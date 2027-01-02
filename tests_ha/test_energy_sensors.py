"""Calculated SolarFlow energy totals: entities for the energy dashboard, and a restart.

The Zendure cloud is replaced by a fake with the same async interface as ZendureApi.
"""

import json
import pathlib
from datetime import datetime
from unittest.mock import patch

import pytest
from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.const import UnitOfEnergy
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zendure_cloud import coordinator as coordinator_module
from custom_components.zendure_cloud.client import DERIVED, DeviceRef, Session
from custom_components.zendure_cloud.const import (
    CONF_ACCOUNT,
    CONF_PASSWORD,
    CONF_POLL_INTERVAL_S,
    DOMAIN,
)
from custom_components.zendure_cloud.energy import KWH_PER_WS
from custom_components.zendure_cloud.sensor import SENSORS

FIXTURE = pathlib.Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "snapshot.json"
METER_DETAIL = json.loads(FIXTURE.read_text(encoding="utf-8"))["meter_detail"]
SF_DETAIL = json.loads(FIXTURE.read_text(encoding="utf-8"))["solarflow_detail"]
# The PV total is the sum of the four channels (235 W); solarInputPower (500 W) is not used.
SAMPLE_DETAIL = {
    **SF_DETAIL,
    "outputPackPower": 800,
    "packInputPower": 300,
    "solarInputPower": 500,
    "pvPower1": 110,
    "pvPower2": 0,
    "pvPower3": 125,
    "pvPower4": 0,
}
PV_SUM_W = 235
CONFIG = {
    CONF_ACCOUNT: "user@example.invalid",
    CONF_PASSWORD: "correct-password",
}
STORE_KEY_PREFIX = f"{DOMAIN}.energy."


class FakeApi:
    """Same async interface as ZendureApi, no network. One meter and one SolarFlow device."""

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
        return SAMPLE_DETAIL

    async def hems_system_details(self):
        return []


async def _setup_entry(hass, entry: MockConfigEntry) -> MockConfigEntry:
    entry.add_to_hass(hass)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


def _totals(entry: MockConfigEntry) -> dict[str, float]:
    values = entry.runtime_data.data[2].values
    return {
        "charge": values["sf_pack_charge_total_kwh"].value,
        "discharge": values["sf_pack_discharge_total_kwh"].value,
        "pv": values["sf_pv_total_kwh"].value,
    }


async def test_totals_are_energy_sensors_for_the_energy_dashboard(hass, enable_custom_integrations):
    await _setup_entry(hass, MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1"))
    registry = er.async_get(hass)
    for key in ("sf_pack_charge_total_kwh", "sf_pack_discharge_total_kwh"):
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"2_{key}")
        assert entity_id is not None, key
        state = hass.states.get(entity_id)
        assert state is not None, key
        assert state.attributes["device_class"] == "energy"
        assert state.attributes["state_class"] == "total_increasing"
        assert state.attributes["unit_of_measurement"] == "kWh"
        assert registry.async_get(entity_id).disabled_by is None


async def test_d0_daily_reset_sensors_have_total_with_last_reset(hass, enable_custom_integrations):
    await _setup_entry(hass, MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1"))
    registry = er.async_get(hass)
    for key in ("meter_energy_today_kwh", "meter_export_today_kwh"):
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"1_{key}")
        assert entity_id is not None, key
        state = hass.states.get(entity_id)
        assert state is not None, key
        assert state.attributes["device_class"] == "energy"
        assert state.attributes["state_class"] == "total"
        assert state.attributes["unit_of_measurement"] == "kWh"
        last_reset = state.attributes.get("last_reset")
        assert last_reset is not None
        parsed = datetime.fromisoformat(last_reset)
        assert parsed.hour == 0
        assert parsed.minute == 0
        assert parsed.second == 0
        assert parsed.utcoffset() is not None
        assert parsed.utcoffset().total_seconds() == 0
        description = next(d for d in SENSORS if d.key == key)
        assert description.state_class is SensorStateClass.TOTAL


def test_solarflow_daily_energy_is_reset_aware_total() -> None:
    description = next(d for d in SENSORS if d.key == "sf_today_energy_kwh")
    assert description.status_default == "hypothesis"
    assert description.state_class is SensorStateClass.TOTAL


async def test_pv_total_is_enabled_visible_and_derived(hass, enable_custom_integrations):
    await _setup_entry(hass, MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1"))
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, "2_sf_pv_total_kwh")
    assert entity_id is not None
    entry = registry.async_get(entity_id)
    assert entry.disabled_by is None
    assert entry.entity_category is None
    assert hass.states.get(entity_id).attributes["evidence_status"] == DERIVED
    description = next(d for d in SENSORS if d.key == "sf_pv_total_kwh")
    assert description.status_default == DERIVED
    assert description.device_class is SensorDeviceClass.ENERGY
    assert description.state_class is SensorStateClass.TOTAL_INCREASING
    assert description.native_unit_of_measurement == UnitOfEnergy.KILO_WATT_HOUR


async def _pv_total_after_two_polls(hass, detail: dict) -> float:
    clock = [1000.0]

    async def solarflow_detail(self, device):
        return detail

    with (
        patch.object(coordinator_module, "wall_time", lambda: clock[0]),
        patch.object(FakeApi, "solarflow_detail", solarflow_detail),
    ):
        entry = await _setup_entry(
            hass, MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
        )
        for _ in range(2):
            clock[0] += 60
            await entry.runtime_data.async_refresh()
            await hass.async_block_till_done()
    return _totals(entry)["pv"]


