"""Diagnostics download: measurements and status, with credentials and identifiers redacted."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from . import ZendureConfigEntry
from .const import CONF_ACCOUNT, CONF_APP_KEY, CONF_PASSWORD

TO_REDACT = {CONF_ACCOUNT, CONF_PASSWORD, CONF_APP_KEY, "unique_id", "title"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ZendureConfigEntry
) -> dict[str, Any]:
    coordinator = entry.runtime_data
    devices = {
        f"device_{number}": {
            "kind": device.kind,
            "model": device.model,
            "values": {
                key: {
                    "value": measurement.value,
                    "unit": measurement.unit,
                    "status": measurement.status,
                }
                for key, measurement in device.values.items()
            },
        }
        for number, device in enumerate((coordinator.data or {}).values(), start=1)
    }
    return {
        "entry": async_redact_data(
            {"data": dict(entry.data), "title": entry.title, "unique_id": entry.unique_id},
            TO_REDACT,
        ),
        "last_update_success": coordinator.last_update_success,
        "devices": devices,
    }
