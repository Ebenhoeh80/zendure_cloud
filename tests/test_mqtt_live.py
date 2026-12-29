import base64
import inspect
import json
import logging
import ssl
from types import SimpleNamespace
from unittest.mock import patch

from cryptography import x509
from cryptography.hazmat.primitives import serialization

from tests import _client  # noqa: F401  (loads the library)
from zendure_client import mqtt_live
from zendure_client.api import DeviceRef, Session
from zendure_client.mapping import as_dict, map_mqtt_energy
from zendure_client.mqtt_live import (
    KEEPALIVE_S,
    LIVE_ENERGY,
    LIVE_REPORT,
    MQTT_TLS_PORT,
    MqttCredentials,
    MqttTlsVerificationError,
    ZendureMqttFeed,
    _verify_zendure_tls_certificate,
    _verify_zendure_tls_chain,
    credentials_from_session,
)

from tests.test_crypto import D, N, PUB

# Synthetic values only. No real account, token, key or device identifier.
TOKEN = "synthetic-token-0001"
IOT_USER = "synthetic-user"
IOT_PASSWORD = "synthetic-password"
HOST = "mq.invalid"
PK_METER, DK_METER = "pk-meter", "dk-meter"
PK_SF, DK_SF = "pk-sf", "dk-sf"
METER_TOPIC = f"/{PK_METER}/{DK_METER}/properties/report"
SF_TOPIC = f"/{PK_SF}/{DK_SF}/properties/energy"
DEVICES = [
    DeviceRef(1, 25, "D", PK_METER, DK_METER, "meter"),
    DeviceRef(2, 22, "O", PK_SF, DK_SF, "solarflow"),
]
CREDS = MqttCredentials(
    host=HOST,
    port=8883,
    username=IOT_USER,
    password=IOT_PASSWORD,
    client_id=TOKEN,
    tls=True,
    tls_verify=True,
)


def _broker_cipher(message: bytes) -> bytes:
    """Seal a message the way the cloud seals the broker password: padding type 1, private key."""
    k = PUB.size
    em = b"\x00\x01" + b"\xff" * (k - len(message) - 3) + b"\x00" + message
    return pow(int.from_bytes(em, "big"), D, N).to_bytes(k, "big")


def _session(**changes) -> Session:
    values = {
        "token": TOKEN,
        "base_url": "https://region.invalid/v2/",
        "user_id": "user-1",
        "iot_url": HOST,
        "iot_user": IOT_USER,
        "iot_password_enc": base64.b64encode(_broker_cipher(IOT_PASSWORD.encode())).decode(),
    }
    values.update(changes)
    return Session(**values)


class FakeClient:
    """Stands in for the paho client. It has no publish method: any publish would fail."""

    def __init__(self, client_id):
        self.client_id = client_id
        self.on_connect = None
        self.on_message = None
        self.subscribed = []
        self.reconnect = None
        self.address = None
        self.calls = []
        self.tls = None
        self.tls_insecure = None
        self.tls_context = None

    def username_pw_set(self, username, password):
        self.username = username
        self.password = password

    def tls_set(self, cert_reqs=None, **kwargs):
        self.tls = cert_reqs
        self.tls_kwargs = kwargs

    def tls_set_context(self, context):
        self.tls_context = context

    def tls_insecure_set(self, value):
        self.tls_insecure = value

    def reconnect_delay_set(self, min_delay=1, max_delay=120):
        self.reconnect = (min_delay, max_delay)

    def connect_async(self, host, port=1883, keepalive=60):
        self.address = (host, port, keepalive)

    def loop_start(self):
        self.calls.append("loop_start")

    def subscribe(self, topic):
        self.subscribed.append(topic)

    def disconnect(self):
        self.calls.append("disconnect")

    def loop_stop(self):
        self.calls.append("loop_stop")


def _start(handler, devices=DEVICES):
    clients = []

    def factory(client_id):
        client = FakeClient(client_id)
        clients.append(client)
        return client

    feed = ZendureMqttFeed(handler, client_factory=factory)
    with patch("zendure_client.mqtt_live._verify_zendure_tls_certificate"):
        feed.start(CREDS, devices)
    return feed, clients[0]


def _connect(client, failed=False):
    client.on_connect(client, None, None, SimpleNamespace(is_failure=failed), None)


def _deliver(client, topic, payload):
    raw = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
    client.on_message(client, None, SimpleNamespace(topic=topic, payload=raw))


def test_password_is_decrypted_and_token_is_the_client_id():
    assert credentials_from_session(_session(), PUB) == CREDS


def test_broker_url_scheme_and_port_are_normalized():
    credentials = credentials_from_session(
        _session(iot_url="mqtts://mqtt-eu.zen-iot.com:8883"), PUB
    )
    assert credentials is not None
    assert credentials.host == "mqtt-eu.zen-iot.com"
    assert credentials.port == 8883

    credentials = credentials_from_session(_session(iot_url="mqtt://mqtt.zen-iot.com:1883"), PUB)
    assert credentials is not None
    assert credentials.host == "mqtt.zen-iot.com"
    assert credentials.port == 8883
    assert credentials.tls is True
    assert credentials.tls_verify is True


