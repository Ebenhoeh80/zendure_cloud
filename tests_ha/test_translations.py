"""Every sensor has a name in every shipped language, and no translation key is orphaned."""

import json
import pathlib

from custom_components.zendure_cloud.sensor import PARALLEL_UPDATES, SENSORS

COMPONENT = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "zendure_cloud"

LANGUAGES = ("en", "de", "fr", "es")
SHIPPED = ("strings.json", *(f"translations/{language}.json" for language in LANGUAGES))

# Marker that the name of every unverified sensor carries, per language. Word stems, because
# a name may list the marker among other qualifiers, e.g. "(calculated, unverified)".
UNVERIFIED_MARKERS = {
    "en": "unverified",
    "de": "unbestätigt",
    "fr": "non vérifi",
    "es": "no verific",
}

# Sensors whose name carries an "unverified" marker, with the reason (kept in English).
UNVERIFIED_REASONS = {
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

GRID_INPUT_NAMES = {
    "strings.json": "AC total input power",
    "translations/en.json": "AC total input power",
    "translations/de.json": "AC-Gesamteingangsleistung",
    "translations/fr.json": "Puissance d'entrée CA totale",
    "translations/es.json": "Potencia total de entrada CA",
}

PV_POWER_NAMES = {
    "strings.json": "PV power",
    "translations/en.json": "PV power",
    "translations/de.json": "PV-Leistung",
    "translations/fr.json": "Puissance PV",
    "translations/es.json": "Potencia FV",
}

PV_TOTAL_NAMES = {
    "strings.json": "PV energy total (calculated)",
    "translations/en.json": "PV energy total (calculated)",
    "translations/de.json": "PV-Energie gesamt (berechnet)",
    "translations/fr.json": "Énergie PV totale (calculée)",
    "translations/es.json": "Energía FV total (calculada)",
}


def _load(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _sensor_names(language: str) -> dict:
    return _load(COMPONENT / language)["entity"]["sensor"]


def _key_paths(node, prefix=()) -> set:
    if not isinstance(node, dict):
        return {prefix}
    paths = set()
    for key, value in node.items():
        paths |= _key_paths(value, (*prefix, key))
    return paths


def test_every_sensor_has_a_name_in_every_language():
    for language in SHIPPED:
        names = _load(COMPONENT / language)["entity"]["sensor"]
        missing = sorted(d.key for d in SENSORS if d.key not in names)
        assert missing == [], f"{language} lacks names for {missing}"


def test_no_orphaned_sensor_names():
    keys = {d.key for d in SENSORS}
    for language in SHIPPED:
        names = _load(COMPONENT / language)["entity"]["sensor"]
        assert sorted(set(names) - keys) == [], language


def test_config_entity_and_issue_keys_match_english_in_every_language():
    reference = _load(COMPONENT / "translations/en.json")
    for language in LANGUAGES:
        translated = _load(COMPONENT / f"translations/{language}.json")
        for section in ("config", "entity", "issues", "options"):
            expected = _key_paths(reference[section])
            actual = _key_paths(translated[section])
            assert actual == expected, f"{language} {section}: {sorted(expected ^ actual)}"


def test_exception_keys_exist_in_every_language():
    reference = _key_paths(_load(COMPONENT / "translations/en.json")["exceptions"])
    assert reference
    for language in LANGUAGES:
        translated = _load(COMPONENT / f"translations/{language}.json")
        assert _key_paths(translated["exceptions"]) == reference, language


def test_unverified_names_match_the_reasons_list():
    for language in LANGUAGES:
        names = _sensor_names(f"translations/{language}.json")
        marker = UNVERIFIED_MARKERS[language]
        marked = {key for key, entry in names.items() if marker in entry["name"]}
        assert marked == set(UNVERIFIED_REASONS), language
    assert all(UNVERIFIED_REASONS.values())


def test_grid_input_is_named_without_unverified_marker():
    for language in SHIPPED:
        names = _sensor_names(language)
        assert names["sf_grid_input_w"]["name"] == GRID_INPUT_NAMES[language], language


def test_pv_power_is_named_without_unverified_marker():
    for language in SHIPPED:
        names = _sensor_names(language)
        assert names["sf_pv_power_w"]["name"] == PV_POWER_NAMES[language], language


def test_pv_total_is_named_without_unverified_marker():
    for language in SHIPPED:
        names = _sensor_names(language)
        assert names["sf_pv_total_kwh"]["name"] == PV_TOTAL_NAMES[language], language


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
