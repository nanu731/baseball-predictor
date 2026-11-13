"""Explicitly synthetic sources and clocks; every written file lives in a temporary directory."""
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

from capture_forecasts import digest, encoded, event, read_ledger
from capture_forecasts import record_snapshot
from capture_shadow import (T1_LEDGER, complete_day_batch, run, save_day, validate_shadow_archive, verified_state)
from capture_shadow import _state_from_validated_witnesses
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
        fetch_result = {"side_effect": content} if isinstance(content, Exception) else {"return_value": content}
        with patch("capture_shadow.load_shadow", return_value=(self.model, self.initial, self.identity)), \
             patch("capture_shadow.load_artifact", return_value=(self.p0, self.p0_identity)), \
             patch("capture_shadow.fetch_day", **fetch_result), \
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
        save_day(source("2027-01-01", fixture("2027-01-01", "Postponed: Rain", "D")),
                 "2027-01-01", "2027-01-03T11:00:00Z", self.cache)
        before = {str(path): path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        with patch("capture_shadow.load_shadow", return_value=(self.model, self.initial, self.identity)), \
             patch("capture_shadow.load_artifact", return_value=(self.p0, self.p0_identity)):
            self.assertEqual(validate_shadow_archive(self.root)["validated_forecasts"], 2)
            self.assertEqual({str(path): path.read_bytes() for path in self.root.rglob("*") if path.is_file()}, before)
            rows = read_ledger(self.root / T1_LEDGER, "forecast")
            rows[0]["home_win_probability"] = .99
            fields = {k: v for k, v in rows[0].items() if k not in {"event_id", "kind", "schema_version"}}
            rows[0] = event("forecast", fields)
            (self.root / T1_LEDGER).write_bytes(b"".join(encoded(row) + b"\n" for row in rows))
            with self.assertRaisesRegex(ValueError, "probability/identity"):
                validate_shadow_archive(self.root)

    def test_archive_reuses_identical_state_only_within_one_validation_call(self):
        save_day(source("2027-01-01"), "2027-01-01", "2027-01-02T10:00:00Z", self.cache)
        games = [fixture("2027-01-02", "Scheduled", "S", game_id=game_id) for game_id in (1001, 1002)]
        self.command("issue", "2027-01-02", "2027-01-02T12:00:00Z", source("2027-01-02", *games))
        with patch("capture_shadow.load_shadow", return_value=(self.model, self.initial, self.identity)), \
             patch("capture_shadow.load_artifact", return_value=(self.p0, self.p0_identity)), \
             patch("capture_shadow._state_from_validated_witnesses", wraps=_state_from_validated_witnesses) as rebuild:
            self.assertEqual(validate_shadow_archive(self.root)["validated_forecasts"], 2)
            self.assertEqual(rebuild.call_count, 1)
            games[0]["gameDate"] = "2027-01-02T19:00:00Z"
            self.command("issue", "2027-01-02", "2027-01-02T13:00:00Z", source("2027-01-02", *games))
            rebuild.reset_mock()
            self.assertEqual(validate_shadow_archive(self.root)["validated_forecasts"], 3)
            self.assertEqual(rebuild.call_count, 2)
            original = (self.root / T1_LEDGER).read_bytes()
            rows = read_ledger(self.root / T1_LEDGER, "forecast")
            state = dict(self.initial, processed_through_date="2027-01-02")
            changed = encoded(state)
            (self.cache / (digest(changed) + ".state.json")).write_bytes(changed)
            for overrides in ({"state_sha256": digest(changed)}, {"witness_ids": []}):
                fields = {k: v for k, v in rows[1].items() if k not in {"event_id", "kind", "schema_version"}}
                altered = [rows[0], event("forecast", {**fields, **overrides}), *rows[2:]]
                (self.root / T1_LEDGER).write_bytes(b"".join(encoded(row) + b"\n" for row in altered))
                with self.subTest(overrides=overrides):
                    with self.assertRaises(ValueError):
                        validate_shadow_archive(self.root)
            (self.root / T1_LEDGER).write_bytes(original)
            witness = read_ledger(self.cache / "day_witnesses.jsonl", "verified_day")[0]
            (self.cache / (witness["batch"]["source_sha256"] + ".json")).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                validate_shadow_archive(self.root)

    def test_archive_reads_witnesses_once_and_public_calls_reject_later_ledger_tampering(self):
        save_day(source("2027-01-01"), "2027-01-01", "2027-01-02T10:00:00Z", self.cache)
        game = fixture("2027-01-02", "Scheduled", "S")
        self.command("issue", "2027-01-02", "2027-01-02T12:00:00Z", source("2027-01-02", game))
        game["gameDate"] = "2027-01-02T19:00:00Z"
        self.command("issue", "2027-01-02", "2027-01-02T13:00:00Z", source("2027-01-02", game))
        path = self.cache / "day_witnesses.jsonl"
        with patch("capture_shadow.load_shadow", return_value=(self.model, self.initial, self.identity)), \
             patch("capture_shadow.load_artifact", return_value=(self.p0, self.p0_identity)), \
             patch("capture_shadow.read_ledger", wraps=read_ledger) as reads:
            self.assertEqual(validate_shadow_archive(self.root)["validated_forecasts"], 2)
            self.assertEqual(sum(call.args[0] == path for call in reads.call_args_list), 1)
            state, _ = verified_state(self.initial, "2027-01-02", "2027-01-02T14:00:00Z", self.cache)
            self.assertEqual(state["processed_through_date"], "2027-01-01")
            self.assertEqual(sum(call.args[0] == path for call in reads.call_args_list), 2)
            original = path.read_bytes()
            path.write_bytes(original + original)
            with self.assertRaisesRegex(ValueError, "Ledger identity check failed"):
                validate_shadow_archive(self.root)
            with self.assertRaisesRegex(ValueError, "Ledger identity check failed"):
                verified_state(self.initial, "2027-01-02", "2027-01-02T14:00:00Z", self.cache)
            self.assertEqual(sum(call.args[0] == path for call in reads.call_args_list), 4)

    def test_archive_rejects_witness_append_or_tampering_during_validation(self):
        save_day(source("2027-01-01"), "2027-01-01", "2027-01-02T10:00:00Z", self.cache)
        self.command("issue", "2027-01-02", "2027-01-02T12:00:00Z",
                     source("2027-01-02", fixture("2027-01-02", "Scheduled", "S")))
        path = self.cache / "day_witnesses.jsonl"
        original = path.read_bytes()
        batch_hash = read_ledger(path, "verified_day")[0]["batch_sha256"].encode()
        with patch("capture_shadow.load_shadow", return_value=(self.model, self.initial, self.identity)), \
             patch("capture_shadow.load_artifact", return_value=(self.p0, self.p0_identity)):
            for changed in (original + original, original.replace(batch_hash, b"0" * 64, 1)):
                def change_after_reconstruction(*args, **kwargs):
                    result = _state_from_validated_witnesses(*args, **kwargs)
                    path.write_bytes(changed)
                    return result
                with self.subTest(changed=changed != original), \
                     patch("capture_shadow._state_from_validated_witnesses", side_effect=change_after_reconstruction):
                    with self.assertRaisesRegex(ValueError, "Witness ledger changed"):
                        validate_shadow_archive(self.root)
                path.write_bytes(original)

    def test_archive_rejects_unknown_prefix_and_prefix_missing_a_used_witness(self):
        for day in ("2027-01-01", "2027-01-02"):
            save_day(source(day), day, "2027-01-03T10:00:00Z", self.cache)
        self.command("issue", "2027-01-03", "2027-01-03T12:00:00Z",
                     source("2027-01-03", fixture("2027-01-03", "Scheduled", "S")))
        row = read_ledger(self.root / T1_LEDGER, "forecast")[0]
        first = read_ledger(self.cache / "day_witnesses.jsonl", "verified_day")[0]
        with patch("capture_shadow.load_shadow", return_value=(self.model, self.initial, self.identity)), \
             patch("capture_shadow.load_artifact", return_value=(self.p0, self.p0_identity)):
            self.assertEqual(validate_shadow_archive(self.root)["validated_forecasts"], 1)
            for prefix_hash in ("0" * 64, digest(encoded(first) + b"\n")):
                fields = {k: v for k, v in row.items() if k not in {"event_id", "kind", "schema_version"}}
                fields["witness_ledger_sha256"] = prefix_hash
                (self.root / T1_LEDGER).write_bytes(encoded(event("forecast", fields)) + b"\n")
                with self.subTest(prefix_hash=prefix_hash):
                    with self.assertRaisesRegex(ValueError, "witness ledger prefix"):
                        validate_shadow_archive(self.root)

    def test_isolated_multi_date_rehearsal_with_retry_correction_and_publication_handoff(self):
        from evaluate_prospective import P0, T1, evaluate
        from expected_schedule import expected_schedule_manifest
        from publication_membership import PUBLIC_URL, verified_membership

        save_day(source("2027-01-01"), "2027-01-01", "2027-01-02T10:00:00Z", self.cache)
        scheduled = fixture("2027-01-02", "Scheduled", "S")
        unannounced = fixture("2027-01-02", "Scheduled", "S", game_id=1002)
        unannounced["status"]["startTimeTBD"] = True
        initial = source("2027-01-02", scheduled, unannounced)
        self.assertEqual(self.command("issue", "2027-01-02", "2027-01-02T12:00:00Z", initial)["added"], 1)
        original = (self.root / T1_LEDGER).read_bytes()
        failed = self.command("issue", "2027-01-02", "2027-01-02T12:01:00Z", OSError("synthetic timeout"))
        self.assertEqual(failed["status"], "not_ready")
        self.assertEqual((self.root / T1_LEDGER).read_bytes(), original)
        self.assertEqual(self.command("issue", "2027-01-02", "2027-01-02T12:02:00Z", initial)["added"], 0)
        scheduled["gameDate"] = "2027-01-02T19:00:00Z"
        self.assertEqual(self.command("issue", "2027-01-02", "2027-01-02T13:00:00Z",
                                     source("2027-01-02", scheduled, unannounced))["added"], 1)
        shadows = read_ledger(self.root / T1_LEDGER, "forecast")
        self.assertTrue((self.root / T1_LEDGER).read_bytes().startswith(original))

        def simulated_receipt(records, verified_at):
            asset_hash = digest(encoded({"synthetic_only": True, "forecasts": records}))
            return {"kind": "verified_publication", "synthetic_only": True, "public_url": PUBLIC_URL,
                    "verified_at": verified_at, "source_commit": "a" * 40, "deployment_id": "synthetic-local-only",
                    "public_assets_sha256": {"/api/forecasts.json": asset_hash},
                    "forecast_membership": [{"forecast_event_id": row["event_id"], "forecast_type": row["forecast_type"],
                        "artifact_sha256": row["artifact_sha256"], "issued_at": row["issued_at"],
                        "public_path": "/api/forecasts.json", "public_sha256": asset_hash} for row in records]}

        first_receipt = simulated_receipt([shadows[-1], shadows[-1]["paired_p0"]], "2027-01-02T13:05:00Z")
        unannounced["status"]["startTimeTBD"] = False
        late_source = source("2027-01-02", scheduled, unannounced)
        late = self.command("issue", "2027-01-02", "2027-01-02T16:30:00Z", late_source)
        self.assertEqual(late["added"], 0)
        record_snapshot(late_source, "2027-01-02", self.p0, self.p0_identity, "2027-01-02T16:30:00Z",
                        self.root, self.root / "cache/forecasts")
        finals = [fixture("2027-01-02", start="2027-01-02T19:00:00Z"), fixture("2027-01-02", game_id=1002)]
        self.assertEqual(self.command("collect-day", "2027-01-02", "2027-01-03T10:00:00Z",
                                     source("2027-01-02", *finals))["status"], "day_complete")
        finals[0]["teams"]["home"]["score"], finals[0]["teams"]["away"]["score"] = 1, 4
        self.command("collect-day", "2027-01-02", "2027-01-03T10:30:00Z", source("2027-01-02", *finals))
        outcomes = read_ledger(self.root / "outcome_ledger.jsonl", "outcome")
        self.assertEqual(len(outcomes), 3)
        self.assertEqual(outcomes[0]["home_win"], 1)
        self.assertEqual(outcomes[-1]["home_win"], 0)
        p0 = read_ledger(self.root / "forecast_ledger.jsonl", "forecast")
        later_receipt = simulated_receipt([*shadows, shadows[-1]["paired_p0"], *p0], "2027-01-03T11:00:00Z")
        memberships = verified_membership(receipts=[first_receipt, later_receipt], as_of="2027-01-03T12:00:00Z")
        self.assertEqual(next(row["verified_at"] for row in memberships
                              if row["forecast_event_id"] == shadows[-1]["event_id"]), "2027-01-02T13:05:00Z")
        manifest = expected_schedule_manifest(self.root, "2027-01-03T12:00:00Z")
        observations = read_ledger(self.root / "game_observations.jsonl", "schedule_observation")
        identities = {P0: {**self.p0_identity, "model_version": self.p0["model_version"]},
                      T1: {**self.identity, "model_version": self.model["model_version"]}}
        result = evaluate(manifest, observations, outcomes, p0, shadows, memberships, identities, "2027-01-03T12:00:00Z")
        self.assertEqual(result["full_season_coverage"], "unknown")
        self.assertEqual(result["completed_eligible_coverage"]["eligible_games"], 2)
        self.assertEqual(result["matched_game_ids"], ["1001"])
        self.assertEqual(result["completed_eligible_coverage"][T1]["fraction"], .5)
        self.assertEqual(next(row["outcome_event_id"] for row in result["games"] if row["game_id"] == "1001"), outcomes[-1]["event_id"])
        before_gap = (self.root / T1_LEDGER).read_bytes()
        missing = self.command("issue", "2027-01-04", "2027-01-04T12:00:00Z", source("2027-01-04"))
        self.assertEqual(missing["status"], "not_ready")
        self.assertIn("2027-01-03", missing["reason"])
        self.assertEqual((self.root / T1_LEDGER).read_bytes(), before_gap)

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
