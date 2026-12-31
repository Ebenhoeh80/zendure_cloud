"""HTTPS-backed HEMS limits and restored SolarFlow power hypotheses."""

import json
import pathlib
from unittest.mock import patch

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zendure_cloud import coordinator as coordinator_module
from custom_components.zendure_cloud.client import ApiError, DeviceRef, Session
from custom_components.zendure_cloud.const import CONF_ACCOUNT, CONF_PASSWORD, DOMAIN
from custom_components.zendure_cloud.coordinator import DETAIL_MAX_AGE_S

FIXTURE = pathlib.Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "snapshot.json"
SNAPSHOT = json.loads(FIXTURE.read_text(encoding="utf-8"))
METER_DETAIL = SNAPSHOT["meter_detail"]
SF_DETAIL = SNAPSHOT["solarflow_detail"]
CONFIG = {CONF_ACCOUNT: "user@example.invalid", CONF_PASSWORD: "synthetic-password"}
HEMS_DETAIL = {"id": 101, "chargeLimit": 1200, "dischargeLimit": 800, "currentLimit": 63}


class FakeApi:
    """Same async interface as ZendureApi, no network."""

    hems_details: list[dict] = [HEMS_DETAIL]
    hems_error: Exception | None = None

    def __init__(self, session, key, base_url=None, timeout_s=None):
        self._key = key

    async def login(self, account, password):
        return Session(
            token="fake-token",
            base_url="https://fake.invalid/v2/",
            user_id="user-1",
        )

    async def list_devices(self):
        return [DeviceRef(1, 25, "D", "pk1", "dk1", ""), DeviceRef(2, 22, "O", "pk2", "dk2", "")]

    async def meter_detail(self, device):
        return METER_DETAIL

    async def solarflow_detail(self, device):
        return SF_DETAIL

    async def hems_system_details(self):
        if FakeApi.hems_error is not None:
            raise FakeApi.hems_error
        return list(FakeApi.hems_details)


async def _setup_entry(hass) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def test_hems_limits_are_entities_on_a_hems_device(hass, enable_custom_integrations):
    FakeApi.hems_details = [HEMS_DETAIL]
    FakeApi.hems_error = None
    entry = await _setup_entry(hass)
    registry = er.async_get(hass)
    devices = dr.async_get(hass)

    for key, expected in (
        ("hems_charge_limit_w", "1200.0"),
        ("hems_discharge_limit_w", "800.0"),
        ("hems_current_limit_a", "63.0"),
    ):
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"hems_101_{key}")
        assert entity_id is not None, key
        state = hass.states.get(entity_id)
        assert state is not None
        assert float(state.state) == float(expected)
        assert state.attributes["evidence_status"] == "verified"
    device = devices.async_get_device_by_identifier((DOMAIN, "hems_101"), entry.entry_id)
    assert device is not None
    assert device.model == "HEMS"
    assert entry.runtime_data.data["hems_101"].kind == "hems"


async def test_restored_solarflow_power_entities_are_hypotheses_disabled_by_default(
    hass, enable_custom_integrations
):
    FakeApi.hems_details = []
    FakeApi.hems_error = None
    entry = await _setup_entry(hass)
    registry = er.async_get(hass)
    for key in ("sf_output_power_w", "sf_charge_power_w"):
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"2_{key}")
        assert entity_id is not None, key
        assert registry.async_get(entity_id).disabled_by is not None
        measurement = entry.runtime_data.data[2].values[key]
        assert measurement.value == 0.0
        assert measurement.status == "hypothesis"


async def test_hems_limit_change_updates_the_entity(hass, enable_custom_integrations):
    FakeApi.hems_details = [HEMS_DETAIL]
    FakeApi.hems_error = None
    entry = await _setup_entry(hass)
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, "hems_101_hems_charge_limit_w")
    assert entity_id is not None

    FakeApi.hems_details = [{**HEMS_DETAIL, "chargeLimit": 1000}]
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()

    assert float(hass.states.get(entity_id).state) == 1000.0


async def test_hems_failure_keeps_devices_and_holds_then_drops_hems(
    hass, enable_custom_integrations
):
    clock = [1000.0]
    FakeApi.hems_details = [HEMS_DETAIL]
    FakeApi.hems_error = None
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with patch.object(coordinator_module, "monotonic", lambda: clock[0]):
        with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()
        coordinator = entry.runtime_data
        registry = er.async_get(hass)
        hems_entity = registry.async_get_entity_id("sensor", DOMAIN, "hems_101_hems_charge_limit_w")
        assert hems_entity is not None
        FakeApi.hems_error = ApiError(500, "server")
        clock[0] += DETAIL_MAX_AGE_S + 1
        with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
            await coordinator.async_refresh()
            await hass.async_block_till_done()

    assert set(coordinator.data) == {1, 2}
    assert hass.states.get(hems_entity).state == STATE_UNAVAILABLE
    assert registry.async_get_entity_id("sensor", DOMAIN, "1_meter_power_w") is not None


async def test_malformed_hems_details_are_ignored(hass, enable_custom_integrations):
    FakeApi.hems_details = [
        {"chargeLimit": 1200},
        {"id": 102},
        {"id": 103, "chargeLimit": None, "dischargeLimit": None, "currentLimit": None},
    ]
    FakeApi.hems_error = None
    entry = await _setup_entry(hass)

    assert set(entry.runtime_data.data) == {1, 2}
    registry = er.async_get(hass)
    assert registry.async_get_entity_id("sensor", DOMAIN, "hems_102_hems_charge_limit_w") is None
    assert registry.async_get_entity_id("sensor", DOMAIN, "1_meter_power_w") is not None
