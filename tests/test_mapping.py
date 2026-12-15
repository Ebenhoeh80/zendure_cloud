import json
import pathlib
import unittest

from tests import _client  # noqa: F401  (loads the library)
from zendure_client.mapping import (
    as_dict,
    map_meter,
    map_mqtt_energy,
    map_mqtt_report,
    map_solarflow,
)

FIXTURE = pathlib.Path(__file__).parent / "fixtures" / "snapshot.json"


def _load():
    with FIXTURE.open(encoding="utf-8") as fh:
        return json.load(fh)


class MeterMappingTest(unittest.TestCase):
    def setUp(self):
        self.values = as_dict(map_meter(_load()["meter_detail"]))

    def test_total_power_value_and_status(self):
        self.assertEqual(self.values["meter_power_w"]["value"], 177.0)
        self.assertEqual(self.values["meter_power_w"]["status"], "derived")

    def test_total_energy_is_wh_converted_to_kwh(self):
        self.assertAlmostEqual(self.values["meter_energy_total_kwh"]["value"], 19666.343, places=3)

    def test_phases_sum_close_to_total(self):
        phases = [self.values[f"meter_phase{n}_w"]["value"] for n in (1, 2, 3)]
        self.assertEqual(phases, [45.0, 88.0, 44.0])
        self.assertLessEqual(abs(sum(phases) - self.values["meter_power_w"]["value"]), 2)

    def test_today_forward_is_sum_of_grid_energy(self):
        self.assertAlmostEqual(self.values["meter_energy_today_kwh"]["value"], 2.637, places=3)
        self.assertEqual(self.values["meter_energy_today_kwh"]["status"], "derived")

    def test_export_today_from_reverse_energy(self):
        self.assertAlmostEqual(self.values["meter_export_today_kwh"]["value"], 0.01325, places=5)

    def test_export_total_is_wh_converted(self):
        self.assertAlmostEqual(self.values["meter_export_total_kwh"]["value"], 548.654, places=3)

    def test_numeric_strings_are_accepted_and_nonfinite_values_are_rejected(self):
        detail = dict(_load()["meter_detail"])
        detail["totalPower"] = " 250.5 "
        detail["totalActiveEnergy"] = "19666287"
        detail["totalReverseEnergy"] = float("inf")
        values = as_dict(map_meter(detail))
        self.assertEqual(values["meter_power_w"]["value"], 250.5)
        self.assertAlmostEqual(values["meter_energy_total_kwh"]["value"], 19666.287, places=3)
        self.assertIsNone(values["meter_export_total_kwh"]["value"])

    def test_boolean_nan_and_empty_meter_values_are_rejected(self):
        detail = {"totalPower": True, "totalActiveEnergy": float("nan"), "totalReverseEnergy": ""}
        values = as_dict(map_meter(detail))
        self.assertIsNone(values["meter_power_w"]["value"])
        self.assertIsNone(values["meter_energy_total_kwh"]["value"])
        self.assertIsNone(values["meter_export_total_kwh"]["value"])


