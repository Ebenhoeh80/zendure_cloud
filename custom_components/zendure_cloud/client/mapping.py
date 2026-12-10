"""Map raw cloud payloads to named measurements with an evidence status.

Status values:
  verified   - compared with the value shown in the Zendure app
  derived    - follows from the payload structure or a consistent measurement, not compared with the app
  hypothesis - plausible from field names or labels, not validated (do not use for automations)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, Mapping

VERIFIED = "verified"
DERIVED = "derived"
HYPOTHESIS = "hypothesis"


@dataclass(frozen=True)
class Measurement:
    key: str
    value: float | None
    unit: str
    status: str
    evidence: str


def _num(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def _scaled(value: Any, divisor: float) -> float | None:
    number = _num(value)
    return None if number is None else number / divisor


def map_meter(detail: Mapping[str, Any]) -> list[Measurement]:
    """Smart Meter D0 (productType 25, standard D) from device/ct/circuit/detail."""
    circuits = [c for c in detail.get("circuits") or [] if isinstance(c, dict)]
    phases: dict[int, float | None] = {}
    for c in circuits:
        try:
            phases[int(c["circuitNo"])] = _num(c.get("gridPower"))
        except (KeyError, TypeError, ValueError):
            continue
    grid_energy_wh = [_num(c.get("gridEnergy")) for c in circuits]
    reverse_energy_wh = [_num(c.get("reverseEnergy")) for c in circuits]

    def total(values: Iterable[float | None]) -> float | None:
        numbers = [v for v in values if v is not None]
        return sum(numbers) if numbers else None

    out = [
        Measurement("meter_power_w", _num(detail.get("totalPower")), "W", VERIFIED, "app comparison"),
        Measurement("meter_energy_total_kwh", _scaled(detail.get("totalActiveEnergy"), 1000.0), "kWh", VERIFIED, "app comparison"),
        Measurement("meter_export_total_kwh", _scaled(detail.get("totalReverseEnergy"), 1000.0), "kWh", DERIVED, "payload field; not compared with app"),
        Measurement("meter_energy_today_kwh", _scaled(total(grid_energy_wh), 1000.0), "kWh", DERIVED, "sum of circuits; daily reset not yet observed"),
        Measurement("meter_export_today_kwh", _scaled(total(reverse_energy_wh), 1000.0), "kWh", DERIVED, "sum of circuits; daily reset not yet observed"),
    ]
    for number in (1, 2, 3):
        out.append(Measurement(f"meter_phase{number}_w", phases.get(number), "W", DERIVED, "per-circuit value; may lag the total by up to 9 s"))
    return out


def map_solarflow(detail: Mapping[str, Any]) -> list[Measurement]:
    """SolarFlow 800 Pro (productType 22, standard O) from device/solarFlow/detail."""
    pack_list = [p for p in detail.get("packDataList") or [] if isinstance(p, dict)]
    pack_temp = max((_scaled(p.get("maxTemp"), 10.0) for p in pack_list if _num(p.get("maxTemp")) is not None), default=None)
    charge_w = _num(detail.get("packInputPower"))
    discharge_w = _num(detail.get("outputPackPower"))
    battery_w = None
    if charge_w is not None and discharge_w is not None:
        battery_w = discharge_w - charge_w
    return [
        Measurement("sf_soc_percent", _num(detail.get("electricLevel")), "%", VERIFIED, "app comparison"),
        Measurement("sf_soc_min_percent", _scaled(detail.get("minSoc"), 10.0), "%", VERIFIED, "app comparison"),
        Measurement("sf_soc_set_percent", _scaled(detail.get("socSet"), 10.0), "%", VERIFIED, "app comparison"),
        Measurement("sf_pack_temperature_c", pack_temp, "°C", DERIVED, "payload field; not compared with app"),
        Measurement("sf_output_limit_w", _num(detail.get("outputLimit")), "W", DERIVED, "payload field; value changed between tests"),
        Measurement("sf_inverse_max_power_w", _num(detail.get("inverseMaxPower")), "W", DERIVED, "payload field"),
        Measurement("sf_pv_power_w", _num(detail.get("solarInputPower")), "W", HYPOTHESIS, "zero during test; no daylight measurement yet"),
        Measurement("sf_pv1_power_w", _num(detail.get("pvPower1")), "W", HYPOTHESIS, "PV1/PV2 assignment not validated"),
        Measurement("sf_pv2_power_w", _num(detail.get("pvPower2")), "W", HYPOTHESIS, "PV1/PV2 assignment not validated"),
        Measurement("sf_battery_power_w", battery_w, "W", HYPOTHESIS, "sign convention not validated"),
        Measurement("sf_grid_input_w", _num(detail.get("gridInputPower")), "W", HYPOTHESIS, "label in app; zero during test"),
        Measurement("sf_home_power_w", _num(detail.get("outputHomePower")), "W", HYPOTHESIS, "label in app; zero during test"),
        Measurement("sf_off_grid_w", _num(detail.get("gridOffPower")), "W", HYPOTHESIS, "label in app; zero during test"),
    ]


def map_mqtt_report(properties: Mapping[str, Any], circuits: Iterable[Mapping[str, Any]]) -> list[Measurement]:
    """Live meter values from a /report message (properties plus circuit list with keys phase, p)."""
    phases = {}
    for c in circuits:
        if isinstance(c, Mapping) and c.get("phase") is not None:
            phases[int(c["phase"])] = _num(c.get("p"))
    out = [
        Measurement("meter_power_w", _num(properties.get("totalPower")), "W", VERIFIED, "app comparison"),
        Measurement("meter_energy_total_kwh", _scaled(properties.get("totalActiveEnergy"), 1000.0), "kWh", VERIFIED, "app comparison"),
    ]
    for number in (1, 2, 3):
        out.append(Measurement(f"meter_phase{number}_w", phases.get(number), "W", DERIVED, "per-phase report value"))
    return out


def as_dict(measurements: Iterable[Measurement]) -> dict[str, dict[str, Any]]:
    """Plain structure for JSON output and for Home Assistant entities."""
    return {m.key: {"value": m.value, "unit": m.unit, "status": m.status, "evidence": m.evidence}
            for m in measurements}
