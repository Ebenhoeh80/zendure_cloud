"""Live MQTT in the coordinator: merge with the cloud poll, failure isolation, shutdown.

The cloud is replaced by a fake with the same async interface as ZendureApi. The MQTT feed is
replaced by a fake that records its start and lets the test push messages. No socket is opened.
"""

import base64
import contextlib
import json
import pathlib
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant import config_entries
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zendure_cloud import coordinator as coordinator_module
from custom_components.zendure_cloud.client import AuthError, DeviceRef, Session
from custom_components.zendure_cloud.const import CONF_ACCOUNT, CONF_PASSWORD, DOMAIN
from custom_components.zendure_cloud.coordinator import MQTT_MAX_AGE_S
from tests.test_crypto import D, E, N, build_spki_base64

FIXTURE = pathlib.Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "snapshot.json"
SNAPSHOT = json.loads(FIXTURE.read_text(encoding="utf-8"))
METER_DETAIL = SNAPSHOT["meter_detail"]
SF_DETAIL = SNAPSHOT["solarflow_detail"]
ACCOUNT = "user@example.invalid"
TEST_APP_PUBLIC_KEY_B64 = build_spki_base64(N, E)
CONFIG = {CONF_ACCOUNT: ACCOUNT, CONF_PASSWORD: "synthetic-password"}
IOT_PASSWORD = "synthetic-iot-password"


def _seal(message: bytes) -> str:
    """Seal like the cloud does for the broker password: padding type 1 with the private key."""
    k = (N.bit_length() + 7) // 8
    em = b"\x00\x01" + b"\xff" * (k - len(message) - 3) + b"\x00" + message
    return base64.b64encode(pow(int.from_bytes(em, "big"), D, N).to_bytes(k, "big")).decode()


SEALED_IOT_PASSWORD = _seal(IOT_PASSWORD.encode())


class FakeApi:
    """Same async interface as ZendureApi, no network. Login includes broker data unless disabled."""

    iot_url = "mq.invalid"

    def __init__(self, session, key, base_url=None, timeout_s=None):
        self._key = key

    async def login(self, account, password):
        return Session(
            token="synthetic-token",
            base_url="https://fake.invalid/v2/",
            user_id="user-1",
            iot_url=FakeApi.iot_url,
            iot_user="synthetic-user",
            iot_password_enc=SEALED_IOT_PASSWORD,
        )

    async def list_devices(self):
        return [DeviceRef(1, 25, "D", "pk1", "dk1", ""), DeviceRef(2, 22, "O", "pk2", "dk2", "")]

    async def meter_detail(self, device):
        return METER_DETAIL

    async def solarflow_detail(self, device):
        return SF_DETAIL


class FakeFeed:
    """Stands in for ZendureMqttFeed: no thread, no socket."""

    created: list = []
    fail_start = False

    def __init__(self, on_message):
        self.on_message = on_message
        self.started = None
        self.stopped = False
        FakeFeed.created.append(self)

    def start(self, credentials, devices):
        if FakeFeed.fail_start:
            raise OSError("broker unreachable")
        self.started = (credentials, [d.device_id for d in devices])

    def stop(self):
        self.stopped = True


@pytest.fixture(autouse=True)
def _reset_fakes():
    FakeFeed.created = []
    FakeFeed.fail_start = False
    FakeApi.iot_url = "mq.invalid"
    yield
    FakeFeed.created = []
    FakeFeed.fail_start = False
    FakeApi.iot_url = "mq.invalid"


@contextlib.contextmanager
def _patched():
    with (
        patch(
            "custom_components.zendure_cloud.coordinator.APP_PUBLIC_KEY_B64",
            TEST_APP_PUBLIC_KEY_B64,
        ),
        patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi),
        patch("custom_components.zendure_cloud.coordinator.ZendureMqttFeed", FakeFeed),
    ):
        yield


async def _setup(hass) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with _patched():
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


def _state(hass, unique_id: str):
    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, unique_id)
    assert entity_id is not None, unique_id
    return hass.states.get(entity_id)


async def test_feed_starts_with_decrypted_broker_login_and_supported_devices(
    hass, enable_custom_integrations
):
    await _setup(hass)
    assert len(FakeFeed.created) == 1
    credentials, device_ids = FakeFeed.created[0].started
    assert credentials.host == "mq.invalid"
    assert credentials.username == "synthetic-user"
    assert credentials.password == IOT_PASSWORD
    assert credentials.client_id == "synthetic-token"
    assert device_ids == [1, 2]


async def test_live_report_updates_meter_and_keeps_other_values(hass, enable_custom_integrations):
    entry = await _setup(hass)
    before = float(_state(hass, "1_meter_energy_total_kwh").state)
    FakeFeed.created[0].on_message(
        1, "report", {"properties": {"totalPower": 300}, "circuits": [{"phase": 1, "p": 120}]}
    )
    await hass.async_block_till_done()
    assert float(_state(hass, "1_meter_power_w").state) == 300.0
    assert float(_state(hass, "1_meter_phase1_w").state) == 120.0
    assert float(_state(hass, "1_meter_energy_total_kwh").state) == before
    assert float(_state(hass, "2_sf_soc_percent").state) == 10.0
    assert entry.runtime_data.last_update_success


