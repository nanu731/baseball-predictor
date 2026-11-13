"""Download reusable Retrosheet regular-season logs using only Python's stdlib."""

import argparse
import csv
import hashlib
import io
import json
import os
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
MLB_TEAM_IDS = {
    108: "ANA", 109: "ARI", 110: "BAL", 111: "BOS", 112: "CHN", 113: "CIN",
    114: "CLE", 115: "COL", 116: "DET", 117: "HOU", 118: "KCA", 119: "LAN",
    120: "WAS", 121: "NYN", 133: "ATH", 134: "PIT", 135: "SDN", 136: "SEA",
    137: "SFN", 138: "SLN", 139: "TBA", 140: "TEX", 141: "TOR", 142: "MIN",
    143: "PHI", 144: "ATL", 145: "CHA", 146: "MIA", 147: "NYA", 158: "MIL",
}
KNOWN_TEAM_IDS = frozenset(MLB_TEAM_IDS.values())
TOTAL_FIELDS = [
    "season", "team_id", "wins", "losses", "ties", "games_played",
    "runs_scored", "runs_allowed", "source", "source_fetched_at",
]
# One-off reviewed completion evidence; replacing this snapshot requires another review.
STANDINGS_2026_COMPLETION = {
    "reviewed_on": "2026-11-12",
    "sha256": "0c1d146f0e6e081f32a6a9a93e50687380d3ef4aab67d7bdeeaf83d8a7d2db6f",
    "regular_season_end": "2026-09-27",
    "calendar_source": "https://www.mlb.com/press-release/press-release-mlb-announces-2026-regular-season-schedule",
    "cancelled_game_id": 823490,
    "cancelled_game_not_rescheduled": True,
    "cancellation_source": "https://www.mlb.com/yankees/press-release/today-s-yankees-orioles-game-sunday-september-27-will-not-be-played",
    "unplayed_team_games": {"BAL": 1, "NYA": 1},
}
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


def canonical_team_id(team_id):
    canonical = TEAM_ALIASES.get(team_id, team_id) if isinstance(team_id, str) else None
    if canonical not in KNOWN_TEAM_IDS:
        raise ValueError(f"Unknown MLB team ID: {team_id!r}")
    return canonical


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


