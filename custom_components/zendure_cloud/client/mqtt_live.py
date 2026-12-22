"""Live values over the Zendure MQTT broker. Read-only: the feed subscribes and never publishes.

The broker login comes from the cloud login answer. The password is encrypted with the app key
(padding type 1); the access token is the client id. Plain TCP remains the compatibility default.
When TLS is enabled, the live connection preflights the pinned Zendure EMQ RootCA and leaf chain.
paho-mqtt reconnects after a lost connection with an exponential delay.
"""

from __future__ import annotations

import base64
import logging
import socket
import ssl
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import paho.mqtt.client as mqtt
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from .api import DeviceRef, Session
from .crypto import RsaPublicKey, pkcs1_public_decrypt
from .mqtt_feed import ENERGY_SUFFIX, REPORT_SUFFIX, parse_report

_LOGGER = logging.getLogger(__name__)

MQTT_PORT = 1883
MQTT_TLS_PORT = 8883
KEEPALIVE_S = 30
RECONNECT_MIN_S = 1
RECONNECT_MAX_S = 300

LIVE_REPORT = "report"
LIVE_ENERGY = "energy"

MessageHandler = Callable[[int, str, dict[str, Any]], None]
ClientFactory = Callable[[str], Any]


@dataclass(frozen=True)
class MqttCredentials:
    host: str = field(repr=False)
    port: int
    username: str = field(repr=False)
    password: str = field(repr=False)
    client_id: str = field(repr=False)
    tls: bool = False
    tls_verify: bool = False


def credentials_from_session(
    session: Session,
    key: RsaPublicKey,
    *,
    mqtt_tls: bool = False,
) -> MqttCredentials | None:
    """Broker login from the cloud login answer. None if the answer has no usable IoT data."""
    if not (session.iot_url and session.iot_user and session.iot_password_enc and session.token):
        return None
    try:
        password = pkcs1_public_decrypt(key, base64.b64decode(session.iot_password_enc)).decode(
            "utf-8"
        )
    except ValueError:
        _LOGGER.debug("Broker password could not be decrypted")
        return None
    if not password:
        return None
    broker_host = session.iot_url.strip()
    if broker_host.startswith("mqtt://"):
        broker_host = broker_host[len("mqtt://") :]
    if broker_host.startswith("mqtts://"):
        broker_host = broker_host[len("mqtts://") :]
    for port in (1883, 8883):
        suffix = f":{port}"
        if broker_host.endswith(suffix):
            broker_host = broker_host[: -len(suffix)]
            break
    return MqttCredentials(
        host=broker_host,
        port=MQTT_TLS_PORT if mqtt_tls else MQTT_PORT,
        tls=mqtt_tls,
        tls_verify=mqtt_tls,
        username=session.iot_user,
        password=password,
        client_id=session.token,
    )


_ZENDURE_MQTT_TLS_HOSTS = frozenset(
    ("mqtt.zen-iot.com", "mqtt-eu.zen-iot.com", "mqtteu.zen-iot.com")
)
_ZENDURE_MQTT_ROOT = (
    Path(__file__).resolve().parent.parent / "certificates" / "zendure_mqtt_root.pem"
)
_ZENDURE_MQTT_LEAF = (
    Path(__file__).resolve().parent.parent / "certificates" / "zendure_mqtt_leaf.pem"
)


class MqttTlsVerificationError(ConnectionError):
    """The Zendure broker certificate chain does not match the pinned trust anchor."""


def _verify_zendure_tls_chain(leaf_der: bytes, peer_root_der: bytes) -> None:
    """Validate a Zendure leaf and private RootCA chain by pinned DER and signatures."""
    root_pem = _ZENDURE_MQTT_ROOT.read_bytes()
    pinned_root = x509.load_pem_x509_certificate(root_pem)

    try:
        leaf = x509.load_der_x509_certificate(leaf_der)
        peer_root = x509.load_der_x509_certificate(peer_root_der)
        pinned_root_der = pinned_root.public_bytes(serialization.Encoding.DER)
    except ValueError as err:
        raise MqttTlsVerificationError("broker certificate could not be parsed") from err

    if peer_root.public_bytes(serialization.Encoding.DER) != pinned_root_der:
        raise MqttTlsVerificationError("broker root certificate changed")

    now = datetime.now(UTC)
    if now < leaf.not_valid_before_utc or now > leaf.not_valid_after_utc:
        raise MqttTlsVerificationError("broker leaf certificate is not currently valid")
    if now < pinned_root.not_valid_before_utc or now > pinned_root.not_valid_after_utc:
        raise MqttTlsVerificationError("pinned Zendure root certificate is not currently valid")
    if leaf.issuer != pinned_root.subject:
        raise MqttTlsVerificationError("broker leaf issuer does not match the pinned root")

    try:
        root_public_key = pinned_root.public_key()
        if not isinstance(root_public_key, rsa.RSAPublicKey):
            raise MqttTlsVerificationError("pinned root public key is not RSA")
        root_hash = pinned_root.signature_hash_algorithm
        leaf_hash = leaf.signature_hash_algorithm
        if root_hash is None or leaf_hash is None:
            raise MqttTlsVerificationError("broker certificate signature algorithm is unavailable")
        root_public_key.verify(
            pinned_root.signature,
            pinned_root.tbs_certificate_bytes,
            padding.PKCS1v15(),
            root_hash,
        )
        root_public_key.verify(
            leaf.signature,
            leaf.tbs_certificate_bytes,
            padding.PKCS1v15(),
            leaf_hash,
        )
    except InvalidSignature as err:
        raise MqttTlsVerificationError("broker certificate signature is invalid") from err