class SolarflowMappingTest(unittest.TestCase):
    def setUp(self):
        self.values = as_dict(map_solarflow(_load()["solarflow_detail"]))

    def test_soc_is_electric_level(self):
        self.assertEqual(self.values["sf_soc_percent"]["value"], 10.0)
        self.assertEqual(self.values["sf_soc_percent"]["status"], "derived")

    def test_soc_limits_are_scaled_by_ten(self):
        self.assertEqual(self.values["sf_soc_set_percent"]["value"], 100.0)
        self.assertEqual(self.values["sf_soc_min_percent"]["value"], 10.0)

    def test_pack_temperature_is_scaled_and_derived(self):
        self.assertAlmostEqual(self.values["sf_pack_temperature_c"]["value"], 28.41, places=2)
        self.assertEqual(self.values["sf_pack_temperature_c"]["status"], "derived")
        self.assertIn("not app-confirmed", self.values["sf_pack_temperature_c"]["evidence"])

    def test_battery_power_is_a_hypothesis(self):
        self.assertEqual(self.values["sf_battery_power_w"]["status"], "hypothesis")

    def test_output_to_home_is_verified_against_app(self):
        detail = dict(_load()["solarflow_detail"])
        detail["outputHomePower"] = 203
        home = as_dict(map_solarflow(detail))["sf_home_power_w"]
        self.assertEqual(home["value"], 203.0)
        self.assertEqual(home["unit"], "W")
        self.assertEqual(home["status"], "verified")
        for evidence in (
            "2026-12-11",
            "09:15",
            "202 W",
            "203 W",
            "not total household consumption",
        ):
            self.assertIn(evidence, home["evidence"])

    def test_grid_input_is_derived_from_one_charging_event(self):
        detail = dict(_load()["solarflow_detail"])
        detail.update(gridInputPower=1000, outputPackPower=1000, outputHomePower=0, gridOffPower=0)
        value = as_dict(map_solarflow(detail))["sf_grid_input_w"]
        self.assertEqual(value["value"], 1000.0)
        self.assertEqual(value["unit"], "W")
        self.assertEqual(value["status"], "derived")
        for evidence in (
            "2026-12-11",
            "16:38:20",
            "999.7 W",
            "not app-compared",
            "not household grid import",
        ):
            self.assertIn(evidence, value["evidence"])

    def test_pv_power_is_directly_mapped_and_verified_against_app(self):
        detail = dict(_load()["solarflow_detail"])
        detail.update(solarInputPower=270, pvPower1=110, pvPower2=0, pvPower3=125, pvPower4=0)
        pv = as_dict(map_solarflow(detail))["sf_pv_power_w"]
        self.assertEqual(pv["value"], 270.0)
        self.assertEqual(pv["unit"], "W")
        self.assertEqual(pv["status"], "verified")
        for evidence in ("2026-12-11", "09:15", "266 W", "270 W", "11 W", "unexplained"):
            self.assertIn(evidence, pv["evidence"])

        detail["solarInputPower"] = 11
        detail.update(pvPower1=0, pvPower2=0, pvPower3=0, pvPower4=0)
        self.assertEqual(as_dict(map_solarflow(detail))["sf_pv_power_w"]["value"], 11.0)

    def test_all_four_pv_inputs_are_mapped(self):
        self.assertEqual(self.values["sf_pv_num"]["value"], 4)
        for key in ("sf_pv1_power_w", "sf_pv2_power_w", "sf_pv3_power_w", "sf_pv4_power_w"):
            self.assertIn(key, self.values, key)

    def test_pv1_and_pv3_are_verified_against_the_app(self):
        self.assertEqual(self.values["sf_pv1_power_w"]["status"], "verified")
        self.assertEqual(self.values["sf_pv3_power_w"]["status"], "verified")

    def test_pv2_and_pv4_are_derived_at_zero_only(self):
        for key in ("sf_pv2_power_w", "sf_pv4_power_w"):
            self.assertEqual(self.values[key]["status"], "derived", key)
            self.assertIn("0 W", self.values[key]["evidence"], key)
            self.assertIn("not yet compared at a non-zero value", self.values[key]["evidence"], key)

    def test_off_grid_is_derived_from_device_and_daily_energy_evidence(self):
        value = self.values["sf_off_grid_w"]
        self.assertEqual(value["status"], "derived")
        self.assertIn("device has off-grid outlet", value["evidence"])
        self.assertIn("no power comparison yet", value["evidence"])

    def test_pv_input_count_is_a_whole_number_without_unit(self):
        value = self.values["sf_pv_num"]
        self.assertIs(type(value["value"]), int)
        self.assertEqual(value["unit"], "")

    def test_pv_input_count_drops_non_whole_numbers(self):
        detail = dict(_load()["solarflow_detail"])
        detail["pvNum"] = 4.0
        self.assertIs(type(as_dict(map_solarflow(detail))["sf_pv_num"]["value"]), int)
        detail["pvNum"] = 3.5
        self.assertIsNone(as_dict(map_solarflow(detail))["sf_pv_num"]["value"])

    def test_pack_voltage_and_cell_voltages_use_centivolts(self):
        self.assertAlmostEqual(self.values["sf_pack_voltage_v"]["value"], 48.30, places=2)
        self.assertAlmostEqual(self.values["sf_cell_max_voltage_v"]["value"], 3.22, places=2)
        self.assertAlmostEqual(self.values["sf_cell_min_voltage_v"]["value"], 3.21, places=2)
        self.assertEqual(self.values["sf_pack_voltage_v"]["status"], "derived")

    def test_remaining_time_placeholder_is_not_a_value(self):
        detail = dict(_load()["solarflow_detail"])
        detail["remainOutTime"] = 59940
        values = as_dict(map_solarflow(detail))
        self.assertIsNone(values["sf_remaining_output_min"]["value"])
        self.assertEqual(self.values["sf_remaining_output_min"]["value"], 35.0)

    def test_battery_power_is_flow_a_minus_flow_b(self):
        detail = dict(_load()["solarflow_detail"])
        detail["outputPackPower"] = 11
        detail["packInputPower"] = 0
        values = as_dict(map_solarflow(detail))
        self.assertEqual(values["sf_battery_power_w"]["value"], 11.0)
        self.assertEqual(values["sf_pack_output_power_w"]["value"], 11.0)
        self.assertEqual(values["sf_pack_input_power_w"]["value"], 0.0)

    def test_battery_power_can_be_negative(self):
        detail = dict(_load()["solarflow_detail"])
        detail["outputPackPower"] = 0
        detail["packInputPower"] = 25
        values = as_dict(map_solarflow(detail))
        self.assertEqual(values["sf_battery_power_w"]["value"], -25.0)

    def test_discharge_event_is_flow_b_and_negative_battery_power(self):
        detail = dict(_load()["solarflow_detail"])
        detail["outputPackPower"] = 0
        detail["packInputPower"] = 799
        values = as_dict(map_solarflow(detail))
        self.assertEqual(values["sf_pack_input_power_w"]["value"], 799.0)
        self.assertEqual(values["sf_pack_input_power_w"]["status"], "derived")
        self.assertEqual(values["sf_battery_power_w"]["value"], -799.0)

    def test_charging_is_flow_a_and_positive_battery_power(self):
        detail = dict(_load()["solarflow_detail"])
        detail["outputPackPower"] = 11
        detail["packInputPower"] = 0
        values = as_dict(map_solarflow(detail))
        self.assertEqual(values["sf_pack_output_power_w"]["value"], 11.0)
        self.assertEqual(values["sf_pack_output_power_w"]["status"], "verified")
        self.assertEqual(values["sf_battery_power_w"]["value"], 11.0)

    def test_battery_firmware_is_the_pack_version_string(self):
        self.assertEqual(self.values["sf_battery_firmware"]["value"], "1.1.2")

    def test_two_pack_readings_are_mapped_without_serial_numbers(self):
        detail = dict(_load()["solarflow_detail"])
        detail["packNum"] = 2
        detail["packDataList"] = [
            {
                "socLevel": 83,
                "power": 236,
                "batcur": 47,
                "state": 1,
                "heatState": 0,
                "totalVol": 4830,
                "maxVol": 322,
                "minVol": 321,
                "maxTemp": 284.1,
                "sn": "serial-must-not-be-public",
            },
            {
                "socLevel": 70,
                "power": -12,
                "batcur": 65526,
                "state": 2,
                "heatState": 1,
                "totalVol": 4820,
                "maxVol": 321,
                "minVol": 320,
                "maxTemp": 283.1,
                "sn": "second-must-not-be-public",
            },
        ]
        values = as_dict(map_solarflow(detail))
        self.assertEqual(values["sf_pack1_soc_percent"]["value"], 83.0)
        self.assertEqual(values["sf_pack1_power_w"]["value"], 236.0)
        self.assertEqual(values["sf_pack1_current_a"]["value"], 4.7)
        self.assertEqual(values["sf_pack1_state"]["value"], 1.0)
        self.assertEqual(values["sf_pack1_heat_state"]["value"], 0.0)
        self.assertEqual(values["sf_pack2_soc_percent"]["value"], 70.0)
        self.assertEqual(values["sf_pack2_power_w"]["value"], -12.0)
        self.assertEqual(values["sf_pack2_current_a"]["value"], -1.0)
        self.assertEqual(values["sf_pack2_state"]["value"], 2.0)
        self.assertEqual(values["sf_pack2_heat_state"]["value"], 1.0)
        for key in values:
            if "pack" in key:
                assert "serial-must-not-be-public" not in str(values[key])
                assert "second-must-not-be-public" not in str(values[key])

    def test_pack_power_falls_back_to_signed_current_times_voltage(self):
        detail = dict(_load()["solarflow_detail"])
        detail["packDataList"] = [
            {"socLevel": 83, "batcur": 47, "state": 1, "heatState": 0, "totalVol": 4790}
        ]
        values = as_dict(map_solarflow(detail))
        self.assertAlmostEqual(values["sf_pack1_power_w"]["value"], 225.13, places=2)
        self.assertIn("derived from signed batcur", values["sf_pack1_power_w"]["evidence"])

    def test_today_energy_is_an_unverified_hypothesis_in_wh(self):
        self.assertAlmostEqual(self.values["sf_today_energy_kwh"]["value"], 0.57, places=2)
        self.assertEqual(self.values["sf_today_energy_kwh"]["unit"], "Wh")
        self.assertEqual(self.values["sf_today_energy_kwh"]["status"], "hypothesis")

    def test_remaining_time_is_mapped_as_hypothesis(self):
        self.assertEqual(self.values["sf_remaining_output_min"]["value"], 35.0)
        self.assertEqual(self.values["sf_remaining_output_min"]["status"], "hypothesis")

    def test_remaining_input_and_pack_count_are_mapped(self):
        detail = dict(_load()["solarflow_detail"])
        detail["remainInputTime"] = 42
        detail["packNum"] = 2
        values = as_dict(map_solarflow(detail))
        self.assertEqual(values["sf_remaining_input_min"]["value"], 42.0)
        self.assertEqual(values["sf_remaining_input_min"]["status"], "hypothesis")
        self.assertEqual(values["sf_pack_num"]["value"], 2)
        self.assertEqual(values["sf_pack_num"]["status"], "derived")


