import importlib.util
import json
import pathlib
import sys
import unittest

# Loaded from its file, like tests/_client.py: the package __init__ imports Home Assistant.
_PATH = (
    pathlib.Path(__file__).resolve().parents[1]
    / "custom_components"
    / "zendure_cloud"
    / "energy.py"
)
_spec = importlib.util.spec_from_file_location("zendure_energy", _PATH)
energy = importlib.util.module_from_spec(_spec)
sys.modules["zendure_energy"] = energy
_spec.loader.exec_module(energy)

EnergyTotals = energy.EnergyTotals
KWH_PER_WS = energy.KWH_PER_WS
MAX_GAP_S = energy.MAX_GAP_S
PV_CHANNEL_KEYS = energy.PV_CHANNEL_KEYS
summed_power_w = energy.summed_power_w


class IntegrationTest(unittest.TestCase):
    def setUp(self):
        self.totals = EnergyTotals()

    def test_first_sample_integrates_nothing(self):
        self.totals.update("1", "charge", 800, 0)
        self.assertEqual(self.totals.total("1", "charge"), 0.0)

    def test_two_samples_one_minute_apart_use_the_mean_power(self):
        self.totals.update("1", "charge", 800, 0)
        self.totals.update("1", "charge", 0, 60)
        self.assertAlmostEqual(self.totals.total("1", "charge"), 400 * 60 * KWH_PER_WS)

    def test_gap_up_to_the_limit_is_integrated(self):
        self.totals.update("1", "charge", 800, 0)
        self.totals.update("1", "charge", 800, MAX_GAP_S)
        self.assertAlmostEqual(self.totals.total("1", "charge"), 800 * MAX_GAP_S * KWH_PER_WS)

    def test_gap_over_the_limit_is_not_integrated_but_resampled(self):
        self.totals.update("1", "charge", 800, 0)
        self.totals.update("1", "charge", 800, MAX_GAP_S + 1)
        self.assertEqual(self.totals.total("1", "charge"), 0.0)
        self.totals.update("1", "charge", 800, MAX_GAP_S + 61)
        self.assertAlmostEqual(self.totals.total("1", "charge"), 800 * 60 * KWH_PER_WS)

    def test_long_poll_interval_integrates_with_a_wider_gap_limit(self):
        self.totals.update("1", "charge", 800, 0, 900)
        self.totals.update("1", "charge", 800, 300, 900)
        self.assertAlmostEqual(self.totals.total("1", "charge"), 800 * 300 * KWH_PER_WS)

    def test_zero_or_backwards_time_is_not_integrated(self):
        self.totals.update("1", "charge", 800, 60)
        self.totals.update("1", "charge", 800, 60)
        self.totals.update("1", "charge", 800, 30)
        self.assertEqual(self.totals.total("1", "charge"), 0.0)

    def test_negative_power_counts_as_zero(self):
        self.totals.update("1", "discharge", -500, 0)
        self.totals.update("1", "discharge", -300, 60)
        self.assertEqual(self.totals.total("1", "discharge"), 0.0)
        self.totals.update("1", "discharge", 800, 120)
        self.totals.update("1", "discharge", -500, 180)
        self.assertAlmostEqual(self.totals.total("1", "discharge"), 2 * 400 * 60 * KWH_PER_WS)

    def test_non_finite_power_counts_as_zero(self):
        self.totals.update("1", "pv", float("inf"), 0)
        self.totals.update("1", "pv", 800, 60)
        self.totals.update("1", "pv", float("nan"), 120)
        self.assertAlmostEqual(self.totals.total("1", "pv"), 2 * 400 * 60 * KWH_PER_WS)

    def test_sum_never_decreases(self):
        samples = [(800, 0), (-100, 60), (500, 120), (0, 300), (900, 360), (float("nan"), 420)]
        samples += [(200, 480), (0, 2000), (1000, 2060)]
        previous = 0.0
        for power, now_s in samples:
            self.totals.update("1", "charge", power, now_s)
            total = self.totals.total("1", "charge")
            self.assertGreaterEqual(total, previous)
            previous = total

    def test_devices_and_channels_are_independent(self):
        self.totals.update("1", "charge", 800, 0)
        self.totals.update("1", "charge", 800, 60)
        self.assertGreater(self.totals.total("1", "charge"), 0.0)
        self.assertEqual(self.totals.total("1", "pv"), 0.0)
        self.assertEqual(self.totals.total("2", "charge"), 0.0)


