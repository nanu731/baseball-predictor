"""Synthetic boundary/chronology checks for the separate R0 model."""
import copy
import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from scipy.stats import poisson

from fetch_data import KNOWN_TEAM_IDS
from frozen_documents import DOCUMENT_SHA256
import run_distribution as r0
from run_distribution import (NAMES, TAIL, build_design, fit_model, market_probabilities,
                              marginal_scores, normalization, objective, pair_design,
                              prior_inputs, rates_from_model, score_distribution,
                              validation_decision, paired_intervals)


def totals():
    return pd.DataFrame([dict(season=year, team_id=team, wins=81, losses=81, ties=0,
        games_played=162, runs_scored=700, runs_allowed=700)
        for year in (2022, 2023, 2024) for team in sorted(KNOWN_TEAM_IDS)])


def games():
    return pd.DataFrame([dict(game_id=str(i), season=year, official_date=f'{year}-04-01',
        home_team_id='LAN', away_team_id='CHN', home_score=home, away_score=away)
        for i, (year, home, away) in enumerate([(2023, 3, 2), (2023, 4, 1), (2024, 1, 3)])])


class DistributionTests(unittest.TestCase):
    def test_hash_reads_missing_frozen_plans_and_rejects_modified_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with patch('run_distribution.ROOT', root), \
                 patch.dict(os.environ, {'MLB_HISTORY_REPOSITORY': str(Path(__file__).resolve().parent)}):
                for name, expected in DOCUMENT_SHA256.items():
                    self.assertEqual(r0.sha(root / name), expected)
                    self.assertFalse((root / name).exists())
                normal = root / 'ordinary.json'
                normal.write_bytes(b'ordinary bytes')
                self.assertEqual(r0.sha(normal), hashlib.sha256(b'ordinary bytes').hexdigest())
                changed = root / 'MODEL_PLAN.md'
                changed.write_bytes(b'changed frozen plan')
                with self.assertRaisesRegex(ValueError, 'Frozen document changed'):
                    r0.sha(changed)

    def test_analytic_gradient_matches_finite_difference(self):
        rng = np.random.default_rng(7)
        design = rng.normal(0, .15, (40, 2, 4))
        design[:, :, 0] = 1
        design[:, 0, 1], design[:, 1, 1] = 1, 0
        offsets = np.full(40, np.log(4.5))
        outcomes = np.array([[i % 8, (i + 3) % 8] for i in range(40)])
        beta = np.array([.12, -.08, .7, .5])
        value, derivative = objective(beta, design, offsets, outcomes)
        step = 1e-5
        numeric = np.array([(objective(beta + np.eye(4)[j]*step, design, offsets, outcomes)[0] -
                             objective(beta - np.eye(4)[j]*step, design, offsets, outcomes)[0]) / (2*step)
                            for j in range(4)])
        self.assertTrue(np.isfinite(value))
        np.testing.assert_allclose(derivative, numeric, atol=1e-8, rtol=1e-6)

    def test_pmfs_normalize_no_ties_and_match_independent_enumeration(self):
        d = score_distribution(4.2, 3.6)
        grid = np.arange(100)
        joint = poisson.pmf(grid, 4.2)[:, None] * poisson.pmf(grid, 3.6)[None, :]
        np.fill_diagonal(joint, 0)
        joint /= joint.sum()
        h, a = np.indices(joint.shape)
        for key in ('margin', 'total'):
            self.assertAlmostEqual(sum(d[key]['probabilities']), 1, places=13)
        self.assertEqual(d['margin']['probabilities'][-d['margin']['min']], 0)
        self.assertEqual(d['total']['probabilities'][0], 0)
        self.assertAlmostEqual(d['expected_home_runs'], float((h * joint).sum()), places=10)
        self.assertAlmostEqual(d['expected_away_runs'], float((a * joint).sum()), places=10)
        self.assertAlmostEqual(d['home_win_probability'], float(joint[h > a].sum()), places=12)
        norm, tie, tied_mean = normalization(np.array([4.2, 3.6]))
        self.assertAlmostEqual(d['expected_home_runs'], float((4.2 - tie * tied_mean) / norm), places=10)
        self.assertLessEqual(d['tail_mass_bound'], TAIL)

    def test_pushes_signs_complements_arbitrary_lines_and_extremes(self):
        d = score_distribution(5, 4)
        for line in (-2, -1.5, 0, 1.5, 2, 1.23, -100, 100):
            home = market_probabilities(d, 'home_runline', line)
            away = market_probabilities(d, 'away_runline', -line)
            self.assertAlmostEqual(sum(home.values()), 1)
            self.assertAlmostEqual(home['win'], away['loss'])
            self.assertAlmostEqual(home['push'], away['push'])
            if line != int(line):
                self.assertEqual(home['push'], 0)
        m = d['margin']
        self.assertAlmostEqual(market_probabilities(d, 'home_runline', -1)['push'], m['probabilities'][1-m['min']])
        over, under = market_probabilities(d, 'over', 8), market_probabilities(d, 'under', 8)
        self.assertAlmostEqual(over['push'], d['total']['probabilities'][8])
        self.assertAlmostEqual(over['win'], under['loss'])
        self.assertEqual(market_probabilities(d, 'over', 8.5)['push'], 0)
        self.assertEqual(market_probabilities(d, 'over', 1000)['win'], 0)
        self.assertEqual(market_probabilities(d, 'under', 1000)['win'], 1)

    def test_large_rate_support_expands_and_invalid_inputs_refuse(self):
        d = score_distribution(35, 30)
        self.assertGreater(len(d['total']['probabilities']), 100)
        self.assertLessEqual(d['tail_mass_bound'], TAIL)
        for pair in ((0, 2), (-1, 2), (np.nan, 3), (np.inf, 3), (1001, 3)):
            with self.subTest(pair=pair), self.assertRaises(ValueError):
                score_distribution(*pair)
        for line in ('8', True, np.nan, np.inf, 1+2j):
            with self.subTest(line=line), self.assertRaises(ValueError):
                market_probabilities(d, 'over', line)
        with self.assertRaises(ValueError):
            market_probabilities(d, 'asian_split', 8.25)
        broken = copy.deepcopy(d)
        broken['margin']['probabilities'][0] = -1
        with self.assertRaises(ValueError):
            market_probabilities(broken, 'home_runline', 1)

    def test_rps_and_coverage_use_integer_support(self):
        marginal = {'min': -1, 'probabilities': [.2, .3, .5]}
        result = marginal_scores(marginal, 0)
        self.assertAlmostEqual(result['rps'], .2**2 + .5**2)
        self.assertAlmostEqual(result['nll'], -np.log(.3))
        self.assertTrue(result['covered_90'])
        with self.assertRaises(ValueError):
            marginal_scores(marginal, 5)

    def test_target_season_totals_and_future_outcomes_cannot_change_features(self):
        frame, design, offsets = build_design(games(), totals())
        changed = totals()
        changed.loc[changed.season == 2024, ['runs_scored', 'runs_allowed']] = 1500
        labels = games()
        labels['home_score'] += 30
        _, after, after_offsets = build_design(labels, changed)
        np.testing.assert_array_equal(design, after)
        np.testing.assert_array_equal(offsets, after_offsets)
        train = frame.season < 2024
        model = fit_model(design[train], offsets[train], frame.loc[train, ['home_score', 'away_score']].to_numpy(), baseline=True)
        labels = games()
        labels.loc[labels.season == 2024, 'away_score'] = 20
        after_frame, after_design, after_offset = build_design(labels, changed)
        repeated = fit_model(after_design[train], after_offset[train], after_frame.loc[train, ['home_score', 'away_score']].to_numpy(), baseline=True)
        np.testing.assert_array_equal(model['coefficients'], repeated['coefficients'])
        self.assertEqual(design.shape, (3, 2, 4))
        self.assertEqual(frame.loc[0, 'official_date'], frame.loc[1, 'official_date'])

    def test_prior_mapping_formula_and_fail_closed_inputs(self):
        source = totals()
        source.loc[(source.season == 2022) & (source.team_id == 'LAN'), 'runs_scored'] += 100
        source.loc[(source.season == 2022) & (source.team_id == 'CHN'), 'runs_allowed'] += 100
        priors = prior_inputs(source)
        x, offset = pair_design(priors, 2023, 'LAN', 'CHN')
        league = source[source.season == 2022].runs_scored.sum() / (30 * 162)
        self.assertAlmostEqual(offset, np.log(league))
        self.assertAlmostEqual(x[0, 2], np.log(((800+30*league)/192)/league))
        self.assertAlmostEqual(x[0, 3], x[0, 2])
        with self.assertRaisesRegex(ValueError, 'previous-season'):
            build_design(games(), totals()[lambda f: f.season == 2024])
        for column, value in [('home_team_id', 'ZZZ'), ('home_score', 2)]:
            bad = games();bad.loc[0, column] = value
            with self.assertRaises(ValueError):
                build_design(bad, totals())
        with self.assertRaises(ValueError):
            build_design(pd.concat([games(), games().iloc[:1]]), totals())
        invalid = totals();invalid.loc[0, 'team_id'] = 'ZZZ'
        with self.assertRaises(ValueError):
            prior_inputs(invalid)

    def test_exported_coefficient_parity_and_fit_failure(self):
        _, x, offset = build_design(games(), totals())
        model = {'feature_names': NAMES, 'coefficients': [.1, -.05, .7, .4]}
        actual = rates_from_model(model, x, offset)
        expected = np.array([[np.exp(offset[n] + sum(a*b for a,b in zip(row, model['coefficients']))) for row in pair] for n,pair in enumerate(x)])
        np.testing.assert_allclose(actual, expected, atol=1e-12, rtol=0)
        with patch('run_distribution.minimize') as minimize:
            minimize.return_value.success = False
            minimize.return_value.message = 'synthetic failure'
            minimize.return_value.x = np.zeros(4)
            with self.assertRaisesRegex(ValueError, 'fit failed'):
                fit_model(x, offset, games()[['home_score', 'away_score']].to_numpy())

    def test_bootstrap_stratifies_seasons_and_keeps_pairs(self):
        rows = [dict(game_id=str(i), season=year, official_date=f'{year}-04-{day:02}', joint_nll=2., margin_rps=1., total_rps=1.)
                for i,(year,day) in enumerate([(2023,1),(2023,20),(2024,1),(2024,20)])]
        ref = [{**r, 'joint_nll': 2.5} for r in rows]
        result = paired_intervals(rows, ref, 14)
        self.assertEqual(result['intervals_95']['joint_nll'], [-.5, -.5])
        self.assertEqual(result['blocks']['2023']['calendar_blocks'], 2)
        self.assertEqual(result['blocks']['2024']['calendar_blocks'], 2)
        with self.assertRaises(ValueError):
            paired_intervals(rows, ref[::-1], 14)

    def test_decision_ignores_2025_and_failure_suppresses_eligibility(self):
        metrics = {'margin_standardized_squared_error': 1., 'total_standardized_squared_error': 1.,
                   'margin_covered_90': .9, 'total_covered_90': .9}
        folds = {year: {'model': dict(metrics)} for year in ('2023','2024','2025')}
        pooled = {'margin_rps': 1., 'total_rps': 1., 'market_diagnostics': [{'calibration': [{'n': 101, 'gap': .02}]}]}
        interval = {'14': {'intervals_95': {'joint_nll': [-.1, -.01]}}}
        folds['2025']['model'] = {k: 999 for k in metrics}
        self.assertTrue(validation_decision(folds, pooled, pooled, interval)['offline_validation_passed'])
        folds['2024']['model']['total_standardized_squared_error'] = 2.
        result = validation_decision(folds, pooled, pooled, interval)
        self.assertFalse(result['offline_validation_passed'])
        self.assertFalse(result['value_picks_eligible'])
        self.assertIn('2024_total_dispersion', result['failed_checks'])


if __name__ == '__main__':
    unittest.main()
