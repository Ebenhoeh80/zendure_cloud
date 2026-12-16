"""Map raw cloud payloads to named measurements with an evidence status.

Status values:
  verified   - compared with the value shown in the Zendure app
  derived    - follows from the payload structure or a consistent measurement, not compared with the app
  hypothesis - plausible from field names or labels, not validated (do not use for automations)

Every numeric or boolean field of the SolarFlow detail payload is either mapped to a measurement
(SOLARFLOW_MAPPED_FIELDS) or listed with the reason it is not mapped (SOLARFLOW_IGNORED_FIELDS).
A test enforces that no field is left unclassified.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

VERIFIED = "verified"
DERIVED = "derived"
HYPOTHESIS = "hypothesis"

REASON_ID = "identifier, counter or cloud metadata, not a measurement"
REASON_CONFIG = "configuration or control value, not a measurement"
REASON_CYCLE = "average over a cycle; the instantaneous value is used instead"
REASON_FLAG = "switch or state flag, meaning not established"
REASON_UNCLEAR = "meaning not established; zero or without information in the tests"
REASON_DUPLICATE = "same value as a mapped field, or the same information in another encoding"
REASON_TIME = "timestamp of the cloud record; not a measurement and not used yet"

MAX_PACKS = 8

SOLARFLOW_MAPPED_FIELDS = frozenset(
    {
        "electricLevel",
        "socSet",
        "minSoc",
        "outputLimit",
        "inverseMaxPower",
        "solarInputPower",
        "pvPower1",
        "pvPower2",
        "pvPower3",
        "pvPower4",
        "pvNum",
        "packInputPower",
        "outputPackPower",
        "outputHomePower",
        "gridInputPower",
        "gridOffPower",
        "acOutputPower",
        "dcOutputPower",
        "invOutputPower",
        "chargeAvailPower",
        "dischargeAvailPower",
        "todayEnergy",
        "remainOutTime",
        "remainInputTime",
        "packNum",
        "packState",
        "gridState",
        "faultLevel",
        "pack.maxTemp",
        "pack.totalVol",
        "pack.maxVol",
        "pack.minVol",
        "pack.version",
        "pack.socLevel",
        "pack.power",
        "pack.batcur",
        "pack.state",
        "pack.heatState",
    }
)

SOLARFLOW_IGNORED_FIELDS: dict[str, str] = {
    # identifiers, counters and metadata
    "productType": REASON_ID,
    "networkType": REASON_ID,
    "iotVersion": REASON_ID,
    "brandId": REASON_ID,
    "pvBrand": REASON_ID,
    "bindNum": REASON_ID,
    "hyperNum": REASON_ID,
    "bindId": REASON_ID,
    "clusterId": REASON_ID,
    "isDeleted": REASON_ID,
    "net": REASON_ID,
    "version": REASON_ID,
    "isShare": REASON_ID,
    "hemsShareFlag": REASON_ID,
    "otaBatch": REASON_ID,
    "bindProduct": REASON_ID,
    "nodeStatus": REASON_ID,
    "clusterStatus": REASON_ID,
    "bateUser": REASON_ID,
    "hemsUpgrade": REASON_ID,
    "pack.updateUser": REASON_ID,
    "pack.isDeleted": REASON_ID,
    "pack.packType": REASON_ID,
    "pack.softVersion": REASON_DUPLICATE,
    "createTime": REASON_TIME,
    "updateTime": REASON_TIME,
    "pack.createTime": REASON_TIME,
    "pack.updateTime": REASON_TIME,
    # cycle averages
    "cycle": REASON_CYCLE,
    "solarInputPowerCycle": REASON_CYCLE,
    "solarInputPower1Cycle": REASON_CYCLE,
    "solarInputPower2Cycle": REASON_CYCLE,
    "packInputPowerCycle": REASON_CYCLE,
    "outputPackPowerCycle": REASON_CYCLE,
    "outputInverseCycle": REASON_CYCLE,
    "outputHomePowerCycle": REASON_CYCLE,
    "gridInputPowerCycle": REASON_CYCLE,
    "acOutputPowerCycle": REASON_CYCLE,
    "dcOutputPowerCycle": REASON_CYCLE,
    # configuration and control
    "restState": REASON_CONFIG,
    "hubState": REASON_CONFIG,
    "autoHeat": REASON_CONFIG,
    "loraInvState": REASON_CONFIG,
    "ambientLightMode": REASON_CONFIG,
    "ambientLightColor": REASON_CONFIG,
    "ambientLightNess": REASON_CONFIG,
    "derateFlag": REASON_CONFIG,
    "inputLimit": REASON_CONFIG,
    "blueOta": REASON_CONFIG,
    "smartMode": REASON_CONFIG,
    "smartPower": REASON_CONFIG,
    "pass": REASON_CONFIG,
    "passMode": REASON_CONFIG,
    "lowTemperature": REASON_CONFIG,
    "lowTempNotice": REASON_CONFIG,
    "autoRecover": REASON_CONFIG,
    "acMode": REASON_CONFIG,
    "acDelay": REASON_CONFIG,
    "acSwitch": REASON_CONFIG,
    "dcSwitch": REASON_CONFIG,
    "socStatus": REASON_CONFIG,
    "socLimit": REASON_CONFIG,
    "priority": REASON_CONFIG,
    "gridReverse": REASON_CONFIG,
    "lampSwitch": REASON_CONFIG,
    "clusterSw": REASON_CONFIG,
    "plugState": REASON_CONFIG,
    "gridOffMode": REASON_CONFIG,
    "gridOffNum": REASON_CONFIG,
    "localState": REASON_CONFIG,
    "panelType": REASON_CONFIG,
    "panelPower": REASON_CONFIG,
    "panelNums": REASON_CONFIG,
    "fanSwitch": REASON_CONFIG,
    "fanSpeed": REASON_CONFIG,
    "aiState": REASON_CONFIG,
    "aiSetTime": REASON_CONFIG,
    "phaseSwitch": REASON_CONFIG,
    "psState": REASON_CONFIG,
    "psPower": REASON_CONFIG,
    "lockState": REASON_CONFIG,
    "offGridState": REASON_CONFIG,
    "pvacSwitch": REASON_CONFIG,
    "batCalTime": REASON_CONFIG,
    "gridHdStatus": REASON_CONFIG,
    "powerhubStatus": REASON_CONFIG,
    "temperatureUnit": REASON_CONFIG,
    "autoModel": REASON_CONFIG,
    "acCoupling": REASON_CONFIG,
    "pvInAc": REASON_CONFIG,
    "masterSwitch": REASON_CONFIG,
    "wifiState": REASON_CONFIG,
    "buzzerSwitch": REASON_CONFIG,
    "ambientSwitch": REASON_CONFIG,
    "phaseCheck": REASON_CONFIG,
    "faultFlag": REASON_FLAG,
    # meaning not established
    "solarPower1": REASON_UNCLEAR,
    "solarPower2": REASON_UNCLEAR,
    "energyPower": REASON_UNCLEAR,
    "outputPower": REASON_UNCLEAR,
    "chargePower": REASON_UNCLEAR,
    "outputInversePower": REASON_UNCLEAR,
    "aceSolarPower": REASON_UNCLEAR,
    "hyperTmp": REASON_UNCLEAR,
    "heatState": REASON_FLAG,
    "reverseState": REASON_FLAG,
    # not present on this device
    "gridOffPower2": "device has one off-grid outlet only; field always 0",
}


@dataclass(frozen=True)
class Measurement:
    key: str
    value: float | bool | str | None
    unit: str
    status: str
    evidence: str


def _num(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int | float):
        number = float(value)
    elif isinstance(value, str):
        try:
            number = float(value.strip())
        except ValueError:
            return None
    else:
        return None
    return number if math.isfinite(number) else None


def _signed_int16(value: Any) -> int | None:
    """Convert a 16-bit container value to its signed integer representation."""
    number = _num(value)
    if number is None or not number.is_integer():
        return None
    raw = int(number)
    if raw < -32768 or raw > 65535:
        return None
    if raw >= 32768:
        raw -= 65536
    return raw


def _signed_current_a(value: Any) -> float | None:
    raw = _signed_int16(value)
    return None if raw is None else raw / 10.0


def _scaled(value: Any, divisor: float) -> float | None:
    number = _num(value)
    return None if number is None else number / divisor


def _count(value: Any) -> int | None:
    number = _num(value)
    if number is None or not number.is_integer():
        return None
    return int(number)


def _text(value: Any) -> str | None:
    return value if isinstance(value, str) and value else None


NO_ESTIMATE_MINUTES = 59940  # 999 hours, seen as a placeholder when no runtime is estimated


def _remaining_minutes(value: Any) -> float | None:
    number = _num(value)
    if number is None or number >= NO_ESTIMATE_MINUTES:
        return None
    return number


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
        Measurement(
            "meter_power_w",
            _num(detail.get("totalPower")),
            "W",
            DERIVED,
            "cloud value, consistent with the meter energy counter (integral); not compared with app",
        ),
        Measurement(
            "meter_energy_total_kwh",
            _scaled(detail.get("totalActiveEnergy"), 1000.0),
            "kWh",
            DERIVED,
            "cloud counter; not compared with app for the total",
        ),
        Measurement(
            "meter_export_total_kwh",
            _scaled(detail.get("totalReverseEnergy"), 1000.0),
            "kWh",
            DERIVED,
            "payload field; not compared with app",
        ),
        Measurement(
            "meter_energy_today_kwh",
            _scaled(total(grid_energy_wh), 1000.0),
            "kWh",
            DERIVED,
            "sum of circuits; daily reset at UTC midnight (01:00 CET / 02:00 CEST)",
        ),
        Measurement(
            "meter_export_today_kwh",
            _scaled(total(reverse_energy_wh), 1000.0),
            "kWh",
            DERIVED,
            "sum of circuits; daily reset at UTC midnight (01:00 CET / 02:00 CEST)",
        ),
    ]
    for number in (1, 2, 3):
        out.append(
            Measurement(
                f"meter_phase{number}_w",
                phases.get(number),
                "W",
                DERIVED,
                "per-circuit value; may lag the total by up to 9 s",
            )
        )
    return out


def _pack_measurements(pack_list: Iterable[Mapping[str, Any]]) -> list[Measurement]:
    """Map per-pack telemetry without exposing pack serial numbers."""
    out: list[Measurement] = []
    for index, pack in enumerate(list(pack_list)[:MAX_PACKS], start=1):
        prefix = f"sf_pack{index}"
        pack_power = _num(pack.get("power"))
        if pack_power is None:
            pack_current = _signed_current_a(pack.get("batcur"))
            pack_voltage = _scaled(pack.get("totalVol"), 100.0)
            if pack_current is not None and pack_voltage is not None:
                pack_power = pack_current * pack_voltage
        power_evidence = (
            "battery pack power reported by the cloud"
            if _num(pack.get("power")) is not None
            else "battery pack power derived from signed batcur × totalVol / 100"
        )
        out.extend(
            (
                Measurement(
                    f"{prefix}_soc_percent",
                    _scaled(pack.get("socLevel"), 1.0),
                    "%",
                    DERIVED,
                    "battery pack SOC reported by the cloud",
                ),
                Measurement(
                    f"{prefix}_power_w",
                    pack_power,
                    "W",
                    DERIVED,
                    power_evidence,
                ),
                Measurement(
                    f"{prefix}_current_a",
                    _signed_current_a(pack.get("batcur")),
                    "A",
                    DERIVED,
                    "battery pack current; signed 16-bit raw value divided by 10",
                ),
                Measurement(
                    f"{prefix}_state",
                    _num(pack.get("state")),
                    "",
                    DERIVED,
                    "battery pack state code; 0 standby, 1 charging, 2 discharging",
                ),
                Measurement(
                    f"{prefix}_heat_state",
                    _num(pack.get("heatState")),
                    "",
                    DERIVED,
                    "battery pack heating state; 0 off, 1 on",
                ),
            )
        )
    return out


def map_solarflow(detail: Mapping[str, Any]) -> list[Measurement]:
    """SolarFlow 800 Pro2 (productType 22, standard O) from device/solarFlow/detail."""
    pack_list = [p for p in detail.get("packDataList") or [] if isinstance(p, dict)]
    pack = pack_list[0] if pack_list else {}
    pack_temps = [
        scaled for p in pack_list if (scaled := _scaled(p.get("maxTemp"), 10.0)) is not None
    ]
    pack_temp = max(pack_temps) if pack_temps else None
    # Flow A is charging power, flow B discharging power: battery_w is positive while charging.
    flow_a_w = _num(detail.get("outputPackPower"))
    flow_b_w = _num(detail.get("packInputPower"))
    battery_w = None
    if flow_a_w is not None and flow_b_w is not None:
        battery_w = flow_a_w - flow_b_w
    measurements = [
        Measurement(
            "sf_soc_percent",
            _num(detail.get("electricLevel")),
            "%",
            DERIVED,
            "consistent with battery voltage and limits; not yet compared with app",
        ),
        Measurement(
            "sf_soc_min_percent",
            _scaled(detail.get("minSoc"), 10.0),
            "%",
            DERIVED,
            "consistent with battery voltage and limits; not yet compared with app",
        ),
        Measurement(
            "sf_soc_set_percent",
            _scaled(detail.get("socSet"), 10.0),
            "%",
            DERIVED,
            "consistent with battery voltage and limits; not yet compared with app",
        ),
        Measurement(
            "sf_pack_temperature_c",
            pack_temp,
            "°C",
            DERIVED,
            "unit plausible from local formula (value - 2731)/10, not app-confirmed",
        ),
        Measurement(
            "sf_output_limit_w",
            _num(detail.get("outputLimit")),
            "W",
            DERIVED,
            "payload field; value changed between tests",
        ),
        Measurement(
            "sf_inverse_max_power_w",
            _num(detail.get("inverseMaxPower")),
            "W",
            DERIVED,
            "payload field",
        ),
        Measurement(
            "sf_pv_num",
            _count(detail.get("pvNum")),
            "",
            DERIVED,
            "pvNum field of the cloud payload; whole number, not compared with app",
        ),
        Measurement(
            "sf_pack_num",
            _count(detail.get("packNum")),
            "",
            DERIVED,
            "number of battery packs reported by the cloud",
        ),
        Measurement(
            "sf_pv_power_w",
            _num(detail.get("solarInputPower")),
            "W",
            VERIFIED,
            "approximate app comparison on 2026-12-11 around 09:15: app 266 W, "
            "HA sensor 270 W at 09:15:10; an earlier snapshot of 11 W vs 0 W "
            "on all four channels remains unexplained",
        ),
        Measurement(
            "sf_pv1_power_w",
            _num(detail.get("pvPower1")),
            "W",
            VERIFIED,
            "matched the app display on 2026-12-11 at 09:12 (110 vs 111 W); one reading",
        ),
        Measurement(
            "sf_pv2_power_w",
            _num(detail.get("pvPower2")),
            "W",
            DERIVED,
            "matched app at 0 W on 2026-12-11; not yet compared at a non-zero value, so field identity only",
        ),
        Measurement(
            "sf_pv3_power_w",
            _num(detail.get("pvPower3")),
            "W",
            VERIFIED,
            "matched the app display on 2026-12-11 at 09:12 (125 vs 126 W); one reading",
        ),
        Measurement(
            "sf_pv4_power_w",
            _num(detail.get("pvPower4")),
            "W",
            DERIVED,
            "matched app at 0 W on 2026-12-11; not yet compared at a non-zero value, so field identity only",
        ),
        Measurement(
            "sf_battery_power_w",
            battery_w,
            "W",
            HYPOTHESIS,
            "flow A minus flow B; positive while charging",
        ),
        Measurement(
            "sf_pack_input_power_w",
            flow_b_w,
            "W",
            DERIVED,
            "discharge power (packInputPower); external sources and one measured discharge event, not compared with the app",
        ),
        Measurement(
            "sf_pack_output_power_w",
            flow_a_w,
            "W",
            VERIFIED,
            "charge power (outputPackPower); external sources and app comparison (11 W while charging)",
        ),
        Measurement(
            "sf_grid_input_w",
            _num(detail.get("gridInputPower")),
            "W",
            DERIVED,
            "AC input supported by one charging event on 2026-12-11 around 16:38:20: "
            "1000 W vs about 999.7 W at the SolarFlow socket; battery charge 1000 W, "
            "home output and off-grid 0 W, D0 grid power rose from about 158 to 1179 W; "
            "not app-compared or established for all modes, and not household grid import",
        ),
        Measurement(
            "sf_home_power_w",
            _num(detail.get("outputHomePower")),
            "W",
            VERIFIED,
            "output to the house; approximate app comparison on 2026-12-11 around 09:15: "
            "app 202 W, HA sensor 203 W; not total household consumption or battery power alone",
        ),
        Measurement(
            "sf_off_grid_w",
            _num(detail.get("gridOffPower")),
            "W",
            DERIVED,
            "device has off-grid outlet; daily energy seen in app, no power comparison yet",
        ),
        Measurement(
            "sf_ac_output_power_w",
            _num(detail.get("acOutputPower")),
            "W",
            HYPOTHESIS,
            "AC output field; zero during test",
        ),
        Measurement(
            "sf_dc_output_power_w",
            _num(detail.get("dcOutputPower")),
            "W",
            HYPOTHESIS,
            "DC output field; zero during test",
        ),
        Measurement(
            "sf_inverter_output_power_w",
            _num(detail.get("invOutputPower")),
            "W",
            HYPOTHESIS,
            "inverter output field; zero during test",
        ),
        Measurement(
            "sf_charge_available_w",
            _num(detail.get("chargeAvailPower")),
            "W",
            HYPOTHESIS,
            "maximum charge power the cloud reports",
        ),
        Measurement(
            "sf_discharge_available_w",
            _num(detail.get("dischargeAvailPower")),
            "W",
            HYPOTHESIS,
            "maximum discharge power the cloud reports",
        ),
        Measurement(
            "sf_today_energy_kwh",
            _num(detail.get("todayEnergy")),
            "Wh",
            HYPOTHESIS,
            "not reproduced: app daily balance differs (239 Wh in, 77 Wh out); constant during a discharge",
        ),
        Measurement(
            "sf_remaining_output_min",
            _remaining_minutes(detail.get("remainOutTime")),
            "min",
            HYPOTHESIS,
            "unit minutes assumed; 59940 (999 h) is treated as no estimate",
        ),
        Measurement(
            "sf_remaining_input_min",
            _remaining_minutes(detail.get("remainInputTime")),
            "min",
            HYPOTHESIS,
            "remaining input time; unit minutes assumed; 59940 (999 h) is treated as no estimate",
        ),
        Measurement(
            "sf_pack_voltage_v",
            _scaled(pack.get("totalVol"), 100.0),
            "V",
            DERIVED,
            "payload in 0.01 V; consistent with the cell voltages",
        ),
        Measurement(
            "sf_cell_max_voltage_v",
            _scaled(pack.get("maxVol"), 100.0),
            "V",
            DERIVED,
            "payload in 0.01 V per cell",
        ),
        Measurement(
            "sf_cell_min_voltage_v",
            _scaled(pack.get("minVol"), 100.0),
            "V",
            DERIVED,
            "payload in 0.01 V per cell",
        ),
        Measurement(
            "sf_pack_state",
            _num(detail.get("packState")),
            "",
            HYPOTHESIS,
            "state code; codes not established",
        ),
        Measurement(
            "sf_grid_state",
            _num(detail.get("gridState")),
            "",
            HYPOTHESIS,
            "state code; codes not established",
        ),
        Measurement(
            "sf_fault_level",
            _num(detail.get("faultLevel")),
            "",
            HYPOTHESIS,
            "fault level code; zero during test",
        ),
        Measurement(
            "sf_battery_firmware",
            _text(pack.get("version")),
            "",
            DERIVED,
            "battery pack firmware string",
        ),
    ]
    measurements.extend(_pack_measurements(pack_list))
    return measurements


def map_mqtt_report(
    properties: Mapping[str, Any], circuits: Iterable[Mapping[str, Any]]
) -> list[Measurement]:
    """Live meter values from a /report message (properties plus circuit list with keys phase, p)."""
    phases: dict[int, float | None] = {}
    for c in circuits:
        if isinstance(c, Mapping) and c.get("phase") is not None:
            try:
                phases[int(c["phase"])] = _num(c.get("p"))
            except (TypeError, ValueError):
                continue
    out = [
        Measurement(
            "meter_power_w",
            _num(properties.get("totalPower")),
            "W",
            DERIVED,
            "cloud value, consistent with the meter energy counter (integral); not compared with app",
        ),
        Measurement(
            "meter_energy_total_kwh",
            _scaled(properties.get("totalActiveEnergy"), 1000.0),
            "kWh",
            DERIVED,
            "cloud counter; not compared with app for the total",
        ),
    ]
    for number in (1, 2, 3):
        out.append(
            Measurement(
                f"meter_phase{number}_w", phases.get(number), "W", DERIVED, "per-phase report value"
            )
        )
    return out


def as_dict(measurements: Iterable[Measurement]) -> dict[str, dict[str, Any]]:
    """Plain structure for JSON output and for Home Assistant entities."""
    return {
        m.key: {"value": m.value, "unit": m.unit, "status": m.status, "evidence": m.evidence}
        for m in measurements
    }


def map_mqtt_energy(properties: Mapping[str, Any]) -> list[Measurement]:
    """SolarFlow live values from properties and nested pack data.

    HTTP remains the complete source. This mapping overlays the fields that a live message
    can reliably provide and does not infer values that are absent from the current payload.
    """
    live_evidence = "MQTT live message; HTTP remains the complete source"
    direction_evidence = "MQTT energy topic; direction not validated"

    flow_a_w = _num(properties.get("outputPackPower"))
    flow_b_w = _num(properties.get("packInputPower"))
    battery_w = None
    if flow_a_w is not None and flow_b_w is not None:
        battery_w = flow_a_w - flow_b_w

    pack_list = [p for p in properties.get("packData") or [] if isinstance(p, dict)]
    pack = pack_list[0] if pack_list else {}
    pack_temps = [
        scaled for p in pack_list if (scaled := _scaled(p.get("maxTemp"), 10.0)) is not None
    ]
    pack_temp = max(pack_temps) if pack_temps else None

    measurements = [
        Measurement(
            "sf_output_power_w",
            _num(properties.get("outputPower")),
            "W",
            HYPOTHESIS,
            direction_evidence,
        ),
        Measurement(
            "sf_charge_power_w",
            _num(properties.get("chargePower")),
            "W",
            HYPOTHESIS,
            direction_evidence,
        ),
        Measurement(
            "sf_soc_percent", _num(properties.get("electricLevel")), "%", DERIVED, live_evidence
        ),
        Measurement(
            "sf_soc_min_percent",
            _scaled(properties.get("minSoc"), 10.0),
            "%",
            DERIVED,
            live_evidence,
        ),
        Measurement(
            "sf_soc_set_percent",
            _scaled(properties.get("socSet"), 10.0),
            "%",
            DERIVED,
            live_evidence,
        ),
        Measurement("sf_pack_temperature_c", pack_temp, "°C", DERIVED, live_evidence),
        Measurement(
            "sf_output_limit_w", _num(properties.get("outputLimit")), "W", DERIVED, live_evidence
        ),
        Measurement(
            "sf_pv_power_w", _num(properties.get("solarInputPower")), "W", VERIFIED, live_evidence
        ),
        Measurement(
            "sf_pv1_power_w", _num(properties.get("solarPower1")), "W", VERIFIED, live_evidence
        ),
        Measurement(
            "sf_pv2_power_w", _num(properties.get("solarPower2")), "W", DERIVED, live_evidence
        ),
        Measurement(
            "sf_pv3_power_w", _num(properties.get("solarPower3")), "W", VERIFIED, live_evidence
        ),
        Measurement(
            "sf_pv4_power_w", _num(properties.get("solarPower4")), "W", DERIVED, live_evidence
        ),
        Measurement("sf_battery_power_w", battery_w, "W", HYPOTHESIS, live_evidence),
        Measurement("sf_pack_input_power_w", flow_b_w, "W", DERIVED, live_evidence),
        Measurement("sf_pack_output_power_w", flow_a_w, "W", VERIFIED, live_evidence),
        Measurement(
            "sf_grid_input_w", _num(properties.get("gridInputPower")), "W", DERIVED, live_evidence
        ),
        Measurement(
            "sf_home_power_w", _num(properties.get("outputHomePower")), "W", VERIFIED, live_evidence
        ),
        Measurement(
            "sf_off_grid_w", _num(properties.get("gridOffPower")), "W", DERIVED, live_evidence
        ),
        Measurement(
            "sf_pack_voltage_v", _scaled(pack.get("totalVol"), 100.0), "V", DERIVED, live_evidence
        ),
        Measurement(
            "sf_cell_max_voltage_v", _scaled(pack.get("maxVol"), 100.0), "V", DERIVED, live_evidence
        ),
        Measurement(
            "sf_cell_min_voltage_v", _scaled(pack.get("minVol"), 100.0), "V", DERIVED, live_evidence
        ),
        Measurement(
            "sf_remaining_output_min",
            _remaining_minutes(properties.get("remainOutTime")),
            "min",
            HYPOTHESIS,
            live_evidence,
        ),
        Measurement(
            "sf_remaining_input_min",
            _remaining_minutes(properties.get("remainInputTime")),
            "min",
            HYPOTHESIS,
            live_evidence,
        ),
        Measurement("sf_pack_num", _count(properties.get("packNum")), "", DERIVED, live_evidence),
        Measurement(
            "sf_battery_firmware",
            _text(pack.get("version") or pack.get("softVersion")),
            "",
            DERIVED,
            live_evidence,
        ),
    ]
    measurements.extend(_pack_measurements(pack_list))
    return measurements
