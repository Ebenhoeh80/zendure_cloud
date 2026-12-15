"""Live values over the Zendure MQTT broker. Read-only: the feed subscribes and never publishes.

The broker login comes from the cloud login answer. The password is encrypted with the app key
(padding type 1); the access token is the client id. The cloud provides a plain TCP connection.
paho-mqtt reconnects after a lost connection with an exponential delay.
"""

from __future__ import annotations

import base64
import logging
import ssl
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Any

import paho.mqtt.client as mqtt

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
        tls_verify=False,
        username=session.iot_user,
        password=password,
        client_id=session.token,
    )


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
            client.tls_set(cert_reqs=ssl.CERT_NONE)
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
