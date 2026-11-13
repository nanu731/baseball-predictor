import copy
import unittest
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

from fetch_data import KNOWN_TEAM_IDS

from train_reset import (FEATURES, advance_verified_date, apply_date, build_reset,
                         initialize_state, score_state, state_features)


class ResetTests(unittest.TestCase):
    def totals(self):
        return pd.DataFrame([dict(season=year, team_id=team, wins=81, losses=81, ties=0,
                                  games_played=162, runs_scored=700, runs_allowed=700)
                             for year in [2023, 2024, 2026] for team in sorted(KNOWN_TEAM_IDS)])

    def games(self):
        return [dict(game_id=str(i), season=2024, official_date=day, home_team_id="LAN", away_team_id="CHN",
                     home_score=h, away_score=a, home_win=int(h > a))
                for i, (day, h, a) in enumerate([("2024-01-01", 3, 1), ("2024-01-01", 4, 1),
                                                ("2024-01-02", 1, 2), ("2024-01-03", 4, 2)])]

    def witness(self, games=()):
        return dict(official_date="2024-01-01", observed_at="2024-01-02T10:00:00Z", source_sha256="a" * 64,
                    source_total_games=len(games), expected_game_ids=[r["game_id"] for r in games],
                    completed_games=[dict(r, observed_at="2024-01-02T09:00:00Z") for r in games],
                    excluded_games=[], unknown_ids=[], batch_complete=True)

    def test_initialization_is_zero_and_uses_only_previous_year(self):
        state = initialize_state(2027, self.totals())
        self.assertIsNone(state["processed_through_date"])
        self.assertTrue(all(t["games"] == t["run_diff"] == 0 for t in state["teams"].values()))
        np.testing.assert_array_equal(state_features(state, "LAN", "CHN"), [0, 0, 0])
        with self.assertRaises(ValueError):
            initialize_state(2026, self.totals())

    def test_date_freeze_future_isolation_and_adjustment(self):
        games = pd.DataFrame(self.games())
        before = build_reset(games, self.totals())
        np.testing.assert_array_equal(before.loc[:1, FEATURES].to_numpy(), np.zeros((2, 3)))
        self.assertAlmostEqual(before.current_run_diff_adjustment_difference.iloc[2], 10 / 32)
        changed = games.copy()
        changed.loc[2:, "home_score"] = 20
        changed.loc[2:, "home_win"] = 1
        after = build_reset(changed, self.totals())
        np.testing.assert_array_equal(before.loc[:2, FEATURES], after.loc[:2, FEATURES])
        pd.testing.assert_frame_equal(build_reset(games.iloc[:3], self.totals()), before.iloc[:3])

    def test_season_reset_does_not_carry_counters(self):
        games = self.games() + [dict(self.games()[0], game_id="2025", season=2025, official_date="2025-01-01")]
        frame = build_reset(pd.DataFrame(games), self.totals())
        self.assertEqual(frame.current_run_diff_adjustment_difference.iloc[-1], 0)

    def test_state_updates_are_atomic_and_reject_repeats_or_skips(self):
        state = initialize_state(2024, self.totals())
        original = copy.deepcopy(state)
        updated = apply_date(state, "2024-01-01", self.games()[:2])
        self.assertEqual(state, original)
        self.assertEqual(updated["teams"]["LAN"]["run_diff"], 5)
        for on_date, games in [("2024-01-01", []), ("2024-01-03", []),
                                ("2024-01-02", [dict(self.games()[0], official_date="2024-01-02")])]:
            with self.assertRaises(ValueError):
                apply_date(updated, on_date, games)

    def test_operational_witness_and_observation_cutoff(self):
        state = initialize_state(2024, self.totals())
        cutoff = "2024-01-02T12:00:00Z"
        for changes in [dict(batch_complete=False), dict(unknown_ids=["missing"]),
                        dict(source_total_games=1), dict(source_sha256=""), dict(observed_at="2024-01-03T12:00:00Z")]:
            with self.assertRaises(ValueError):
                advance_verified_date(state, {**self.witness(), **changes}, cutoff)
        late = self.witness(self.games()[:1])
        late["completed_games"][0]["observed_at"] = "2024-01-03T12:00:00Z"
        with self.assertRaises(ValueError):
            advance_verified_date(state, late, cutoff)
        updated = advance_verified_date(state, self.witness(self.games()[:2]), cutoff)
        direct = apply_date(state, "2024-01-01", self.games()[:2])
        self.assertEqual(updated["teams"], direct["teams"])
        model = dict(type="logistic", feature_names=FEATURES, coefficients=[1, 1, 1], intercept=0, probability_clip=[.01, .99])
        with self.assertRaises(ValueError):
            score_state(state, model, "LAN", "CHN", "2024-01-02")
        self.assertAlmostEqual(score_state(updated, model, "LAN", "CHN", "2024-01-02"), 1 / (1 + np.exp(-10 / 32)))
        with self.assertRaises(ValueError):
            score_state(updated, model, "missing", "CHN", "2024-01-02")

    def test_explicit_exclusions_are_never_later_released(self):
        state = initialize_state(2024, self.totals())
        batch = self.witness()
        batch.update(source_total_games=2, expected_game_ids=["suspended", "tied"],
                     excluded_games=[dict(game_id="suspended", reason="suspended"), dict(game_id="tied", reason="tie")])
        state = advance_verified_date(state, batch, "2024-01-02T12:00:00Z")
        self.assertTrue(all(team["games"] == 0 for team in state["teams"].values()))
        with self.assertRaises(ValueError):
            apply_date(state, "2024-01-02", [dict(self.games()[0], game_id="suspended", official_date="2024-01-02")])

    def test_postponed_identity_can_complete_once_when_rescheduled(self):
        state = initialize_state(2024, self.totals())
        state = apply_date(state, "2024-01-01", [], [dict(game_id="rescheduled", reason="postponed")])
        game = dict(self.games()[0], game_id="rescheduled", official_date="2024-01-02")
        state = apply_date(state, "2024-01-02", [game])
        self.assertEqual(state["teams"]["LAN"]["games"], 1)
        self.assertEqual(state["excluded_games"][0]["official_date"], "2024-01-01")
        with self.assertRaises(ValueError):
            apply_date(state, "2024-01-03", [dict(game, official_date="2024-01-03")])

    def test_future_calendar_prefix_cannot_be_certified_from_earlier_snapshot(self):
        state = initialize_state(2027, self.totals())
        batch = self.witness()
        batch.update(official_date="2027-01-01", observed_at="2026-11-12T10:00:00Z")
        with self.assertRaises(ValueError):
            advance_verified_date(state, batch, "2026-11-12T11:00:00Z")
        tomorrow = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        with self.assertRaisesRegex(ValueError, "future issuance"):
            advance_verified_date(initialize_state(2024, self.totals()), self.witness(), tomorrow)

    def test_repeat_permanent_exclusion_is_observed_without_counting_game(self):
        state = initialize_state(2024, self.totals())
        excluded = [dict(game_id="suspended", reason="suspended")]
        state = apply_date(state, "2024-01-01", [], excluded)
        state = apply_date(state, "2024-01-02", [], excluded)
        self.assertEqual(state["seen_game_ids"], ["suspended"])
        self.assertEqual(len(state["excluded_games"]), 2)
        self.assertTrue(all(team["games"] == 0 for team in state["teams"].values()))
        with self.assertRaises(ValueError):
            apply_date(state, "2024-01-03", [dict(self.games()[0], game_id="suspended", official_date="2024-01-03")])
        state = apply_date(initialize_state(2024, self.totals()), "2024-01-01", self.games()[:1])
        with self.assertRaises(ValueError):
            apply_date(state, "2024-01-02", [], [dict(game_id="0", reason="suspended")])


if __name__ == "__main__":
    unittest.main()