def _verify_zendure_tls_certificate(  # pragma: no cover - live broker network boundary
    host: str, port: int, timeout_s: float = 10.0
) -> None:
    """Pin the live Zendure MQTT TLS chain and its validity when TLS is selected.

    The Zendure EMQ chain uses a private RootCA and may not expose a DNS SAN.  It is therefore
    verified by the pinned RootCA DER, issuer/subject identity, validity, and RSA signatures rather
    than by Python's public-CA/hostname check.  The broker hostname is still restricted to the
    documented Zendure MQTT hostnames.
    """
    normalized = host.strip().lower().rstrip(".")
    if not normalized:  # pragma: no cover - defensive constant guard
        raise MqttTlsVerificationError("empty broker hostname")
    if normalized not in _ZENDURE_MQTT_TLS_HOSTS:
        raise MqttTlsVerificationError("broker hostname is not a Zendure MQTT host")

    context = ssl._create_unverified_context()
    context.check_hostname = False
    try:
        with socket.create_connection((normalized, port), timeout=timeout_s) as raw:
            with context.wrap_socket(raw, server_hostname=normalized) as tls_socket:
                if hasattr(tls_socket, "get_unverified_chain"):
                    chain = tls_socket.get_unverified_chain()
                else:
                    leaf_der = tls_socket.getpeercert(binary_form=True)
                    if leaf_der is None:
                        raise MqttTlsVerificationError("broker returned no leaf certificate")
                    chain = [leaf_der]
    except (OSError, ssl.SSLError) as err:
        raise MqttTlsVerificationError("TLS connection failed") from err

    if not chain:
        raise MqttTlsVerificationError("broker returned no certificate")

    leaf_der = chain[0]
    root_from_peer = chain[-1]
    _verify_zendure_tls_chain(leaf_der, root_from_peer)


def _paho_client(client_id: str) -> mqtt.Client:
    return mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2, client_id=client_id, protocol=mqtt.MQTTv311
    )


def _is_plain_segment(text: str) -> bool:
    return bool(text) and not any(char in text for char in "/+#")


def _routes(devices: Iterable[DeviceRef]) -> dict[str, tuple[int, str]]:
    """Topic -> (device id, message kind) for each supported device with usable keys."""
    routes: dict[str, tuple[int, str]] = {}
    for device in devices:
        if device.is_meter:
            suffix, kind = REPORT_SUFFIX, LIVE_REPORT
        elif device.is_solarflow:
            suffix, kind = ENERGY_SUFFIX, LIVE_ENERGY
        else:
            continue
        if not (_is_plain_segment(device.product_key) and _is_plain_segment(device.device_key)):
            continue
        routes[f"/{device.product_key}/{device.device_key}{suffix}"] = (device.device_id, kind)
    return routes


class ZendureMqttFeed:
    """Subscribes to the property topic of each device and passes parsed messages on.

    on_message(device_id, kind, payload) is called from the MQTT thread. The payload has the
    keys "properties" and "circuits", as returned by parse_report().
    """

    def __init__(
        self, on_message: MessageHandler, client_factory: ClientFactory = _paho_client
    ) -> None:
        self._handler = on_message
        self._client_factory = client_factory
        self._client: Any = None
        self._routes: dict[str, tuple[int, str]] = {}

    def start(self, credentials: MqttCredentials, devices: Iterable[DeviceRef]) -> None:
        """Connect in the background and return at once; paho retries until the broker answers."""
        self.stop()
        self._routes = _routes(devices)
        client = self._client_factory(credentials.client_id)
        client.username_pw_set(credentials.username, credentials.password)
        client.on_connect = self._on_connect
        client.on_message = self._on_message
        client.reconnect_delay_set(min_delay=RECONNECT_MIN_S, max_delay=RECONNECT_MAX_S)
        if credentials.tls:
            if credentials.tls_verify:
                _verify_zendure_tls_certificate(credentials.host, credentials.port)
                client.tls_set(
                    ca_certs=str(_ZENDURE_MQTT_ROOT),
                    cert_reqs=ssl.CERT_REQUIRED,
                    tls_version=ssl.PROTOCOL_TLS_CLIENT,
                )
                # The broker uses a private RootCA and may not expose a public DNS SAN.
                # Certificate chain verification remains CERT_REQUIRED; only hostname checking
                # is disabled after the separate Zendure host allowlist and chain preflight.
                client.tls_insecure_set(True)
            else:
                raise MqttTlsVerificationError("TLS verification is required")
        self._client = client
        client.connect_async(credentials.host, credentials.port, keepalive=KEEPALIVE_S)
        client.loop_start()

    def stop(self) -> None:
        client, self._client = self._client, None
        if client is not None:
            client.disconnect()
            client.loop_stop()

    def _on_connect(
        self, client: Any, userdata: Any, flags: Any, reason_code: Any, properties: Any = None
    ) -> None:
        if reason_code.is_failure:
            _LOGGER.debug("MQTT broker refused the connection, retrying later")
            return
        for topic in self._routes:
            client.subscribe(topic)
        _LOGGER.debug("MQTT connected, subscribed to %d topics", len(self._routes))

    def _on_message(self, client: Any, userdata: Any, message: Any) -> None:
        route = self._routes.get(message.topic)
        if route is None:
            return
        device_id, kind = route
        try:
            properties, circuits = parse_report(message.payload)
        except (ValueError, TypeError, KeyError, IndexError) as err:
            _LOGGER.debug("Ignored a %s message (%s)", kind, type(err).__name__)
            return
        _LOGGER.debug("Received a %s message", kind)
        try:
            self._handler(device_id, kind, {"properties": properties, "circuits": circuits})
        except Exception as err:
            # An exception here would end the paho network thread and with it the live feed.
            _LOGGER.debug("Live message dropped (%s)", type(err).__name__)
