"""Sensors for every supported Zendure device. Read-only."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import ZendureConfigEntry
from .client import DERIVED, HYPOTHESIS, MAX_PACKS, VERIFIED
from .coordinator import (
    KIND_HEMS,
    KIND_METER,
    KIND_SOLARFLOW,
    DeviceData,
    ZendureCoordinator,
)
from .entity import ZendureEntity, make_unique_id

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class ZendureSensorDescription(SensorEntityDescription):
    kind: str
    status_default: str


DIAG = EntityCategory.DIAGNOSTIC


def _power(
    key: str, kind: str, status: str, category: EntityCategory | None = None
) -> ZendureSensorDescription:
    return ZendureSensorDescription(
        key=key,
        kind=kind,
        status_default=status,
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=category,
    )


def _energy(
    key: str,
    kind: str,
    status: str,
    state_class: SensorStateClass,
    category: EntityCategory | None = None,
) -> ZendureSensorDescription:
    return ZendureSensorDescription(
        key=key,
        kind=kind,
        status_default=status,
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=state_class,
        suggested_display_precision=2,
        entity_category=category,
    )


def _percent(
    key: str, kind: str, status: str, category: EntityCategory | None = None
) -> ZendureSensorDescription:
    return ZendureSensorDescription(
        key=key,
        kind=kind,
        status_default=status,
        native_unit_of_measurement="%",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=category,
    )


def _voltage(
    key: str, kind: str, status: str, category: EntityCategory | None = None
) -> ZendureSensorDescription:
    return ZendureSensorDescription(
        key=key,
        kind=kind,
        status_default=status,
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        entity_category=category,
    )


def _current(
    key: str, kind: str, status: str, category: EntityCategory | None = None
) -> ZendureSensorDescription:
    return ZendureSensorDescription(
        key=key,
        kind=kind,
        status_default=status,
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=category,
    )


def _plain(
    key: str,
    kind: str,
    status: str,
    category: EntityCategory | None = None,
    state_class: SensorStateClass | None = None,
) -> ZendureSensorDescription:
    return ZendureSensorDescription(
        key=key, kind=kind, status_default=status, state_class=state_class, entity_category=category
    )


SENSORS: tuple[ZendureSensorDescription, ...] = (
    _power("meter_power_w", KIND_METER, DERIVED),
    _power("meter_phase1_w", KIND_METER, DERIVED),
    _power("meter_phase2_w", KIND_METER, DERIVED),
    _power("meter_phase3_w", KIND_METER, DERIVED),
    _energy("meter_energy_total_kwh", KIND_METER, DERIVED, SensorStateClass.TOTAL_INCREASING),
    _energy("meter_export_total_kwh", KIND_METER, DERIVED, SensorStateClass.TOTAL_INCREASING),
    _energy("meter_energy_today_kwh", KIND_METER, DERIVED, SensorStateClass.TOTAL),
    _energy("meter_export_today_kwh", KIND_METER, DERIVED, SensorStateClass.TOTAL),
    ZendureSensorDescription(
        key="sf_soc_percent",
        kind=KIND_SOLARFLOW,
        status_default=DERIVED,
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement="%",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    _percent("sf_soc_min_percent", KIND_SOLARFLOW, DERIVED, DIAG),
    _percent("sf_soc_set_percent", KIND_SOLARFLOW, DERIVED, DIAG),
    ZendureSensorDescription(
        key="sf_pack_temperature_c",
        kind=KIND_SOLARFLOW,
        status_default=DERIVED,
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    _power("sf_output_limit_w", KIND_SOLARFLOW, DERIVED, DIAG),
    _power("sf_inverse_max_power_w", KIND_SOLARFLOW, DERIVED, DIAG),
    ZendureSensorDescription(
        key="sf_pv_num",
        kind=KIND_SOLARFLOW,
        status_default=DERIVED,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        entity_category=DIAG,
    ),
    ZendureSensorDescription(
        key="sf_pack_num",
        kind=KIND_SOLARFLOW,
        status_default=DERIVED,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        entity_category=DIAG,
    ),
    _plain("sf_battery_firmware", KIND_SOLARFLOW, DERIVED, DIAG),
    _voltage("sf_pack_voltage_v", KIND_SOLARFLOW, DERIVED),
    _voltage("sf_cell_max_voltage_v", KIND_SOLARFLOW, DERIVED, DIAG),
    _voltage("sf_cell_min_voltage_v", KIND_SOLARFLOW, DERIVED, DIAG),
    # Mostly hypotheses: created disabled until validated against the app.
    _power("sf_pv_power_w", KIND_SOLARFLOW, VERIFIED, DIAG),
    _power("sf_pv1_power_w", KIND_SOLARFLOW, VERIFIED, DIAG),
    _power("sf_pv2_power_w", KIND_SOLARFLOW, DERIVED, DIAG),
    _power("sf_pv3_power_w", KIND_SOLARFLOW, VERIFIED, DIAG),
    _power("sf_pv4_power_w", KIND_SOLARFLOW, DERIVED, DIAG),
    _power("sf_battery_power_w", KIND_SOLARFLOW, HYPOTHESIS, DIAG),
    _power("sf_pack_input_power_w", KIND_SOLARFLOW, DERIVED, DIAG),
    _power("sf_pack_output_power_w", KIND_SOLARFLOW, VERIFIED, DIAG),
    _power("sf_grid_input_w", KIND_SOLARFLOW, DERIVED, DIAG),
    _power("sf_home_power_w", KIND_SOLARFLOW, VERIFIED, DIAG),
    _power("sf_off_grid_w", KIND_SOLARFLOW, DERIVED, DIAG),
    _power("sf_ac_output_power_w", KIND_SOLARFLOW, HYPOTHESIS, DIAG),
    _power("sf_dc_output_power_w", KIND_SOLARFLOW, HYPOTHESIS, DIAG),
    _power("sf_inverter_output_power_w", KIND_SOLARFLOW, HYPOTHESIS, DIAG),
    _power("sf_charge_available_w", KIND_SOLARFLOW, HYPOTHESIS, DIAG),
    _power("sf_discharge_available_w", KIND_SOLARFLOW, HYPOTHESIS, DIAG),
    ZendureSensorDescription(
        key="sf_today_energy_kwh",
        kind=KIND_SOLARFLOW,
        status_default=HYPOTHESIS,
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.WATT_HOUR,
        state_class=SensorStateClass.TOTAL,
    ),
    # Integrated from power samples (energy.py); the cloud provides no counting energy values.
    ZendureSensorDescription(
        key="sf_pack_charge_total_kwh",
        kind=KIND_SOLARFLOW,
        status_default=DERIVED,
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=3,
    ),
    ZendureSensorDescription(
        key="sf_pack_discharge_total_kwh",
        kind=KIND_SOLARFLOW,
        status_default=DERIVED,
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=3,
    ),
    ZendureSensorDescription(
        key="sf_pv_total_kwh",
        kind=KIND_SOLARFLOW,
        status_default=DERIVED,
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=3,
    ),
    ZendureSensorDescription(
        key="sf_remaining_output_min",
        kind=KIND_SOLARFLOW,
        status_default=HYPOTHESIS,
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=DIAG,
    ),
    ZendureSensorDescription(
        key="sf_remaining_input_min",
        kind=KIND_SOLARFLOW,
        status_default=HYPOTHESIS,
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=DIAG,
    ),
    _plain("sf_pack_state", KIND_SOLARFLOW, HYPOTHESIS, DIAG),
    _plain("sf_grid_state", KIND_SOLARFLOW, HYPOTHESIS, DIAG),
    _plain("sf_fault_level", KIND_SOLARFLOW, HYPOTHESIS, DIAG),
    # Recovered HTTPS detail fields; battery-flow directions remain unconfirmed.
    _power("sf_output_power_w", KIND_SOLARFLOW, HYPOTHESIS, DIAG),
    _power("sf_charge_power_w", KIND_SOLARFLOW, HYPOTHESIS, DIAG),
    # HEMS system limits from hems/system/detail (read-only, app-confirmed).
    _power("hems_charge_limit_w", KIND_HEMS, VERIFIED, DIAG),
    _power("hems_discharge_limit_w", KIND_HEMS, VERIFIED, DIAG),
    _current("hems_current_limit_a", KIND_HEMS, VERIFIED, DIAG),
) + tuple(
    description
    for pack_number in range(1, MAX_PACKS + 1)
    for description in (
        _percent(
            f"sf_pack{pack_number}_soc_percent",
            KIND_SOLARFLOW,
            DERIVED,
            DIAG,
        ),
        _power(
            f"sf_pack{pack_number}_power_w",
            KIND_SOLARFLOW,
            DERIVED,
            DIAG,
        ),
        _current(
            f"sf_pack{pack_number}_current_a",
            KIND_SOLARFLOW,
            DERIVED,
            DIAG,
        ),
        _plain(
            f"sf_pack{pack_number}_state",
            KIND_SOLARFLOW,
            DERIVED,
            DIAG,
        ),
        _plain(
            f"sf_pack{pack_number}_heat_state",
            KIND_SOLARFLOW,
            DERIVED,
            DIAG,
        ),
    )
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ZendureConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def _add_new_entities() -> None:
        new: list[ZendureSensor] = []
        for device in (coordinator.data or {}).values():
            for description in SENSORS:
                unique_id = make_unique_id(device.device_id, description.key)
                if (
                    description.kind != device.kind
                    or description.key not in device.values
                    or unique_id in known
                ):
                    continue
                known.add(unique_id)
                new.append(ZendureSensor(coordinator, device, description, known))
        if new:
            async_add_entities(new)

    _add_new_entities()
    entry.async_on_unload(coordinator.async_add_listener(_add_new_entities))


class ZendureSensor(ZendureEntity, SensorEntity):
    """One measurement of one device."""

    entity_description: ZendureSensorDescription

    def __init__(
        self,
        coordinator: ZendureCoordinator,
        device: DeviceData,
        description: ZendureSensorDescription,
        known: set[str],
    ) -> None:
        super().__init__(coordinator, device, description.key, known)
        self.entity_description = description
        self._attr_translation_key = description.key
        self._attr_entity_registry_enabled_default = description.status_default != HYPOTHESIS
        if description.key in (
            "meter_energy_today_kwh",
            "meter_export_today_kwh",
            "sf_today_energy_kwh",
        ):
            self._attr_last_reset = dt_util.utcnow().replace(
                hour=0, minute=0, second=0, microsecond=0
            )

    @property
    def native_value(self) -> float | str | None:
        measurement = self._measurement
        value = measurement.value if measurement is not None else None
        if self.entity_description.key in (
            "meter_energy_today_kwh",
            "meter_export_today_kwh",
            "sf_today_energy_kwh",
        ):
            self._attr_last_reset = dt_util.utcnow().replace(
                hour=0, minute=0, second=0, microsecond=0
            )
        return value

    @property
    def extra_state_attributes(self) -> dict[str, str] | None:
        measurement = self._measurement
        if measurement is None:
            return None
        return {"evidence_status": measurement.status}
