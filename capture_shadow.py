"""Manual verified-day collection and guarded experimental T1 shadow issuance."""

import argparse
import copy
import fcntl
import json
import os
from pathlib import Path
import subprocess
import urllib.request
from datetime import date, datetime, timedelta, timezone

from capture_forecasts import (GAME_KEYS, ROOT, artifact_probabilities, digest, encoded, event, load_artifact,
                               read_ledger, record_snapshot, schedule_games, timestamp)
from fetch_data import atomic_write
from train_preseason import load_totals
from train_reset import advance_verified_date, initialize_state, score_state

T1_LEDGER = "t1_forecast_ledger.jsonl"


def source_url(day):
    return ("https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R"
            f"&date={day}&hydrate=probablePitcher")


def fetch_day(day):
    schedule_games({"dates": []}, day)
    request = urllib.request.Request(source_url(day), headers={"User-Agent": "MLBPredictor/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        content = response.read(2_000_001)
    if len(content) > 2_000_000:
        raise ValueError("Unexpected selected-date response size")
    return content


def complete_day_batch(content, day, observed_at):
    observed = timestamp(observed_at)
    if date.fromisoformat(day) >= observed.date():
        raise ValueError("A complete-day witness requires a strictly earlier calendar date")
    payload = json.loads(content)
    games = schedule_games(payload, day, allow_resumed=True)
    total = payload.get("totalGames")
    raw_games = [game for entry in payload["dates"] for game in entry["games"]]
    if type(total) is not int or total < 0 or total != len(raw_games) or total != len(games):
        raise ValueError("Source totalGames must explicitly reconcile with all unique returned game IDs")
    raw_by_id = {game["gamePk"]: game for game in raw_games}
    completed, excluded, unknown = [], [], []
    for game in games:
        gid, raw = str(game["game_id"]), raw_by_id[game["game_id"]]
        resumed = any(raw.get(k) for k in ("resumeDate", "resumedFrom", "resumedFromDate"))
        reason = "suspended" if resumed else game["state"] if game["state"] in {"cancelled", "postponed", "suspended"} else None
        if game["coded_game_state"] in {"Q", "R"}:
            reason = "forfeit"
        if game["state"] == "completed" and not reason:
            if game["scheduled_start"] and timestamp(game["scheduled_start"]) > observed:
                raise ValueError("A completed outcome cannot precede its scheduled start")
            if raw.get("isTie") or game["home_score"] == game["away_score"]:
                reason = "tie"
            else:
                completed.append({"game_id": gid, "season": 2027, "official_date": game["official_date"],
                    "home_team_id": game["home_team_id"], "away_team_id": game["away_team_id"],
                    "home_score": game["home_score"], "away_score": game["away_score"],
                    "home_win": int(game["home_score"] > game["away_score"]), "observed_at": observed.isoformat()})
        elif not reason:
            unknown.append(gid)
        if reason:
            excluded.append({"game_id": gid, "reason": reason})
    return {"official_date": day, "observed_at": observed.isoformat(), "source_sha256": digest(content),
            "source_total_games": total, "expected_game_ids": [str(game["game_id"]) for game in games],
            "completed_games": completed, "excluded_games": excluded, "unknown_ids": unknown,
            "batch_complete": not unknown}


def append_rows(path, rows):
    with path.open("ab") as output:
        output.write(b"".join(encoded(row) + b"\n" for row in rows))
        output.flush()
        os.fsync(output.fileno())


def save_day(content, day, observed_at, cache):
    batch = complete_day_batch(content, day, observed_at)
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    raw = cache / (batch["source_sha256"] + ".json")
    if raw.exists() and raw.read_bytes() != content:
        raise ValueError("Archived source digest mismatch")
    if not raw.exists():
        raw.write_bytes(content)
    path = cache / "day_witnesses.jsonl"
    read_ledger(path, "verified_day")
    witness = event("verified_day", {"recorded_at": batch["observed_at"], "source_url": source_url(day),
                    "batch_sha256": digest(encoded(batch)), "batch": batch})
    append_rows(path, [witness])
    return witness


def verified_state(initial, target_date, cutoff, cache):
    cache = Path(cache)
    latest = {}
    for witness in read_ledger(cache / "day_witnesses.jsonl", "verified_day"):
        batch = witness["batch"]
        day = batch["official_date"]
        if day >= target_date:
            continue
        if timestamp(witness["recorded_at"]) > timestamp(cutoff):
            raise ValueError("Date witness observed after actual issuance cutoff")
        raw = (cache / (batch["source_sha256"] + ".json")).read_bytes()
        if digest(raw) != batch["source_sha256"] or witness["source_url"] != source_url(day):
            raise ValueError("Date source identity or archived checksum mismatch")
        rebuilt = complete_day_batch(raw, day, witness["recorded_at"])
        if encoded(rebuilt) != encoded(batch) or digest(encoded(batch)) != witness["batch_sha256"]:
            raise ValueError("Date witness disagrees with its actual archived source")
        latest[day] = witness
    state, used = copy.deepcopy(initial), []
    current = date(state["season"], 1, 1)
    while current < date.fromisoformat(target_date):
        day = current.isoformat()
        if day not in latest:
            raise ValueError(f"Missing verified complete-day witness: {day}")
        witness = latest[day]
        state = advance_verified_date(state, witness["batch"], cutoff)
        used.append(witness["event_id"])
        current += timedelta(days=1)
    return state, used


def load_shadow(root=ROOT):
    content = (root / "reset_artifact.json").read_bytes()
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", "reset_artifact.json"], cwd=root, text=True).strip()
    if subprocess.check_output(["git", "show", f"{commit}:reset_artifact.json"], cwd=root) != content:
        raise ValueError("T1 artifact differs from its committed version")
    artifact = json.loads(content)
    if artifact["status"] != "experimental_shadow_initialization_only" or artifact["target_season"] != 2027:
        raise ValueError("Expected the locked experimental 2027 T1 artifact")
    if digest((root / "train_reset.py").read_bytes()) != artifact["runtime_source_sha256"]:
        raise ValueError("T1 runtime differs from its artifact lineage")
    totals, _ = load_totals()
    if digest((root / "data/preseason_team_totals.csv").read_bytes()) != artifact["input_hashes"]["totals"]:
        raise ValueError("T1 previous-season summaries changed")
    initial = initialize_state(2027, totals)
    if encoded(initial) != encoded(artifact["initial_state"]):
        raise ValueError("T1 initialized state differs from the locked artifact")
    return artifact, initial, {"artifact_sha256": digest(content), "artifact_git_commit": commit,
                               "artifact_git_path": "reset_artifact.json"}


def shadow_events(content, day, artifact, identity, state, witness_ids, issued_at, root=ROOT, cache=None,
                  *, p0_artifact=None, p0_identity=None):
    cutoff = timestamp(issued_at)
    if date.fromisoformat(day) > cutoff.date():
        raise ValueError("Target official date is beyond the actual issuance horizon")
    games = schedule_games(json.loads(content), day)
    ledger = Path(root) / T1_LEDGER
    old = read_ledger(ledger, "forecast")
    if any(timestamp(row["issued_at"]) > cutoff for row in old):
        raise ValueError("Actual clock precedes a recorded shadow issue")
    if p0_artifact is None:
        p0_artifact, p0_identity = load_artifact(Path(root))
    p0_probabilities = artifact_probabilities(p0_artifact)
    if timestamp(p0_artifact["source_fetched_at"]) > cutoff:
        raise ValueError("P0 input snapshot was observed after issuance")
    rows, unavailable = [], []
    state_hash = digest(encoded(state))
    witness_path = Path(cache) / "day_witnesses.jsonl"
    witness_hash = digest(witness_path.read_bytes())
    for game in games:
        start = timestamp(game["scheduled_start"]) if game["scheduled_start"] else None
        intended = start - timedelta(minutes=60) if start else None
        if (game["state"] != "upcoming" or not intended or cutoff > intended
                or str(game["game_id"]) in state["seen_game_ids"]):
            unavailable.append({"game_id": game["game_id"], "reason": "status_start_or_deadline_unavailable"})
            continue
        if any(row["game_id"] == game["game_id"] and row["scheduled_start"] == game["scheduled_start"]
               and row["artifact_sha256"] == identity["artifact_sha256"] and row["state_sha256"] == state_hash for row in old):
            continue
        probability = score_state(state, artifact["model"], game["home_team_id"], game["away_team_id"], day)
        common = {**{key: game[key] for key in GAME_KEYS}, "recorded_at": cutoff.isoformat(),
                  "issued_at": cutoff.isoformat(), "intended_cutoff_at": intended.isoformat(),
                  "schedule_sha256": digest(content), "source_url": source_url(day)}
        paired_p0 = event("forecast", {**common, **p0_identity, "forecast_type": "preseason_prior",
            "home_win_probability": p0_probabilities[game["home_team_id"], game["away_team_id"]],
            "model_version": p0_artifact["model_version"], "input_season": 2026, "target_season": 2027,
            "input_cutoff_at": None, "source_fetched_at": p0_artifact["source_fetched_at"],
            "input_snapshot_sha256": p0_artifact["source_sha256"]})
        rows.append(event("forecast", {**common, **identity,
            "recorded_at": cutoff.isoformat(), "issued_at": cutoff.isoformat(), "forecast_type": "experimental_shadow_t1",
            "home_win_probability": probability, "model_version": artifact["model_version"],
            "input_season": 2026, "target_season": 2027, "input_cutoff_at": cutoff.isoformat(),
            "intended_cutoff_at": intended.isoformat(), "processed_through_date": state["processed_through_date"],
            "source_fetched_at": artifact["source_fetched_at"], "state_sha256": state_hash,
            "witness_ledger_sha256": witness_hash, "witness_ids": witness_ids,
            "schedule_sha256": digest(content), "source_url": source_url(day),
            "early_lead_minutes": (intended - cutoff).total_seconds() / 60,
            "paired_p0": paired_p0, "publication_verified": False}))
    return rows, unavailable


def run(action, day, root=ROOT):
    root, cache = Path(root), Path(root) / "cache/t1"
    cache.mkdir(parents=True, exist_ok=True)
    artifact, initial, identity = load_shadow(root)
    status = {"schema_version": 1, "capture_mode": "manual_selected_date", "forecast_type": "experimental_shadow_t1",
              "attempted_date": day, "checked_at": datetime.now(timezone.utc).isoformat(),
              "model_version": artifact["model_version"], "artifact_sha256": identity["artifact_sha256"],
              "processed_through_date": None, "publication_verified": False}
    with (cache / "capture.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        ledger = root / T1_LEDGER
        if not ledger.exists():
            ledger.touch()
        try:
            schedule_games({"dates": []}, day)
            if action == "collect-day":
                if date.fromisoformat(day) >= datetime.now(timezone.utc).date():
                    raise ValueError("Cannot collect a complete current/future calendar day")
                content = fetch_day(day)
                observed = datetime.now(timezone.utc).isoformat()
                batch = complete_day_batch(content, day, observed)
                p0, p0_identity = load_artifact(root)
                record_snapshot(content, day, p0, p0_identity, observed, root,
                                root / "cache/forecasts", results_only=True)
                witness = save_day(content, day, observed, cache)
                status.update(status="day_complete" if batch["batch_complete"] else "not_ready",
                              reason="complete_day_source_recorded" if batch["batch_complete"] else "unsettled_or_unknown_games",
                              source_sha256=batch["source_sha256"], witness_id=witness["event_id"])
            else:
                cutoff = datetime.now(timezone.utc).isoformat()
                if date.fromisoformat(day) > timestamp(cutoff).date():
                    raise ValueError("Target official date is beyond the actual issuance horizon; prior-day coverage is unavailable")
                state, witnesses = verified_state(initial, day, cutoff, cache)
                status["processed_through_date"] = state["processed_through_date"]
                content = fetch_day(day)
                cutoff = datetime.now(timezone.utc).isoformat()
                rows, unavailable = shadow_events(content, day, artifact, identity, state, witnesses, cutoff, root, cache)
                raw_path = cache / (digest(content) + ".json")
                if not raw_path.exists():
                    raw_path.write_bytes(content)
                state_path = cache / (digest(encoded(state)) + ".state.json")
                if not state_path.exists():
                    state_path.write_bytes(encoded(state))
                append_rows(ledger, rows)
                status.update(status="recorded" if rows else "not_ready" if unavailable else "unchanged",
                              reason="shadow_records_created" if rows else "no_new_eligible_shadow_records",
                              added=len(rows), unavailable_games=unavailable, ledger_sha256=digest(ledger.read_bytes()))
        except (ValueError, KeyError, OSError) as error:
            status.update(status="not_ready", reason=str(error) if isinstance(error, ValueError) else "Required source or local witness unavailable")
        status["checked_at"] = datetime.now(timezone.utc).isoformat()
        status["recorded_shadow_forecasts"] = len(read_ledger(ledger, "forecast"))
        atomic_write(root / "t1_capture_status.json", encoded(status) + b"\n")
    return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["collect-day", "issue"])
    parser.add_argument("date")
    args = parser.parse_args()
    result = run(args.action, args.date)
    print(json.dumps(result, indent=2))
    raise SystemExit(2 if result["status"] == "not_ready" else 0)
