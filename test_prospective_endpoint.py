"""Synthetic endpoint machinery checks. Fixture policy is NOT adopted project policy."""

import copy
from datetime import date, timedelta
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from capture_forecasts import digest, encoded, event
from evaluate_prospective import P0, T1
from prospective_endpoint import (REQUIRED_LOCK_FILES, first_1000, gate_scores, load_lock,
                                  missing_dates, primary_readiness)
from test_capture_forecasts import game, payload


def fixture_games(n=1001, with_forecasts=True):
    games = []
    for i in range(n):
        day = (date(2027, 3, 24) + timedelta(days=i // 15)).isoformat()
        games.append({"game_id": str(i + 1), "official_date": day, "scheduled_start": day + "T19:00:00Z",
                      "outcome_event_id": f"synthetic-outcome-{i}", "home_win": i % 2, "exclusion_reason": None,
                      "selected": {P0: {"home_win_probability": .5}, T1: {"home_win_probability": .5}}
                                  if with_forecasts else {},
                      "paired_p0": {"home_win_probability": .5} if with_forecasts else None})
    return games


class EndpointTests(unittest.TestCase):
    def test_first_1000_uses_declared_order_and_ignores_forecast_presence(self):
        games = fixture_games()
        order = ["official_date", "scheduled_start", "game_id"]
        selected = first_1000(list(reversed(games)), order)
        self.assertEqual([g["game_id"] for g in selected], [str(i + 1) for i in range(1000)])
        games[0]["selected"] = {}
        games[0]["paired_p0"] = None
        self.assertEqual([g["game_id"] for g in first_1000(games, order)], [g["game_id"] for g in selected])
        with self.assertRaisesRegex(ValueError, "tie-break"):
            first_1000(games, ["official_date"])
        with self.assertRaises(ValueError):
            first_1000(games, ["home_win"])
        with self.assertRaisesRegex(ValueError, "unavailable"):
            first_1000(games, ["completed_at", "game_id"])

    def test_complete_calendar_does_not_treat_absence_as_empty_day(self):
        self.assertEqual(missing_dates(["2027-01-01", "2027-01-03"], "2027-01-03"), ["2027-01-02"])
        self.assertEqual(missing_dates(["2027-01-01"], "2027-01-01"), [])

    def checkpoint_fixture(self):
        # Deliberately synthetic placeholders: no production trigger is selected by these tests.
        policy = {"cohort_order": ["official_date", "scheduled_start", "game_id"],
                  "checkpoint_and_corrections": "SYNTHETIC_ONLY", "coverage_population": "joint_pair",
                  "integrity_population": "SYNTHETIC_ONLY"}
        lock = event("prospective_lock", {"policy": policy, "regular_season_end": "2027-09-26"})
        days = [(date(2027, 1, 1) + timedelta(days=i)).isoformat() for i in range(151)]
        report = {"games": fixture_games(), "complete_result_dates": days,
                  "evaluated_as_of": "2027-06-01T12:00:00+00:00", "unknown_eligibility_game_ids": [],
                  "archive": {"outcomes_outside_expected_manifest": []}}
        checkpoint = event("prospective_checkpoint", {"lock_event_id": lock["event_id"],
                           "report_sha256": digest(encoded(report)), "as_of": report["evaluated_as_of"],
                           "coverage_through": "2027-05-31"})
        return lock, report, checkpoint

    def test_unresolved_policy_missing_lock_and_missing_checkpoint_refuse_inference(self):
        lock, report, checkpoint = self.checkpoint_fixture()
        self.assertEqual(primary_readiness(report, None)["reason"], "missing_operational_lock")
        unresolved = event("prospective_lock", {"policy": {}})
        self.assertEqual(primary_readiness(report, unresolved)["reason"], "unresolved_endpoint_policy")
        self.assertEqual(primary_readiness(report, lock)["reason"], "missing_immutable_single_checkpoint")
        self.assertEqual(primary_readiness(report, lock, checkpoint)["reason"], "checkpoint_trigger_policy_not_implemented")

    def test_checkpoint_snapshot_is_fixed_and_second_analysis_is_refused(self):
        lock, report, checkpoint = self.checkpoint_fixture()
        changed = copy.deepcopy(report)
        changed["games"][0]["home_win"] = 1
        with self.assertRaisesRegex(ValueError, "exact lock and input"):
            primary_readiness(changed, lock, checkpoint)
        prior = event("prospective_analysis", {"checkpoint_event_id": "other-checkpoint"})
        with self.assertRaisesRegex(ValueError, "already analyzed"):
            primary_readiness(report, lock, checkpoint, prior)
        prior = event("prospective_analysis", {"checkpoint_event_id": checkpoint["event_id"]})
        self.assertEqual(primary_readiness(report, lock, checkpoint, prior)["status"], "already_assessed")

    def test_missing_coverage_unknown_eligibility_and_small_samples_refuse(self):
        lock, report, checkpoint = self.checkpoint_fixture()
        for changes, reason in [({"complete_result_dates": []}, "incomplete_date_coverage"),
                                ({"unknown_eligibility_game_ids": ["1"]}, "unknown_game_eligibility"),
                                ({"games": fixture_games(999)}, "fewer_than_1000_eligible_games")]:
            updated = {**report, **changes}
            point = event("prospective_checkpoint", {**{k: v for k, v in checkpoint.items() if k != "event_id"},
                          "report_sha256": digest(encoded(updated))})
            self.assertEqual(primary_readiness(updated, lock, point)["reason"], reason)

    def test_existing_bootstrap_and_frozen_gates_are_paired(self):
        games = fixture_games(1000)
        result = gate_scores(games, "joint_pair", [])
        self.assertEqual(result["log_loss_difference_95"], [0, 0])
        self.assertFalse(result["criteria"]["log_loss_gain"])
        self.assertFalse(result["independent_review_eligible"])
        self.assertFalse(result["promotion"])
        self.assertEqual((result["bootstrap_draws"], result["bootstrap_seed"]), (10000, 20261112))
        for g in games[:11]:
            g["paired_p0"] = None
        result = gate_scores(games, "joint_pair", ["synthetic_future_input_violation"])
        self.assertEqual(result["coverage"], .989)
        self.assertFalse(result["criteria"]["timely_coverage"])
        self.assertFalse(result["criteria"]["zero_integrity_violations"])
        self.assertEqual(result["matched_n"], 989)
        self.assertTrue(gate_scores(games, "t1", [])["criteria"]["timely_coverage"])
        for g in games:
            g["selected"] = {}
            g["paired_p0"] = None
        self.assertIsNone(gate_scores(games, "joint_pair", [])["log_loss_difference_95"])

    def test_passing_synthetic_gates_only_enable_review_and_99_percent_is_inclusive(self):
        games = fixture_games(1000)
        for i, g in enumerate(games):
            g["home_win"] = int(i % 10 < 9)
            g["selected"][T1]["home_win_probability"] = .9
        result = gate_scores(games, "joint_pair", [])
        self.assertTrue(all(result["criteria"].values()))
        self.assertTrue(result["independent_review_eligible"])
        self.assertFalse(result["promotion"])
        for g in games[:10]:
            g["selected"] = {}
            g["paired_p0"] = None
        result = gate_scores(games, "joint_pair", [])
        self.assertEqual(result["coverage"], .99)
        self.assertTrue(result["criteria"]["timely_coverage"])

    def test_lock_identity_and_publication_are_checked_without_writing(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.assertIsNone(load_lock(root, "2026-12-01T12:00:00Z"))
            files = {name: b"synthetic" for name in REQUIRED_LOCK_FILES}
            files["decision.md"] = b"SYNTHETIC decision, not adopted policy"
            policy = {"status": "approved", "decision_evidence_path": "decision.md"}
            files["prospective_endpoint_policy.json"] = encoded(policy)
            opening = game(start="2027-03-24T23:00:00Z")
            opening["officialDate"] = "2027-03-24"
            files["opening.json"] = encoded({"totalGames": 1, "dates": [{"date": "2027-03-24", "games": [opening]}]})
            for name, content in files.items():
                (root / name).write_bytes(content)
            lock = event("prospective_lock", {"source_commit": "a"*40, "files_sha256": {k: digest(v) for k,v in files.items()},
                         "policy": policy, "recorded_at": "2026-12-01T12:00:00Z",
                         "regular_season_end": "2027-09-26", "opening_schedule_path": "opening.json"})
            content = encoded(lock)
            (root / "prospective_lock.json").write_bytes(content)
            receipt = {"kind": "verified_publication", "public_url": "https://mlbpredictions.happybuddha1008.workers.dev",
                       "public_assets_sha256": {"/api/prospective-lock.json": digest(content)},
                       "verified_at": "2026-12-01T12:05:00Z", "source_commit": "b"*40}
            (root / "publication_receipts.jsonl").write_bytes(encoded(receipt)+b"\n")
            def git_show(args, **kwargs):
                name = args[-1].split(":", 1)[1]
                return content if name == "prospective_lock.json" else files[name]
            with patch("prospective_endpoint.subprocess.check_output", side_effect=git_show):
                self.assertEqual(load_lock(root, "2026-12-01T13:00:00Z"), lock)
                with self.assertRaisesRegex(ValueError, "pre-opening receipt"):
                    load_lock(root, "2026-12-01T12:01:00Z")
                (root / "train_reset.py").write_bytes(b"changed runtime")
                with self.assertRaisesRegex(ValueError, "Frozen source identity changed"):
                    load_lock(root, "2026-12-01T13:00:00Z")


if __name__ == "__main__":
    unittest.main()