class PvSumTest(unittest.TestCase):
    def test_pv_channels_are_summed_and_integrated(self):
        readings = {"sf_pv1_power_w": 110.0, "sf_pv3_power_w": 125.0, "sf_pv_power_w": 500.0}
        power = summed_power_w(readings, PV_CHANNEL_KEYS)
        self.assertEqual(power, 235.0)
        totals = EnergyTotals()
        totals.update("2", "pv", power, 0)
        totals.update("2", "pv", power, 60)
        self.assertAlmostEqual(totals.total("2", "pv"), 235 * 60 * KWH_PER_WS)

    def test_missing_channel_counts_as_zero(self):
        readings = {"sf_pv1_power_w": 110.0, "sf_pv3_power_w": 125.0, "sf_pv4_power_w": None}
        self.assertEqual(summed_power_w(readings, PV_CHANNEL_KEYS), 235.0)
        self.assertEqual(summed_power_w({"sf_pv1_power_w": 110.0}, PV_CHANNEL_KEYS), 110.0)

    def test_negative_channel_counts_as_zero(self):
        readings = {"sf_pv1_power_w": -5.0, "sf_pv3_power_w": 125.0}
        self.assertEqual(summed_power_w(readings, PV_CHANNEL_KEYS), 125.0)

    def test_no_channel_present_integrates_nothing(self):
        self.assertIsNone(summed_power_w({}, PV_CHANNEL_KEYS))
        self.assertIsNone(summed_power_w({"sf_pv1_power_w": None}, PV_CHANNEL_KEYS))

    def test_solar_input_power_is_not_a_fallback(self):
        self.assertIsNone(summed_power_w({"sf_pv_power_w": 500.0}, PV_CHANNEL_KEYS))

    def test_single_key_returns_its_value(self):
        self.assertEqual(
            summed_power_w({"sf_pack_output_power_w": 800.0}, ("sf_pack_output_power_w",)), 800.0
        )
        self.assertIsNone(
            summed_power_w({"sf_pack_output_power_w": None}, ("sf_pack_output_power_w",))
        )


class StorageTest(unittest.TestCase):
    def test_round_trip_keeps_totals_and_continues_integration(self):
        before = EnergyTotals()
        before.update("2", "charge", 800, 0)
        before.update("2", "charge", 800, 60)
        before.update("2", "pv", 300, 0)
        stored = json.loads(json.dumps(before.to_dict()))
        after = EnergyTotals.from_dict(stored)
        self.assertEqual(after.total("2", "charge"), before.total("2", "charge"))
        self.assertEqual(after.total("2", "pv"), 0.0)
        before.update("2", "charge", 800, 120)
        after.update("2", "charge", 800, 120)
        self.assertEqual(after.total("2", "charge"), before.total("2", "charge"))
        self.assertAlmostEqual(after.total("2", "charge"), 2 * 800 * 60 * KWH_PER_WS)

    def test_stored_data_holds_only_device_keys_and_numbers(self):
        totals = EnergyTotals()
        totals.update("2", "discharge", 500, 0)
        totals.update("2", "discharge", 500, 60)
        self.assertEqual(
            totals.to_dict(),
            {
                "2": {
                    "discharge": {
                        "kwh": totals.total("2", "discharge"),
                        "last_s": 60,
                        "last_w": 500,
                    }
                }
            },
        )

    def test_malformed_data_is_rejected(self):
        bad_inputs = [
            [],
            {"2": "x"},
            {"2": {"charge": {"kwh": "1", "last_s": 0, "last_w": 0}}},
            {"2": {"charge": {"kwh": -1, "last_s": None, "last_w": 0}}},
            {"2": {"charge": {"kwh": 1.0}}},
        ]
        for bad in bad_inputs:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                EnergyTotals.from_dict(bad)
