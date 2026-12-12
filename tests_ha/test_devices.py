"""Device removal: a device can only be removed once the cloud no longer delivers it.

The Zendure cloud is replaced by a fake with the same async interface as ZendureApi.
"""

import json
import pathlib
from unittest.mock import patch

from homeassistant.helpers import device_registry as dr
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.zendure_cloud import async_remove_config_entry_device
from custom_components.zendure_cloud.client import DeviceRef, Session
from custom_components.zendure_cloud.const import CONF_ACCOUNT, CONF_PASSWORD, DOMAIN

FIXTURE = pathlib.Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "snapshot.json"
SNAPSHOT = json.loads(FIXTURE.read_text(encoding="utf-8"))
ACCOUNT = "user@example.invalid"


CONFIG = {CONF_ACCOUNT: ACCOUNT, CONF_PASSWORD: "correct-password"}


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
        return SNAPSHOT["meter_detail"]

    async def solarflow_detail(self, device):
        return SNAPSHOT["solarflow_detail"]


async def _setup_entry(hass) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    with patch("custom_components.zendure_cloud.coordinator.ZendureApi", FakeApi):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def test_device_with_active_source_cannot_be_removed(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    device = dr.async_get(hass).async_get_device_by_identifier((DOMAIN, "1"), entry.entry_id)
    assert device is not None
    assert await async_remove_config_entry_device(hass, entry, device) is False


async def test_device_without_source_can_be_removed(hass, enable_custom_integrations):
    entry = await _setup_entry(hass)
    stale = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(DOMAIN, "99")}, name="Former device"
    )
    assert await async_remove_config_entry_device(hass, entry, stale) is True


async def test_device_is_kept_while_the_entry_is_not_loaded(hass, enable_custom_integrations):
    entry = MockConfigEntry(domain=DOMAIN, data=CONFIG, unique_id="user-1")
    entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(DOMAIN, "1")}, name="Smart Meter D0"
    )
    assert await async_remove_config_entry_device(hass, entry, device) is False
