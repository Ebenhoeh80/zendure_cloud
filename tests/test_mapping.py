import json
import pathlib
from tests import _client  # noqa: F401  (loads the library)
import unittest

from zendure_client.mapping import as_dict, map_meter, map_mqtt_report, map_solarflow

FIXTURE = pathlib.Path(__file__).parent / "fixtures" / "snapshot.json"


def _load():
    with FIXTURE.open(encoding="utf-8") as fh:
        return json.load(fh)


class MeterMappingTest(unittest.TestCase):
    def setUp(self):
        self.values = as_dict(map_meter(_load()["meter_detail"]))

    def test_total_power_matches_app_display(self):
        self.assertEqual(self.values["meter_power_w"]["value"], 177.0)
        self.assertEqual(self.values["meter_power_w"]["status"], "verified")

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


class SolarflowMappingTest(unittest.TestCase):
    def setUp(self):
        self.values = as_dict(map_solarflow(_load()["solarflow_detail"]))

    def test_soc_is_electric_level(self):
        self.assertEqual(self.values["sf_soc_percent"]["value"], 10.0)
        self.assertEqual(self.values["sf_soc_percent"]["status"], "verified")

    def test_soc_limits_are_scaled_by_ten(self):
        self.assertEqual(self.values["sf_soc_set_percent"]["value"], 100.0)
        self.assertEqual(self.values["sf_soc_min_percent"]["value"], 10.0)

    def test_pack_temperature_is_scaled(self):
        self.assertAlmostEqual(self.values["sf_pack_temperature_c"]["value"], 28.1, places=1)

    def test_unverified_flows_are_marked_as_hypothesis(self):
        for key in ("sf_pv_power_w", "sf_battery_power_w", "sf_grid_input_w", "sf_home_power_w", "sf_off_grid_w"):
            self.assertEqual(self.values[key]["status"], "hypothesis", key)


class MqttMappingTest(unittest.TestCase):
    def test_report_maps_power_energy_and_phases(self):
        props = {"totalPower": 303, "totalActiveEnergy": 19666287}
        circuits = [{"phase": 1, "p": 84}, {"phase": 2, "p": 173}, {"phase": 3, "p": 44}]
        values = as_dict(map_mqtt_report(props, circuits))
        self.assertEqual(values["meter_power_w"]["value"], 303.0)
        self.assertAlmostEqual(values["meter_energy_total_kwh"]["value"], 19666.287, places=3)
        self.assertEqual(values["meter_phase2_w"]["value"], 173.0)


if __name__ == "__main__":
    unittest.main()

