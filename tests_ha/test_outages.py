"""Outage paths: cloud unreachable at setup, failing polls, unknown device types.

The Zendure cloud is replaced by a fake with the same async interface as ZendureApi, no network.
"""

import json
import pathlib
from datetime import timedelta
from unittest.mock import patch

import pytest
from homeassistant import config_entries
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.zendure_cloud import coordinator as coordinator_module
from custom_components.zendure_cloud.client import ApiError, DeviceRef, Session
from custom_components.zendure_cloud.const import CONF_ACCOUNT, CONF_PASSWORD, DOMAIN
from custom_components.zendure_cloud.coordinator import DETAIL_MAX_AGE_S
from custom_components.zendure_cloud.diagnostics import async_get_config_entry_diagnostics

FIXTURE = pathlib.Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "snapshot.json"
SNAPSHOT = json.loads(FIXTURE.read_text(encoding="utf-8"))
METER_DETAIL = SNAPSHOT["meter_detail"]
SF_DETAIL = SNAPSHOT["solarflow_detail"]
METER = DeviceRef(1, 25, "D", "pk1", "dk1", "")
SOLARFLOW = DeviceRef(2, 22, "O", "pk2", "dk2", "")
UNKNOWN = DeviceRef(3, 99, "", "pk3", "dk3", "Unknown device")
ALL_DEVICES = (METER, SOLARFLOW)
CONFIG = {
    CONF_ACCOUNT: "user@example.invalid",
    CONF_PASSWORD: "synthetic-password",
}


class FakeApi:
    """Same async interface as ZendureApi, no network. Behaviour is switched per test."""

    online = True
    devices: list[DeviceRef] = []
    detail_error: ApiError | None = None

    def __init__(self, session, key, base_url=None, timeout_s=None):
        self._key = key

    async def login(self, account, password):
        if not FakeApi.online:
            raise ApiError(None, "network error")
        return Session(
            token="fake-token",
            base_url="https://fake.invalid/v2/",
            user_id="user-1",
            iot_url="",
            iot_user="",
            iot_password_enc="",
        )

    async def list_devices(self):
        if not FakeApi.online:
            raise ApiError(None, "network error")
        return list(FakeApi.devices)

    async def meter_detail(self, device):
        if FakeApi.detail_error is not None:
            raise FakeApi.detail_error
        return METER_DETAIL

    async def solarflow_detail(self, device):
        if FakeApi.detail_error is not None:
            raise FakeApi.detail_error
        return SF_DETAIL


class _PatchedApi:
    def __enter__(self):
        self._patches = [
            patch("custom_components.zendure_cloud.config_flow.ZendureApi", FakeApi),
            patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi),
        ]
        for p in self._patches:
            p.start()
        return self

    def __exit__(self, *exc):
        for p in self._patches:
            p.stop()
        return False


@pytest.fixture(autouse=True)
def _cloud_state():
    FakeApi.online = True
    FakeApi.devices = list(ALL_DEVICES)
    FakeApi.detail_error = None
    yield
    FakeApi.online = True
    FakeApi.devices = []
    FakeApi.detail_error = None


async def _setup_entry(hass) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with _PatchedApi():
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def _refresh(hass, entry) -> None:
    with _PatchedApi():
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()


def _state(hass, unique_id: str):
    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, unique_id)
    assert entity_id is not None, unique_id
    return hass.states.get(entity_id)


async def test_unreachable_cloud_at_setup_leaves_entry_in_setup_retry(
    hass, enable_custom_integrations
):
    FakeApi.online = False
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with _PatchedApi():
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    assert entry.state is config_entries.ConfigEntryState.SETUP_RETRY
    assert er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id) == []
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert diagnostics["entry"]["data"]["account"] == "**REDACTED**"
    assert diagnostics["devices"] == {}
    await hass.config_entries.async_unload(entry.entry_id)


async def test_entry_loads_once_the_cloud_is_reachable_again(hass, enable_custom_integrations):
    FakeApi.online = False
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with _PatchedApi():
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    assert entry.state is config_entries.ConfigEntryState.SETUP_RETRY

    FakeApi.online = True
    with _PatchedApi():
        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=5))
        await hass.async_block_till_done(wait_background_tasks=True)
    assert entry.state is config_entries.ConfigEntryState.LOADED
    assert _state(hass, "1_meter_power_w").state != STATE_UNAVAILABLE


async def test_failed_device_list_makes_entities_unavailable_at_once(
    hass, enable_custom_integrations
):
    entry = await _setup_entry(hass)
    soc = _state(hass, "2_sf_soc_percent")
    assert float(soc.state) == 10.0

    FakeApi.online = False
    await _refresh(hass, entry)

    assert not entry.runtime_data.last_update_success
    assert _state(hass, "2_sf_soc_percent").state == STATE_UNAVAILABLE
    assert _state(hass, "1_meter_power_w").state == STATE_UNAVAILABLE


async def test_failed_detail_requests_hold_values_until_the_age_limit(
    hass, enable_custom_integrations
):
    clock = [1000.0]
    with patch.object(coordinator_module, "monotonic", lambda: clock[0]):
        entry = await _setup_entry(hass)
        FakeApi.detail_error = ApiError(500, "server")

        clock[0] = 1000.0 + DETAIL_MAX_AGE_S / 2
        await _refresh(hass, entry)
        assert float(_state(hass, "1_meter_power_w").state) == 177.0
        assert float(_state(hass, "2_sf_soc_percent").state) == 10.0

        clock[0] = 1000.0 + DETAIL_MAX_AGE_S
        await _refresh(hass, entry)
        assert float(_state(hass, "2_sf_soc_percent").state) == 10.0

        clock[0] = 1000.0 + DETAIL_MAX_AGE_S + 1
        await _refresh(hass, entry)
    assert entry.runtime_data.last_update_success
    assert _state(hass, "1_meter_power_w").state == STATE_UNAVAILABLE
    assert _state(hass, "2_sf_soc_percent").state == STATE_UNAVAILABLE


async def test_unknown_device_type_is_skipped_and_the_others_stay_available(
    hass, enable_custom_integrations
):
    FakeApi.devices = [METER, UNKNOWN, SOLARFLOW]
    entry = await _setup_entry(hass)

    assert entry.runtime_data.last_update_success
    assert 3 not in entry.runtime_data.data
    assert dr.async_get(hass).async_get_device_by_identifier((DOMAIN, "3"), entry.entry_id) is None
    entries = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    assert not any(e.unique_id.startswith("3_") for e in entries)
    assert float(_state(hass, "1_meter_power_w").state) == 177.0
    assert float(_state(hass, "2_sf_soc_percent").state) == 10.0