async def test_live_energy_message_adds_hypothesis_values(hass, enable_custom_integrations):
    entry = await _setup(hass)
    FakeFeed.created[0].on_message(
        2,
        "energy",
        {
            "properties": {
                "outputPower": 216,
                "chargePower": 0,
                "electricLevel": 71,
                "minSoc": 150,
                "socSet": 800,
                "outputPackPower": 432,
                "packInputPower": 12,
                "packData": [
                    {
                        "totalVol": 4830,
                        "maxVol": 322,
                        "minVol": 321,
                        "maxTemp": 284.1,
                    }
                ],
            },
            "circuits": [],
        },
    )
    await hass.async_block_till_done()
    values = entry.runtime_data.data[2].values
    assert values["sf_output_power_w"].value == 216.0
    assert values["sf_output_power_w"].status == "hypothesis"
    assert values["sf_charge_power_w"].value == 0.0
    assert values["sf_soc_percent"].value == 71.0
    assert values["sf_soc_min_percent"].value == 15.0
    assert values["sf_soc_set_percent"].value == 80.0
    assert values["sf_pack_output_power_w"].value == 432.0
    assert values["sf_pack_input_power_w"].value == 12.0
    assert values["sf_battery_power_w"].value == 420.0
    assert abs(values["sf_pack_voltage_v"].value - 48.30) < 0.01
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, "2_sf_output_power_w")
    assert registry.async_get(entity_id).disabled_by is not None


async def test_live_value_survives_cloud_poll_and_expires_afterwards(
    hass, enable_custom_integrations
):
    entry = await _setup(hass)
    clock = [1000.0]
    with patch.object(coordinator_module, "monotonic", lambda: clock[0]):
        FakeFeed.created[0].on_message(1, "report", {"properties": {"totalPower": 300}})
        await hass.async_block_till_done()
        clock[0] = 1010.0
        with _patched():
            await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert float(_state(hass, "1_meter_power_w").state) == 300.0

        clock[0] = 1000.0 + MQTT_MAX_AGE_S + 1
        with _patched():
            await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
    assert float(_state(hass, "1_meter_power_w").state) == 177.0


async def test_live_value_times_out_without_a_following_poll(hass, enable_custom_integrations):
    await _setup(hass)
    callbacks = []

    def capture_call_later(delay, callback, *args):
        callbacks.append((delay, callback))
        return SimpleNamespace(cancel=lambda: None)

    with patch.object(hass.loop, "call_later", side_effect=capture_call_later):
        FakeFeed.created[0].on_message(1, "report", {"properties": {"totalPower": 300}})
        await hass.async_block_till_done()
        assert float(_state(hass, "1_meter_power_w").state) == 300.0

    matching = [callback for delay, callback in callbacks if delay == MQTT_MAX_AGE_S + 1]
    assert len(matching) == 1
    matching[0]()
    await hass.async_block_till_done()
    assert float(_state(hass, "1_meter_power_w").state) == 177.0


async def test_cloud_poll_does_not_restart_the_feed(hass, enable_custom_integrations):
    entry = await _setup(hass)
    with _patched():
        await entry.runtime_data.async_refresh()
    assert len(FakeFeed.created) == 1
    assert not FakeFeed.created[0].stopped


async def test_live_message_keeps_the_cloud_poll_timer(hass, enable_custom_integrations):
    entry = await _setup(hass)
    FakeFeed.created[0].on_message(2, "energy", {"properties": {"outputPower": 5}})
    await hass.async_block_till_done()
    assert entry.runtime_data._unsub_refresh is not None


async def test_feed_start_failure_keeps_cloud_polling(hass, enable_custom_integrations):
    FakeFeed.fail_start = True
    entry = await _setup(hass)
    assert entry.state is config_entries.ConfigEntryState.LOADED
    assert entry.runtime_data.last_update_success
    assert float(_state(hass, "1_meter_power_w").state) == 177.0
    with _patched():
        await entry.runtime_data.async_refresh()
    assert entry.runtime_data.last_update_success
    assert "sf_output_power_w" not in entry.runtime_data.data[2].values


async def test_login_without_broker_data_starts_no_feed(hass, enable_custom_integrations):
    FakeApi.iot_url = ""
    entry = await _setup(hass)
    assert entry.state is config_entries.ConfigEntryState.LOADED
    assert FakeFeed.created == []
    assert float(_state(hass, "1_meter_power_w").state) == 177.0


async def test_live_message_for_unknown_device_is_ignored(hass, enable_custom_integrations):
    entry = await _setup(hass)
    FakeFeed.created[0].on_message(99, "report", {"properties": {"totalPower": 1}})
    await hass.async_block_till_done()
    assert sorted(entry.runtime_data.data) == [1, 2]
    assert float(_state(hass, "1_meter_power_w").state) == 177.0


async def test_unload_stops_the_feed(hass, enable_custom_integrations):
    entry = await _setup(hass)
    feed = FakeFeed.created[0]
    assert float(_state(hass, "1_meter_power_w").state) == 177.0
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert feed.stopped

    feed.on_message(1, "report", {"properties": {"totalPower": 999}})
    await hass.async_block_till_done()
    assert _state(hass, "1_meter_power_w").state == "unavailable"


async def test_rejected_sign_in_stops_the_live_feed(hass, enable_custom_integrations):
    entry = await _setup(hass)
    feed = FakeFeed.created[0]
    api = entry.runtime_data._api

    async def rejected(*args, **kwargs):
        raise AuthError(401, "session not accepted")

    with patch.object(api, "list_devices", rejected), patch.object(api, "login", rejected):
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
    assert feed.stopped
    assert entry.runtime_data._live_feed is None
    assert not entry.runtime_data.last_update_success
