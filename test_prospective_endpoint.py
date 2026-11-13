"""Synthetic endpoint machinery checks under the approved policy; no actual forecasts or locks."""

import copy
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from capture_forecasts import digest, encoded, event
from evaluate_prospective import P0, T1
from prospective_endpoint import (CHECKPOINT_PATH, CUTOFF, POLICY, REQUIRED_LOCK_FILES, build_checkpoint,
                                  finalize_checkpoint, first_1000, gate_scores, integrity_scan, load_lock,
                                  missing_dates, primary_readiness, read_checkpoint, read_primary_status)
from prospective_endpoint import LockNotPublished, snapshot_inputs, validate_lock_content
from prospective_endpoint import FROZEN_PROTOCOL_DOCUMENTS, LEGACY_LOCK_DOCUMENTS, REQUIRED_LOCK_FILES_V2
from test_capture_forecasts import game, payload

ANALYSIS_FIXTURE = b'''import hashlib
from pathlib import Path
DRAWS = 10000
def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def statistical_result(values):
    return sum(values) / len(values)
def main():
    result = statistical_result([1, 2])
    Path("ROBUSTNESS_REPORT.md").write_text(markdown_report(result))
'''


def fixture_games(n=1001, with_forecasts=True):
    games = []
    for i in range(n):
        day = (date(2027, 3, 24) + timedelta(days=i // 15)).isoformat()
        games.append({"game_id": str(i + 1), "official_date": day, "scheduled_start": day + "T19:00:00Z",
                      "home_team_id": "LAN", "away_team_id": "CHN", "state": "completed",
                      "outcome_event_id": f"synthetic-outcome-{i}", "home_win": i % 2, "exclusion_reason": None,
                      "selected": {P0: {"home_win_probability": .5, "event_id": f"p0-{i}"},
                                   T1: {"home_win_probability": .5, "event_id": f"t1-{i}"}}
                                  if with_forecasts else {},
                      "paired_p0": {"home_win_probability": .5, "event_id": f"pair-{i}"} if with_forecasts else None})
    return games


def lock_context(lock, receipt, original_receipt=None):
    lineage = [{"lock_event_id": lock["event_id"], "receipt": receipt}]
    if original_receipt:
        lineage.append({"lock_event_id": "synthetic-original-lock", "receipt": original_receipt})
    return {"lock": lock, "receipt": receipt, "lineage": lineage, "integrity_anchor": lineage[-1]}


class EndpointTests(unittest.TestCase):
    def test_first_1000_uses_declared_order_and_ignores_forecast_presence(self):
        games = fixture_games()
        order = POLICY["cohort_order"]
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
        lock = event("prospective_lock", {"policy": POLICY, "regular_season_end": "2027-09-26"})
        days = [(date(2027, 1, 1) + timedelta(days=i)).isoformat() for i in range(269)]
        report = {"games": fixture_games(), "complete_result_dates": days,
                  "evaluated_as_of": CUTOFF, "unknown_eligibility_game_ids": [],
                  "archive": {"outcomes_outside_expected_manifest": []}}
        inputs = {"report": report, "calendar": {"status": "verified", "regular_season_end": "2027-09-26"},
                  "integrity": {"violations": [], "checked_event_ids": []}, "private_file_sha256": {}}
        return lock, report, inputs

    def test_unresolved_policy_missing_lock_and_missing_checkpoint_refuse_inference(self):
        lock, report, _ = self.checkpoint_fixture()
        self.assertEqual(primary_readiness(report, None)["reason"], "missing_operational_lock")
        unresolved = event("prospective_lock", {"policy": {}})
        with self.assertRaisesRegex(ValueError, "approved Council"):
            primary_readiness(report, unresolved)
        self.assertEqual(primary_readiness(report, lock)["status"], "ready")
        self.assertEqual(primary_readiness({**report, "evaluated_as_of": "2027-10-03T00:00:00Z"}, lock)["reason"], "fixed_evidence_cutoff_required")

    def test_checkpoint_snapshot_is_fixed_and_second_analysis_is_refused(self):
        lock, report, inputs = self.checkpoint_fixture()
        context = lock_context(lock, {"verified_at": "2026-12-01T12:00:00Z"})
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with patch("prospective_endpoint.now", return_value=datetime(2027,10,4,tzinfo=timezone.utc)), \
                 patch("prospective_endpoint.load_lock", return_value=context), \
                 patch("prospective_endpoint.fixed_evidence_commit", return_value="a"*40), \
                 patch("prospective_endpoint.snapshot_inputs", return_value=inputs) as snapshot:
                first = finalize_checkpoint(root)
                original = (root / CHECKPOINT_PATH).read_bytes()
                report["games"][0]["home_win"] = 1
                second = finalize_checkpoint(root)
                self.assertEqual(first, second)
                self.assertEqual(snapshot.call_count, 1)
                self.assertEqual((root / CHECKPOINT_PATH).read_bytes(), original)
                self.assertEqual(read_checkpoint(root)["input_report"]["games"][0]["home_win"], 0)
            (root / CHECKPOINT_PATH).write_bytes(original.replace(b'"promotion":false', b'"promotion":true'))
            with self.assertRaisesRegex(ValueError, "identity"):
                read_checkpoint(root)
            (root / CHECKPOINT_PATH).write_bytes(original)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "add", str(CHECKPOINT_PATH)], cwd=root, check=True)
            subprocess.run(["git", "-c", "user.name=Synthetic Test", "-c", "user.email=synthetic@example.invalid",
                            "commit", "-qm", "Retain synthetic checkpoint"], cwd=root, check=True)
            changed = json.loads(original)
            changed["assessment"]["reason"] = "changed result with recomputed event hash"
            changed = event("prospective_checkpoint", {k:v for k,v in changed.items() if k != "event_id"})
            (root / CHECKPOINT_PATH).write_bytes(encoded(changed)+b"\n")
            with self.assertRaisesRegex(ValueError, "first retained"):
                read_checkpoint(root)
            (root / CHECKPOINT_PATH).unlink()
            with self.assertRaisesRegex(ValueError, "missing locally"):
                finalize_checkpoint(root)

    def test_missing_coverage_unknown_eligibility_and_small_samples_refuse(self):
        lock, report, _ = self.checkpoint_fixture()
        for changes, reason in [({"complete_result_dates": []}, "incomplete_date_coverage"),
                                ({"unknown_eligibility_game_ids": ["1"]}, "unknown_game_eligibility"),
                                ({"games": fixture_games(999)}, "fewer_than_1000_eligible_games")]:
            updated = {**report, **changes}
            self.assertEqual(primary_readiness(updated, lock)["reason"], reason)
        self.assertEqual(primary_readiness(report, lock, "2027-10-04")["reason"], "unfinished_calendar_extension")

    def test_before_cutoff_never_creates_a_checkpoint(self):
        with tempfile.TemporaryDirectory() as folder, patch("prospective_endpoint.now", return_value=datetime(2027,10,3,tzinfo=timezone.utc)):
            self.assertEqual(finalize_checkpoint(folder)["reason"], "awaiting_fixed_cutoff")
            self.assertFalse((Path(folder) / CHECKPOINT_PATH).exists())

    def test_valid_unpublished_lock_does_not_block_first_publication_report(self):
        with patch("prospective_endpoint.read_checkpoint", return_value=None), \
             patch("prospective_endpoint.load_lock", side_effect=LockNotPublished("not public yet")):
            result = read_primary_status({"evaluated_as_of":"2026-12-01T12:00:00Z"})
        self.assertEqual(result["reason"], "lock_publication_unverified")
        self.assertFalse(result["promotion"])

    def test_full_window_integrity_includes_noncohort_and_excluded_records(self):
        from capture_forecasts import schedule_games
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cache = root / "cache/forecasts"
            cache.mkdir(parents=True)
            raw = payload(game(90001))
            source_hash = digest(raw)
            (cache / (source_hash + ".json")).write_bytes(raw)
            normal = schedule_games(json.loads(raw), "2027-04-01")[0]
            common = {**normal, "forecast_type": P0, "source_url": "https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R&date=2027-04-01&hydrate=probablePitcher",
                      "schedule_sha256": source_hash, "source_fetched_at": "2026-11-12T12:00:00Z", "input_cutoff_at": None}
            late_prestart = event("forecast", {**common, "issued_at": "2027-04-01T16:30:00Z", "recorded_at": "2027-04-01T16:30:00Z"})
            after_start = event("forecast", {**common, "issued_at": "2027-04-01T17:00:00Z", "recorded_at": "2027-04-01T17:00:00Z"})
            future_input = event("forecast", {**common, "issued_at": "2027-04-01T15:00:00Z", "recorded_at": "2027-04-01T15:00:00Z",
                                              "source_fetched_at": "2027-04-01T15:01:00Z"})
            (root / "forecast_ledger.jsonl").write_bytes(b"".join(encoded(r)+b"\n" for r in [late_prestart, after_start, future_input]))
            result = integrity_scan(root, "2026-12-01T12:00:00Z")
            self.assertEqual(len(result["checked_event_ids"]), 3)
            self.assertEqual({v["reason"] for v in result["violations"]}, {"after_start_issue_or_recording", "future_input"})
            self.assertNotIn(late_prestart["event_id"], {v["event_id"] for v in result["violations"]})

    def test_later_corrections_are_audit_only_and_integrity_can_withdraw_review(self):
        lock, report, inputs = self.checkpoint_fixture()
        for i, g in enumerate(report["games"]):
            g["home_win"] = int(i % 10 < 9)
            g["selected"][T1]["home_win_probability"] = .9
        context = lock_context(lock, {"verified_at": "2026-12-02T12:00:00Z"},
                               {"verified_at": "2026-12-01T12:00:00Z"})
        checkpoint = build_checkpoint(inputs, context, "a"*40, "2027-10-04T12:00:00Z")
        self.assertEqual(checkpoint["lock_publication"], context["receipt"])
        self.assertEqual(checkpoint["integrity_anchor"], context["integrity_anchor"])
        self.assertEqual(checkpoint["lock_lineage"], context["lineage"])
        self.assertTrue(checkpoint["assessment"]["independent_review_eligible"])
        later = copy.deepcopy(report)
        later["evaluated_as_of"] = "2027-10-05T12:00:00Z"
        later["games"][0]["outcome_event_id"] = "later-correction"
        later["games"][1]["scheduled_start"] = "2027-03-24T20:00:00Z"
        with patch("prospective_endpoint.read_checkpoint", return_value=checkpoint), \
             patch("prospective_endpoint.load_lock", return_value=context), \
             patch("prospective_endpoint.verified_calendar", return_value={"status":"verified", "regular_season_end":"2027-09-27"}), \
             patch("prospective_endpoint.integrity_scan", return_value={"violations": [{"event_id":"late-discovery", "reason":"future_input"}]}) as scan, \
             patch("prospective_endpoint.gate_scores", side_effect=AssertionError("Must not rerun primary tests")):
            result = read_primary_status(later)
        self.assertEqual(scan.call_args.args[1], "2026-12-01T12:00:00Z")
        self.assertFalse(result["independent_review_eligible"])
        self.assertTrue(result["review_eligibility_withdrawn"])
        self.assertEqual(result["later_outcome_corrections"], ["1"])
        self.assertEqual(result["later_game_revisions"], ["2"])
        self.assertEqual(result["later_calendar_correction"]["regular_season_end"], "2027-09-27")

    def test_real_git_archive_excludes_uncommitted_later_input(self):
        from test_capture_forecasts import artifact
        from capture_forecasts import record_snapshot
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in REQUIRED_LOCK_FILES:
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                if name in LEGACY_LOCK_DOCUMENTS:
                    target.write_bytes(b"Synthetic historical protocol document")
                else:
                    shutil.copyfile(Path(__file__).parent / name, target)
            model = artifact()
            (root / "preseason_artifact.json").write_bytes(encoded(model))
            (root / "reset_artifact.json").write_bytes(encoded({"model_version":"synthetic-t1"}))
            receipt = {"kind":"verified_publication", "public_url":"https://mlbpredictions.happybuddha1008.workers.dev",
                       "verified_at":"2026-12-01T13:00:00Z", "source_commit":"a"*40, "public_assets_sha256":{}}
            original_receipt = {**receipt, "verified_at": "2026-12-01T11:00:00Z"}
            (root / "publication_receipts.jsonl").write_bytes(encoded(receipt)+b"\n"+encoded(original_receipt)+b"\n")
            (root / "t1_forecast_ledger.jsonl").write_bytes(b"")
            record_snapshot(payload(game()), "2027-04-01", model,
                {"artifact_sha256":digest(encoded(model)),"artifact_git_commit":"a"*40,"artifact_git_path":"preseason_artifact.json"},
                "2026-12-01T12:00:00Z", root, root / "cache/forecasts")
            locked_files = {name:digest((root / name).read_bytes()) for name in REQUIRED_LOCK_FILES}
            lock = event("prospective_lock", {"files_sha256":locked_files,"policy":POLICY})
            (root / "prospective_lock.json").write_bytes(encoded(lock)+b"\n")
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.DEVNULL).decode().strip()
            git("init", "-q")
            git("add", ".")
            git("-c", "user.name=Synthetic Test", "-c", "user.email=synthetic@example.invalid", "commit", "-qm", "Synthetic retained evidence")
            commit = git("rev-parse", "HEAD")
            (root / "forecast_ledger.jsonl").write_bytes(b"uncommitted later corruption")
            context = lock_context(lock, receipt, original_receipt)
            with patch("prospective_endpoint.load_lock", return_value=context):
                inputs = snapshot_inputs(root, commit)
            self.assertEqual(inputs["report"]["archive"]["p0_forecast_records"], 1)
            self.assertEqual(len(inputs["integrity"]["checked_event_ids"]), 1)
            self.assertNotEqual(inputs["private_file_sha256"]["forecast_ledger.jsonl"], digest(b"uncommitted later corruption"))
            missing_receipt = lock_context(lock, receipt, {**original_receipt, "verified_at": "2026-12-01T10:00:00Z"})
            with patch("prospective_endpoint.load_lock", return_value=missing_receipt):
                with self.assertRaisesRegex(ValueError, "publication proof was not retained"):
                    snapshot_inputs(root, commit)

    def test_existing_bootstrap_and_frozen_gates_are_paired(self):
        games = fixture_games(1000)
        result = gate_scores(games, "joint_pair", [])
        self.assertEqual(result["log_loss_difference_95"], [0, 0])
        self.assertFalse(result["criteria"]["log_loss_gain"])
        self.assertFalse(result["independent_review_eligible"])
        self.assertFalse(result["promotion"])
        self.assertEqual((result["bootstrap_draws"], result["bootstrap_seed"]), (10000, 20261112))
        self.assertEqual(result["calendar_blocks"], 5)
        self.assertEqual(result["valid_bootstrap_fraction"], 1.0)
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
            policy = POLICY
            files["prospective_endpoint_policy.json"] = encoded(policy)
            opening = game(start="2027-03-24T23:00:00Z")
            opening["officialDate"] = "2027-03-24"
            files["opening.json"] = encoded({"totalGames": 1, "dates": [{"date": "2027-03-24", "games": [opening]}]})
            for name, content in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes(content)
            lock = event("prospective_lock", {"source_commit": "a"*40, "files_sha256": {k: digest(v) for k,v in files.items()},
                         "policy": policy, "recorded_at": "2026-12-01T12:00:00Z",
                         "regular_season_end": "2027-09-26", "opening_schedule_path": "opening.json"})
            content = encoded(lock) + b"\n"
            (root / "prospective_lock.json").write_bytes(content)
            receipt = {"kind": "verified_publication", "public_url": "https://mlbpredictions.happybuddha1008.workers.dev",
                       "public_assets_sha256": {"/api/prospective-lock.json": digest(content)},
                       "verified_at": "2026-12-01T12:05:00Z", "source_commit": "b"*40,
                       "deployment_id": "12345678-1234-1234-1234-123456789abc"}
            (root / "publication_receipts.jsonl").write_bytes(encoded(receipt)+b"\n")
            def git_show(args, **kwargs):
                name = args[-1].split(":", 1)[1]
                return content if name == "prospective_lock.json" else files[name]
            with patch("prospective_endpoint.subprocess.check_output", side_effect=git_show):
                self.assertEqual(load_lock(root, "2026-12-01T13:00:00Z")["lock"], lock)
                with self.assertRaisesRegex(ValueError, "pre-2027 receipt"):
                    load_lock(root, "2026-12-01T12:01:00Z")
                (root / "train_reset.py").write_bytes(b"changed runtime")
                with self.assertRaisesRegex(ValueError, "Frozen source identity changed"):
                    load_lock(root, "2026-12-01T13:00:00Z")


class LockSupersessionTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Synthetic Test")
        self.git("config", "user.email", "synthetic@example.invalid")
        for name in REQUIRED_LOCK_FILES | {"CORRECTION_DISCOVERY_DECISION.md"}:
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(encoded(POLICY) if name == "prospective_endpoint_policy.json" else b"synthetic original")
        (self.root / "analyze_robustness.py").write_bytes(ANALYSIS_FIXTURE)
        self.receipts = []
        self.original = self.make_lock(1)
        self.revision = self.make_lock(2, self.original)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, stderr=subprocess.DEVNULL).decode().strip()

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "Synthetic lock evidence")
        return self.git("rev-parse", "HEAD")

    def write_receipts(self):
        (self.root / "publication_receipts.jsonl").write_bytes(b"".join(encoded(r)+b"\n" for r in self.receipts))

    def write_lock(self, lock):
        lock = event("prospective_lock", {k: v for k, v in lock.items() if k != "event_id"})
        content = encoded(lock)+b"\n"
        (self.root / "prospective_lock.json").write_bytes(content)
        return lock, content

    def make_lock(self, day, prior=None, layout=1):
        (self.root / "operate.py").write_bytes(f"synthetic runtime revision {day}".encode())
        names = REQUIRED_LOCK_FILES | ({"CORRECTION_DISCOVERY_DECISION.md"} if prior else set())
        if layout == 2:
            names = REQUIRED_LOCK_FILES_V2
            for name in names - REQUIRED_LOCK_FILES:
                target = self.root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(f"Synthetic professional documentation {day}: {name}".encode())
            for name in LEGACY_LOCK_DOCUMENTS | {"CORRECTION_DISCOVERY_DECISION.md"}:
                (self.root / name).unlink(missing_ok=True)
        source = self.commit()
        lock = {"source_commit": source, "files_sha256": {name: digest((self.root / name).read_bytes()) for name in names},
                "policy": POLICY, "recorded_at": f"2026-12-{day:02}T12:00:00Z", "regular_season_end": "2027-09-26"}
        if prior:
            lock.update(supersedes={"lock_sha256": digest(prior[1]), "source_commit": prior[2]["source_commit"]},
                        revision_decision_path="docs/releases.md" if layout == 2 else "CORRECTION_DISCOVERY_DECISION.md")
        if layout == 2:
            frozen = (prior[0]["frozen_protocol_documents_sha256"] if prior[0].get("documentation_layout") == 2
                      else {name: prior[0]["files_sha256"][name] for name in FROZEN_PROTOCOL_DOCUMENTS})
            lock.update(documentation_layout=2, frozen_protocol_documents_sha256=frozen)
        lock, content = self.write_lock(lock)
        release = self.commit()
        receipt = {"kind": "verified_publication", "public_url": "https://mlbpredictions.happybuddha1008.workers.dev",
                   "public_assets_sha256": {"/api/prospective-lock.json": digest(content)},
                   "verified_at": f"2026-12-{day:02}T12:05:00Z", "source_commit": release,
                   "deployment_id": "12345678-1234-1234-1234-123456789abc"}
        self.receipts.append(receipt)
        self.write_receipts()
        return lock, content, receipt

    def test_real_history_preserves_original_anchor_across_two_revisions(self):
        self.make_lock(3, self.revision)
        context = load_lock(self.root, "2026-12-04T00:00:00Z")
        self.assertEqual(context["receipt"], self.receipts[-1])
        self.assertEqual(context["integrity_anchor"]["receipt"], self.original[2])
        self.assertEqual(context["integrity_anchor"]["lock_sha256"], digest(self.original[1]))
        self.assertEqual(len(context["lineage"]), 3)
        historical = subprocess.check_output(["git", "show", f"{self.original[0]['source_commit']}:operate.py"], cwd=self.root)
        self.assertNotEqual(historical, (self.root / "operate.py").read_bytes())
        self.assertEqual(subprocess.check_output(["git", "show", f"{self.original[2]['source_commit']}:prospective_lock.json"],
                                                cwd=self.root), self.original[1])
        (self.root / "operate.py").write_bytes(b"unlocked change")
        with self.assertRaisesRegex(ValueError, "Frozen source identity changed"):
            load_lock(self.root, "2026-12-04T00:00:00Z")

    def test_current_revision_requires_own_timely_exact_receipt(self):
        original, revision = copy.deepcopy(self.receipts)
        for receipts in ([original], [original, {**revision, "verified_at": "2027-01-01T00:00:00Z"}],
                         [original, {**revision, "verified_at": original["verified_at"]}]):
            with self.subTest(receipts=receipts):
                self.receipts = receipts
                self.write_receipts()
                self.assertEqual(validate_lock_content(self.root, self.revision[1], "2027-01-02T00:00:00Z"), self.revision[0])
                with self.assertRaises(LockNotPublished):
                    load_lock(self.root, "2027-01-02T00:00:00Z")

    def test_missing_or_invalid_prior_publication_cannot_authorize_revision(self):
        original, revision = copy.deepcopy(self.receipts)
        bad_receipts = [None, {**original, "public_url": "https://example.invalid"},
                        {**original, "public_assets_sha256": {"/wrong-route": digest(self.original[1])}},
                        {**original, "public_assets_sha256": {"/api/prospective-lock.json": "0"*64}},
                        {**original, "source_commit": revision["source_commit"]},
                        {**original, "verified_at": "2027-01-01T00:00:00Z"},
                        {**original, "deployment_id": "invalid"},
                        {**original, "verified_at": "2026-12-02T12:01:00Z"}]
        for bad in bad_receipts:
            with self.subTest(receipt=bad):
                self.receipts = ([bad] if bad else []) + [revision]
                self.write_receipts()
                with self.assertRaises(ValueError):
                    validate_lock_content(self.root, self.revision[1], "2026-12-04T00:00:00Z")

    def test_prior_identity_decision_and_silent_anchor_reset_are_rejected(self):
        base = self.revision[0]
        changes = [{"supersedes": {**base["supersedes"], "lock_sha256": "0"*64}},
                   {"supersedes": {**base["supersedes"], "source_commit": "short"}},
                   {"supersedes": {**base["supersedes"], "source_commit": self.revision[2]["source_commit"]}},
                   {"revision_decision_path": "unbound-decision.md"}, {"supersedes": None}]
        for change in changes:
            with self.subTest(change=change):
                _, content = self.write_lock({**base, **change})
                with self.assertRaises(ValueError):
                    validate_lock_content(self.root, content, "2026-12-04T00:00:00Z")
        for recorded_at in (base["recorded_at"], "2026-11-01T12:00:00Z"):
            _, content = self.write_lock({**{k: v for k, v in base.items() if k != "supersedes"},
                                          "recorded_at": recorded_at})
            with self.assertRaisesRegex(ValueError, "missing from the supersession chain"):
                validate_lock_content(self.root, content, "2026-12-04T00:00:00Z")

    def test_changed_model_cannot_be_hidden_in_runtime_revision(self):
        (self.root / "reset_artifact.json").write_bytes(b"different model")
        changed = self.make_lock(3, self.revision)
        with self.assertRaisesRegex(ValueError, "changed frozen model or numerical protocol"):
            validate_lock_content(self.root, changed[1], "2026-12-04T00:00:00Z")

    def test_later_receipt_cannot_replace_original_committed_proof(self):
        self.receipts[0] = {**self.original[2], "verified_at": "2026-12-01T13:00:00Z"}
        self.write_receipts()
        with self.assertRaisesRegex(ValueError, "Original lock publication proof must remain"):
            load_lock(self.root, "2026-12-04T00:00:00Z")

    def test_historical_lock_must_be_canonical_and_match_its_own_source(self):
        original = self.original[0]
        invalid = {**original, "files_sha256": {**original["files_sha256"], "operate.py": "0"*64}}
        for historical, message in ((encoded(original), "canonical JSON"),
                (encoded(event("prospective_lock", {k: v for k, v in invalid.items() if k != "event_id"}))+b"\n", "Frozen source identity")):
            with self.subTest(message=message):
                (self.root / "prospective_lock.json").write_bytes(historical)
                prior_commit = self.commit()
                _, content = self.write_lock({**self.revision[0], "supersedes": {
                    "lock_sha256": digest(historical), "source_commit": prior_commit}})
                with self.assertRaisesRegex(ValueError, message):
                    validate_lock_content(self.root, content, "2026-12-04T00:00:00Z")

    def test_documentation_migration_preserves_historical_sources_and_anchor(self):
        migrated = self.make_lock(3, self.revision, layout=2)
        latest = self.make_lock(4, migrated, layout=2)
        context = load_lock(self.root, "2026-12-05T00:00:00Z")
        self.assertEqual(context["lock"], latest[0])
        self.assertEqual(context["receipt"], latest[2])
        self.assertEqual(context["integrity_anchor"]["receipt"], self.original[2])
        self.assertEqual(len(context["lineage"]), 4)
        self.assertNotEqual(migrated[0]["files_sha256"]["docs/evaluation.md"],
                            latest[0]["files_sha256"]["docs/evaluation.md"])
        for name in LEGACY_LOCK_DOCUMENTS | {"CORRECTION_DISCOVERY_DECISION.md"}:
            self.assertFalse((self.root / name).exists())
        for name in FROZEN_PROTOCOL_DOCUMENTS:
            historical = subprocess.check_output(
                ["git", "show", f"{self.original[0]['source_commit']}:{name}"], cwd=self.root)
            self.assertEqual(digest(historical), latest[0]["frozen_protocol_documents_sha256"][name])
        self.assertEqual((self.root / "prospective_endpoint_policy.json").read_bytes(), encoded(POLICY))
        (self.root / "docs/evaluation.md").write_bytes(b"uncommitted documentation change")
        with self.assertRaisesRegex(ValueError, "Frozen source identity changed"):
            load_lock(self.root, "2026-12-05T00:00:00Z")

    def test_migrated_lock_requires_own_receipt_and_retains_original_proof(self):
        migrated = self.make_lock(3, self.revision, layout=2)
        self.receipts.pop()
        self.write_receipts()
        self.assertEqual(validate_lock_content(self.root, migrated[1], "2026-12-04T00:00:00Z"), migrated[0])
        with self.assertRaises(LockNotPublished):
            load_lock(self.root, "2026-12-04T00:00:00Z")
        self.receipts = [self.revision[2], migrated[2]]
        self.write_receipts()
        with self.assertRaisesRegex(ValueError, "Original lock publication proof must remain"):
            load_lock(self.root, "2026-12-04T00:00:00Z")

    def test_migrated_revision_cannot_change_models_or_numerical_protocol(self):
        migrated = self.make_lock(3, self.revision, layout=2)
        receipts = copy.deepcopy(self.receipts)
        for day, name in enumerate(("preseason_artifact.json", "reset_artifact.json",
                                    "analyze_robustness.py", "prospective_endpoint_policy.json"), start=4):
            with self.subTest(name=name):
                target = self.root / name
                original = target.read_bytes()
                changed_bytes = (encoded({**POLICY, "required_completed_games": 999})
                                 if name.endswith("policy.json") else b"changed frozen content")
                target.write_bytes(changed_bytes)
                changed = self.make_lock(day, migrated, layout=2)
                with self.assertRaisesRegex(ValueError, "changed frozen model or numerical protocol|Endpoint policy differs"):
                    validate_lock_content(self.root, changed[1], "2026-12-10T00:00:00Z")
                target.write_bytes(original)
                self.receipts = copy.deepcopy(receipts)
                self.write_receipts()

    def test_migration_rejects_forged_evidence_omitted_docs_and_unknown_layouts(self):
        base = self.make_lock(3, self.revision, layout=2)[0]
        changes = [
            ({"documentation_layout": value}, "Unsupported lock documentation layout")
            for value in (0, 3, True, "2")
        ] + [
            ({"frozen_protocol_documents_sha256": {}}, "document identities"),
            ({"frozen_protocol_documents_sha256": {name: "0" * 64 for name in FROZEN_PROTOCOL_DOCUMENTS}},
             "changed frozen model or numerical protocol"),
            ({"frozen_protocol_documents_sha256": {name: "invalid" for name in FROZEN_PROTOCOL_DOCUMENTS}},
             "document identities"),
            ({"files_sha256": {name: value for name, value in base["files_sha256"].items()
                               if name != "docs/evaluation.md"}}, "Lock omits"),
            ({"revision_decision_path": "CORRECTION_DISCOVERY_DECISION.md"}, "bind its revision decision"),
        ]
        for changeset, message in changes:
            with self.subTest(changeset=changeset):
                _, content = self.write_lock({**base, **changeset})
                with self.assertRaisesRegex(ValueError, message):
                    validate_lock_content(self.root, content, "2026-12-04T00:00:00Z")
        for name in ("supersedes", "frozen_protocol_documents_sha256"):
            _, content = self.write_lock({key: value for key, value in base.items() if key != name})
            with self.assertRaisesRegex(ValueError, "requires inherited protocol evidence"):
                validate_lock_content(self.root, content, "2026-12-04T00:00:00Z")

    def test_analysis_migration_allows_only_exact_document_access_and_output_edits(self):
        migrated = ANALYSIS_FIXTURE.replace(b"from pathlib import Path\n",
            b"from pathlib import Path\nfrom frozen_documents import read_frozen_bytes\n").replace(
            b"Path(path).read_bytes()", b"read_frozen_bytes(path)").replace(
            b'Path("ROBUSTNESS_REPORT.md")', b'Path("docs/uncertainty.md")')
        target = self.root / "analyze_robustness.py"
        target.write_bytes(migrated)
        accepted = self.make_lock(3, self.revision, layout=2)
        self.assertEqual(load_lock(self.root, "2026-12-04T00:00:00Z")["lock"], accepted[0])
        baseline_receipts = copy.deepcopy(self.receipts[:2])
        for change in (migrated.replace(b"10000", b"999"), migrated + b"import os\n",
                       migrated.replace(b"sum(values)", b"max(values)"),
                       migrated.replace(b"[1, 2]", b"[1, 3]"),
                       migrated.replace(b"read_frozen_bytes(path)", b"b'fake'")):
            with self.subTest(change=change):
                self.receipts = copy.deepcopy(baseline_receipts)
                self.write_receipts()
                target.write_bytes(change)
                rejected = self.make_lock(3, self.revision, layout=2)
                with self.assertRaisesRegex(ValueError, "changed frozen model or numerical protocol"):
                    validate_lock_content(self.root, rejected[1], "2026-12-04T00:00:00Z")
        self.receipts = baseline_receipts + [accepted[2]]
        self.write_receipts()
        target.write_bytes(migrated + b"\n")
        later = self.make_lock(4, accepted, layout=2)
        with self.assertRaisesRegex(ValueError, "changed frozen model or numerical protocol"):
            validate_lock_content(self.root, later[1], "2026-12-05T00:00:00Z")


if __name__ == "__main__":
    unittest.main()
