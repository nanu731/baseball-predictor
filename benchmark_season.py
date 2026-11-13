"""Isolated synthetic season benchmark. Never publishes, pushes, fits, or calls MLB."""
import argparse
from contextlib import ExitStack
from datetime import date, datetime, timedelta, timezone
import io
import json
import math
import os
from pathlib import Path
import platform
import resource
import shutil
import signal
import subprocess
import sys
import tarfile
import time
from unittest.mock import patch

from capture_forecasts import ROOT, digest, encoded, read_ledger

MARKER = "SYNTHETIC_BENCHMARK.json"
START = date(2027, 4, 1)


def write(path, value):
    path.write_bytes(encoded(value) + b"\n")


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.DEVNULL)


def marker(root):
    value = json.loads((root / MARKER).read_bytes())
    if value.get("synthetic_only") is not True or Path(value["fixture_root"]).resolve() != root.resolve():
        raise ValueError("Refusing an unmarked or moved fixture root")
    return value


def clocks(root):
    """Only clocks and cached HTTP input are substituted; validators run unchanged."""
    moment = datetime.fromisoformat(marker(root)["benchmark_at"])
    class SyntheticClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return moment.astimezone(tz or timezone.utc)
    stack = ExitStack()
    for module in ("train_reset", "capture_shadow"):
        stack.enter_context(patch(module + ".datetime", SyntheticClock))
    return stack


def prepare(root, days):
    started = time.perf_counter()
    root = root.resolve()
    if root.exists() or root == ROOT or ROOT in root.parents or not 1 <= days <= 162:
        raise ValueError("Use a new isolated directory and 1–162 synthetic game dates")
    source = git(ROOT, "rev-parse", "HEAD").decode().strip()
    subprocess.run(["git", "clone", "--shared", "--no-checkout", "--quiet", str(ROOT), str(root)], check=True)
    excluded = {"data", "cache", "prospective_lock.json", "prospective_evaluation.json", "publication_receipts.jsonl",
                "forecast_ledger.jsonl", "t1_forecast_ledger.jsonl", "game_observations.jsonl", "outcome_ledger.jsonl",
                "operation_status.json", "operation_journal.jsonl", "t1_capture_status.json"}
    with tarfile.open(fileobj=io.BytesIO(git(ROOT, "archive", source))) as archive:
        archive.extractall(root, members=[m for m in archive.getmembers() if m.name.split("/", 1)[0] not in excluded])
    shutil.copyfile(Path(__file__), root / "benchmark_season.py")
    (root / "data").mkdir()
    for name in ("preseason_team_totals.csv", "preseason_manifest.json"):
        shutil.copyfile(ROOT / "data" / name, root / "data" / name)
    for name in ("forecast_ledger.jsonl", "t1_forecast_ledger.jsonl", "game_observations.jsonl", "outcome_ledger.jsonl",
                 "publication_receipts.jsonl", "operation_journal.jsonl"):
        (root / name).write_bytes(b"")
    target = START + timedelta(days=days)
    write(root / MARKER, {"synthetic_only": True, "fixture_root": str(root), "source_commit": source,
                         "game_dates": days, "base_games": days * 15,
                         "benchmark_script_sha256": digest(Path(__file__).read_bytes()),
                         "benchmark_at": target.isoformat() + "T16:00:00+00:00",
                         "no_publish": True, "no_network": True})
    (root / "synthetic-clock.cjs").write_text(
        "const RealDate=Date;const fixed=RealDate.parse(" + json.dumps(target.isoformat() + "T16:00:00Z") + ");"
        "global.Date=class extends RealDate{constructor(...args){super(...(args.length?args:[fixed]));}static now(){return fixed;}};\n")
    env = environment(root)
    subprocess.run([sys.executable, str(root / "benchmark_season.py"), "populate", str(root)], cwd=root, env=env, check=True)
    info = marker(root)
    info["prepare_seconds"] = time.perf_counter() - started
    write(root / MARKER, info)
    print(json.dumps({"fixture": str(root), "base_games": days * 15, "synthetic_only": True}, indent=2))


def environment(root):
    env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1",
           "NODE_OPTIONS": "--require=" + str(root / "synthetic-clock.cjs")}
    env.pop("MLB_HISTORY_REPOSITORY", None)
    env.pop("MLB_SOURCE_COMMIT", None)
    return env


