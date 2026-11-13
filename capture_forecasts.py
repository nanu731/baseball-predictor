"""Manually record a selected 2027 date; local recording is not public publication."""

import argparse
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import urllib.request
from datetime import date, datetime, timezone

from fetch_data import MLB_TEAM_IDS

ROOT = Path(__file__).resolve().parent
LEDGERS = {"forecast": "forecast_ledger.jsonl", "schedule_observation": "game_observations.jsonl",
           "outcome": "outcome_ledger.jsonl"}
GAME_KEYS = ("game_id", "season", "official_date", "scheduled_start", "status", "status_code",
             "coded_game_state", "abstract_game_state", "state",
             "home_team_id", "away_team_id", "start_time_tbd")


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(content):
    return hashlib.sha256(content).hexdigest()


def timestamp(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError("Timestamp must include a timezone")
    return result.astimezone(timezone.utc)


def schedule_games(payload, selected_date, *, allow_resumed=False):
    if date.fromisoformat(selected_date).isoformat() != selected_date or not selected_date.startswith("2027-"):
        raise ValueError("Choose a real calendar date in 2027")
    if not isinstance(payload.get("dates"), list):
        raise ValueError("Missing schedule dates")
    total = payload.get("totalGames")
    if type(total) is not int or total < 0:
        raise ValueError("Missing or invalid explicit totalGames")
    games = {}
    for day in payload["dates"]:
        if day.get("date") != selected_date or not isinstance(day.get("games"), list):
            raise ValueError("Invalid schedule day or wrong date")
        day_ids = set()
        for game in day["games"]:
            game_id = game.get("gamePk")
            if type(game_id) is not int or game_id <= 0:
                raise ValueError("Game ID must be a positive integer")
            official = game.get("officialDate")
            resumed = any(game.get(key) for key in ("resumeDate", "resumedFrom", "resumedFromDate"))
            date_matches = official == selected_date or (allow_resumed and resumed and
                            isinstance(official, str) and "2027-01-01" <= official < selected_date)
            if (str(game.get("season")) != "2027" or not date_matches
                    or game.get("gameType") != "R"):
                raise ValueError("Wrong schedule season, official date or game type")
            date.fromisoformat(official)
            home = MLB_TEAM_IDS[game["teams"]["home"]["team"]["id"]]
            away = MLB_TEAM_IDS[game["teams"]["away"]["team"]["id"]]
            if home == away:
                raise ValueError("Game teams must be distinct")
            status = game["status"]["detailedState"]
            code = game["status"]["codedGameState"]
            abstract = game["status"]["abstractGameState"]
            status_code = game["status"]["statusCode"]
            if any(not isinstance(value, str) or not value for value in (status, code, abstract, status_code)):
                raise ValueError("Missing game status")
            state = "unknown"
            # Machine codes cover reason suffixes; Warmup is Live despite its pregame P code.
            if code == "C":
                state = "cancelled"
            elif code == "D":
                state = "postponed"
            elif code in {"T", "U"}:
                state = "suspended"
            elif abstract == "Final" and code in {"F", "O", "Q", "R"}:
                state = "completed"
            elif abstract == "Live":
                state = "started"
            elif abstract == "Preview" and code in {"S", "P"}:
                state = "upcoming"
            if state == "upcoming" and any(game.get(key) for key in ("resumeDate", "resumedFrom", "resumedFromDate")):
                state = "suspended"
            tbd = game["status"].get("startTimeTBD", False)
            if type(tbd) is not bool:
                raise ValueError("Invalid start-time indicator")
            raw_start = game.get("gameDate")
            if not isinstance(raw_start, str) or not re.search(r"T.*(?:Z|[+-]\d{2}:\d{2})$", raw_start):
                raise ValueError("Scheduled start requires a timestamp with an explicit timezone")
            parsed_start = timestamp(raw_start)
            noon = timestamp(official + "T12:00:00Z")
            if abs((parsed_start - noon).total_seconds()) > 36 * 60 * 60:
                raise ValueError("Scheduled start is unrelated to the source official date")
            start = parsed_start.isoformat() if not tbd else None
            row = dict(zip(GAME_KEYS, [game_id, 2027, official, start, status, status_code,
                                       code, abstract, state, home, away, tbd]))
            if state == "completed":
                scores = [game["teams"][side].get("score") for side in ("home", "away")]
                if any(type(score) is not int or score < 0 for score in scores):
                    raise ValueError("Completed game needs nonnegative integer scores")
                row.update(home_score=scores[0], away_score=scores[1])
            if game_id in games and games[game_id] != row:
                raise ValueError("Conflicting duplicate game ID")
            games[game_id] = row
            day_ids.add(game_id)
        if "totalGames" in day and (type(day["totalGames"]) is not int or day["totalGames"] != len(day_ids)):
            raise ValueError("Day totalGames does not match unique returned game IDs")
    if total != len(games):
        raise ValueError("Source totalGames does not match unique returned game IDs")
    return list(games.values())


def load_artifact(root=ROOT):
    path = "preseason_artifact.json"
    content = (root / path).read_bytes()
    history_path, source_commit = os.environ.get("MLB_HISTORY_REPOSITORY"), os.environ.get("MLB_SOURCE_COMMIT")
    if bool(history_path) != bool(source_commit):
        raise ValueError("Immutable preseason validation requires both history repository and source commit")
    history = Path(history_path) if history_path else root
    if source_commit:
        if not re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", source_commit):
            raise ValueError("Preseason source must be a full immutable commit")
        resolved = subprocess.check_output(["git", "rev-parse", "--verify", f"{source_commit}^{{commit}}"],
                                           cwd=history, text=True).strip()
        if resolved != source_commit:
            raise ValueError("Preseason source commit identity mismatch")
    revision = [source_commit] if source_commit else []
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", *revision, "--", path],
                                     cwd=history, text=True).strip()
    tracked = subprocess.check_output(["git", "show", f"{source_commit or commit}:{path}"], cwd=history)
    if not commit or tracked != content:
        raise ValueError("Capture requires the unchanged, committed preseason artifact")
    return json.loads(content), {"artifact_sha256": digest(content), "artifact_git_commit": commit,
                                 "artifact_git_path": path}


