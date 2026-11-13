"""Mechanical checks on synthetic data; no study conclusions are selected by these tests."""
from datetime import date, timedelta
import unittest

import numpy as np

from analyze_robustness import block_sums
from assess_precision import conditional_simulation, development_design


class PrecisionTests(unittest.TestCase):
    def rows(self):
        return [{"game_id":f"synthetic-{i:04d}", "season":2023,
                 "official_date":(date(2023,3,1)+timedelta(days=i//15)).isoformat(), "home_win":i%2,
                 "reset_probability":.5+.03*np.sin(i), "preseason_probability":.5} for i in range(1000)]

    def test_observed_interval_reuses_the_frozen_block_calculation(self):
        rows = self.rows()
        summary, counts, weights = development_design(rows, 2023)
        y = np.array([r["home_win"] for r in rows])
        p = np.array([r["reset_probability"] for r in rows])
        difference = -y*np.log(p)-(1-y)*np.log1p(-p)+np.log(.5)
        sums, k = block_sums([r["official_date"] for r in rows], np.column_stack([np.ones(1000),difference]), 14)
        valid = sums[:,0]>0
        np.testing.assert_allclose(summary["interval_95"], np.quantile(sums[valid,1]/sums[valid,0],[.025,.975]), atol=1e-14)
        self.assertEqual(sum(counts), 1000)
        self.assertEqual(summary["calendar_blocks"], k)
        np.testing.assert_allclose(weights.sum(axis=1),1)

    def test_other_years_and_ambiguous_cohorts_refuse(self):
        rows = self.rows()
        with self.assertRaisesRegex(ValueError, "Only 2023/2024"):
            development_design(rows+[dict(rows[0],season=2025)],2023)
        rows[1]["game_id"] = rows[0]["game_id"]
        with self.assertRaisesRegex(ValueError,"distinct"):
            development_design(rows,2023)

    def test_simulation_is_reproducible_and_location_coverage_is_invariant(self):
        summary, counts, weights = development_design(self.rows(),2023)
        args = counts, weights, summary["calibrated_block_mean_sd"],2023,.5
        first = conditional_simulation(*args,replicates=30)
        self.assertEqual(first,conditional_simulation(*args,replicates=30))
        self.assertEqual(first[0]["interval_coverage"],first[1]["interval_coverage"])
        rates = [r["both_log_loss_conditions"]["rate"] for r in first]
        self.assertEqual(rates,sorted(rates))

    def test_zero_variance_threshold_boundary_is_explicit(self):
        result = conditional_simulation([500,500],np.array([[1.,0.],[.5,.5],[0.,1.]]),0.,2023,0.,replicates=20)
        self.assertEqual(result[0]["negative_interval"]["rate"],0.)
        self.assertEqual(result[1]["both_log_loss_conditions"]["rate"],1.)
        self.assertEqual(result[2]["interval_width_p05_median_p95"],[0.,0.,0.])


if __name__ == "__main__":
    unittest.main()