def add_refresh_witnesses(root):
    """Stress scheduled witness volume without rewriting historical forecast proofs."""
    from capture_forecasts import event
    from capture_shadow import append_rows, complete_day_batch, source_url
    from operate import collection_dates

    info = marker(root)
    cutoff = datetime.fromisoformat(info["benchmark_at"])
    path = root / "cache/t1/day_witnesses.jsonl"
    original = path.read_bytes()
    witnesses = read_ledger(path, "verified_day")
    sources = {row["batch"]["official_date"]: row["batch"]["source_sha256"] for row in witnesses}
    forecasts = read_ledger(root / "t1_forecast_ledger.jsonl", "forecast")
    observed = max(datetime.fromisoformat(row[key]) for rows, key in
                   ((witnesses, "recorded_at"), (forecasts, "issued_at")) for row in rows)
    visits, added = {}, []
    day = date(2027, 1, 2)
    attempts = 0
    while day <= cutoff.date():
        for hour in ([12] if day < date(2027, 3, 24) else [0, 6, 12, 18]):
            moment = datetime(day.year, day.month, day.day, hour, 17, tzinfo=timezone.utc)
            if moment >= cutoff:
                continue
            selected, _ = collection_dates(moment, visits.values())
            attempts += 1
            for selected_day in selected:
                visits[selected_day] = {"recorded_at": moment.isoformat(),
                                        "batch": {"official_date": selected_day, "batch_complete": True}}
                observed += timedelta(microseconds=1)
                if observed >= cutoff:
                    raise ValueError("Refresh stress timestamps must precede measured capture")
                raw = (root / "cache/t1" / (sources[selected_day] + ".json")).read_bytes()
                batch = complete_day_batch(raw, selected_day, observed.isoformat())
                added.append(event("verified_day", {"recorded_at": batch["observed_at"],
                    "source_url": source_url(selected_day), "batch_sha256": digest(encoded(batch)), "batch": batch}))
        day += timedelta(days=1)
    append_rows(path, added)
    assert path.read_bytes().startswith(original)
    info["witness_stress"] = {
        "mode": "cadence-derived volume; compressed refresh timestamps, not chronological operator simulation",
        "planned_attempts": attempts, "base_witness_count": len(witnesses), "additional_refresh_count": len(added),
        "total_witness_count": len(witnesses) + len(added), "witness_bytes": path.stat().st_size,
        "original_prefix_sha256": digest(original), "original_forecasts_sha256": digest((root / "t1_forecast_ledger.jsonl").read_bytes()),
        "refresh_observed_through": observed.isoformat()}
    write(root / MARKER, info)


