"""Binary sensors for Zendure HEMS state. Read-only."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import ZendureConfigEntry
from .coordinator import KIND_SOLARFLOW, DeviceData, ZendureCoordinator
from .entity import ZendureEntity, make_unique_id

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class ZendureBinarySensorDescription(BinarySensorEntityDescription):
    kind: str


BINARY_SENSORS: tuple[ZendureBinarySensorDescription, ...] = (
    ZendureBinarySensorDescription(
        key="sf_hems_active",
        kind=KIND_SOLARFLOW,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ZendureConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def _add_new_entities() -> None:
        new: list[ZendureHemsActiveBinarySensor] = []
        for device in (coordinator.data or {}).values():
            for description in BINARY_SENSORS:
                unique_id = make_unique_id(device.device_id, description.key)
                if (
                    description.kind != device.kind
                    or description.key not in device.values
                    or unique_id in known
                ):
                    continue
                known.add(unique_id)
                new.append(ZendureHemsActiveBinarySensor(coordinator, device, description, known))
        if new:
            async_add_entities(new)

    _add_new_entities()
    entry.async_on_unload(coordinator.async_add_listener(_add_new_entities))


class ZendureHemsActiveBinarySensor(ZendureEntity, BinarySensorEntity):
    """HEMS heartbeat state of one SolarFlow device."""

    entity_description: ZendureBinarySensorDescription

    def __init__(
        self,
        coordinator: ZendureCoordinator,
        device: DeviceData,
        description: ZendureBinarySensorDescription,
        known: set[str],
    ) -> None:
        super().__init__(coordinator, device, description.key, known)
        self.entity_description = description
        self._attr_translation_key = description.key

    @property
    def is_on(self) -> bool | None:
        measurement = self._measurement
        if measurement is None or not isinstance(measurement.value, bool):
            return None
        return measurement.value

    @property
    def extra_state_attributes(self) -> dict[str, str] | None:
        measurement = self._measurement
        if measurement is None:
            return None
        return {"evidence_status": measurement.status}
