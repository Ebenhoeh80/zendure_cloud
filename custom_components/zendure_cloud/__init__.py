"""Zendure Cloud (read-only) integration for Home Assistant."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntry

from .const import CONF_ACCOUNT, DOMAIN
from .coordinator import ZendureCoordinator, poll_interval_of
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
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_options_updated(hass: HomeAssistant, entry: ZendureConfigEntry) -> None:
    # Reauth and reconfigure reload the entry themselves; reload here only if the interval changed.
    if poll_interval_of(entry) != entry.runtime_data.update_interval:
        await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ZendureConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ZendureConfigEntry) -> None:
    async_delete_reauth_issue(hass, entry)


async def async_remove_config_entry_device(
    hass: HomeAssistant, config_entry: ZendureConfigEntry, device_entry: DeviceEntry
) -> bool:
    coordinator = getattr(config_entry, "runtime_data", None)
    # Without a loaded coordinator and its data, nothing shows that a device is gone.
    if coordinator is None or coordinator.data is None:
        return False
    active = {str(device_id) for device_id in coordinator.data}
    return not any(
        domain == DOMAIN and identifier in active for domain, identifier in device_entry.identifiers
    )
