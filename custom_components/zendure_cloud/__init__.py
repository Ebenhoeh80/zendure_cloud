"""Zendure Cloud (read-only) integration for Home Assistant."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import CONF_ACCOUNT
from .coordinator import ZendureCoordinator
from .repairs import async_delete_reauth_issue

PLATFORMS: list[Platform] = [Platform.SENSOR]

type ZendureConfigEntry = ConfigEntry[ZendureCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: ZendureConfigEntry) -> bool:
    if entry.title != entry.data[CONF_ACCOUNT]:
        hass.config_entries.async_update_entry(entry, title=entry.data[CONF_ACCOUNT])
    coordinator = ZendureCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    async_delete_reauth_issue(hass, entry)
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ZendureConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ZendureConfigEntry) -> None:
    async_delete_reauth_issue(hass, entry)
