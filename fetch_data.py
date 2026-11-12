"""Download reusable Retrosheet regular-season logs using only Python's stdlib."""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import time
import urllib.error
import urllib.request
import zipfile
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

BASE_URL = "https://www.retrosheet.org/gamelogs"
# Preserve one franchise's history across its 2025 location/name change.
TEAM_ALIASES = {"OAK": "ATH"}
FIELDS = [
    "game_id", "season", "game_type", "official_date", "game_datetime",
    "home_team_id", "away_team_id", "home_score", "away_score", "home_win",
    "status", "game_number", "double_header", "venue_id", "day_night",
    "source", "source_fetched_at",
]
ATTRIBUTION = (
    "The information used here was obtained free of charge from and is copyrighted "
    'by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".'
)


def atomic_write(path, content):
    """Keep the previous file intact if a write fails."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_bytes(content)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def download_season(season, cache_dir, refresh=False):
    archive = Path(cache_dir) / f"gl{season}.zip"
    metadata_path = archive.with_suffix(".json")
    url = f"{BASE_URL}/gl{season}.zip"
    if not refresh and archive.exists() and metadata_path.exists():
        content = archive.read_bytes()
        metadata = json.loads(metadata_path.read_text())
        if (metadata["url"] != url or
                metadata["sha256"] != hashlib.sha256(content).hexdigest()):
            raise ValueError(f"Cache integrity check failed: {archive}")
        return content, metadata
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "MLBPredictor/1.0"})
            with urllib.request.urlopen(request, timeout=60) as response:
                content = response.read(10_000_001)
            if len(content) > 10_000_000:
                raise ValueError(f"Unexpected archive size: {url}")
            with zipfile.ZipFile(io.BytesIO(content)) as zipped:
                if zipped.testzip() is not None:
                    raise ValueError(f"Corrupt archive: {url}")
            metadata = {
                "url": url,
                "fetched_at": datetime.now(timezone.utc).isoformat(),
                "sha256": hashlib.sha256(content).hexdigest(),
                "bytes": len(content),
            }
            atomic_write(archive, content)
            atomic_write(metadata_path, (json.dumps(metadata, indent=2) + "\n").encode())
            return content, metadata
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def parse_season(content, season, fetched_at):
    rows = {}
    excluded = Counter()
    raw_count = 0
    raw_dates = []
    raw_teams = set()
    with zipfile.ZipFile(io.BytesIO(content)) as zipped:
        members = [x for x in zipped.infolist()
                   if x.filename.lower() == f"gl{season}.txt"]
        if len(members) != 1 or members[0].file_size > 30_000_000:
            raise ValueError(f"Expected one gl{season}.txt game log")
        with zipped.open(members[0]) as log:
            for line_number, values in enumerate(csv.reader(io.TextIOWrapper(log, encoding="utf-8-sig")), 1):
                raw_count += 1
                if len(values) != 161:
                    raise ValueError(f"{season} row {line_number}: expected 161 fields")
                try:
                    played = datetime.strptime(values[0], "%Y%m%d").date()
                    if played.year != season or played > date.today():
                        raise ValueError("date outside requested historical season")
                    away, home = values[3], values[6]
                    if (not re.fullmatch(r"[A-Z]{3}", away) or
                            not re.fullmatch(r"[A-Z]{3}", home) or away == home):
                        raise ValueError("invalid team IDs")
                    number = values[1]
                    if number not in {"0", "1", "2", "3", "A", "B"}:
                        raise ValueError("invalid game number")
                    away_score, home_score = int(values[9]), int(values[10])
                    if min(away_score, home_score) < 0:
                        raise ValueError("negative score")
                except ValueError as error:
                    raise ValueError(f"{season} row {line_number}: {error}") from error
                raw_dates.append(played.isoformat())
                raw_teams.update((home, away))
                # shortcut: date-only logs cannot establish intra-day availability; use prior dates only.
                if values[13]:
                    excluded["completed_later"] += 1
                    continue
                if values[14] or any(code in values[15] for code in "XY"):
                    excluded["forfeit_or_upheld_protest"] += 1
                    continue
                if home_score == away_score:
                    excluded["tie"] += 1
                    continue
                game_id = f"{home}{values[0]}{number}"
                row = dict(zip(FIELDS, [
                    game_id, season, "R", played.isoformat(), "",
                    TEAM_ALIASES.get(home, home), TEAM_ALIASES.get(away, away),
                    home_score, away_score, int(home_score > away_score), "Final",
                    number, "N" if number == "0" else "Y", values[16], values[12],
                    "retrosheet", fetched_at,
                ]))
                if game_id in rows:
                    if row != rows[game_id]:
                        raise ValueError(f"Conflicting duplicate game: {game_id}")
                    excluded["duplicate"] += 1
                else:
                    rows[game_id] = row
    if not raw_count:
        raise ValueError(f"Empty season archive: {season}")
    coverage = {
        "season": season, "raw_games": raw_count, "retained_games": len(rows),
        "excluded": dict(sorted(excluded.items())), "team_count": len(raw_teams),
        "first_date": min(raw_dates), "last_date": max(raw_dates),
        "published_season_archive": True,
    }
    return list(rows.values()), coverage


def collect(start_season=2015, end_season=2025, cache_dir="cache/retrosheet", output_dir="data", refresh=False):
    if not 2015 <= start_season <= end_season < date.today().year:
        raise ValueError("Request completed historical seasons from 2015 through the prior year")
    games, seasons = [], []
    for season in range(start_season, end_season + 1):
        content, metadata = download_season(season, cache_dir, refresh)
        rows, coverage = parse_season(content, season, metadata["fetched_at"])
        games.extend(rows)
        seasons.append({**coverage, **metadata})
        print(f"{season}: {len(rows)}/{coverage['raw_games']} retained; exclusions {coverage['excluded']}", flush=True)
    games.sort(key=lambda row: (row["official_date"], row["game_id"]))
    if len({row["game_id"] for row in games}) != len(games):
        raise ValueError("Duplicate game IDs across seasons")
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, FIELDS)
    writer.writeheader()
    writer.writerows(games)
    csv_bytes = output.getvalue().encode()
    manifest = {
        "schema_version": 1, "source": "retrosheet", "attribution": ATTRIBUTION,
        "source_index": f"{BASE_URL}/index.html",
        "source_field_guide": f"{BASE_URL}/glfields.txt",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_games": len(games), "csv_sha256": hashlib.sha256(csv_bytes).hexdigest(),
        "prediction_cutoff": "Only outcomes from strictly earlier official_date values",
        "game_datetime_available": False, "pregame_pitchers_available": False,
        "team_aliases": TEAM_ALIASES,
        "seasons": seasons,
    }
    output_dir = Path(output_dir)
    atomic_write(output_dir / "games.csv", csv_bytes)
    # Consumers verify this hash before training, including after an interrupted two-file update.
    atomic_write(output_dir / "manifest.json", (json.dumps(manifest, indent=2) + "\n").encode())
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-season", type=int, default=2015)
    parser.add_argument("--end-season", type=int, default=2025)
    parser.add_argument("--cache-dir", default="cache/retrosheet")
    parser.add_argument("--output-dir", default="data")
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    collect(**vars(args))
