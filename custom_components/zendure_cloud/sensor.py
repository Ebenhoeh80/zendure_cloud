"""Sensors for every supported Zendure device. Read-only."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.sensor import (SensorDeviceClass, SensorEntity, SensorEntityDescription,
                                              SensorStateClass)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .client import DERIVED, HYPOTHESIS, VERIFIED
from .const import DOMAIN, MANUFACTURER, MODEL_METER, MODEL_SOLARFLOW
from .coordinator import KIND_METER, KIND_SOLARFLOW, ZendureCoordinator


@dataclass(frozen=True, kw_only=True)
class ZendureSensorDescription(SensorEntityDescription):
    kind: str
    status_default: str


_METER = KIND_METER
_SOLAR = KIND_SOLARFLOW

SENSORS: tuple[ZendureSensorDescription, ...] = (
    ZendureSensorDescription(key="meter_power_w", kind=_METER, status_default=VERIFIED,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="meter_phase1_w", kind=_METER, status_default=DERIVED,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="meter_phase2_w", kind=_METER, status_default=DERIVED,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="meter_phase3_w", kind=_METER, status_default=DERIVED,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="meter_energy_total_kwh", kind=_METER, status_default=VERIFIED,
                             device_class=SensorDeviceClass.ENERGY, native_unit_of_measurement="kWh",
                             state_class=SensorStateClass.TOTAL_INCREASING),
    ZendureSensorDescription(key="meter_export_total_kwh", kind=_METER, status_default=DERIVED,
                             device_class=SensorDeviceClass.ENERGY, native_unit_of_measurement="kWh",
                             state_class=SensorStateClass.TOTAL_INCREASING),
    ZendureSensorDescription(key="meter_energy_today_kwh", kind=_METER, status_default=DERIVED,
                             device_class=SensorDeviceClass.ENERGY, native_unit_of_measurement="kWh",
                             state_class=SensorStateClass.TOTAL),
    ZendureSensorDescription(key="meter_export_today_kwh", kind=_METER, status_default=DERIVED,
                             device_class=SensorDeviceClass.ENERGY, native_unit_of_measurement="kWh",
                             state_class=SensorStateClass.TOTAL),
    ZendureSensorDescription(key="sf_soc_percent", kind=_SOLAR, status_default=VERIFIED,
                             device_class=SensorDeviceClass.BATTERY, native_unit_of_measurement="%",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="sf_soc_min_percent", kind=_SOLAR, status_default=VERIFIED,
                             native_unit_of_measurement="%", state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="sf_soc_set_percent", kind=_SOLAR, status_default=VERIFIED,
                             native_unit_of_measurement="%", state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="sf_pack_temperature_c", kind=_SOLAR, status_default=DERIVED,
                             device_class=SensorDeviceClass.TEMPERATURE, native_unit_of_measurement="°C",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="sf_output_limit_w", kind=_SOLAR, status_default=DERIVED,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="sf_inverse_max_power_w", kind=_SOLAR, status_default=DERIVED,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    # Hypotheses: created disabled until validated against the app.
    ZendureSensorDescription(key="sf_pv_power_w", kind=_SOLAR, status_default=HYPOTHESIS,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="sf_pv1_power_w", kind=_SOLAR, status_default=HYPOTHESIS,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="sf_pv2_power_w", kind=_SOLAR, status_default=HYPOTHESIS,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="sf_battery_power_w", kind=_SOLAR, status_default=HYPOTHESIS,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="sf_grid_input_w", kind=_SOLAR, status_default=HYPOTHESIS,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="sf_home_power_w", kind=_SOLAR, status_default=HYPOTHESIS,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
    ZendureSensorDescription(key="sf_off_grid_w", kind=_SOLAR, status_default=HYPOTHESIS,
                             device_class=SensorDeviceClass.POWER, native_unit_of_measurement="W",
                             state_class=SensorStateClass.MEASUREMENT),
)

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: ZendureCoordinator = entry.runtime_data
    entities: list[ZendureSensor] = []
    for device_id, device in (coordinator.data or {}).items():
        for description in SENSORS:
            if description.kind != device.kind or description.key not in device.values:
                continue
            entities.append(ZendureSensor(coordinator, entry, device_id, description))
    async_add_entities(entities)


class ZendureSensor(CoordinatorEntity[ZendureCoordinator], SensorEntity):
    """One measurement of one device."""

    _attr_has_entity_name = True
    entity_description: ZendureSensorDescription

    def __init__(self, coordinator: ZendureCoordinator, entry: ConfigEntry, device_id: int,
                 description: ZendureSensorDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._device_id = device_id
        self._attr_unique_id = f"{entry.entry_id}_{device_id}_{description.key}"
        self._attr_translation_key = description.key
        self._attr_entity_registry_enabled_default = description.status_default != HYPOTHESIS
        model = MODEL_METER if description.kind == KIND_METER else MODEL_SOLARFLOW
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{entry.entry_id}_{device_id}")},
            manufacturer=MANUFACTURER,
            model=model,
            name=model,
        )

    @property
    def _measurement(self):
        device = (self.coordinator.data or {}).get(self._device_id)
        return device.values.get(self.entity_description.key) if device else None

    @property
    def available(self) -> bool:
        return super().available and self._measurement is not None

    @property
    def native_value(self) -> float | None:
        measurement = self._measurement
        return measurement.value if measurement is not None else None

    @property
    def extra_state_attributes(self) -> dict[str, str] | None:
        measurement = self._measurement
        if measurement is None:
            return None
        return {"evidence_status": measurement.status}

    @callback
    def _handle_coordinator_update(self) -> None:
        self.async_write_ha_state()
