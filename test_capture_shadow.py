"""Explicitly synthetic sources and clocks; every written file lives in a temporary directory."""
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

from capture_forecasts import digest, encoded, read_ledger
from capture_shadow import (T1_LEDGER, complete_day_batch, run, save_day, verified_state)
from fetch_data import MLB_TEAM_IDS
from test_capture_forecasts import artifact as p0_fixture, game as game_fixture
from train_reset import FEATURES, initialize_state


def fixture(day, status="Final", code="F", game_id=1001, start=None):
    game = game_fixture(game_id, status, code, start or day + "T17:00:00Z")
    game["officialDate"] = day
    if code == "F":
        game["teams"]["home"]["score"], game["teams"]["away"]["score"] = 4, 2
    return game


def source(day, *games):
    return encoded({"totalGames": len(games), "dates": [{"date": day, "games": list(games)}]})


class ShadowTests(unittest.TestCase):
    def setUp(self):
        class SyntheticModelClock(datetime):
            @classmethod
            def now(cls, tz=None):
                return datetime(2027, 1, 4, tzinfo=timezone.utc).astimezone(tz or timezone.utc)
        clock_patch = patch("train_reset.datetime", SyntheticModelClock)
        clock_patch.start()
        self.addCleanup(clock_patch.stop)
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root, self.cache = Path(self.directory.name), Path(self.directory.name) / "cache/t1"
        totals = pd.DataFrame([dict(season=2026, team_id=team, wins=81, losses=81, ties=0,
                                   games_played=162, runs_scored=700, runs_allowed=700)
                               for team in MLB_TEAM_IDS.values()])
        self.initial = initialize_state(2027, totals)
        self.model = {"model_version": "synthetic-T1", "source_fetched_at": "2026-11-12T17:00:00Z",
                      "model": {"type": "logistic", "feature_names": FEATURES,
                                "coefficients": [0.1, 0.2, 0.3], "intercept": 0,
                                "probability_clip": [0.01, 0.99]}}
        self.identity = {"artifact_sha256": digest(encoded(self.model)), "artifact_git_commit": "b" * 40,
                         "artifact_git_path": "reset_artifact.json"}
        self.p0 = p0_fixture()
        self.p0_identity = {"artifact_sha256": digest(encoded(self.p0)), "artifact_git_commit": "c" * 40,
                            "artifact_git_path": "preseason_artifact.json"}

    def command(self, action, day, at, content):
        instant = datetime.fromisoformat(at.replace("Z", "+00:00"))
        class SyntheticClock(datetime):
            @classmethod
            def now(cls, tz=None):
                return instant.astimezone(tz or timezone.utc)
        with patch("capture_shadow.load_shadow", return_value=(self.model, self.initial, self.identity)), \
             patch("capture_shadow.load_artifact", return_value=(self.p0, self.p0_identity)), \
             patch("capture_shadow.fetch_day", return_value=content), \
             patch("capture_shadow.datetime", SyntheticClock), patch("train_reset.datetime", SyntheticClock):
            return run(action, day, self.root)

    def test_synthetic_issuance_reschedule_and_final_settlement(self):
        save_day(source("2027-01-01", fixture("2027-01-01", "Postponed: Rain", "D")),
                 "2027-01-01", "2027-01-02T10:00:00Z", self.cache)
        scheduled = fixture("2027-01-02", "Scheduled", "S")
        first = self.command("issue", "2027-01-02", "2027-01-02T12:00:00Z", source("2027-01-02", scheduled))
        self.assertEqual((first["status"], first["added"]), ("recorded", 1))
        original = (self.root / T1_LEDGER).read_bytes()
        scheduled["gameDate"] = "2027-01-02T19:00:00Z"
        second = self.command("issue", "2027-01-02", "2027-01-02T13:00:00Z", source("2027-01-02", scheduled))
        self.assertEqual(second["added"], 1)
        self.assertTrue((self.root / T1_LEDGER).read_bytes().startswith(original))
        issued = read_ledger(self.root / T1_LEDGER, "forecast")
        self.assertEqual(issued[0]["issued_at"], issued[0]["paired_p0"]["issued_at"])
        self.assertLessEqual(issued[0]["issued_at"], issued[0]["intended_cutoff_at"])
        final = fixture("2027-01-02", start="2027-01-02T19:00:00Z")
        result = self.command("collect-day", "2027-01-02", "2027-01-03T10:00:00Z", source("2027-01-02", final))
        self.assertEqual(result["status"], "day_complete")
        self.assertEqual(len(read_ledger(self.root / "outcome_ledger.jsonl", "outcome")), 1)
        self.assertEqual(read_ledger(self.root / "forecast_ledger.jsonl", "forecast"), [])
        self.assertEqual(len(read_ledger(self.root / T1_LEDGER, "forecast")), 2)
        state, _ = verified_state(self.initial, "2027-01-03", "2027-01-03T12:00:00Z", self.cache)
        self.assertEqual(state["teams"]["LAN"]["games"], 1)
        self.assertEqual(state["teams"]["LAN"]["run_diff"], 2)

    def test_missing_day_prevents_scoring_and_writes_nothing(self):
        result = self.command("issue", "2027-01-03", "2027-01-03T12:00:00Z", source("2027-01-03"))
        self.assertEqual(result["status"], "not_ready")
        self.assertIn("2027-01-01", result["reason"])
        self.assertEqual((self.root / T1_LEDGER).read_bytes(), b"")

    def test_missing_or_unsettled_result_cannot_be_an_empty_day(self):
        with self.assertRaisesRegex(ValueError, "totalGames"):
            complete_day_batch(encoded({"totalGames": 1, "dates": []}), "2027-01-01", "2027-01-02T10:00:00Z")
        with self.assertRaisesRegex(ValueError, "totalGames"):
            complete_day_batch(encoded({"dates": []}), "2027-01-01", "2027-01-02T10:00:00Z")
        save_day(source("2027-01-01", fixture("2027-01-01", "Scheduled", "S")),
                 "2027-01-01", "2027-01-02T10:00:00Z", self.cache)
        with self.assertRaisesRegex(ValueError, "not verified complete"):
            verified_state(self.initial, "2027-01-02", "2027-01-02T12:00:00Z", self.cache)

    def test_future_observed_at_or_changed_raw_source_fails_closed(self):
        save_day(source("2027-01-01"), "2027-01-01", "2027-01-03T10:00:00Z", self.cache)
        with self.assertRaisesRegex(ValueError, "after actual issuance"):
            verified_state(self.initial, "2027-01-02", "2027-01-02T12:00:00Z", self.cache)
        witness = read_ledger(self.cache / "day_witnesses.jsonl", "verified_day")[0]
        (self.cache / (witness["batch"]["source_sha256"] + ".json")).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "checksum"):
            verified_state(self.initial, "2027-01-02", "2027-01-03T12:00:00Z", self.cache)

    def test_resumed_suspended_game_remains_excluded_on_later_day(self):
        save_day(source("2027-01-01", fixture("2027-01-01", "Suspended: Rain", "T")),
                 "2027-01-01", "2027-01-02T10:00:00Z", self.cache)
        resumed = fixture("2027-01-01")
        resumed["resumedFrom"] = "2027-01-01T17:00:00Z"
        result = self.command("collect-day", "2027-01-02", "2027-01-03T10:00:00Z", source("2027-01-02", resumed))
        self.assertEqual(result["status"], "day_complete")
        state, _ = verified_state(self.initial, "2027-01-03", "2027-01-03T12:00:00Z", self.cache)
        self.assertEqual(state["teams"]["LAN"]["games"], 0)
        self.assertEqual(state["seen_game_ids"], ["1001"])

    def test_deadline_tbd_and_future_horizon_block_new_records(self):
        save_day(source("2027-01-01"), "2027-01-01", "2027-01-02T10:00:00Z", self.cache)
        scheduled = fixture("2027-01-02", "Scheduled", "S")
        late = self.command("issue", "2027-01-02", "2027-01-02T16:01:00Z", source("2027-01-02", scheduled))
        self.assertEqual((late["status"], late["added"]), ("not_ready", 0))
        scheduled["status"]["startTimeTBD"] = True
        tbd = self.command("issue", "2027-01-02", "2027-01-02T16:02:00Z", source("2027-01-02", scheduled))
        self.assertEqual(tbd["added"], 0)
        future = self.command("issue", "2027-04-01", "2026-11-12T20:00:00Z", source("2027-04-01"))
        self.assertIn("issuance horizon", future["reason"])
        self.assertEqual((self.root / T1_LEDGER).read_bytes(), b"")


if __name__ == "__main__":
    unittest.main()
