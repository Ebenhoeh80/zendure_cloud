"""Shared base for Zendure entities: one entity per device and measurement key."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER
from .coordinator import DeviceData, ZendureCoordinator


def make_unique_id(device_id: int | str, key: str) -> str:
    return f"{device_id}_{key}"


class ZendureEntity(CoordinatorEntity[ZendureCoordinator]):
    """Entity bound to one measurement of one device. Keys and unique IDs must not change."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: ZendureCoordinator, device: DeviceData, key: str, known: set[str]
    ) -> None:
        super().__init__(coordinator)
        self._device_id = device.device_id
        self._key = key
        self._known = known
        self._attr_unique_id = make_unique_id(device.device_id, key)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, str(device.device_id))},
            manufacturer=MANUFACTURER,
            model=device.model,
            name=device.name,
        )

    @property
    def _measurement(self) -> Any:
        device = (self.coordinator.data or {}).get(self._device_id)
        return device.values.get(self._key) if device else None

    @property
    def available(self) -> bool:
        return super().available and self._measurement is not None

    async def async_will_remove_from_hass(self) -> None:
        self._known.discard(self._attr_unique_id)
        await super().async_will_remove_from_hass()