class FieldCoverageTest(unittest.TestCase):
    """Every field of a SolarFlow payload is either mapped or listed with a reason."""

    def setUp(self):
        from zendure_client.mapping import SOLARFLOW_IGNORED_FIELDS, SOLARFLOW_MAPPED_FIELDS

        self.mapped = SOLARFLOW_MAPPED_FIELDS
        self.ignored = SOLARFLOW_IGNORED_FIELDS
        self.detail = _load()["solarflow_detail"]

    def _payload_fields(self):
        names = {k for k in self.detail if k != "packDataList"}
        for pack in self.detail.get("packDataList") or []:
            names.update(f"pack.{k}" for k in pack)
        return names

    def test_every_payload_field_is_classified(self):
        unclassified = sorted(self._payload_fields() - self.mapped - set(self.ignored))
        self.assertEqual(unclassified, [], "new cloud fields need a mapping or a reason")

    def test_mapped_and_ignored_names_exist_in_payload(self):
        known = self._payload_fields()
        self.assertEqual(sorted(self.mapped - known), [], "mapped name not found in payload")
        self.assertEqual(sorted(set(self.ignored) - known), [], "ignored name not found in payload")

    def test_no_field_is_both_mapped_and_ignored(self):
        self.assertEqual(sorted(self.mapped & set(self.ignored)), [])


