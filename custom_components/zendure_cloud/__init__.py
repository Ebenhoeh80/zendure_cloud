"""Zendure Cloud (read-only) integration for Home Assistant."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntry

from .const import (
    APP_PUBLIC_KEY_B64,
    CONF_ACCOUNT,
    CONF_APP_KEY,
    CONF_MQTT_TLS,
    DOMAIN,
)
from .coordinator import ZendureCoordinator, poll_interval_of
from .repairs import async_delete_reauth_issue

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR]

type ZendureConfigEntry = ConfigEntry[ZendureCoordinator]


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Remove the legacy per-entry key; the integration now uses its bundled app key."""
    if entry.version == 1:
        data = dict(entry.data)
        legacy_key = data.get(CONF_APP_KEY)
        if isinstance(legacy_key, str) and "".join(legacy_key.split()) == "".join(
            APP_PUBLIC_KEY_B64.split()
        ):
            data.pop(CONF_APP_KEY)
        hass.config_entries.async_update_entry(entry, data=data, version=2)
        return True
    return entry.version == 2


async def async_setup_entry(hass: HomeAssistant, entry: ZendureConfigEntry) -> bool:
    if entry.title != entry.data[CONF_ACCOUNT]:
        hass.config_entries.async_update_entry(entry, title=entry.data[CONF_ACCOUNT])
    coordinator = ZendureCoordinator(hass, entry)
    entry.runtime_data = coordinator
    await coordinator.async_config_entry_first_refresh()
    async_delete_reauth_issue(hass, entry)
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_options_updated(hass: HomeAssistant, entry: ZendureConfigEntry) -> None:
    coordinator = entry.runtime_data
    poll_changed = poll_interval_of(entry) != coordinator.update_interval
    tls_changed = bool(entry.options.get(CONF_MQTT_TLS, False)) != getattr(
        coordinator, "mqtt_tls", False
    )
    if poll_changed or tls_changed:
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
