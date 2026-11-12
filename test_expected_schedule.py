from pathlib import Path
import tempfile
import unittest

from capture_forecasts import digest, encoded, event, record_snapshot
from expected_schedule import expected_schedule_manifest
from test_capture_forecasts import artifact, game, payload


class ExpectedScheduleTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.model = artifact()
        self.identity = {"artifact_sha256": digest(encoded(self.model)), "artifact_git_commit": "b" * 40,
                         "artifact_git_path": "preseason_artifact.json"}

    def capture(self, content, at):
        return record_snapshot(content, "2027-04-01", self.model, self.identity, at,
                               self.root, self.root / "cache/forecasts")

    def test_counts_and_latest_revisions_are_independent_of_forecast_coverage(self):
        tbd = game(1002)
        tbd["status"]["startTimeTBD"] = True
        self.capture(payload(game(), tbd), "2026-11-13T12:00:00Z")
        self.capture(payload(game(start="2027-04-01T19:00:00Z")), "2026-11-14T12:00:00Z")
        result = expected_schedule_manifest(self.root, "2026-11-15T00:00:00Z")
        self.assertEqual(result["coverage_scope"], "selected_observed_dates")
        self.assertEqual(result["covered_dates"], ["2027-04-01"])
        self.assertEqual(len(result["expected_games"]), 2)
        by_id = {row["game_id"]: row for row in result["expected_games"]}
        self.assertEqual(by_id["1001"]["scheduled_start"], "2027-04-01T19:00:00+00:00")
        self.assertTrue(by_id["1002"]["missing_from_latest_snapshot"])
        earlier = expected_schedule_manifest(self.root, "2026-11-13T15:00:00Z")
        self.assertEqual(len(earlier["source_snapshots"]), 1)

    def test_raw_hash_and_count_failure_is_not_empty_coverage(self):
        content = payload(game())
        self.capture(content, "2026-11-13T12:00:00Z")
        path = self.root / "cache/forecasts" / (digest(content) + ".json")
        path.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "checksum"):
            expected_schedule_manifest(self.root, "2026-11-14T00:00:00Z")

    def test_resumption_marker_survives_a_later_source_revision(self):
        resumed = game()
        resumed["resumedFrom"] = "2027-04-01T16:00:00Z"
        self.capture(payload(resumed), "2027-04-01T16:30:00Z")
        final = game(status="Final", code="F")
        final["teams"]["home"]["score"], final["teams"]["away"]["score"] = 4, 2
        self.capture(payload(final), "2027-04-01T22:00:00Z")
        manifest = expected_schedule_manifest(self.root, "2027-04-02T00:00:00Z")
        self.assertEqual(manifest["expected_games"][0]["state"], "completed")
        self.assertTrue(manifest["expected_games"][0]["resumed"])

    def test_explicit_zero_day_witness_preserves_scope(self):
        cache = self.root / "cache/t1"
        cache.mkdir(parents=True)
        raw = encoded({"totalGames": 0, "dates": []})
        (cache / (digest(raw) + ".json")).write_bytes(raw)
        batch = {"official_date": "2027-01-01", "observed_at": "2027-01-02T10:00:00Z",
                 "source_sha256": digest(raw), "source_total_games": 0, "expected_game_ids": [],
                 "completed_games": [], "excluded_games": [], "unknown_ids": [], "batch_complete": True}
        witness = event("verified_day", {"recorded_at": batch["observed_at"], "batch": batch,
            "batch_sha256": digest(encoded(batch)),
            "source_url": "https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R&date=2027-01-01&hydrate=probablePitcher"})
        (cache / "day_witnesses.jsonl").write_bytes(encoded(witness) + b"\n")
        manifest = expected_schedule_manifest(self.root, "2027-01-03T00:00:00Z")
        self.assertEqual(manifest["expected_games"], [])
        self.assertEqual(manifest["complete_result_dates"], ["2027-01-01"])
        self.assertEqual(manifest["covered_dates"], ["2027-01-01"])


if __name__ == "__main__":
    unittest.main()