class MqttMappingTest(unittest.TestCase):
    def test_report_maps_power_energy_and_phases(self):
        props = {"totalPower": 303, "totalActiveEnergy": 19666287}
        circuits = [{"phase": 1, "p": 84}, {"phase": 2, "p": 173}, {"phase": 3, "p": 44}]
        values = as_dict(map_mqtt_report(props, circuits))
        self.assertEqual(values["meter_power_w"]["value"], 303.0)
        self.assertAlmostEqual(values["meter_energy_total_kwh"]["value"], 19666.287, places=3)
        self.assertEqual(values["meter_phase2_w"]["value"], 173.0)

    def test_solarflow_mqtt_overlay_maps_properties_and_first_pack(self):
        props = {
            "electricLevel": 71,
            "minSoc": 150,
            "socSet": 800,
            "outputLimit": 1200,
            "solarInputPower": 842,
            "solarPower1": 420,
            "solarPower2": 422,
            "outputPackPower": 432,
            "packInputPower": 12,
            "gridInputPower": 50,
            "outputHomePower": 410,
            "gridOffPower": 25,
            "remainOutTime": 35,
            "remainInputTime": 42,
            "packNum": 2,
            "outputPower": 216,
            "chargePower": 0,
            "packData": [
                {
                    "totalVol": 4830,
                    "maxVol": 322,
                    "minVol": 321,
                    "maxTemp": 284.1,
                    "version": "1.1.2",
                }
            ],
        }
        values = as_dict(map_mqtt_energy(props))
        self.assertEqual(values["sf_soc_percent"]["value"], 71.0)
        self.assertEqual(values["sf_soc_min_percent"]["value"], 15.0)
        self.assertEqual(values["sf_soc_set_percent"]["value"], 80.0)
        self.assertEqual(values["sf_output_limit_w"]["value"], 1200.0)
        self.assertEqual(values["sf_pv_power_w"]["value"], 842.0)
        self.assertEqual(values["sf_pv1_power_w"]["value"], 420.0)
        self.assertEqual(values["sf_pv2_power_w"]["value"], 422.0)
        self.assertEqual(values["sf_pack_output_power_w"]["value"], 432.0)
        self.assertEqual(values["sf_pack_input_power_w"]["value"], 12.0)
        self.assertEqual(values["sf_battery_power_w"]["value"], 420.0)
        self.assertEqual(values["sf_grid_input_w"]["value"], 50.0)
        self.assertEqual(values["sf_home_power_w"]["value"], 410.0)
        self.assertEqual(values["sf_off_grid_w"]["value"], 25.0)
        self.assertAlmostEqual(values["sf_pack_voltage_v"]["value"], 48.30, places=2)
        self.assertAlmostEqual(values["sf_cell_max_voltage_v"]["value"], 3.22, places=2)
        self.assertAlmostEqual(values["sf_cell_min_voltage_v"]["value"], 3.21, places=2)
        self.assertAlmostEqual(values["sf_pack_temperature_c"]["value"], 28.41, places=2)
        self.assertEqual(values["sf_remaining_output_min"]["value"], 35.0)
        self.assertEqual(values["sf_remaining_input_min"]["value"], 42.0)
        self.assertEqual(values["sf_pack_num"]["value"], 2)
        self.assertEqual(values["sf_battery_firmware"]["value"], "1.1.2")
        self.assertEqual(values["sf_output_power_w"]["value"], 216.0)
        self.assertEqual(values["sf_charge_power_w"]["value"], 0.0)

    def test_solarflow_mqtt_maps_two_pack_readings_without_serial_numbers(self):
        props = {
            "packNum": 2,
            "packData": [
                {
                    "socLevel": 83,
                    "power": 236,
                    "batcur": 47,
                    "state": 1,
                    "heatState": 0,
                    "sn": "one",
                },
                {
                    "socLevel": 70,
                    "power": -12,
                    "batcur": 65526,
                    "state": 2,
                    "heatState": 1,
                    "sn": "two",
                },
            ],
        }
        values = as_dict(map_mqtt_energy(props))
        self.assertEqual(values["sf_pack1_soc_percent"]["value"], 83.0)
        self.assertEqual(values["sf_pack1_power_w"]["value"], 236.0)
        self.assertEqual(values["sf_pack1_current_a"]["value"], 4.7)
        self.assertEqual(values["sf_pack2_soc_percent"]["value"], 70.0)
        self.assertEqual(values["sf_pack2_power_w"]["value"], -12.0)
        self.assertEqual(values["sf_pack2_current_a"]["value"], -1.0)
        self.assertEqual(values["sf_pack2_state"]["value"], 2.0)
        assert all("sn" not in key for key in values)

    def test_report_skips_invalid_phase_fields(self):
        props = {"totalPower": 303, "totalActiveEnergy": 19666287}
        circuits = [
            {"phase": "invalid", "p": 84},
            {"phase": None, "p": 173},
            {"phase": [], "p": 44},
            {"phase": 2, "p": None},
        ]
        values = as_dict(map_mqtt_report(props, circuits))
        self.assertIsNone(values["meter_phase1_w"]["value"])
        self.assertIsNone(values["meter_phase2_w"]["value"])
        self.assertIsNone(values["meter_phase3_w"]["value"])


class MeterMappingMalformedCircuitTest(unittest.TestCase):
    def test_meter_skips_missing_and_invalid_circuit_numbers(self):
        detail = {
            "circuits": [
                {},
                {"circuitNo": "invalid", "gridPower": 84},
                {"circuitNo": [], "gridPower": 173},
                {"circuitNo": 2, "gridPower": None},
                {"circuitNo": 3, "gridPower": 44},
            ]
        }
        values = as_dict(map_meter(detail))
        self.assertIsNone(values["meter_phase1_w"]["value"])
        self.assertIsNone(values["meter_phase2_w"]["value"])
        self.assertEqual(values["meter_phase3_w"]["value"], 44.0)


if __name__ == "__main__":
    unittest.main()