def artifact_probabilities(artifact):
    if (artifact.get("projection_status") != "preseason_prior" or artifact.get("input_season") != 2026
            or artifact.get("target_season") != 2027 or not artifact.get("model_version")):
        raise ValueError("Expected the fixed 2027 preseason artifact from 2026 inputs")
    timestamp(artifact["source_fetched_at"])
    probabilities = {}
    teams = set(MLB_TEAM_IDS.values())
    for row in artifact["preseason_matchups"]:
        pair = row["home_team_id"], row["away_team_id"]
        probability = row["home_win_probability"]
        if (pair[0] not in teams or pair[1] not in teams or pair[0] == pair[1] or pair in probabilities
                or type(probability) not in (float, int) or not math.isfinite(probability) or not 0 <= probability <= 1):
            raise ValueError("Invalid or duplicate artifact matchup probability")
        probabilities[pair] = probability
    if len(probabilities) != 870:
        raise ValueError("Expected all 870 distinct team pairings")
    return probabilities


def event(kind, fields):
    row = {"schema_version": 1, "kind": kind, **fields}
    return {**row, "event_id": digest(encoded(row))}


def read_ledger(path, kind):
    if not path.exists():
        return []
    content = path.read_bytes()
    if content and not content.endswith(b"\n"):
        raise ValueError(f"Incomplete ledger write: {path.name}; preserve it for manual recovery")
    rows, ids = [], set()
    for line in content.splitlines():
        row = json.loads(line)
        identity = row.pop("event_id")
        if row.get("kind") != kind or identity != digest(encoded(row)) or identity in ids:
            raise ValueError(f"Ledger identity check failed: {path.name}")
        ids.add(identity)
        rows.append({**row, "event_id": identity})
    return rows


