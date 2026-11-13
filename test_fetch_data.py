import csv
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from fetch_data import (MLB_TEAM_IDS, STANDINGS_2026_COMPLETION, TOTAL_FIELDS, atomic_write, collect,
                        collect_preseason_totals, download_season, parse_season,
                        read_standings_snapshot, summarize_full_season, validate_team_totals)


def record(day="20250401", number="0", away="LAN", home="CHN", away_score="4", home_score="1"):
    values = [""] * 161
    for index, value in {0: day, 1: number, 3: away, 6: home, 9: away_score,
                         10: home_score, 12: "D", 16: "CHI11"}.items():
        values[index] = value
    return values


def archive(records, name="gl2025.txt"):
    text, content = io.StringIO(newline=""), io.BytesIO()
    csv.writer(text).writerows(records)
    with zipfile.ZipFile(content, "w") as zipped:
        zipped.writestr(name, text.getvalue())
    return content.getvalue()


class DataTests(unittest.TestCase):
    def test_scores_dates_and_doubleheaders(self):
        rows, coverage = parse_season(archive([
            record(number="1"), record(number="2", home_score="6"),
        ]), 2025, "2026-11-12T00:00:00+00:00")
        self.assertEqual([r["home_win"] for r in rows], [0, 1])
        self.assertEqual([r["game_id"] for r in rows], ["CHN202504011", "CHN202504012"])
        self.assertEqual(rows[0]["official_date"], "2025-04-01")
        self.assertEqual(rows[0]["game_datetime"], "")
        self.assertEqual(coverage["retained_games"], 2)

    def test_excludes_late_completion_forfeit_upheld_protest_and_tie(self):
        delayed, forfeited, protested = record(), record(), record()
        delayed[13] = "20250402,CHI11,1,0,18"
        forfeited[14], protested[15] = "H", "X"
        rows, coverage = parse_season(archive([
            delayed, forfeited, protested, record(home_score="4"), record(),
        ]), 2025, "now")
        self.assertEqual(len(rows), 1)
        self.assertEqual(coverage["excluded"], {
            "completed_later": 1, "forfeit_or_upheld_protest": 2, "tie": 1,
        })

    def test_exact_duplicate_deduped_conflict_rejected(self):
        rows, coverage = parse_season(archive([record(), record()]), 2025, "now")
        self.assertEqual(len(rows), 1)
        self.assertEqual(coverage["excluded"]["duplicate"], 1)
        with self.assertRaisesRegex(ValueError, "Conflicting duplicate"):
            parse_season(archive([record(), record(home_score="6")]), 2025, "now")

    def test_athletics_history_uses_one_franchise_key(self):
        rows, _ = parse_season(archive([record(home="OAK")]), 2025, "now")
        self.assertEqual(rows[0]["home_team_id"], "ATH")
        self.assertEqual(rows[0]["game_id"], "OAK202504010")

    def test_unknown_team_codes_fail_after_only_the_approved_alias(self):
        for preseason in (False, True):
            for bad in (record(home="ZZZ"), record(away="ZZZ"), record(home="OAK", away="ATH")):
                with self.subTest(preseason=preseason, teams=(bad[3], bad[6])), self.assertRaises(ValueError):
                    parse_season(archive([bad]), 2025, "now", preseason=preseason)

    def test_invalid_source_data_fails_closed(self):
        for values in [record(day="20240230"), record(away_score="-1"),
                       record(away_score=""), record(home="LAN"), record()[:-1]]:
            with self.subTest(values=values[:11]), self.assertRaises(ValueError):
                parse_season(archive([values]), 2025, "now")
        with self.assertRaisesRegex(ValueError, "Expected one"):
            parse_season(archive([record()], "unexpected.txt"), 2025, "now")

    def test_failed_season_preserves_previous_dataset(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "games.csv"
            atomic_write(path, b"previous data")
            with patch("fetch_data.download_season", side_effect=ValueError("bad archive")):
                with self.assertRaises(ValueError):
                    collect(2025, 2025, output_dir=directory)
            self.assertEqual(path.read_bytes(), b"previous data")

    def test_cache_hash_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "gl2025.zip").write_bytes(b"changed")
            Path(directory, "gl2025.json").write_text(
                '{"url":"https://www.retrosheet.org/gamelogs/gl2025.zip","sha256":"wrong"}')
            with self.assertRaisesRegex(ValueError, "Cache integrity"):
                download_season(2025, directory)

    def test_preseason_includes_late_completion_and_half_credit_tie_inputs(self):
        delayed = record(number="1")
        delayed[13] = "20250402,CHI11,1,0,18"
        games, _ = parse_season(archive([delayed, record(number="2", home_score="4")]),
                                2025, "now", preseason=True)
        totals = {row["team_id"]: row for row in summarize_full_season(games, 2025, "now")}
        self.assertEqual(len(games), 2)
        self.assertEqual(totals["CHN"]["games_played"], 2)
        self.assertEqual(totals["CHN"]["losses"], 1)
        self.assertEqual(totals["CHN"]["ties"], 1)
        self.assertEqual(totals["CHN"]["runs_scored"], 5)
        self.assertEqual(totals["CHN"]["runs_allowed"], 8)
        self.assertEqual(games[1]["home_win"], "")
        delayed[13] = "20260402,CHI11,1,0,18"
        with self.assertRaisesRegex(ValueError, "not completed"):
            parse_season(archive([delayed]), 2025, "now", preseason=True)

    def test_team_totals_require_full_balanced_coverage(self):
        rows = [dict(zip(TOTAL_FIELDS, [2025, team, 81, 81, 0, 162, 700, 700,
                                       "fixture", "now"])) for team in MLB_TEAM_IDS.values()]
        self.assertEqual(validate_team_totals(rows, 2025)["games"], 2430)
        for field, value in [("wins", 80), ("runs_scored", 701), ("games_played", 150)]:
            changed = [dict(row) for row in rows]
            changed[0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_team_totals(changed, 2025)
        with self.assertRaises(ValueError):
            validate_team_totals(rows[:-1], 2025)

    def test_standings_snapshot_validates_hash_and_explicit_ties(self):
        teams = [{"team": {"id": team}, "season": "2026", "wins": 81, "losses": 81,
                  "gamesPlayed": 162, "runsScored": 700, "runsAllowed": 700,
                  "leagueRecord": {"ties": 0}, "lastUpdated": "2026-10-01T00:00:00Z"}
                 for team in MLB_TEAM_IDS]
        for team in teams:
            if team["team"]["id"] in (110, 147):
                team["gamesPlayed"] = 161
                team["wins" if team["team"]["id"] == 110 else "losses"] = 80
        with tempfile.TemporaryDirectory() as directory:
            data = json.dumps({"records": [{"standingsType": "regularSeason", "teamRecords": teams}]}).encode()
            path = Path(directory, "standings_2026.json")
            path.write_bytes(data)
            Path(directory, "standings_2026.metadata.json").write_text(json.dumps({
                "url": "https://statsapi.mlb.com/api/v1/standings?leagueId=103,104&season=2026&standingsTypes=regularSeason",
                "fetched_at": "2026-11-12T00:00:00Z", "sha256": hashlib.sha256(data).hexdigest(),
            }))
            # A fixture gets its own deliberate attestation; production pins the real source bytes.
            with patch.dict(STANDINGS_2026_COMPLETION, sha256=hashlib.sha256(data).hexdigest()):
                rows, coverage = read_standings_snapshot(directory)
            self.assertEqual(len(rows), 30)
            self.assertEqual(coverage["games"], 2429)
            self.assertFalse(coverage["redistribution_permission_established"])
            with self.assertRaisesRegex(ValueError, "lacks reviewed final-season"):
                read_standings_snapshot(directory)
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "integrity"):
                read_standings_snapshot(directory)

    def test_balanced_unfinished_season_is_not_final(self):
        rows = [dict(zip(TOTAL_FIELDS, [2026, team, 80, 80, 0, 160, 700, 700,
                                       "fixture", "now"])) for team in MLB_TEAM_IDS.values()]
        with self.assertRaisesRegex(ValueError, "reviewed final-season"):
            validate_team_totals(rows, 2026)
        for row in rows:
            row.update(wins=81, losses=81, games_played=162)
        # Even balanced 162-game totals cannot erase the two documented cancellations.
        with self.assertRaisesRegex(ValueError, "reviewed final-season"):
            validate_team_totals(rows, 2026)

    def test_preseason_export_does_not_modify_original_games(self):
        rows = [dict(zip(TOTAL_FIELDS, [2025, team, 81, 81, 0, 162, 700, 700,
                                       "fixture", "now"])) for team in MLB_TEAM_IDS.values()]
        with tempfile.TemporaryDirectory() as directory:
            games, manifest = Path(directory, "games.csv"), Path(directory, "manifest.json")
            games.write_bytes(b"frozen games")
            manifest.write_bytes(b"frozen manifest")
            with patch("fetch_data.download_season", return_value=(b"archive", {"fetched_at": "now"})), \
                 patch("fetch_data.parse_season", return_value=([{}] * 2430, {"excluded": {}})), \
                 patch("fetch_data.summarize_full_season", return_value=rows), \
                 patch("fetch_data.read_standings_snapshot", return_value=([], {})):
                collect_preseason_totals(2025, 2025, output_dir=directory)
            self.assertEqual(games.read_bytes(), b"frozen games")
            self.assertEqual(manifest.read_bytes(), b"frozen manifest")
            output = Path(directory, "preseason_team_totals.csv").read_bytes()
            metadata = json.loads(Path(directory, "preseason_manifest.json").read_text())
            self.assertEqual(hashlib.sha256(output).hexdigest(), metadata["csv_sha256"])


if __name__ == "__main__":
    unittest.main()