def test_missing_iot_data_gives_no_credentials():
    assert credentials_from_session(_session(iot_url=""), PUB) is None
    assert credentials_from_session(_session(iot_user=""), PUB) is None


def test_undecryptable_password_gives_no_credentials():
    broken = base64.b64encode(b"\x00" * PUB.size).decode()
    assert credentials_from_session(_session(iot_password_enc=broken), PUB) is None


def test_tls_credentials_select_tls_port_and_enable_certificate_verification():
    credentials = credentials_from_session(_session(), PUB)
    assert credentials is not None
    assert credentials.port == 8883
    assert credentials.tls is True
    assert credentials.tls_verify is True


def test_verified_tls_start_pins_root_and_keeps_plain_port_available():
    credentials = MqttCredentials(
        host=HOST,
        port=8883,
        username=IOT_USER,
        password=IOT_PASSWORD,
        client_id=TOKEN,
        tls=True,
        tls_verify=True,
    )
    clients = []

    def factory(client_id):
        client = FakeClient(client_id)
        clients.append(client)
        return client

    feed = ZendureMqttFeed(lambda *args: None, client_factory=factory)
    with patch("zendure_client.mqtt_live._verify_zendure_tls_certificate") as verify:
        feed.start(credentials, DEVICES)
    verify.assert_called_once_with(HOST, 8883)
    assert clients[0].tls_context is not None
    assert clients[0].tls_context.check_hostname is False
    assert clients[0].tls_context.verify_mode == ssl.CERT_REQUIRED
    assert clients[0].tls_insecure is False
    assert clients[0].address == (HOST, 8883, KEEPALIVE_S)


def test_tls_without_verification_is_rejected():
    credentials = MqttCredentials(
        host=HOST,
        port=8883,
        username=IOT_USER,
        password=IOT_PASSWORD,
        client_id=TOKEN,
        tls=True,
        tls_verify=False,
    )
    feed = ZendureMqttFeed(lambda *args: None)
    try:
        feed.start(credentials, DEVICES)
    except MqttTlsVerificationError:
        pass
    else:
        raise AssertionError("TLS without certificate verification was accepted")


def test_tls_chain_parse_error_is_rejected():
    try:
        _verify_zendure_tls_chain(b"not-a-certificate", b"not-a-certificate")
    except MqttTlsVerificationError:
        pass
    else:
        raise AssertionError("unparseable TLS chain was accepted")


def test_tls_chain_rejects_another_root():
    leaf = x509.load_pem_x509_certificate(mqtt_live._ZENDURE_MQTT_LEAF.read_bytes())
    try:
        _verify_zendure_tls_chain(
            leaf.public_bytes(serialization.Encoding.DER),
            leaf.public_bytes(serialization.Encoding.DER),
        )
    except MqttTlsVerificationError:
        pass
    else:
        raise AssertionError("different TLS root was accepted")


def test_unrecognized_tls_broker_is_rejected_before_connect():
    try:
        _verify_zendure_tls_certificate("broker.example.invalid", 8883)
    except MqttTlsVerificationError:
        pass
    else:
        raise AssertionError("unrecognized broker hostname was accepted")


def test_pinned_zendure_root_certificate_is_parseable_and_self_signed():
    root = x509.load_pem_x509_certificate(mqtt_live._ZENDURE_MQTT_ROOT.read_bytes())
    assert root.subject == root.issuer
    constraints = root.extensions.get_extension_for_class(x509.BasicConstraints).value
    assert constraints.ca is True


def test_pinned_zendure_leaf_and_root_chain_is_valid():
    leaf = x509.load_pem_x509_certificate(mqtt_live._ZENDURE_MQTT_LEAF.read_bytes())
    root = x509.load_pem_x509_certificate(mqtt_live._ZENDURE_MQTT_ROOT.read_bytes())
    _verify_zendure_tls_chain(
        leaf.public_bytes(serialization.Encoding.DER),
        root.public_bytes(serialization.Encoding.DER),
    )


def test_credentials_hide_secrets_in_repr():
    text = repr(CREDS)
    for secret in (TOKEN, IOT_PASSWORD, IOT_USER, HOST):
        assert secret not in text


def test_energy_message_maps_output_and_charge_hypothesis_values():
    values = as_dict(map_mqtt_energy({"outputPower": 216, "chargePower": 0, "socSet": 1000}))
    assert values["sf_output_power_w"] == {
        "value": 216.0,
        "unit": "W",
        "status": "hypothesis",
        "evidence": "MQTT energy topic; direction not validated",
    }
    assert values["sf_charge_power_w"]["value"] == 0.0
    assert values["sf_charge_power_w"]["status"] == "hypothesis"
    assert values["sf_soc_set_percent"]["value"] == 100.0


