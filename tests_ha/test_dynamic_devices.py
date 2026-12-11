"""Devices that are missing at setup appear at a later poll, without reloading the entry.

The Zendure cloud is replaced by a fake with the same async interface as ZendureApi, no network.
"""

import json
import pathlib
from unittest.mock import patch

from homeassistant import config_entries
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zendure_cloud.client import DeviceRef, Session
from custom_components.zendure_cloud.const import CONF_ACCOUNT, CONF_APP_KEY, CONF_PASSWORD, DOMAIN
from tests.test_crypto import E, N, build_spki_base64

FIXTURE = pathlib.Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "snapshot.json"
SNAPSHOT = json.loads(FIXTURE.read_text(encoding="utf-8"))
METER_DETAIL = SNAPSHOT["meter_detail"]
SF_DETAIL = SNAPSHOT["solarflow_detail"]
METER = DeviceRef(1, 25, "D", "pk1", "dk1", "")
SOLARFLOW = DeviceRef(2, 22, "O", "pk2", "dk2", "")
CONFIG = {
    CONF_ACCOUNT: "user@example.invalid",
    CONF_PASSWORD: "synthetic-password",
    CONF_APP_KEY: build_spki_base64(N, E),
}


class FakeApi:
    """Same async interface as ZendureApi, no network. The device list is changed per test."""

    devices: list[DeviceRef] = []

    def __init__(self, session, key, base_url=None, timeout_s=None):
        self._key = key

    async def login(self, account, password):
        return Session(
            token="fake-token",
            base_url="https://fake.invalid/v2/",
            user_id="user-1",
            iot_url="",
            iot_user="",
            iot_password_enc="",
        )

    async def list_devices(self):
        return list(FakeApi.devices)

    async def meter_detail(self, device):
        return METER_DETAIL

    async def solarflow_detail(self, device):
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


async def test_device_missing_at_setup_appears_at_the_next_poll_without_reload(
    hass, enable_custom_integrations
):
    FakeApi.devices = [METER]
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with _PatchedApi():
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    coordinator = entry.runtime_data
    registry = er.async_get(hass)
    assert registry.async_get_entity_id("sensor", DOMAIN, "2_sf_soc_percent") is None

    FakeApi.devices = [METER, SOLARFLOW]
    with _PatchedApi():
        await coordinator.async_refresh()
        await hass.async_block_till_done()

    soc = registry.async_get_entity_id("sensor", DOMAIN, "2_sf_soc_percent")
    assert soc is not None
    assert float(hass.states.get(soc).state) == 10.0
    assert dr.async_get(hass).async_get_device_by_identifier((DOMAIN, "2"), entry.entry_id)
    assert entry.runtime_data is coordinator
    assert entry.state is config_entries.ConfigEntryState.LOADED
