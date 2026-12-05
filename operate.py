"""One private, serialized capture/publication transaction; never trains a model."""
import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parent
BRANCH = "codex/operations"
PUBLIC_URL = "https://mlbpredictions.happybuddha1008.workers.dev"
WRANGLER_VERSION = "4.158.0"
STATE_FILES = (
    "forecast_ledger.jsonl", "game_observations.jsonl", "outcome_ledger.jsonl",
    "t1_forecast_ledger.jsonl", "t1_capture_status.json", "prospective_evaluation.json",
    "publication_receipts.jsonl", "operation_journal.jsonl", "operation_status.json",
    "season_calendar_witnesses.jsonl", "cache/prospective/primary_checkpoint.json",
    "correction_reconciliation.json", "markets_status.json",
)


def now():
    return datetime.now(timezone.utc)


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def git(*arguments, root=ROOT):
    return subprocess.check_output(["git", *arguments], cwd=root, text=True).strip()


def files_hashes(folder):
    return {"/" + str(path.relative_to(folder)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(Path(folder).rglob("*")) if path.is_file()}


def append_event(kind, root=ROOT, **fields):
    row = {"schema_version": 1, "kind": kind, "recorded_at": now().isoformat(), **fields}
    row["event_id"] = hashlib.sha256(encoded(row)).hexdigest()
    with (Path(root) / "operation_journal.jsonl").open("ab") as handle:
        handle.write(encoded(row) + b"\n")
        handle.flush()
        os.fsync(handle.fileno())
    return row


def pending_intent(root=ROOT):
    path = Path(root) / "operation_journal.jsonl"
    pending = {}
    for line in path.read_text().splitlines() if path.exists() else []:
        row = json.loads(line)
        content = {key: value for key, value in row.items() if key != "event_id"}
        if row["event_id"] != hashlib.sha256(encoded(content)).hexdigest():
            raise ValueError("Operation journal identity mismatch")
        if row["kind"] == "publication_intent":
            pending[row["event_id"]] = row
        elif row["kind"] == "publication_verified":
            if row["intent_id"] not in pending:
                raise ValueError("Publication completion has no pending intent")
            del pending[row["intent_id"]]
    if len(pending) > 1:
        raise ValueError("Multiple unresolved publication intents require reconciliation")
    return next(iter(pending.values()), None)


def state_paths(root=ROOT):
    root = Path(root)
    paths = [name for name in STATE_FILES if (root / name).exists()]
    for folder in ("cache/forecasts", "cache/t1", "cache/season_calendar"):
        for path in sorted((root / folder).glob("*")):
            if path.is_file() and (re.fullmatch(r"[a-f0-9]{64}(?:\.state)?\.json", path.name)
                                   or folder == "cache/t1" and path.name == "day_witnesses.jsonl"):
                paths.append(str(path.relative_to(root)))
    paths.extend(str(path.relative_to(root)) for path in sorted((root / "cache/picks").glob("????-??-??.json"))
                 if re.fullmatch(r"2027-\d{2}-\d{2}\.json", path.name))
    market_cache = root / "cache/markets"
    paths.extend(str(path.relative_to(root)) for path in (
        market_cache / "attempts.jsonl", market_cache / "snapshots.jsonl") if path.is_file())
    paths.extend(str(path.relative_to(root)) for path in sorted(market_cache.glob("*.json"))
                 if re.fullmatch(r"[a-f0-9]{64}\.json", path.name))
    paths.extend(str(path.relative_to(root)) for path in sorted((root / "cache/paper").glob("*.json"))
                 if re.fullmatch(r"[a-f0-9]{64}\.(?:snapshot|settlement)\.json", path.name))
    return paths


def commit_state(message, root=ROOT):
    paths = state_paths(root)
    if paths:
        git("add", "-f", "--", *paths, root=root)
    if git("diff", "--cached", "--name-only", root=root):
        git("commit", "-m", message, root=root)
    # A non-fast-forward or unavailable remote blocks the next external action.
    git("push", "origin", f"HEAD:refs/heads/{BRANCH}", root=root)
    return git("rev-parse", "HEAD", root=root)


def require_private_writer(root=ROOT):
    if os.environ.get("MLB_ZERO_SPEND_VERIFIED") != "true":
        raise ValueError("A verified blocking $0 budget is required; no paid fallback")
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("An explicit GitHub repository identity is required")
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise ValueError("Repository-scoped GitHub authentication is required")
    request = urllib.request.Request(f"https://api.github.com/repos/{repository}", headers={
        "Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "MLBPredictorOperator/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        metadata = json.load(response)
    if metadata.get("private") is not True or metadata.get("full_name", "").lower() != repository.lower():
        raise ValueError("Operational witnesses may only be retained in the verified private repository")
    remote = git("remote", "get-url", "origin", root=root)
    if remote.removesuffix(".git").lower() != ("https://github.com/" + repository).lower():
        raise ValueError("State remote differs from the verified private repository")
    if git("branch", "--show-current", root=root) != BRANCH:
        raise ValueError("Use the dedicated operations branch; source work is never overwritten")
    if git("status", "--porcelain", root=root):
        raise ValueError("Uncommitted work must be reconciled before operation")
    git("fetch", "origin", BRANCH, root=root)
    if git("rev-parse", "HEAD", root=root) != git("rev-parse", f"origin/{BRANCH}", root=root):
        raise ValueError("Local and durable state differ; do not discard or force-push either history")


def operating_window(moment):
    return date(2027, 1, 2) <= moment.date() <= date(2027, 10, 4)


def collection_open():
    return now().date() < date(2027, 10, 4)


def collection_dates(moment, witnesses, attempts=(), season_end=None):
    """Share bounded collection between recent games, missing dates and older corrections."""
    yesterday = moment.date() - timedelta(days=1)
    end = min(yesterday, date.fromisoformat(season_end)) if season_end else yesterday
    latest, visited = {}, {}
    for row in witnesses:
        day = row["batch"]["official_date"]
        latest[day] = row["batch"]
        observed = datetime.fromisoformat(row["recorded_at"])
        visited[day] = max(visited.get(day, observed), observed)
    for row in attempts:
        if row["kind"] == "collect_day_attempt":
            attempted = datetime.fromisoformat(row["recorded_at"])
            visited[row["date"]] = max(visited.get(row["date"], attempted), attempted)
    start = date(2027, 1, 1)
    days = [(start + timedelta(days=i)).isoformat() for i in range((end-start).days + 1)]
    order = lambda day: (visited.get(day, datetime.min.replace(tzinfo=timezone.utc)), day)
    missing = sorted((day for day in days if latest.get(day, {}).get("batch_complete") is not True), key=order)
    selected = [yesterday.isoformat()] if yesterday.isoformat() in days else []
    next_missing = next((day for day in missing if day not in selected), None)
    if next_missing:
        selected.append(next_missing)
    # shortcut: bounded polling can miss corrections after the last successful visit.
    selected.extend(day for day in sorted(days, key=order) if day not in selected)
    selected = selected[:7]
    return selected, len(missing)


def collect(root=ROOT):
    from capture_forecasts import capture, read_ledger
    from capture_shadow import run
    from season_calendar import capture_calendar, calendar_as_of

    moment = now()
    if not operating_window(moment):
        return {"status": "outside_operating_window", "attempted_at": moment.isoformat()}
    if moment.date() == date(2027, 10, 4):
        return {"status": "checkpoint_only", "attempted_at": moment.isoformat()}
    attempts = []
    try:
        if collection_open():
            capture_calendar(root)
            attempts.append({"action": "calendar", "status": "observed"})
    except (ValueError, OSError):
        attempts.append({"action": "calendar", "status": "source_unavailable"})
    calendar = calendar_as_of(root, now().isoformat())
    pending_intent(root)
    journal = Path(root) / "operation_journal.jsonl"
    history = [json.loads(line) for line in journal.read_text().splitlines()] if journal.exists() else []
    season_end = calendar["witness"]["regular_season_end"] if calendar["status"] == "verified" else None
    days, backlog = collection_dates(moment, read_ledger(Path(root) / "cache/t1/day_witnesses.jsonl", "verified_day"),
                                     history, season_end)
    for day in days:
        if not collection_open():
            break
        intent = append_event("collect_day_attempt", root, date=day)
        result = run("collect-day", day, root)
        append_event("collect_day_result", root, date=day, attempt_id=intent["event_id"], result=result)
        attempts.append({"action": "collect_day", "date": day, "status": result["status"]})
    if (calendar["status"] == "verified"
            and moment.date() <= date.fromisoformat(calendar["witness"]["regular_season_end"])):
        for day in ((moment.date() - timedelta(days=1)).isoformat(), moment.date().isoformat()):
            if not collection_open():
                break
            try:
                capture(day)
                attempts.append({"action": "capture_p0", "date": day, "status": "observed"})
            except (ValueError, OSError):
                attempts.append({"action": "capture_p0", "date": day, "status": "source_unavailable"})
            if not collection_open():
                break
            result = run("issue", day, root)
            attempts.append({"action": "capture_t1", "date": day, "status": result["status"]})
    if collection_open():
        try:
            from daily_picks import collect_daily_picks
            market_status = collect_daily_picks(root, now())
            attempts.append({"action": "daily_picks", "status": market_status["status"]})
        except (ImportError, ValueError, OSError, KeyError):
            attempts.append({"action": "daily_picks", "status": "source_unavailable"})
    status = {"schema_version": 1, "mode": "scheduled_attempt", "attempted_at": moment.isoformat(),
              "operating_window": ["2027-01-02", "2027-10-04"], "prior_date_backlog_before_attempt": backlog,
              "status": "partial" if any(a["status"] in ("not_ready", "source_unavailable", "unavailable") for a in attempts) else "observed",
              "attempts": attempts, "continuous_service_guaranteed": False}
    if not collection_open():
        # An in-flight response keeps its actual time and cannot enter the pre-cutoff snapshot.
        status["status"] = "checkpoint_only"
    (Path(root) / "operation_status.json").write_bytes(encoded(status) + b"\n")
    append_event("capture_attempt", root, summary=status)
    return status


def finalize_current(root=ROOT):
    from prospective_endpoint import finalize_checkpoint
    return finalize_checkpoint(root)


def evaluate_current(root=ROOT):
    from evaluate_prospective import evaluate_root
    result = evaluate_root(root)
    (Path(root) / "prospective_evaluation.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    write_reconciliation(root)


def reconciliation_report(root, as_of, evidence_commit, acknowledged_at=None):
    """Describe successful refreshes in a committed snapshot, never inferred from attempts."""
    from capture_forecasts import read_ledger, timestamp
    from capture_shadow import complete_day_batch, source_url
    from season_calendar import calendar_as_of
    root = Path(root)
    final = timestamp(as_of) >= timestamp("2027-10-04T00:00:00Z")
    calendar = calendar_as_of(root, as_of, require_final=final)
    durable = bool(acknowledged_at and timestamp(acknowledged_at) <= timestamp(as_of)
                   and timestamp(acknowledged_at) < timestamp("2027-10-04T00:00:00Z"))
    report = {"schema_version": 1, "evidence_commit": evidence_commit, "evidence_as_of": as_of,
              "window_start": "2027-09-20T00:00:00Z", "window_end": "2027-10-04T00:00:00Z",
              "durability_basis": "actual_successful_push_acknowledgment", "acknowledged_at": acknowledged_at,
              "durability_verified_by_cutoff": durable, "final_calendar_attested": calendar.get("final_date_attested", False),
              "status": "calendar_unavailable", "dates": [], "exhaustive_correction_discovery": False}
    if calendar["status"] != "verified":
        return report
    pending_intent(root)
    path = root / "operation_journal.jsonl"
    journal = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    latest, successful, attempts, failures = {}, {}, {}, {}
    for row in journal:
        if timestamp(row["recorded_at"]) > timestamp(as_of):
            continue
        if row["kind"] == "collect_day_attempt":
            attempts[row["date"]] = row["recorded_at"]
        elif row["kind"] == "collect_day_result" and row["result"]["status"] != "day_complete":
            failures[row["date"]] = failures.get(row["date"], 0) + 1
    for witness in read_ledger(root / "cache/t1/day_witnesses.jsonl", "verified_day"):
        if timestamp(witness["recorded_at"]) > timestamp(as_of):
            continue
        batch = witness["batch"]
        day = batch["official_date"]
        raw = (root / "cache/t1" / (batch["source_sha256"] + ".json")).read_bytes()
        rebuilt = complete_day_batch(raw, day, witness["recorded_at"])
        if (witness["source_url"] != source_url(day) or encoded(rebuilt) != encoded(batch)
                or hashlib.sha256(encoded(batch)).hexdigest() != witness["batch_sha256"]):
            raise ValueError("Reconciliation witness differs from its archived source")
        latest[day] = witness
        if batch["batch_complete"]:
            successful[day] = witness
    end = date.fromisoformat(calendar["witness"]["regular_season_end"])
    start = date(2027, 1, 1)
    for i in range((end-start).days + 1):
        day = (start + timedelta(days=i)).isoformat()
        success, last = successful.get(day), latest.get(day)
        refreshed = bool(success and timestamp(report["window_start"]) <= timestamp(success["recorded_at"]) < timestamp(report["window_end"]))
        complete = bool(last and last["batch"]["batch_complete"])
        report["dates"].append({"official_date": day, "last_attempt_at": attempts.get(day),
            "last_success_at": success["recorded_at"] if success else None,
            "witness_event_id": success["event_id"] if success else None,
            "source_sha256": success["batch"]["source_sha256"] if success else None,
            "failed_or_incomplete_results": failures.get(day, 0), "latest_witness_complete": complete,
            "refreshed_in_final_window": refreshed, "outstanding": not (refreshed and complete and durable)})
    report["status"] = ("complete" if calendar.get("final_date_attested") else "provisionally_complete") if all(
        not row["outstanding"] for row in report["dates"]) else "incomplete"
    return report


def write_reconciliation(root=ROOT):
    from prospective_endpoint import CUTOFF, fixed_evidence_commit
    moment = min(now(), datetime.fromisoformat(CUTOFF.replace("Z", "+00:00")))
    source = fixed_evidence_commit(root)
    with tempfile.TemporaryDirectory(prefix="mlb-reconciliation-") as folder:
        snapshot = Path(folder)
        content = subprocess.check_output(["git", "archive", source], cwd=root)
        with tarfile.open(fileobj=io.BytesIO(content)) as archive:
            archive.extractall(snapshot, filter="data")
        pending_intent(snapshot)
        journal = snapshot / "operation_journal.jsonl"
        rows = [json.loads(line) for line in journal.read_text().splitlines()] if journal.exists() else []
        acknowledgments = [row for row in rows if row["kind"] == "capture_durable"
                           and datetime.fromisoformat(row["recorded_at"]) <= moment
                           and datetime.fromisoformat(row["recorded_at"]) < datetime.fromisoformat(CUTOFF.replace("Z", "+00:00"))]
        acknowledged_at, acknowledged_source = None, None
        evidence_changed = False
        if acknowledgments:
            acknowledgment = max(acknowledgments, key=lambda row: datetime.fromisoformat(row["recorded_at"]))
            acknowledged_source = acknowledgment["source_commit"]
            if not re.fullmatch(r"[a-f0-9]{40}", acknowledged_source):
                raise ValueError("Capture acknowledgment requires an immutable commit")
            subprocess.run(["git", "merge-base", "--is-ancestor", acknowledged_source, source], cwd=root, check=True)
            acknowledged = Path(folder) / "acknowledged"
            acknowledged.mkdir()
            content = subprocess.check_output(["git", "archive", acknowledged_source], cwd=root)
            with tarfile.open(fileobj=io.BytesIO(content)) as archive:
                archive.extractall(acknowledged, filter="data")
            evidence_changed = capture_evidence(acknowledged) != capture_evidence(snapshot)
            if not evidence_changed:
                acknowledged_at = acknowledgment["recorded_at"]
        report = reconciliation_report(snapshot, moment.isoformat(), source, acknowledged_at)
        report.update(acknowledged_source_commit=acknowledged_source,
                      evidence_changed_since_acknowledgment=evidence_changed)
    (Path(root) / "correction_reconciliation.json").write_bytes(encoded(report) + b"\n")


def capture_evidence(root):
    """Do not hide a later failed/unacknowledged capture behind an older successful snapshot."""
    root = Path(root)
    files = ("cache/t1/day_witnesses.jsonl", "season_calendar_witnesses.jsonl")
    result = {name: (root / name).read_bytes() if (root / name).exists() else b"" for name in files}
    journal = root / "operation_journal.jsonl"
    rows = [json.loads(line) for line in journal.read_text().splitlines()] if journal.exists() else []
    result["capture_events"] = [row["event_id"] for row in rows if row["kind"] in
                                ("collect_day_attempt", "collect_day_result", "capture_attempt")]
    return result


def build_source(source_commit, output, root=ROOT):
    code = ("require('./publication_verification.cjs').rebuildExport("
            "process.argv[1],process.argv[2],process.argv[3])")
    subprocess.run(["node", "-e", code, str(root), source_commit, str(output)], cwd=root, check=True)
    return Path(output) / "verified-static-export"


def active_version():
    account, token = os.environ.get("CLOUDFLARE_ACCOUNT_ID", ""), os.environ.get("CLOUDFLARE_API_TOKEN", "")
    if not re.fullmatch(r"[a-f0-9]{32}", account) or not token:
        raise ValueError("Scoped hosting credentials are required")
    request = urllib.request.Request(
        f"https://api.cloudflare.com/client/v4/accounts/{account}/workers/scripts/mlbpredictions/deployments",
        headers={"Authorization": "Bearer " + token})
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)
    if data.get("success") is not True:
        raise ValueError("Provider deployment metadata unavailable")
    rows = data["result"] if isinstance(data["result"], list) else data["result"]["deployments"]
    current = max(rows, key=lambda row: row["created_on"])
    if len(current["versions"]) != 1 or current["versions"][0]["percentage"] != 100:
        raise ValueError("Expected one fully active static release")
    version = current["versions"][0]["version_id"]
    if not re.fullmatch(r"[a-f0-9-]{36}", version):
        raise ValueError("Invalid provider version identity")
    return version


def verify(intent, assets, version, root=ROOT):
    subprocess.run(["node", str(Path(root) / "verify_publication.cjs"), PUBLIC_URL, str(assets),
                    intent["source_commit"], version], cwd=root, check=True,
                   env={**os.environ, "MLB_WRANGLER_VERSION": WRANGLER_VERSION,
                        "MLB_HISTORY_REPOSITORY": str(root)})


def finish_publication(intent, wrangler, root=ROOT, recovering=False):
    from deploy_static import publish_assets

    with tempfile.TemporaryDirectory(prefix="mlb-operation-export-") as directory:
        assets = build_source(intent["source_commit"], Path(directory), root)
        if files_hashes(assets) != intent["export_files_sha256"]:
            raise ValueError("Pending intent no longer reproduces; publication is blocked")
        if recovering:
            try:
                verify(intent, assets, active_version(), root)
            except (ValueError, OSError, subprocess.CalledProcessError):
                # Re-publish only the durable original intent; later verification stays later.
                output = publish_assets(assets, wrangler, source=assets.parent)
                version = re.search(r"Current Version ID:\s*([a-f0-9-]{36})", output)
                if not version:
                    raise ValueError("Publisher did not return an identifiable version")
                verify(intent, assets, version.group(1), root)
        else:
            output = publish_assets(assets, wrangler, source=assets.parent)
            version = re.search(r"Current Version ID:\s*([a-f0-9-]{36})", output)
            if not version:
                raise ValueError("Publisher did not return an identifiable version")
            verify(intent, assets, version.group(1), root)
    receipt = json.loads((Path(root) / "publication_receipts.jsonl").read_text().splitlines()[-1])
    if receipt["source_commit"] != intent["source_commit"]:
        raise ValueError("Verified receipt belongs to another source")
    append_event("publication_verified", root, intent_id=intent["event_id"],
                 receipt_sha256=hashlib.sha256(encoded(receipt)).hexdigest(),
                 verified_at=receipt["verified_at"], source_commit=intent["source_commit"])
    commit_state("Preserve actual publication receipt before derived evaluation", root)
    evaluate_current(root)
    commit_state("Refresh coverage after durable publication verification", root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "publish", "operate"))
    parser.add_argument("--wrangler", required=True)
    args = parser.parse_args()
    require_private_writer()
    installed = subprocess.check_output([args.wrangler, "--version"], text=True).strip()
    if installed != WRANGLER_VERSION:
        raise ValueError("Unexpected publisher version")
    if args.mode == "check":
        with tempfile.TemporaryDirectory(prefix="mlb-operation-check-") as directory:
            assets = build_source(git("rev-parse", "HEAD"), Path(directory))
            from deploy_static import publish_assets
            publish_assets(assets, args.wrangler, dry_run=True, source=assets.parent)
        print(json.dumps({"status": "validated_without_publication", "durable_state_changed": False}))
        return
    if args.mode == "operate" and not operating_window(now()):
        print(json.dumps({"status": "outside_operating_window", "durable_state_changed": False}))
        return
    pending = pending_intent()
    if pending:
        finish_publication(pending, args.wrangler, recovering=True)
    if args.mode == "operate":
        result = collect()
        if result["status"] == "outside_operating_window":
            print(json.dumps(result))
            return
    captured_source = commit_state("Preserve observed evidence before derived evaluation")
    if args.mode == "operate":
        append_event("capture_durable", source_commit=captured_source)
        commit_state("Preserve the actual capture push acknowledgment")
    if args.mode == "operate" and result["status"] == "checkpoint_only":
        finalize_current()
        commit_state("Preserve the single fixed-cutoff prospective checkpoint")
    evaluate_current()
    source = commit_state("Preserve observed forecast state before publication")
    with tempfile.TemporaryDirectory(prefix="mlb-operation-intent-") as directory:
        assets = build_source(source, Path(directory))
        intent = append_event("publication_intent", source_commit=source, mode=args.mode,
                              export_files_sha256=files_hashes(assets))
    commit_state("Record immutable export intent before static deployment")
    finish_publication(intent, args.wrangler)
    print(json.dumps({"status": "publication_verified_and_persisted", "source_commit": source}))


if __name__ == "__main__":
    main()
