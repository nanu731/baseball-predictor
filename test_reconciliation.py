"""Synthetic retained Git histories; no network, production capture or hosted mutation."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import operate
from capture_shadow import save_day
from test_capture_shadow import fixture, source


class ReconciliationHistoryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.git("init")
        self.git("config", "user.name", "Synthetic fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        save_day(source("2027-01-01"), "2027-01-01", "2027-09-21T12:00:00Z",
                 self.root / "cache/t1")
        self.captured_source = self.commit("Synthetic complete capture", "2027-09-21T12:01:00Z")
        with patch.object(operate, "now", return_value=datetime(2027, 9, 21, 12, 2, tzinfo=timezone.utc)):
            operate.append_event("capture_durable", self.root, source_commit=self.captured_source)
        self.acknowledgment_commit = self.commit("Synthetic retained acknowledgment", "2027-09-21T12:03:00Z")

    def git(self, *arguments):
        return subprocess.check_output(["git", *arguments], cwd=self.root,
                                       stderr=subprocess.DEVNULL, text=True).strip()

    def commit(self, message, at):
        self.git("add", "-A")
        subprocess.run(["git", "commit", "-qm", message], cwd=self.root, check=True,
                       env={**os.environ, "GIT_AUTHOR_DATE": at, "GIT_COMMITTER_DATE": at})
        return self.git("rev-parse", "HEAD")

    def report(self):
        calendar = {"status": "verified", "final_date_attested": True,
                    "witness": {"regular_season_end": "2027-01-01"}}
        with patch.object(operate, "now", return_value=datetime(2027, 10, 4, 12, tzinfo=timezone.utc)), \
             patch("season_calendar.calendar_as_of", return_value=calendar):
            operate.write_reconciliation(self.root)
        return json.loads((self.root / "correction_reconciliation.json").read_text())

    def test_clean_acknowledged_capture_remains_complete(self):
        report = self.report()
        self.assertEqual(report["evidence_commit"], self.acknowledgment_commit)
        self.assertEqual(report["acknowledged_source_commit"], self.captured_source)
        self.assertFalse(report["evidence_changed_since_acknowledgment"])
        self.assertTrue(report["durability_verified_by_cutoff"])
        self.assertEqual(report["status"], "complete")
        self.assertTrue(report["dates"][0]["latest_witness_complete"])
        self.assertFalse(report["dates"][0]["outstanding"])

    def test_later_unacknowledged_incomplete_capture_is_not_hidden(self):
        save_day(source("2027-01-01", fixture("2027-01-01", "Scheduled", "S")),
                 "2027-01-01", "2027-09-22T12:00:00Z", self.root / "cache/t1")
        latest_source = self.commit("Synthetic capture interrupted before acknowledgment", "2027-09-22T12:01:00Z")
        report = self.report()
        self.assertEqual(report["evidence_commit"], latest_source)
        self.assertEqual(report["acknowledged_source_commit"], self.captured_source)
        self.assertTrue(report["evidence_changed_since_acknowledgment"])
        self.assertFalse(report["durability_verified_by_cutoff"])
        self.assertIsNone(report["acknowledged_at"])
        self.assertEqual(report["status"], "incomplete")
        self.assertFalse(report["dates"][0]["latest_witness_complete"])
        self.assertTrue(report["dates"][0]["outstanding"])
        self.assertEqual(report["dates"][0]["last_success_at"], "2027-09-21T12:00:00+00:00")


if __name__ == "__main__":
    unittest.main()