def populate(root):
    from capture_forecasts import event, record_snapshot
    from capture_shadow import append_rows, load_shadow, shadow_events, save_day
    from capture_forecasts import load_artifact
    from fetch_data import MLB_TEAM_IDS
    from train_reset import advance_verified_date
    from test_capture_shadow import fixture, source

    info = marker(root)
    artifact, state, identity = load_shadow(root)
    p0, p0_identity = load_artifact(root)
    cache = root / "cache/t1"
    cache.mkdir(parents=True)
    ids, receipts, finals = [], [], {}
    teams = list(MLB_TEAM_IDS)
    current = date(2027, 1, 1)

    def receive(day):
        raw = source(day.isoformat(), *finals.get(day, []))
        at = (day + timedelta(days=1)).isoformat() + "T10:00:00Z"
        record_snapshot(raw, day.isoformat(), p0, p0_identity, at, root, root / "cache/forecasts", results_only=True)
        witness = save_day(raw, day.isoformat(), at, cache)
        ids.append(witness["event_id"])
        return advance_verified_date(state, witness["batch"], at)

    for index in range(info["game_dates"]):
        day = START + timedelta(days=index)
        while current < day:
            state = receive(current)
            current += timedelta(days=1)
        rotation = teams[index % 30:] + teams[:index % 30]
        games = []
        for pair in range(15):
            game = fixture(day.isoformat(), "Scheduled", "S", 1_000_000 + index * 15 + pair,
                           day.isoformat() + "T20:00:00Z")
            for side, team in (("home", rotation[pair]), ("away", rotation[29-pair])):
                game["teams"][side]["team"] = {"id": team, "name": "Synthetic " + MLB_TEAM_IDS[team]}
            games.append(game)
        for revision in range(2 if index % 20 == 0 else 1):
            if revision:
                games[0]["gameDate"] = day.isoformat() + "T21:00:00Z"
            raw = source(day.isoformat(), *games)
            at = day.isoformat() + ("T16:10:00Z" if revision else "T16:00:00Z")
            record_snapshot(raw, day.isoformat(), p0, p0_identity, at, root, root / "cache/forecasts")
            rows, _ = shadow_events(raw, day.isoformat(), artifact, identity, state, ids.copy(), at, root, cache,
                                    p0_artifact=p0, p0_identity=p0_identity)
            (cache / (digest(raw) + ".json")).write_bytes(raw)
            (cache / (digest(encoded(state)) + ".state.json")).write_bytes(encoded(state))
            append_rows(root / "t1_forecast_ledger.jsonl", rows)
            represented = rows + [row["paired_p0"] for row in rows]
            body = encoded({"synthetic_only": True, "forecasts": represented})
            asset_hash = digest(body)
            public = root / "cache/synthetic_public"
            public.mkdir(exist_ok=True)
            (public / (asset_hash + ".json")).write_bytes(body)
            receipts.append({"schema_version": 1, "kind": "verified_publication", "synthetic_only": True,
                "public_url": "https://mlbpredictions.happybuddha1008.workers.dev",
                "source_commit": info["source_commit"], "deployment_id": "00000000-0000-0000-0000-000000000000",
                "publication_time_basis": "verified_public_availability_upper_bound",
                "verified_at": day.isoformat() + ("T16:15:00Z" if revision else "T16:05:00Z"), "published_at": None,
                "artifact_sha256": p0_identity["artifact_sha256"],
                "ledger_sha256": {name: digest((root / name).read_bytes()) for name in
                                  ("forecast_ledger.jsonl", "game_observations.jsonl", "outcome_ledger.jsonl")},
                "public_assets_sha256": {"/api/t1-forecasts.json": asset_hash},
                "forecast_membership": [{"forecast_event_id": row["event_id"], "forecast_type": row["forecast_type"],
                    "artifact_sha256": row["artifact_sha256"], "issued_at": row["issued_at"],
                    "public_path": "/api/t1-forecasts.json", "public_sha256": asset_hash} for row in represented]})
        final = json.loads(json.dumps(games))
        for game in final:
            game["status"].update(detailedState="Final", codedGameState="F", abstractGameState="Final", statusCode="F")
            home, away = 2 + game["gamePk"] % 7, 1 + game["gamePk"] % 5
            game["teams"]["home"]["score"] = home + int(home == away)
            game["teams"]["away"]["score"] = away
        finals[day] = final
    target = START + timedelta(days=info["game_dates"])
    while current < target:
        state = receive(current)
        current += timedelta(days=1)
    (root / "publication_receipts.jsonl").write_bytes(b"".join(encoded(row) + b"\n" for row in receipts))
    count = len(read_ledger(root / "t1_forecast_ledger.jsonl", "forecast"))
    assert count == info["base_games"] + (info["game_dates"] + 19) // 20
    assert len(read_ledger(root / "forecast_ledger.jsonl", "forecast")) == count
    for receipt in receipts:
        content_hash = receipt["public_assets_sha256"]["/api/t1-forecasts.json"]
        content = (root / "cache/synthetic_public" / (content_hash + ".json")).read_bytes()
        assert digest(content) == content_hash
        assert {row["forecast_event_id"] for row in receipt["forecast_membership"]} == {
            row["event_id"] for row in json.loads(content)["forecasts"]}
    write(root / "t1_capture_status.json", {"schema_version": 1, "status": "recorded", "reason": "synthetic_benchmark_only",
        "capture_mode": "manual_selected_date", "checked_at": info["benchmark_at"], "attempted_date": target.isoformat(),
        "artifact_sha256": identity["artifact_sha256"], "model_version": artifact["model_version"],
        "processed_through_date": state["processed_through_date"], "recorded_shadow_forecasts": count,
        "publication_verified": False})
    next_games = [fixture(target.isoformat(), "Scheduled", "S", 2_000_000 + i, target.isoformat() + "T20:00:00Z") for i in range(15)]
    for i, game in enumerate(next_games):
        game["teams"]["home"]["team"]["id"], game["teams"]["away"]["team"]["id"] = teams[i], teams[29-i]
    (root / "next-source.json").write_bytes(source(target.isoformat(), *next_games))
    add_refresh_witnesses(root)
    print(json.dumps({"prepared_shadow_records": count, "prior_date_witnesses": len(ids), "synthetic_only": True}), flush=True)


def worker(root, stage):
    from capture_shadow import run, validate_shadow_archive
    from capture_forecasts import load_artifact, record_snapshot
    from evaluate_prospective import evaluate_root
    started = time.perf_counter()
    info = marker(root)
    if stage == "capture":
        raw = (root / "next-source.json").read_bytes()
        p0, identity = load_artifact(root)
        record_snapshot(raw, info["benchmark_at"][:10], p0, identity, info["benchmark_at"], root, root / "cache/forecasts")
        with patch("capture_shadow.fetch_day", return_value=raw):
            detail = run("issue", info["benchmark_at"][:10], root)
        if detail["status"] != "recorded":
            raise ValueError("Synthetic capture did not create valid new records")
    elif stage == "validate":
        detail = validate_shadow_archive(root)
        assert detail["validated_forecasts"] == len(read_ledger(root / "t1_forecast_ledger.jsonl", "forecast"))
    elif stage == "evaluate":
        detail = evaluate_root(root, info["benchmark_at"], include_primary=False)
        write(root / "prospective_evaluation.json", detail)
        detail = detail["archive"]
    else:
        import build_static
        build_static.ROOT = root
        try:
            output = build_static.build(root / ("benchmark_" + stage))
        except subprocess.CalledProcessError as error:
            print(error.stderr, file=sys.stderr)
            raise
        archive = json.loads((output / "api/t1-forecasts.json").read_bytes())
        count = len(read_ledger(root / "t1_forecast_ledger.jsonl", "forecast"))
        assert len(archive["forecasts"]) == count and count >= info["base_games"]
        detail = {"public_bytes": sum(p.stat().st_size for p in output.rglob("*") if p.is_file()),
                  "validated_forecasts": count, "archive_validation": "build_static.public_shadow"}
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)
    print(json.dumps({"stage": stage, "status": "passed", "wall_seconds": time.perf_counter()-started,
                      "peak_process_rss_bytes": rss, "detail": detail}), flush=True)


