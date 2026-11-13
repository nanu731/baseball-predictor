import unittest

import numpy as np
import pandas as pd

from fetch_data import KNOWN_TEAM_IDS

from train_preseason import FEATURES, build_preseason, validate_totals


class PreseasonTests(unittest.TestCase):
    def totals(self):
        return pd.DataFrame([dict(season=year, team_id=team, wins=81, losses=81, ties=0,
                                  games_played=162, runs_scored=700, runs_allowed=700)
                             for year in [2023, 2024] for team in sorted(KNOWN_TEAM_IDS)])

    def games(self):
        return pd.DataFrame([dict(game_id="G", season=2024, official_date="2024-04-01", home_team_id="LAN",
                                  away_team_id="CHN", home_score=3, away_score=2)])

    def test_target_season_totals_and_labels_never_change_inputs(self):
        totals = self.totals()
        before = build_preseason(self.games(), totals)
        totals.loc[totals.season == 2024, ["runs_scored", "runs_allowed"]] = 900
        games = self.games()
        games["home_score"] = 1
        after = build_preseason(games, totals)
        np.testing.assert_array_equal(before[FEATURES], after[FEATURES])
        self.assertNotEqual(before.home_win.iloc[0], after.home_win.iloc[0])

    def test_prior_season_values_and_shrinkage(self):
        totals = self.totals()
        totals.loc[(totals.season == 2023) & (totals.team_id == "LAN"), "runs_scored"] += 100
        totals.loc[(totals.season == 2023) & (totals.team_id == "CHN"), "runs_allowed"] += 100
        result = build_preseason(self.games(), totals)
        self.assertAlmostEqual(result.prior_run_diff_difference.iloc[0], 200 / 192)

    def test_missing_prior_year_and_bad_totals_fail(self):
        totals = self.totals()
        with self.assertRaisesRegex(ValueError, "Missing previous"):
            build_preseason(self.games(), totals[totals.season == 2024])
        with self.assertRaises(ValueError):
            validate_totals(pd.concat([totals, totals.iloc[:1]]))
        totals.loc[0, "wins"] = 82
        with self.assertRaises(ValueError):
            validate_totals(totals)


if __name__ == "__main__":
    unittest.main()