def test_missing_energy_fields_are_none_not_zero():
    values = as_dict(map_mqtt_energy({}))
    assert values["sf_output_power_w"]["value"] is None
    assert values["sf_charge_power_w"]["value"] is None


def test_subscribes_only_to_property_topics_of_supported_devices():
    _, client = _start(lambda *args: None, DEVICES + [DeviceRef(3, 99, "", "pk-x", "dk-x", "")])
    _connect(client)
    assert sorted(client.subscribed) == sorted([METER_TOPIC, SF_TOPIC])
    assert client.address == (HOST, MQTT_TLS_PORT, KEEPALIVE_S)


def test_topics_with_wildcards_in_keys_are_not_subscribed():
    _, client = _start(lambda *args: None, [DeviceRef(4, 22, "O", "pk#", "dk", "")])
    _connect(client)
    assert client.subscribed == []


def test_reconnect_delay_is_exponential_up_to_five_minutes():
    _, client = _start(lambda *args: None)
    assert client.reconnect == (1, 300)


def test_refused_connection_subscribes_to_nothing():
    _, client = _start(lambda *args: None)
    _connect(client, failed=True)
    assert client.subscribed == []


def test_energy_message_is_passed_on_with_kind_and_properties():
    received = []
    _, client = _start(lambda *args: received.append(args))
    _connect(client)
    _deliver(client, SF_TOPIC, {"properties": {"outputPower": 216}})
    assert received == [(2, LIVE_ENERGY, {"properties": {"outputPower": 216}, "circuits": []})]


def test_solarflow_pack_data_is_passed_to_the_live_mapper():
    received = []
    _, client = _start(lambda *args: received.append(args))
    _connect(client)
    body = {
        "properties": {"electricLevel": 71, "outputPackPower": 432},
        "packData": [{"totalVol": 4830, "maxVol": 322, "minVol": 321, "maxTemp": 284.1}],
    }
    _deliver(client, SF_TOPIC, body)
    assert received == [
        (
            2,
            LIVE_ENERGY,
            {
                "properties": {
                    **body["properties"],
                    "packData": body["packData"],
                },
                "circuits": [],
            },
        )
    ]


def test_report_message_passes_circuits_on():
    received = []
    _, client = _start(lambda *args: received.append(args))
    _connect(client)
    body = {"properties": {"totalPower": 300}, "circuits": [{"phase": 1, "p": 120}, "junk"]}
    _deliver(client, METER_TOPIC, body)
    assert received == [
        (1, LIVE_REPORT, {"properties": {"totalPower": 300}, "circuits": [{"phase": 1, "p": 120}]})
    ]


def test_unknown_topic_and_invalid_json_are_ignored():
    received = []
    _, client = _start(lambda *args: received.append(args))
    _connect(client)
    _deliver(client, "/other/topic/properties/report", {"properties": {}})
    _deliver(client, SF_TOPIC, b"not json")
    _deliver(client, SF_TOPIC, b"[1, 2]")
    assert received == []


def test_malformed_circuits_are_dropped_and_the_feed_keeps_running():
    received = []
    _, client = _start(lambda *args: received.append(args))
    _connect(client)
    _deliver(client, METER_TOPIC, {"properties": {"totalPower": 300}, "circuits": 5})
    _deliver(client, METER_TOPIC, {"properties": {"totalPower": 301}, "circuits": []})
    assert received == [(1, LIVE_REPORT, {"properties": {"totalPower": 301}, "circuits": []})]


def test_handler_error_does_not_escape_the_network_thread():
    def broken(*args):
        raise RuntimeError("loop closed")

    _, client = _start(broken)
    _connect(client)
    _deliver(client, SF_TOPIC, {"properties": {"outputPower": 1}})


def test_stop_disconnects_and_can_be_called_twice():
    feed, client = _start(lambda *args: None)
    feed.stop()
    feed.stop()
    assert client.calls == ["loop_start", "disconnect", "loop_stop"]


def test_restart_disconnects_the_previous_client():
    clients = []

    def factory(client_id):
        clients.append(FakeClient(client_id))
        return clients[-1]

    feed = ZendureMqttFeed(lambda *args: None, client_factory=factory)
    with patch("zendure_client.mqtt_live._verify_zendure_tls_certificate"):
        feed.start(CREDS, DEVICES)
        feed.start(CREDS, DEVICES)
    assert clients[0].calls[-2:] == ["disconnect", "loop_stop"]


def test_logs_contain_no_secret_identifiers_or_values(caplog):
    caplog.set_level(logging.DEBUG)
    feed, client = _start(lambda *args: None)
    _connect(client)
    _deliver(client, SF_TOPIC, {"properties": {"outputPower": 216}})
    _deliver(client, METER_TOPIC, b"garbage")
    feed.stop()
    assert caplog.text
    for secret in (TOKEN, IOT_PASSWORD, IOT_USER, HOST, PK_SF, DK_SF, PK_METER, DK_METER, "216"):
        assert secret not in caplog.text


def test_module_never_publishes():
    assert ".publish(" not in inspect.getsource(mqtt_live)
