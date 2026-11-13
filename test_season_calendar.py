"""Synthetic calendar revisions/clocks are confined to temporary directories."""
from datetime import datetime, timezone
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from capture_forecasts import digest, encoded, read_ledger
from season_calendar import (LEDGER, SOURCE_URL, calendar_as_of, capture_calendar,
                             record_calendar_snapshot, verified_calendar)


def metadata(end="2027-09-26"):
    return encoded({"seasons": [{"seasonId": "2027", "regularSeasonEndDate": end}]})


class CalendarTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        class SyntheticClock(datetime):
            @classmethod
            def now(cls, tz=None):
                return datetime(2027, 10, 5, tzinfo=timezone.utc).astimezone(tz or timezone.utc)
        clock = patch("season_calendar.datetime", SyntheticClock)
        clock.start()
        self.addCleanup(clock.stop)

    def record(self, content, observed, recorded):
        instant = datetime.fromisoformat(recorded.replace("Z", "+00:00"))
        class SyntheticClock(datetime):
            @classmethod
            def now(cls, tz=None):
                return instant.astimezone(tz or timezone.utc)
        with patch("season_calendar.datetime", SyntheticClock):
            return record_calendar_snapshot(content, observed, self.root)

    def test_initial_calendar_is_not_a_final_2027_attestation(self):
        row = self.record(metadata(), "2026-11-13T00:50:00Z", "2026-11-13T00:50:01Z")
        result = calendar_as_of(self.root, "2026-11-13T01:00:00Z")
        self.assertEqual(result["status"], "verified")
        self.assertEqual(result["witness"]["regular_season_end"], "2027-09-26")
        self.assertFalse(result["final_date_attested"])
        self.assertEqual(row["change"], "initial")
        with self.assertRaisesRegex(ValueError, "postseason"):
            verified_calendar(self.root, "2027-10-04T00:00:00Z")

    def test_extension_is_append_only_and_bound_to_original_fixed_cutoff(self):
        first = self.record(metadata(), "2027-09-27T12:00:00Z", "2027-09-27T12:00:01Z")
        before = (self.root / LEDGER).read_bytes()
        extension = self.record(metadata("2027-10-02"), "2027-10-03T12:00:00Z", "2027-10-03T12:00:01Z")
        self.assertTrue((self.root / LEDGER).read_bytes().startswith(before))
        self.assertEqual(extension["previous_event_id"], first["event_id"])
        self.assertEqual(extension["change"], "extension")
        before_read = {str(path): path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        result = verified_calendar(self.root, "2027-10-04T00:00:00Z")
        self.assertEqual(result["regular_season_end"], "2027-10-02")
        self.assertEqual(result["witness_event_ids"], [first["event_id"], extension["event_id"]])
        self.assertEqual({str(path): path.read_bytes() for path in self.root.rglob("*") if path.is_file()}, before_read)
        self.assertEqual(verified_calendar(self.root, "2027-09-28T00:00:00Z")["regular_season_end"], "2027-09-26")

    def test_recorded_after_cutoff_is_not_backdated_into_evidence(self):
        self.record(metadata(), "2026-11-13T00:50:00Z", "2026-11-13T00:50:01Z")
        self.record(metadata(), "2027-10-03T23:59:00Z", "2027-10-04T00:01:00Z")
        with self.assertRaisesRegex(ValueError, "postseason"):
            verified_calendar(self.root, "2027-10-04T00:00:00Z")

    def test_missing_ambiguous_and_malformed_metadata_append_nothing(self):
        self.assertEqual(calendar_as_of(self.root, "2027-10-04T00:00:00Z")["status"], "unavailable")
        for payload in [{}, {"seasons": []}, {"seasons": [None]},
                        {"seasons": [{"seasonId": "2026", "regularSeasonEndDate": "2026-09-27"}]},
                        {"seasons": [{"seasonId": "2027"}]},
                        {"seasons": [{"seasonId": "2027", "regularSeasonEndDate": "2027-02-30"}]},
                        {"seasons": [{"seasonId": "2027", "regularSeasonEndDate": "2027-09-26"}] * 2}]:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                self.record(encoded(payload), "2027-10-03T12:00:00Z", "2027-10-03T12:00:01Z")
            self.assertFalse((self.root / LEDGER).exists())

    def test_conflicting_same_time_and_changed_raw_evidence_are_unavailable(self):
        self.record(metadata(), "2027-10-03T12:00:00Z", "2027-10-03T12:00:01Z")
        self.record(metadata("2027-10-02"), "2027-10-03T12:00:00Z", "2027-10-03T12:00:02Z")
        self.assertEqual(calendar_as_of(self.root, "2027-10-04T00:00:00Z")["status"], "unavailable")
        (self.root / "cache/season_calendar" / (digest(metadata()) + ".json")).write_bytes(b"changed")
        self.assertEqual(calendar_as_of(self.root, "2027-10-04T00:00:00Z")["status"], "unavailable")

    def test_single_request_records_actual_clock_and_source_identity(self):
        with patch("season_calendar.urllib.request.urlopen", return_value=io.BytesIO(metadata())) as request:
            row = capture_calendar(self.root)
        self.assertEqual(request.call_count, 1)
        self.assertEqual(request.call_args.args[0].full_url, SOURCE_URL)
        self.assertEqual(row["observed_at"], "2027-10-05T00:00:00+00:00")
        self.assertEqual(row["recorded_at"], "2027-10-05T00:00:00+00:00")
        self.assertEqual(row["source_sha256"], digest(metadata()))
        self.assertEqual(len(read_ledger(self.root / LEDGER, "season_calendar")), 1)

    def test_future_cutoff_and_unfinished_extension_remain_unavailable(self):
        self.record(metadata("2027-10-05"), "2027-10-03T12:00:00Z", "2027-10-03T12:00:01Z")
        self.assertEqual(calendar_as_of(self.root, "2027-10-06T00:00:00Z")["reason"], "future_cutoff_not_observable")
        with self.assertRaises(ValueError):
            verified_calendar(self.root, "2027-10-04T00:00:00Z")


if __name__ == "__main__":
    unittest.main()
