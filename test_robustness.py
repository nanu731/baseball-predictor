import unittest

import numpy as np

from analyze_robustness import analyze_track, block_sums, wilson_interval


class RobustnessTests(unittest.TestCase):
    def rows(self):
        return [dict(game_id=str(i), official_date=day, home_win=y,
                     home_win_probability=p, baseline_home_probability=p)
                for i, (day, y, p) in enumerate([("2025-03-18", 1, .7), ("2025-03-24", 0, .3),
                                                ("2025-03-25", 1, .7), ("2025-04-02", 0, .3)])]

    def test_calendar_boundaries_and_pairing(self):
        dates = ["2025-03-18", "2025-03-24", "2025-03-25"]
        # First two rows share one 7-calendar-day block; the third is the next.
        sums, n = block_sums(dates, [[1, 2], [1, 3], [1, 7]], 7, draws=200)
        self.assertEqual(n, 2)
        self.assertTrue(set(map(tuple, sums)).issubset({(4, 10), (3, 12), (2, 14)}))
        np.testing.assert_array_equal(sums, block_sums(dates, [[1, 2], [1, 3], [1, 7]], 7, draws=200)[0])

    def test_identical_forecasts_have_zero_paired_difference(self):
        result = analyze_track(self.rows())
        for block in result["blocks"].values():
            self.assertEqual(block["intervals_95"]["log_loss_difference_vs_baseline"], [0, 0])
            self.assertEqual(block["intervals_95"]["brier_difference_vs_baseline"], [0, 0])
        self.assertEqual(sum(b["n"] for b in result["calibration"]), 4)
        for b in result["calibration"]:
            self.assertTrue(0 < b["valid_bootstrap_fraction"] <= 1)
            self.assertTrue(b["wilson_95"][0] <= b["observed_home_win_rate"] <= b["wilson_95"][1])

    def test_wilson_boundary_and_midpoint(self):
        lo, hi = wilson_interval(50, 100)
        self.assertAlmostEqual(lo, .4038315303659956)
        self.assertAlmostEqual(hi, .5961684696340044)
        self.assertAlmostEqual(wilson_interval(0, 10)[0], 0)
        self.assertAlmostEqual(wilson_interval(10, 10)[1], 1)

    def test_invalid_inputs_rejected(self):
        rows = self.rows()
        with self.assertRaises(ValueError):
            analyze_track(rows + rows[:1])
        rows[0]["home_win_probability"] = float("nan")
        with self.assertRaises(ValueError):
            analyze_track(rows)
        with self.assertRaises(ValueError):
            block_sums(["2025-01-01"], [[1]], 0)


if __name__ == "__main__":
    unittest.main()
