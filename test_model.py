"""Small regression checks for time safety and inference parity."""
import unittest
import json
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from train_model import (FEATURES, build_features, candidates, export_model, features,
                         fit, metrics, new_team, offseason, predict, predict_export,
                         digest, load_data)


class ModelTests(unittest.TestCase):
    def games(self):
        return pd.DataFrame([
            dict(game_id="1", season=2024, official_date="2024-04-01", home_team_id="LAN", away_team_id="CHN", home_score=3, away_score=1),
            dict(game_id="2", season=2024, official_date="2024-04-01", home_team_id="LAN", away_team_id="CHN", home_score=2, away_score=4),
            dict(game_id="3", season=2024, official_date="2024-04-02", home_team_id="LAN", away_team_id="CHN", home_score=5, away_score=1),
            dict(game_id="4", season=2024, official_date="2024-04-03", home_team_id="CHN", away_team_id="LAN", home_score=1, away_score=2),
        ])

    def test_same_day_and_future_labels_cannot_change_features(self):
        games = self.games()
        original, _ = build_features(games)
        np.testing.assert_array_equal(original.loc[0, FEATURES], original.loc[1, FEATURES])
        changed = games.copy()
        changed.loc[2:, "home_score"] = 20
        rebuilt, _ = build_features(changed)
        np.testing.assert_array_equal(original.loc[:2, FEATURES], rebuilt.loc[:2, FEATURES])
        changed = games.copy()
        changed.loc[0, "home_score"] = 0
        rebuilt, _ = build_features(changed)
        np.testing.assert_array_equal(original.loc[:1, FEATURES], rebuilt.loc[:1, FEATURES])
        self.assertFalse(np.array_equal(original.loc[2, FEATURES], rebuilt.loc[2, FEATURES]))
        prefix, _ = build_features(games.iloc[:3])
        pd.testing.assert_frame_equal(prefix, original.iloc[:3])

    def test_dataset_checksum_gate(self):
        with tempfile.TemporaryDirectory() as folder:
            csv = Path(folder) / "games.csv"
            self.games().to_csv(csv, index=False)
            manifest = Path(folder) / "manifest.json"
            manifest.write_text(json.dumps(dict(csv_sha256=digest(csv), seasons=[dict(published_season_archive=True)])))
            self.assertEqual(len(load_data(csv)), 4)
            csv.write_text(csv.read_text() + "\n")
            with self.assertRaisesRegex(ValueError, "checksum"):
                load_data(csv)

    def test_date_order_and_no_mutation(self):
        games = self.games()
        before = games.copy(deep=True)
        ordered, _ = build_features(games)
        shuffled, _ = build_features(games.sample(frac=1, random_state=42))
        pd.testing.assert_frame_equal(ordered, shuffled)
        pd.testing.assert_frame_equal(games, before)

    def test_reject_invalid_games(self):
        games = self.games()
        with self.assertRaises(ValueError):
            build_features(pd.concat([games, games.iloc[:1]]))
        games.loc[0, "away_score"] = games.loc[0, "home_score"]
        with self.assertRaises(ValueError):
            build_features(games)

    def test_unknown_franchise_fails_before_feature_state_is_created(self):
        for column in ("home_team_id", "away_team_id"):
            for value in ("ZZZ", "OAK", "0", "", "LAN "):
                with self.subTest(column=column, value=value):
                    games = self.games()
                    games.loc[0, column] = value
                    before = games.copy(deep=True)
                    with self.assertRaisesRegex(ValueError, "known canonical franchises"):
                        build_features(games)
                    pd.testing.assert_frame_equal(games, before)

    def test_offseason_shrinkage_and_feature_symmetry(self):
        team = new_team()
        team.update(elo=1600, games=100, wins=60, run_diff=100, recent=[2], last_date="2025-09-28")
        state = {"LAN": team, "CHN": new_team()}
        offseason(state)
        self.assertAlmostEqual(team["elo"], 1566.6666666667)
        self.assertEqual(team["prior_win_pct"], 0.55)
        self.assertEqual(team["prior_run_diff"], 0.5)
        self.assertEqual(team["recent"], [])
        x = features(state["LAN"], state["CHN"], "2026-03-01")
        np.testing.assert_array_equal(x, -features(state["CHN"], state["LAN"], "2026-03-01"))
        self.assertAlmostEqual(x[1], 0.05)
        offseason(state)
        self.assertAlmostEqual(team["prior_win_pct"], 0.525)

    def test_all_families_export_exactly(self):
        rng = np.random.default_rng(42)
        data = pd.DataFrame(rng.normal(size=(600, 5)), columns=FEATURES)
        data["home_win"] = rng.binomial(1, 1 / (1 + np.exp(-data.iloc[:, 0])))
        seen = set()
        for spec in candidates():
            if spec["family"] in seen:
                continue
            seen.add(spec["family"])
            model = fit(spec, data)
            artifact = export_model(spec, model)
            expected = predict(spec, model, data.iloc[:30])
            actual = [predict_export(artifact, x) for x in data.iloc[:30][spec["columns"]].to_numpy()]
            np.testing.assert_allclose(actual, expected, atol=1e-7, rtol=0, err_msg=spec["name"])
            with self.assertRaises(ValueError):
                predict_export(artifact, [float("nan")] * len(spec["columns"]))

    def test_metrics_and_calibration_bin_boundaries(self):
        y = [0, 1, 0, 1]
        result = metrics(y, [0.1, 0.9, 0.3, 0.7])
        self.assertEqual(result["accuracy"], 1)
        self.assertAlmostEqual(result["brier"], 0.05)
        self.assertEqual(sum(b["n"] for b in result["calibration_bins"]), 4)


if __name__ == "__main__":
    unittest.main()