def record_snapshot(content, selected_date, artifact, identity, recorded_at, output_dir=ROOT,
                    cache_dir=ROOT / "cache/forecasts", *, results_only=False):
    now = timestamp(recorded_at)
    games = schedule_games(json.loads(content), selected_date, allow_resumed=results_only)
    probabilities = artifact_probabilities(artifact)
    if timestamp(artifact["source_fetched_at"]) > now:
        raise ValueError("Model input snapshot cannot be in the future")
    output_dir, cache_dir = Path(output_dir), Path(cache_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)
    source_url = ("https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R"
                  f"&date={selected_date}&hydrate=probablePitcher")
    source_hash = digest(content)
    # A local lock serializes manual runs; no hosted service or background process is needed.
    with (cache_dir / "capture.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        previous = {kind: read_ledger(output_dir / name, kind) for kind, name in LEDGERS.items()}
        if any(timestamp(row["recorded_at"]) > now for rows in previous.values() for row in rows):
            raise ValueError("Capture time precedes an existing record; check the local clock")
        observations = {row["game_id"]: row for row in previous["schedule_observation"]}
        closed = {row["game_id"] for row in previous["schedule_observation"]
                  if row["state"] in {"started", "completed", "suspended"}}
        forecasts = {(row["game_id"], row["observation_id"], row["artifact_sha256"])
                     for row in previous["forecast"]}
        outcomes = {row["game_id"]: row for row in previous["outcome"]}
        additions = {kind: [] for kind in LEDGERS}
        for game in games:
            common = {key: game[key] for key in GAME_KEYS}
            common.update(recorded_at=now.isoformat(), schedule_sha256=source_hash, source_url=source_url)
            observation = observations.get(game["game_id"])
            if observation is None or any(observation[k] != game[k] for k in GAME_KEYS):
                observation = event("schedule_observation", common)
                additions["schedule_observation"].append(observation)
            start = timestamp(game["scheduled_start"]) if game["scheduled_start"] else None
            if game["state"] == "completed" and (date.fromisoformat(game["official_date"]) > now.date()
                                                  or (start and start > now)):
                raise ValueError("Cannot record a future game as a completed outcome")
            key = game["game_id"], observation["event_id"], identity["artifact_sha256"]
            if (not results_only and game["state"] == "upcoming" and start and start > now
                    and game["game_id"] not in closed and key not in forecasts):
                additions["forecast"].append(event("forecast", {
                    **common, **identity, "observation_id": observation["event_id"],
                    "issued_at": now.isoformat(), "forecast_type": "preseason_prior",
                    "home_win_probability": probabilities[game["home_team_id"], game["away_team_id"]],
                    "model_version": artifact["model_version"], "input_season": 2026, "target_season": 2027,
                    "input_cutoff_at": None, "source_fetched_at": artifact["source_fetched_at"],
                    "input_snapshot_sha256": artifact["source_sha256"],
                }))
            if game["state"] == "completed":
                old = outcomes.get(game["game_id"])
                if old is None or any(old[k] != game[k] for k in ("home_score", "away_score", "home_team_id", "away_team_id")):
                    home, away = game["home_score"], game["away_score"]
                    additions["outcome"].append(event("outcome", {
                        **common, "observation_id": observation["event_id"], "observed_at": now.isoformat(),
                        "home_score": home, "away_score": away, "home_win": None if home == away else int(home > away),
                    }))
        snapshot = cache_dir / f"{source_hash}.json"
        if not snapshot.exists():
            snapshot.write_bytes(content)
        elif snapshot.read_bytes() != content:
            raise ValueError("Cached schedule snapshot integrity failure")
        for kind in ("schedule_observation", "forecast", "outcome"):
            with (output_dir / LEDGERS[kind]).open("ab") as ledger:
                ledger.write(b"".join(encoded(row) + b"\n" for row in additions[kind]))
                ledger.flush()
                os.fsync(ledger.fileno())
        return {"added": {kind: len(rows) for kind, rows in additions.items()},
                "ledger_sha256": {name: digest((output_dir / name).read_bytes()) for name in LEDGERS.values()},
                "recorded_at": now.isoformat(), "artifact_sha256": identity["artifact_sha256"],
                "publication_verified": False}


def capture(selected_date):
    artifact, identity = load_artifact()
    # Validate the date before making the single selected-date request.
    schedule_games({"totalGames": 0, "dates": []}, selected_date)
    url = ("https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R"
           f"&date={selected_date}&hydrate=probablePitcher")
    request = urllib.request.Request(url, headers={"User-Agent": "MLBPredictor/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        content = response.read(2_000_001)
    if len(content) > 2_000_000:
        raise ValueError("Unexpected selected-date response size")
    return record_snapshot(content, selected_date, artifact, identity, datetime.now(timezone.utc).isoformat())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("date", help="Selected regular-season date in 2027")
    args = parser.parse_args()
    print(json.dumps(capture(args.date), indent=2))
