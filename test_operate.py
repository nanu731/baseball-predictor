"""Synthetic operator failures; no hosted mutation or fabricated production record."""
from datetime import datetime, timedelta, timezone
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
        rows = [{"recorded_at": "2027-01-03T12:00:00Z", "batch": {"official_date": "2027-01-01", "batch_complete": True}},
                {"recorded_at": "2027-01-03T12:00:00Z", "batch": {"official_date": "2027-01-02", "batch_complete": False}}]
        days, missing = operate.collection_dates(moment, rows)
        self.assertEqual(days, ["2027-01-11", *[f"2027-01-{day:02}" for day in range(3, 9)]])
        self.assertEqual(missing, 10)
        rows = [{"recorded_at": "2027-01-12T00:00:00Z", "batch": {"official_date": f"2027-01-{day:02}", "batch_complete": True}}
                for day in range(1, 12)]
        self.assertEqual(operate.collection_dates(moment, rows), (["2027-01-11", *[f"2027-01-{day:02}" for day in range(1, 7)]], 0))
        attempts = [{"kind": "collect_day_attempt", "date": "2027-01-01", "recorded_at": "2027-01-12T01:00:00Z"}]
        self.assertNotIn("2027-01-01", operate.collection_dates(moment, rows, attempts)[0])
        self.assertEqual(operate.collection_dates(moment, [], season_end="2027-01-03")[0],
                         ["2027-01-01", "2027-01-02", "2027-01-03"])

    def test_evolving_rotation_remains_bounded_with_failures_and_extension(self):
        moment = datetime(2027, 1, 2, tzinfo=timezone.utc)
        witnesses, attempts, successes, visited = [], [], {}, set()
        while moment < datetime(2027, 10, 4, tzinfo=timezone.utc):
            # Synthetic daily preseason / four daily season attempts, with deterministic missed runs.
            hours = [12] if moment.date().isoformat() < "2027-03-24" else [0, 6, 12, 18]
            for hour in hours:
                at = moment.replace(hour=hour)
                if (at.timetuple().tm_yday * 4 + hour // 6) % 31 == 0:
                    continue
                end = "2027-09-26" if at.date().isoformat() < "2027-09-28" else "2027-10-03"
                days, _ = operate.collection_dates(at, witnesses, attempts, end)
                self.assertLessEqual(len(days), 7)
                self.assertEqual(len(days), len(set(days)))
                self.assertTrue(all(day < at.date().isoformat() and day <= end for day in days))
                for day in days:
                    attempts.append({"kind": "collect_day_attempt", "date": day, "recorded_at": at.isoformat()})
                    visited.add(day)
                    if day == "2027-01-01":  # A permanent failure must not monopolize the missing slot.
                        continue
                    witnesses.append({"recorded_at": at.isoformat(), "batch": {"official_date": day, "batch_complete": True}})
                    successes[day] = at
            moment += timedelta(days=1)
        self.assertEqual(len(visited), 275)  # October 3 cannot be a completed prior date before cutoff.
        self.assertNotIn("2027-01-01", successes)
        self.assertEqual(set(visited) - {"2027-01-01"}, set(successes))
        final_refreshes = sum(at >= datetime(2027, 9, 20, tzinfo=timezone.utc) for at in successes.values())
        self.assertGreater(final_refreshes, 200)
        self.assertLessEqual(final_refreshes, 274)

    def test_rotation_discovers_old_correction_without_rewriting_issued_forecast(self):
        from test_capture_shadow import ShadowTests, fixture, source
        from capture_forecasts import read_ledger
        from capture_shadow import save_day, verified_state, T1_LEDGER
        case = ShadowTests()
        case.setUp()
        try:
            for day in ("2027-01-01", "2027-01-02"):
                save_day(source(day, fixture(day)) if day.endswith("01") else source(day),
                         day, "2027-01-03T10:00:00Z", case.cache)
            scheduled = source("2027-01-03", fixture("2027-01-03", "Scheduled", "S", game_id=1003))
            self.assertEqual(case.command("issue", "2027-01-03", "2027-01-03T12:00:00Z", scheduled)["added"], 1)
            original = (case.root / T1_LEDGER).read_bytes()
            moment = datetime(2027, 1, 4, tzinfo=timezone.utc)
            rows = read_ledger(case.cache / "day_witnesses.jsonl", "verified_day")
            selected, _ = operate.collection_dates(moment, rows)
            self.assertIn("2027-01-01", selected)
            corrected = fixture("2027-01-01")
            corrected["teams"]["home"]["score"] = 1
            for day in selected:
                content = source(day, corrected) if day == "2027-01-01" else source(day)
                case.command("collect-day", day, moment.isoformat(), content)
            state, _ = verified_state(case.initial, "2027-01-04", moment.isoformat(), case.cache)
            self.assertEqual(state["teams"]["LAN"]["run_diff"], -1)
            self.assertEqual((case.root / T1_LEDGER).read_bytes(), original)
            old = read_ledger(case.root / T1_LEDGER, "forecast")[0]
            self.assertEqual(old["issued_at"], "2027-01-03T12:00:00+00:00")
        finally:
            case.doCleanups()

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

    def test_reconciliation_requires_real_complete_observation_not_attempt(self):
        from capture_shadow import save_day
        from test_capture_shadow import source, fixture
        with tempfile.TemporaryDirectory() as folder, patch("season_calendar.calendar_as_of", return_value={
                "status": "verified", "final_date_attested": True, "witness": {"regular_season_end": "2027-01-02"}}):
            root = Path(folder)
            cache = root / "cache/t1"
            save_day(source("2027-01-01"), "2027-01-01", "2027-09-19T12:00:00Z", cache)
            save_day(source("2027-01-02"), "2027-01-02", "2027-09-20T12:00:00Z", cache)
            with patch.object(operate, "now", return_value=datetime(2027, 9, 21, tzinfo=timezone.utc)):
                intent = operate.append_event("collect_day_attempt", root, date="2027-01-01")
                operate.append_event("collect_day_result", root, date="2027-01-01", attempt_id=intent["event_id"],
                                     result={"status": "not_ready"})
            report = operate.reconciliation_report(root, "2027-10-04T00:00:00Z", "synthetic", "2027-10-03T12:00:00Z")
            self.assertEqual(report["status"], "incomplete")
            self.assertTrue(report["dates"][0]["outstanding"])
            self.assertEqual(report["dates"][0]["last_success_at"], "2027-09-19T12:00:00+00:00")
            self.assertEqual(report["dates"][0]["failed_or_incomplete_results"], 1)
            self.assertFalse(report["dates"][1]["outstanding"])
            # A genuinely repeated zero-game response is new success evidence, despite unchanged raw bytes.
            save_day(source("2027-01-01"), "2027-01-01", "2027-09-22T12:00:00Z", cache)
            self.assertEqual(operate.reconciliation_report(root, "2027-10-04T00:00:00Z", "synthetic", "2027-10-03T12:00:00Z")["status"], "complete")
            for ack in (None, "2027-10-04T00:00:05Z"):
                self.assertEqual(operate.reconciliation_report(root, "2027-10-04T00:00:00Z", "synthetic", ack)["status"], "incomplete")
            save_day(source("2027-01-02", fixture("2027-01-02", "Scheduled", "S")),
                     "2027-01-02", "2027-09-23T12:00:00Z", cache)
            self.assertEqual(operate.reconciliation_report(root, "2027-10-04T00:00:00Z", "synthetic")["status"], "incomplete")
            # A response after cutoff cannot repair that incomplete evidence.
            save_day(source("2027-01-02"), "2027-01-02", "2027-10-04T00:01:00Z", cache)
            report = operate.reconciliation_report(root, "2027-10-04T00:00:00Z", "synthetic")
            self.assertFalse(report["dates"][1]["latest_witness_complete"])

    def test_collection_records_intent_before_fetch_and_restart_rotates_failures(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            calls = []
            def failed_fetch(action, day, target):
                self.assertEqual(action, "collect-day")
                last = json.loads((root / "operation_journal.jsonl").read_text().splitlines()[-1])
                self.assertEqual((last["kind"], last["date"]), ("collect_day_attempt", day))
                calls.append(day)
                return {"status": "not_ready"}
            with patch.object(operate, "now", return_value=datetime(2027, 1, 12, tzinfo=timezone.utc)), \
                 patch("season_calendar.capture_calendar"), \
                 patch("season_calendar.calendar_as_of", return_value={"status": "verified", "witness": {"regular_season_end": "2027-01-11"}}), \
                 patch("capture_shadow.run", side_effect=failed_fetch):
                self.assertEqual(operate.collect(root)["status"], "partial")
                first = calls[:]
                self.assertEqual(len(first), 7)
                calls.clear()
                operate.collect(root)
                self.assertTrue(set(["2027-01-07", "2027-01-08", "2027-01-09", "2027-01-10"]) <= set(calls))
                self.assertIsNone(operate.pending_intent(root))

    def test_final_reconciliation_requests_final_calendar_attestation(self):
        with tempfile.TemporaryDirectory() as folder, patch("season_calendar.calendar_as_of", return_value={
                "status": "unavailable", "reason": "no_postseason_calendar_observation"}) as calendar:
            result = operate.reconciliation_report(folder, "2027-10-04T00:00:00Z", "synthetic", "2027-10-03T23:00:00Z")
            self.assertEqual(result["status"], "calendar_unavailable")
            self.assertTrue(calendar.call_args.kwargs["require_final"])

    def test_daily_picks_runs_after_primary_captures_and_failure_is_best_effort(self):
        moment = datetime(2027, 6, 12, 12, tzinfo=timezone.utc)
        clock = [moment]
        order = []
        def capture_p0(*_):
            order.append("p0")
            clock[0] += timedelta(minutes=1)
        def capture_t1(*_):
            order.append("t1")
            clock[0] += timedelta(minutes=1)
            return {"status": "observed"}
        with tempfile.TemporaryDirectory() as folder, \
             patch.object(operate, "now", side_effect=lambda: clock[0]), \
             patch("season_calendar.capture_calendar"), \
             patch("season_calendar.calendar_as_of", return_value={
                 "status": "verified", "witness": {"regular_season_end": "2027-06-12"}}), \
             patch.object(operate, "collection_dates", return_value=([], 0)), \
             patch("capture_forecasts.capture", side_effect=capture_p0), \
             patch("capture_shadow.run", side_effect=capture_t1), \
             patch("daily_picks.collect_daily_picks", side_effect=[OSError("odds unavailable"),
                   {"status": "unavailable"}]) as picks:
            result = operate.collect(folder)
            unavailable = operate.collect(folder)
        self.assertEqual(order, ["p0", "t1", "p0", "t1"] * 2)
        self.assertEqual((Path(picks.call_args.args[0]), picks.call_args.args[1]), (Path(folder), clock[0]))
        self.assertGreater(picks.call_args.args[1], moment)
        self.assertEqual(result["attempts"][-1], {"action": "daily_picks", "status": "source_unavailable"})
        self.assertEqual(result["status"], "partial")
        self.assertEqual(unavailable["attempts"][-1], {"action": "daily_picks", "status": "unavailable"})
        self.assertEqual(unavailable["status"], "partial")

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
                     "markets_status.json", "cache/picks/2027-06-12.json",
                     "cache/markets/attempts.jsonl", "cache/markets/snapshots.jsonl",
                     "cache/markets/" + "d" * 64 + ".json", "cache/markets/capture.lock",
                     "cache/prospective/primary_checkpoint.json",
                     "cache/t1/credentials.json", "cache/t1/capture.lock", ".env", "app.mjs"]
            for name in paths:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("synthetic")
            self.assertEqual(set(operate.state_paths(root)), set(paths[:11] + [paths[12]]))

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
             patch.object(operate, "append_event"), \
             patch.object(operate, "commit_state", side_effect=lambda message: order.append("persist")), \
             patch.object(operate, "finalize_current", side_effect=lambda: order.append("checkpoint")), \
             patch.object(operate, "evaluate_current", side_effect=ValueError("Synthetic evaluation failure")), \
             patch.object(operate, "finish_publication") as publish:
            with self.assertRaisesRegex(ValueError, "Synthetic"):
                operate.main()
            self.assertEqual(order, ["persist", "persist", "checkpoint", "persist"])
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
             patch.object(operate, "append_event"), \
             patch.object(operate, "commit_state", side_effect=lambda message: order.append("persist")), \
             patch.object(operate, "evaluate_current", side_effect=fail_evaluation), \
             patch.object(operate, "finish_publication") as publish:
            with self.assertRaisesRegex(ValueError, "Synthetic"):
                operate.main()
            self.assertEqual(order, ["persist", "persist", "evaluate"])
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
