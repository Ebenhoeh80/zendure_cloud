"""Every sensor has a name in every shipped language, and no translation key is orphaned."""

import json
import pathlib

from custom_components.zendure_cloud.sensor import PARALLEL_UPDATES, SENSORS

COMPONENT = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "zendure_cloud"

# Sensors whose name carries an "unverified" marker, with the reason (kept in English).
UNVERIFIED_REASONS = {
    "sf_pv_power_w": "total PV: external meaning, but zero and inconsistent values in the test",
    "sf_pv1_power_w": "PV channel 1: channel assignment not established externally",
    "sf_pv2_power_w": "PV channel 2: channel assignment not established externally",
    "sf_pv3_power_w": "PV channel 3: field present, zero in the test",
    "sf_pv4_power_w": "PV channel 4: field present, zero in the test",
    "sf_grid_input_w": "grid input: external support only from the generic table; zero in the test",
    "sf_off_grid_w": "off-grid output: external sources agree, but not checkable in the test",
    "sf_off_grid_2_w": "second off-grid output: one source only",
    "sf_ac_output_power_w": "AC output: cloud documentation for another model only",
    "sf_dc_output_power_w": "DC output: cloud documentation for another model only",
    "sf_inverter_output_power_w": "inverter output: one source only",
    "sf_charge_available_w": "maximum charge power: only test data in external code",
    "sf_discharge_available_w": "maximum discharge power: only test data in external code",
    "sf_remaining_output_min": "unit from local sources only; unexplained values in the test",
    "sf_pack_state": "state codes from external sources, not checked on the device",
    "sf_grid_state": "grid state from external sources, code mapping only indirect",
    "sf_fault_level": "fault level from one document only",
    "sf_output_power_w": "MQTT output: external use is a set point; meaning not confirmed",
    "sf_charge_power_w": "MQTT charge: peak without battery change, not confirmed",
    "sf_today_energy_kwh": "app daily balance not reproduced; value constant during a discharge",
    "sf_pack_temperature_c": "unit unresolved: local sources use (value - 2731)/10, cloud doc says Kelvin",
}


def _load(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _sensor_names(language: str) -> dict:
    return _load(COMPONENT / language)["entity"]["sensor"]


def test_every_sensor_has_a_name_in_every_language():
    for language in ("strings.json", "translations/en.json", "translations/de.json"):
        names = _load(COMPONENT / language)["entity"]["sensor"]
        missing = sorted(d.key for d in SENSORS if d.key not in names)
        assert missing == [], f"{language} lacks names for {missing}"


def test_no_orphaned_sensor_names():
    keys = {d.key for d in SENSORS}
    for language in ("strings.json", "translations/en.json", "translations/de.json"):
        names = _load(COMPONENT / language)["entity"]["sensor"]
        assert sorted(set(names) - keys) == [], language


def test_unverified_names_match_the_reasons_list():
    de = _sensor_names("translations/de.json")
    en = _sensor_names("translations/en.json")
    marked_de = {key for key, entry in de.items() if "(unbestätigt)" in entry["name"]}
    marked_en = {key for key, entry in en.items() if "(unverified)" in entry["name"]}
    assert marked_de == set(UNVERIFIED_REASONS)
    assert marked_en == set(UNVERIFIED_REASONS)
    assert all(UNVERIFIED_REASONS.values())


def test_battery_flow_names_match_their_field_meaning():
    de = _sensor_names("translations/de.json")
    en = _sensor_names("translations/en.json")
    assert "Ladeleistung" in de["sf_pack_output_power_w"]["name"]
    assert "Entladeleistung" in de["sf_pack_input_power_w"]["name"]
    assert "charge power" in en["sf_pack_output_power_w"]["name"]
    assert "discharge power" in en["sf_pack_input_power_w"]["name"]
    assert "positiv = Laden" in de["sf_battery_power_w"]["name"]
    assert "positive = charging" in en["sf_battery_power_w"]["name"]


def test_home_output_name_describes_output_not_consumption():
    de = _sensor_names("translations/de.json")
    en = _sensor_names("translations/en.json")
    assert de["sf_home_power_w"]["name"] == "Ausgang zum Haus"
    assert en["sf_home_power_w"]["name"] == "Output to home"


def test_sensor_platform_does_not_limit_parallel_updates():
    assert PARALLEL_UPDATES == 0
