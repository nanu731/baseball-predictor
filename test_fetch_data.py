import csv
import io
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from fetch_data import atomic_write, collect, download_season, parse_season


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


if __name__ == "__main__":
    unittest.main()
