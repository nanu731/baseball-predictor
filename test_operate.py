"""Synthetic operator failures; no hosted mutation or fabricated production record."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import operate


class OperatorTests(unittest.TestCase):
    def test_window_never_issues_outside_target_year(self):
        for value in ("2026-11-12", "2027-01-01", "2027-10-05", "2028-03-25"):
            self.assertFalse(operate.operating_window(datetime.fromisoformat(value)))
        for value in ("2027-01-02", "2027-03-24", "2027-10-03", "2027-10-04"):
            self.assertTrue(operate.operating_window(datetime.fromisoformat(value)))

    def test_missing_and_incomplete_dates_are_retried_without_fake_coverage(self):
        moment = datetime(2027, 1, 12, tzinfo=timezone.utc)
        rows = [{"batch": {"official_date": "2027-01-01", "batch_complete": True}},
                {"batch": {"official_date": "2027-01-02", "batch_complete": False}}]
        days, missing = operate.collection_dates(moment, rows)
        self.assertEqual(days, [f"2027-01-{day:02}" for day in range(2, 9)])
        self.assertEqual(missing, 10)
        rows = [{"batch": {"official_date": f"2027-01-{day:02}", "batch_complete": True}}
                for day in range(1, 12)]
        self.assertEqual(operate.collection_dates(moment, rows), (["2027-01-11"], 0))

    def test_journal_preserves_pending_intent_and_rejects_tampering(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            first = operate.append_event("publication_intent", root, source_commit="a" * 40)
            self.assertEqual(operate.pending_intent(root), first)
            operate.append_event("publication_verified", root, intent_id=first["event_id"])
            self.assertIsNone(operate.pending_intent(root))
            path = root / "operation_journal.jsonl"
            path.write_text(path.read_text().replace("a" * 40, "b" * 40))
            with self.assertRaisesRegex(ValueError, "identity"):
                operate.pending_intent(root)

    def test_multiple_unfinished_publications_fail_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            operate.append_event("publication_intent", folder, source_commit="a" * 40)
            operate.append_event("publication_intent", folder, source_commit="b" * 40)
            with self.assertRaisesRegex(ValueError, "Multiple"):
                operate.pending_intent(folder)

    def test_only_operational_evidence_is_staged(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            paths = ["forecast_ledger.jsonl", "cache/t1/" + "a" * 64 + ".state.json",
                     "cache/t1/day_witnesses.jsonl", "cache/forecasts/" + "b" * 64 + ".json",
                     "season_calendar_witnesses.jsonl", "cache/season_calendar/" + "c" * 64 + ".json",
                     "cache/prospective/primary_checkpoint.json",
                     "cache/t1/credentials.json", "cache/t1/capture.lock", ".env", "app.mjs"]
            for name in paths:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("synthetic")
            self.assertEqual(set(operate.state_paths(root)), set(paths[:7]))

    def test_checkpoint_day_never_collects_new_source_evidence(self):
        with patch.object(operate, "now", return_value=datetime(2027, 10, 4, tzinfo=timezone.utc)), \
             patch("season_calendar.capture_calendar") as calendar, \
             patch("capture_forecasts.capture") as capture, patch("capture_shadow.run") as shadow:
            self.assertEqual(operate.collect()["status"], "checkpoint_only")
            calendar.assert_not_called()
            capture.assert_not_called()
            shadow.assert_not_called()

    def test_inflight_request_crossing_cutoff_stops_remaining_collection(self):
        clock = [datetime(2027, 10, 3, 23, 59, 59, tzinfo=timezone.utc)]
        def crossing_request(root):
            clock[0] = datetime(2027, 10, 4, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as folder, \
             patch.object(operate, "now", side_effect=lambda: clock[0]), \
             patch("season_calendar.capture_calendar", side_effect=crossing_request), \
             patch("season_calendar.calendar_as_of", return_value={"status": "verified", "witness": {"regular_season_end": "2027-10-03"}}), \
             patch("capture_forecasts.capture") as capture, patch("capture_shadow.run") as shadow:
            self.assertEqual(operate.collect(folder)["status"], "checkpoint_only")
            capture.assert_not_called()
            shadow.assert_not_called()

    def test_checkpoint_is_persisted_before_report_or_publication(self):
        order = []
        with patch("sys.argv", ["operate.py", "operate", "--wrangler", "/tool"]), \
             patch.object(operate, "require_private_writer"), \
             patch.object(operate.subprocess, "check_output", return_value=operate.WRANGLER_VERSION), \
             patch.object(operate, "now", return_value=datetime(2027, 10, 4, tzinfo=timezone.utc)), \
             patch.object(operate, "pending_intent", return_value=None), \
             patch.object(operate, "collect", return_value={"status": "checkpoint_only"}), \
             patch.object(operate, "commit_state", side_effect=lambda message: order.append("persist")), \
             patch.object(operate, "finalize_current", side_effect=lambda: order.append("checkpoint")), \
             patch.object(operate, "evaluate_current", side_effect=ValueError("Synthetic evaluation failure")), \
             patch.object(operate, "finish_publication") as publish:
            with self.assertRaisesRegex(ValueError, "Synthetic"):
                operate.main()
            self.assertEqual(order, ["persist", "checkpoint", "persist"])
            publish.assert_not_called()

    def test_missing_no_spend_gate_stops_before_network(self):
        with patch.dict("os.environ", {"MLB_ZERO_SPEND_VERIFIED": "false"}), patch("urllib.request.urlopen") as request:
            with self.assertRaisesRegex(ValueError, "budget"):
                operate.require_private_writer()
            request.assert_not_called()

    def test_failed_durable_commit_prevents_deployment(self):
        with patch("sys.argv", ["operate.py", "publish", "--wrangler", "/tool"]), \
             patch.object(operate, "require_private_writer"), \
             patch.object(operate.subprocess, "check_output", return_value=operate.WRANGLER_VERSION), \
             patch.object(operate, "pending_intent", return_value=None), \
             patch.object(operate, "evaluate_current"), \
             patch.object(operate, "commit_state", side_effect=subprocess.CalledProcessError(1, "git push")), \
             patch.object(operate, "finish_publication") as publish:
            with self.assertRaises(subprocess.CalledProcessError):
                operate.main()
            publish.assert_not_called()

    def test_automatic_attempt_cannot_republish_an_old_intent_outside_the_window(self):
        with patch("sys.argv", ["operate.py", "operate", "--wrangler", "/tool"]), \
             patch.object(operate, "require_private_writer"), \
             patch.object(operate.subprocess, "check_output", return_value=operate.WRANGLER_VERSION), \
             patch.object(operate, "now", return_value=datetime(2028, 1, 1, tzinfo=timezone.utc)), \
             patch.object(operate, "pending_intent") as pending:
            operate.main()
            pending.assert_not_called()

    def test_evaluator_failure_cannot_discard_captured_evidence(self):
        order = []
        def fail_evaluation():
            order.append("evaluate")
            raise ValueError("Synthetic evaluator failure")
        with patch("sys.argv", ["operate.py", "operate", "--wrangler", "/tool"]), \
             patch.object(operate, "require_private_writer"), \
             patch.object(operate.subprocess, "check_output", return_value=operate.WRANGLER_VERSION), \
             patch.object(operate, "now", return_value=datetime(2027, 4, 1, tzinfo=timezone.utc)), \
             patch.object(operate, "pending_intent", return_value=None), \
             patch.object(operate, "collect", return_value={"status": "observed"}), \
             patch.object(operate, "commit_state", side_effect=lambda message: order.append("persist")), \
             patch.object(operate, "evaluate_current", side_effect=fail_evaluation), \
             patch.object(operate, "finish_publication") as publish:
            with self.assertRaisesRegex(ValueError, "Synthetic"):
                operate.main()
            self.assertEqual(order, ["persist", "evaluate"])
            publish.assert_not_called()

    def test_remote_conflict_preserves_both_histories_without_force(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            remote, first, second = base / "remote.git", base / "first", base / "second"
            def run(*args, cwd=base):
                return subprocess.check_output(["git", *args], cwd=cwd, stderr=subprocess.DEVNULL, text=True).strip()
            run("init", "--bare", str(remote))
            run("clone", str(remote), str(first))
            for root in (first,):
                run("config", "user.email", "synthetic@example.invalid", cwd=root)
                run("config", "user.name", "Synthetic fixture", cwd=root)
            run("checkout", "-b", operate.BRANCH, cwd=first)
            (first / "forecast_ledger.jsonl").write_text("initial fixture\n")
            run("add", ".", cwd=first)
            run("commit", "-m", "Synthetic initial state", cwd=first)
            run("push", "-u", "origin", operate.BRANCH, cwd=first)
            run("clone", "--branch", operate.BRANCH, str(remote), str(second))
            run("config", "user.email", "synthetic@example.invalid", cwd=second)
            run("config", "user.name", "Synthetic fixture", cwd=second)
            (first / "forecast_ledger.jsonl").write_text("first writer fixture\n")
            operate.commit_state("Synthetic first writer", first)
            first_head = run("rev-parse", "HEAD", cwd=first)
            (second / "forecast_ledger.jsonl").write_text("second writer fixture\n")
            with self.assertRaises(subprocess.CalledProcessError):
                operate.commit_state("Synthetic conflicting writer", second)
            self.assertEqual(run("rev-parse", f"refs/heads/{operate.BRANCH}", cwd=remote), first_head)
            self.assertEqual((second / "forecast_ledger.jsonl").read_text(), "second writer fixture\n")

    def test_recovery_verifies_existing_release_without_republishing_or_backdating(self):
        self.recovery_case(False)

    def test_failed_release_retries_only_the_durable_original_export(self):
        self.recovery_case(True)

    def test_evaluator_failure_cannot_discard_original_verification_time(self):
        self.recovery_case(False, evaluation_fails=True)

    def recovery_case(self, retry, evaluation_fails=False):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            expected = {"/index.html": operate.hashlib.sha256(b"synthetic fixture").hexdigest()}
            intent = operate.append_event("publication_intent", root, source_commit="a" * 40,
                                          export_files_sha256=expected)
            def build(source, output, repo):
                self.assertEqual(source, intent["source_commit"])
                assets = Path(output) / "verified-static-export"
                assets.mkdir()
                (assets / "index.html").write_bytes(b"synthetic fixture")
                return assets
            calls = []
            def verify(row, assets, version, repo):
                calls.append(version)
                if retry and len(calls) == 1:
                    raise subprocess.CalledProcessError(1, "synthetic mismatched live export")
                self.assertEqual(row, intent)
                receipt = {"source_commit": row["source_commit"], "verified_at": "2027-04-02T23:30:00+00:00"}
                (root / "publication_receipts.jsonl").write_text(json.dumps(receipt) + "\n")
            version = "12345678-1234-1234-1234-123456789abc"
            with patch.object(operate, "build_source", side_effect=build), \
                 patch.object(operate, "active_version", return_value=version), \
                 patch.object(operate, "verify", side_effect=verify), \
                 patch.object(operate, "evaluate_current", side_effect=ValueError("Synthetic evaluation failure") if evaluation_fails else None), \
                 patch.object(operate, "commit_state") as commit, \
                 patch("deploy_static.publish_assets", return_value="Current Version ID: " + version) as publish:
                if evaluation_fails:
                    with self.assertRaisesRegex(ValueError, "Synthetic"):
                        operate.finish_publication(intent, "/synthetic-wrangler", root, recovering=True)
                    self.assertIn("actual publication receipt", commit.call_args.args[0])
                else:
                    operate.finish_publication(intent, "/synthetic-wrangler", root, recovering=True)
                self.assertEqual(publish.call_count, int(retry))
                self.assertEqual(commit.call_count, 1 if evaluation_fails else 2)
            self.assertIsNone(operate.pending_intent(root))
            completion = json.loads((root / "operation_journal.jsonl").read_text().splitlines()[-1])
            self.assertEqual(completion["verified_at"], "2027-04-02T23:30:00+00:00")
            self.assertNotEqual(completion["verified_at"], intent["recorded_at"])


if __name__ == "__main__":
    unittest.main()
