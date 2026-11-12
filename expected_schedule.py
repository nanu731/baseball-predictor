"""Read-only expected-game coverage from archived selected-date source snapshots."""
import json
from pathlib import Path
import re
from datetime import date
from urllib.parse import parse_qs, urlparse

from capture_forecasts import ROOT, digest, encoded, read_ledger, schedule_games, timestamp


def expected_schedule_manifest(root=ROOT, as_of=None):
    if as_of is None:
        raise ValueError("An explicit timezone-aware evaluation cutoff is required")
    root, cutoff = Path(root), timestamp(as_of)
    references = []
    for name, kind in (("game_observations.jsonl", "schedule_observation"),
                       ("outcome_ledger.jsonl", "outcome"), ("t1_forecast_ledger.jsonl", "forecast")):
        for row in read_ledger(root / name, kind):
            references.append((row["source_url"], row["schedule_sha256"], row["recorded_at"], None))
    for row in read_ledger(root / "cache/t1/day_witnesses.jsonl", "verified_day"):
        batch = row["batch"]
        if row["batch_sha256"] != digest(encoded(batch)) or batch["observed_at"] != row["recorded_at"]:
            raise ValueError("Date witness identity mismatch")
        references.append((row["source_url"], batch["source_sha256"], row["recorded_at"], batch))
    sources = {}
    for url, source_hash, observed, witness in references:
        if timestamp(observed) > cutoff:
            continue
        query = parse_qs(urlparse(url).query)
        requested = query.get("date", [None])[0]
        expected_url = ("https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R"
                        f"&date={requested}&hydrate=probablePitcher")
        if url != expected_url or not re.fullmatch(r"[a-f0-9]{64}", source_hash):
            raise ValueError("Invalid archived source identity")
        key = (requested, timestamp(observed), source_hash)
        if key in sources and witness is None:
            continue
        candidates = [root / "cache/forecasts" / (source_hash + ".json"),
                      root / "cache/t1" / (source_hash + ".json")]
        raw = next((path for path in candidates if path.exists()), None)
        if raw is None or digest(raw.read_bytes()) != source_hash:
            raise ValueError("Archived schedule source unavailable or checksum mismatch")
        payload = json.loads(raw.read_bytes())
        games = schedule_games(payload, requested, allow_resumed=True)
        raw_games = {game["gamePk"]: game for day in payload["dates"] for game in day["games"]}
        ids = [str(game["game_id"]) for game in games]
        complete = False
        if witness is not None:
            if date.fromisoformat(requested) >= timestamp(observed).date():
                raise ValueError("Date witness cannot certify a current or future date")
            listed = [row["game_id"] for row in witness["completed_games"] + witness["excluded_games"]]
            if (witness["official_date"] != requested or witness["source_total_games"] != payload["totalGames"]
                    or set(witness["expected_game_ids"]) != set(ids)):
                raise ValueError("Date witness differs from the archived expected-game identities")
            complete = witness["batch_complete"] is True and witness["unknown_ids"] == []
            if complete and (len(listed) != len(set(listed)) or set(listed) != set(ids)
                             or any(game["state"] not in {"completed", "cancelled", "postponed", "suspended"}
                                    for game in games)):
                raise ValueError("Complete-day witness contains unresolved or missing source games")
        rows = [{**game, "game_id": str(game["game_id"]), "source_sha256": source_hash,
                 "schedule_sha256": source_hash, "recorded_at": observed, "observed_at": observed,
                 "requested_date": requested,
                 "resumed": any(raw_games[game["game_id"]].get(k) for k in ("resumeDate", "resumedFrom", "resumedFromDate"))}
                for game in games]
        sources[key] = (rows, {"source_sha256": source_hash, "observed_at": observed,
                              "requested_date": requested, "source_total_games": payload["totalGames"],
                              "expected_game_ids": ids, "complete_result_date": complete})
    latest, latest_dates = {}, {}
    snapshots = [snapshot for _, snapshot in sorted(sources.values(), key=lambda item: timestamp(item[1]["observed_at"]))]
    # Source observation time orders revisions across dates after postponement/rescheduling.
    for games, snapshot in sorted(sources.values(), key=lambda item: timestamp(item[1]["observed_at"])):
        latest_dates[snapshot["requested_date"]] = snapshot
        for game in games:
            prior = latest.get(game["game_id"])
            if prior and timestamp(prior["observed_at"]) == timestamp(game["observed_at"]) and any(
                    prior[key] != game[key] for key in ("official_date", "scheduled_start", "home_team_id", "away_team_id", "state")):
                raise ValueError("Ambiguous simultaneous schedule revisions")
            if prior:
                game["resumed"] = game["resumed"] or prior["resumed"]
            latest[game["game_id"]] = game
    for game in latest.values():
        game["missing_from_latest_snapshot"] = game["game_id"] not in latest_dates[game["requested_date"]]["expected_game_ids"]
    return {"schema_version": 1, "coverage_scope": "selected_observed_dates", "as_of": cutoff.isoformat(),
            "covered_dates": sorted(latest_dates),
            "complete_result_dates": sorted(day for day, snapshot in latest_dates.items() if snapshot["complete_result_date"]),
            "source_snapshots": snapshots, "expected_games": sorted(latest.values(), key=lambda game: game["game_id"])}