async def test_missing_pv_channel_counts_as_zero(hass, enable_custom_integrations):
    detail = {key: value for key, value in SAMPLE_DETAIL.items() if key != "pvPower3"}
    pv = await _pv_total_after_two_polls(hass, detail)
    assert pv == pytest.approx(2 * 110 * 60 * KWH_PER_WS)


async def test_pv_total_integrates_nothing_without_any_pv_channel(hass, enable_custom_integrations):
    detail = {key: value for key, value in SAMPLE_DETAIL.items() if not key.startswith("pvPower")}
    pv = await _pv_total_after_two_polls(hass, detail)
    assert pv == 0.0


async def test_totals_grow_by_the_trapezoid_of_each_poll(hass, enable_custom_integrations):
    clock = [1000.0]
    with patch.object(coordinator_module, "wall_time", lambda: clock[0]):
        entry = await _setup_entry(
            hass, MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
        )
        for _ in range(2):
            clock[0] += 60
            await entry.runtime_data.async_refresh()
            await hass.async_block_till_done()
    totals = _totals(entry)
    assert totals["charge"] == pytest.approx(2 * 800 * 60 * KWH_PER_WS)
    assert totals["discharge"] == pytest.approx(2 * 300 * 60 * KWH_PER_WS)
    assert totals["pv"] == pytest.approx(2 * PV_SUM_W * 60 * KWH_PER_WS)


async def test_totals_survive_a_restart(hass, enable_custom_integrations, hass_storage):
    clock = [1000.0]
    with patch.object(coordinator_module, "wall_time", lambda: clock[0]):
        entry = await _setup_entry(
            hass, MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
        )
        for _ in range(2):
            clock[0] += 60
            await entry.runtime_data.async_refresh()
            await hass.async_block_till_done()
        before = _totals(entry)

        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
        stored = hass_storage[f"{STORE_KEY_PREFIX}{entry.entry_id}"]["data"]
        assert stored["2"]["charge"]["kwh"] == pytest.approx(before["charge"])

        clock[0] += 60
        with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()
    after = _totals(entry)
    assert after["charge"] == pytest.approx(before["charge"] + 800 * 60 * KWH_PER_WS)
    assert after["discharge"] == pytest.approx(before["discharge"] + 300 * 60 * KWH_PER_WS)
    assert after["pv"] == pytest.approx(before["pv"] + PV_SUM_W * 60 * KWH_PER_WS)


async def test_unreadable_stored_totals_start_at_zero(
    hass, enable_custom_integrations, hass_storage, caplog
):
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    hass_storage[f"{STORE_KEY_PREFIX}{entry.entry_id}"] = {
        "version": 1,
        "minor_version": 1,
        "key": f"{STORE_KEY_PREFIX}{entry.entry_id}",
        "data": ["not a totals structure"],
    }
    await _setup_entry(hass, entry)
    assert all(value == 0.0 for value in _totals(entry).values())
    messages = [r.getMessage() for r in caplog.records if r.name.startswith("custom_components")]
    assert any("could not be restored" in message for message in messages)
    assert not any("not a totals structure" in message for message in messages)


async def test_damaged_totals_are_replaced_at_shutdown(
    hass, enable_custom_integrations, hass_storage
):
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    key = f"{STORE_KEY_PREFIX}{entry.entry_id}"
    hass_storage[key] = {"version": 1, "minor_version": 1, "key": key, "data": ["damaged"]}
    await _setup_entry(hass, entry)
    assert all(value == 0.0 for value in _totals(entry).values())

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass_storage[key]["data"]["2"]["charge"]["kwh"] == 0.0


async def test_read_error_keeps_stored_totals_and_retries_on_next_poll(
    hass, enable_custom_integrations, hass_storage, caplog
):
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    key = f"{STORE_KEY_PREFIX}{entry.entry_id}"
    stored = {"2": {"charge": {"kwh": 5.0, "last_s": None, "last_w": 0.0}}}
    hass_storage[key] = {"version": 1, "minor_version": 1, "key": key, "data": stored}
    with patch.object(Store, "async_load", side_effect=HomeAssistantError("busy")):
        await _setup_entry(hass, entry)
    assert "sf_pack_charge_total_kwh" not in entry.runtime_data.data[2].values
    assert hass_storage[key]["data"] == stored

    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert _totals(entry)["charge"] == pytest.approx(5.0)
    messages = [r.getMessage() for r in caplog.records if r.name.startswith("custom_components")]
    assert any("retrying on the next poll" in message for message in messages)


async def test_totals_are_saved_at_least_every_minute_at_a_ten_second_interval(
    hass, enable_custom_integrations, hass_storage
):
    clock = [1000.0]
    saves: list[float] = []
    real_save = Store.async_save

    async def record_save(store, data):
        saves.append(clock[0])
        await real_save(store, data)

    entry = MockConfigEntry(
        domain=DOMAIN, data=CONFIG, unique_id="user-1", options={CONF_POLL_INTERVAL_S: 10}
    )
    key = f"{STORE_KEY_PREFIX}{entry.entry_id}"
    with (
        patch.object(coordinator_module, "monotonic", lambda: clock[0]),
        patch.object(coordinator_module, "wall_time", lambda: clock[0]),
        patch.object(Store, "async_save", record_save),
    ):
        await _setup_entry(hass, entry)
        for _ in range(12):
            clock[0] += 10
            await entry.runtime_data.async_refresh()
            await hass.async_block_till_done()
    assert key in hass_storage
    assert len(saves) >= 2
    gaps = [later - earlier for earlier, later in zip(saves, saves[1:], strict=False)]
    save_delay_s = coordinator_module.ENERGY_SAVE_DELAY_S
    assert all(save_delay_s <= gap <= save_delay_s + 10 for gap in gaps)
