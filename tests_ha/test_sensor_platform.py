"""Sensor platform: entities follow the values the cloud delivers.

The Zendure cloud is replaced by a fake with the same async interface as ZendureApi.
"""

import json
import pathlib
from unittest.mock import patch

from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zendure_cloud import coordinator as coordinator_module
from custom_components.zendure_cloud.client import DeviceRef, Session
from custom_components.zendure_cloud.const import CONF_ACCOUNT, CONF_APP_KEY, CONF_PASSWORD, DOMAIN
from tests.test_crypto import E, N, build_spki_base64

FIXTURE = pathlib.Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "snapshot.json"
METER_DETAIL = json.loads(FIXTURE.read_text(encoding="utf-8"))["meter_detail"]
SF_DETAIL = json.loads(FIXTURE.read_text(encoding="utf-8"))["solarflow_detail"]
REAL_MAP_SOLARFLOW = coordinator_module.map_solarflow
CONFIG = {
    CONF_ACCOUNT: "user@example.invalid",
    CONF_PASSWORD: "correct-password",
    CONF_APP_KEY: build_spki_base64(N, E),
}


class FakeApi:
    """Same async interface as ZendureApi, no network."""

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
        return [DeviceRef(1, 25, "D", "pk1", "dk1", ""), DeviceRef(2, 22, "O", "pk2", "dk2", "")]

    async def meter_detail(self, device):
        return METER_DETAIL

    async def solarflow_detail(self, device):
        return SF_DETAIL


async def _setup_entry(hass) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def test_removed_entity_comes_back_while_the_cloud_delivers_its_value(
    hass, enable_custom_integrations
):
    entry = await _setup_entry(hass)
    registry = er.async_get(hass)
    assert registry.async_get_entity_id("sensor", DOMAIN, "1_meter_power_w") is not None

    entity_id = registry.async_get_entity_id("sensor", DOMAIN, "1_meter_power_w")
    registry.async_remove(entity_id)
    await hass.async_block_till_done()
    assert registry.async_get_entity_id("sensor", DOMAIN, "1_meter_power_w") is None

    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()

    restored = registry.async_get_entity_id("sensor", DOMAIN, "1_meter_power_w")
    assert restored is not None
    assert float(hass.states.get(restored).state) == 177.0


async def test_entity_without_a_source_is_not_created(hass, enable_custom_integrations):
    def without_soc(detail):
        return [m for m in REAL_MAP_SOLARFLOW(detail) if m.key != "sf_soc_percent"]

    with patch.object(coordinator_module, "map_solarflow", without_soc):
        await _setup_entry(hass)
    registry = er.async_get(hass)

    assert registry.async_get_entity_id("sensor", DOMAIN, "2_sf_soc_percent") is None
    assert registry.async_get_entity_id("sensor", DOMAIN, "2_sf_soc_min_percent") is not None
    assert registry.async_get_entity_id("sensor", DOMAIN, "1_meter_power_w") is not None
    assert registry.async_get_entity_id("sensor", DOMAIN, "1_sf_soc_percent") is None