def measure(root, seconds):
    import operate
    info = marker(root)
    intent = operate.append_event("publication_intent", root, source_commit=info["source_commit"], synthetic_only=True)
    started = time.perf_counter()
    report = {"synthetic_only": True, "source_commit": info["source_commit"], "hardware": platform.platform(),
              "prepare_seconds": info.get("prepare_seconds"),
              "witness_stress": info.get("witness_stress"),
              "benchmark_script_sha256": info.get("benchmark_script_sha256"),
              "python": sys.version, "validators_mocked": False, "injected": ["clock", "cached HTTP response"],
              "budget_seconds": seconds, "stages": [], "primary_checkpoint_and_network_publish_measured": False}
    report["scope"] = "capture, evaluator, three independent exports; excludes Git extraction and operator reconciliation"
    required = ("capture", "evaluate", "export", "export_repeat_2", "export_repeat_3")
    report["independent_export_processes"] = 3
    for stage in required:
        remaining = seconds - (time.perf_counter()-started)
        log = root / ("benchmark_" + stage + ".log")
        phase = time.perf_counter()
        with log.open("w") as output:
            process = subprocess.Popen([sys.executable, str(root / "benchmark_season.py"), "worker", str(root), "--stage", stage],
                                       cwd=root, env=environment(root), stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                process.wait(timeout=max(.001, remaining))
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGTERM)
                process.wait()
                report["stages"].append({"stage": stage, "status": "timeout", "wall_seconds": time.perf_counter()-phase})
                print(log.read_text()[-12000:], file=sys.stderr)
                break
        if process.returncode:
            print(log.read_text()[-12000:], file=sys.stderr)
            report["stages"].append({"stage": stage, "status": "failed", "log": log.name,
                                      "wall_seconds": time.perf_counter()-phase})
            break
        row = json.loads(log.read_text().splitlines()[-1])
        row["worker_compute_seconds"] = row["wall_seconds"]
        row["wall_seconds"] = time.perf_counter() - phase
        report["stages"].append(row)
    report["wall_seconds"] = time.perf_counter()-started
    report["pending_intent_retained"] = operate.pending_intent(root)["event_id"] == intent["event_id"]
    report["bytes"] = {name: (root / name).stat().st_size for name in
                       ("forecast_ledger.jsonl", "t1_forecast_ledger.jsonl", "game_observations.jsonl", "outcome_ledger.jsonl")}
    report["base_games"] = info["base_games"]
    stages = {row["stage"]: row for row in report["stages"]}
    if all(stages.get(name, {}).get("status") == "passed" for name in required):
        transaction = sum(stages[name]["wall_seconds"] for name in required)
        attempts = (date(2027,3,24)-date(2027,1,2)).days + 4*((date(2027,10,4)-date(2027,3,24)).days+1)
        report.update(transaction_compute_seconds=transaction, configured_attempts=attempts,
                      projected_compute_minutes=transaction/60*attempts,
                      projected_rounded_compute_job_minutes=math.ceil(transaction/60)*attempts)
    report["projection_excludes"] = ["tool installation", "checkout/push", "Git source extraction", "operator reconciliation",
                                     "network fetch", "publication", "checkpoint bootstrap"]
    write(root / "benchmark_report.json", report)
    print(json.dumps(report, indent=2))
    if len(stages) != len(required) or any(row["status"] != "passed" for row in stages.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "populate", "measure", "worker"])
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--days", type=int, default=160)
    parser.add_argument("--seconds", type=float, default=540)
    parser.add_argument("--stage", choices=["capture", "validate", "evaluate", "export", "export_repeat_2", "export_repeat_3"])
    args = parser.parse_args()
    root = args.fixture.resolve()
    if args.action == "prepare":
        prepare(root, args.days)
    else:
        marker(root)
        os.chdir(root)
        with clocks(root):
            if args.action == "populate": populate(root)
            elif args.action == "worker": worker(root, args.stage)
            else: measure(root, args.seconds)