def parse_season(content, season, fetched_at, *, preseason=False):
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
                    canonical_away, canonical_home = canonical_team_id(away), canonical_team_id(home)
                    if canonical_away == canonical_home:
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
                if values[13] and not preseason:
                    excluded["completed_later"] += 1
                    continue
                if values[14] or any(code in values[15] for code in "XY"):
                    excluded["forfeit_or_upheld_protest"] += 1
                    continue
                if preseason and values[13]:
                    completed = datetime.strptime(values[13].split(",")[0], "%Y%m%d").date()
                    if not played <= completed < date(season + 1, 1, 1):
                        raise ValueError(f"Game not completed within source season: {values[0]}")
                if home_score == away_score and not preseason:
                    excluded["tie"] += 1
                    continue
                game_id = f"{home}{values[0]}{number}"
                row = dict(zip(FIELDS, [
                    game_id, season, "R", played.isoformat(), "",
                    canonical_home, canonical_away,
                    home_score, away_score,
                    "" if home_score == away_score else int(home_score > away_score), "Final",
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


def validate_team_totals(rows, season):
    if len(rows) != 30 or {row["team_id"] for row in rows} != set(MLB_TEAM_IDS.values()):
        raise ValueError(f"{season}: expected exactly 30 unique known franchises")
    numeric = TOTAL_FIELDS[2:8]
    for row in rows:
        if row["season"] != season or any(type(row[k]) is not int or row[k] < 0 for k in numeric):
            raise ValueError(f"{season}: invalid team totals")
        if row["games_played"] != row["wins"] + row["losses"] + row["ties"]:
            raise ValueError(f"{season}: games do not match W/L/T")
        # 2020 was shortened; other archives include cancellations and tiebreakers.
        minimum, maximum = (58, 60) if season == 2020 else (160, 163)
        if not minimum <= row["games_played"] <= maximum:
            raise ValueError(f"{season}: incomplete or unexpected season game count")
        if season == 2026:
            expected = 162 - STANDINGS_2026_COMPLETION["unplayed_team_games"].get(row["team_id"], 0)
            if row["games_played"] != expected:
                raise ValueError("2026: games do not match reviewed final-season completion evidence")
    totals = {k: sum(row[k] for row in rows) for k in numeric}
    if totals["wins"] != totals["losses"] or totals["runs_scored"] != totals["runs_allowed"]:
        raise ValueError(f"{season}: league totals do not balance")
    if totals["games_played"] % 2 or totals["ties"] % 2:
        raise ValueError(f"{season}: unpaired games or ties")
    return {"season": season, "teams": len(rows), "games": totals["games_played"] // 2,
            "min_team_games": min(row["games_played"] for row in rows),
            "max_team_games": max(row["games_played"] for row in rows), **totals}


def summarize_full_season(games, season, fetched_at):
    totals = {}
    for game in games:
        for side, opponent in (("home", "away"), ("away", "home")):
            team = game[f"{side}_team_id"]
            if team not in totals:
                totals[team] = dict(zip(TOTAL_FIELDS, [season, team, 0, 0, 0, 0, 0, 0,
                                                      "retrosheet", fetched_at]))
            row = totals[team]
            scored, allowed = game[f"{side}_score"], game[f"{opponent}_score"]
            row["wins"] += int(scored > allowed)
            row["losses"] += int(scored < allowed)
            row["ties"] += int(scored == allowed)
            row["games_played"] += 1
            row["runs_scored"] += scored
            row["runs_allowed"] += allowed
    return list(totals.values())


def read_standings_snapshot(cache_dir="cache/mlb"):
    """Read the one manually fetched research snapshot; do not schedule API collection."""
    cache_dir = Path(cache_dir)
    content = (cache_dir / "standings_2026.json").read_bytes()
    metadata = json.loads((cache_dir / "standings_2026.metadata.json").read_text())
    expected_url = ("https://statsapi.mlb.com/api/v1/standings?leagueId=103,104"
                    "&season=2026&standingsTypes=regularSeason")
    if metadata["url"] != expected_url or hashlib.sha256(content).hexdigest() != metadata["sha256"]:
        raise ValueError("2026 standings snapshot integrity check failed")
    if metadata["sha256"] != STANDINGS_2026_COMPLETION["sha256"]:
        raise ValueError("2026 snapshot lacks reviewed final-season completion evidence")
    rows, updates = [], []
    for division in json.loads(content)["records"]:
        if division["standingsType"] != "regularSeason":
            raise ValueError("Expected regular-season standings")
        for team in division["teamRecords"]:
            if team["season"] != "2026":
                raise ValueError("Expected 2026 standings")
            code = MLB_TEAM_IDS[team["team"]["id"]]
            rows.append(dict(zip(TOTAL_FIELDS, [
                2026, code, team["wins"], team["losses"],
                team["leagueRecord"]["ties"], team["gamesPlayed"],
                team["runsScored"], team["runsAllowed"], "mlb_statsapi_single_snapshot",
                metadata["fetched_at"],
            ])))
            updates.append(team["lastUpdated"])
    coverage = validate_team_totals(rows, 2026)
    coverage.update(metadata)
    coverage.update({"source": "mlb_statsapi_single_snapshot",
                     "first_source_updated_at": min(updates), "last_source_updated_at": max(updates),
                     "redistribution_permission_established": False})
    return rows, coverage


def collect_preseason_totals(start_season=2015, end_season=2025, cache_dir="cache/retrosheet",
                            output_dir="data", refresh=False):
    if not 2015 <= start_season <= end_season <= 2025:
        raise ValueError("Historical preseason totals require published 2015-2025 archives")
    rows, sources = [], []
    for season in range(start_season, end_season + 1):
        content, metadata = download_season(season, cache_dir, refresh)
        games, coverage = parse_season(content, season, metadata["fetched_at"], preseason=True)
        if coverage["excluded"].get("forfeit_or_upheld_protest"):
            raise ValueError("Full-season totals do not support forfeits/upheld protests")
        totals = summarize_full_season(games, season, metadata["fetched_at"])
        checked = validate_team_totals(totals, season)
        if checked["games"] != len(games):
            raise ValueError("Team totals disagree with raw game count")
        rows.extend(totals)
        sources.append({**coverage, **checked, **metadata, "source": "retrosheet"})
    current_rows, current_source = read_standings_snapshot()
    rows.extend(current_rows)
    sources.append(current_source)
    rows.sort(key=lambda row: (row["season"], row["team_id"]))
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, TOTAL_FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    csv_bytes = output.getvalue().encode()
    manifest = {
        "schema_version": 1, "purpose": "separate prior-season-summary research inputs",
        "generated_at": datetime.now(timezone.utc).isoformat(), "rows": len(rows),
        "csv_sha256": hashlib.sha256(csv_bytes).hexdigest(), "team_aliases": TEAM_ALIASES,
        "availability_rule": "Season S totals are inputs only for seasons greater than S",
        "includes_later_completed_games_and_ties": True, "attribution": ATTRIBUTION,
        "mlb_notice": "https://gdx.mlb.com/components/copyright.txt",
        "scope": "2026 snapshot is individual noncommercial research; redistribution permission not established",
        "seasons": sources,
    }
    output_dir = Path(output_dir)
    atomic_write(output_dir / "preseason_team_totals.csv", csv_bytes)
    atomic_write(output_dir / "preseason_manifest.json", (json.dumps(manifest, indent=2) + "\n").encode())
    print(f"Preseason totals: {len(rows)} team-seasons; original games.csv untouched", flush=True)
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-season", type=int, default=2015)
    parser.add_argument("--end-season", type=int, default=2025)
    parser.add_argument("--cache-dir", default="cache/retrosheet")
    parser.add_argument("--output-dir", default="data")
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--preseason-totals", action="store_true")
    args = parser.parse_args()
    options = vars(args)
    preseason = options.pop("preseason_totals")
    (collect_preseason_totals if preseason else collect)(**options)
