"""One private, serialized capture/publication transaction; never trains a model."""
import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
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


def collection_dates(moment, witnesses):
    """Bound catch-up work; unavailable dates stay missing rather than being certified."""
    yesterday = moment.date() - timedelta(days=1)
    latest = {}
    for row in witnesses:
        latest[row["batch"]["official_date"]] = row["batch"]
    missing = []
    day = date(2027, 1, 1)
    while day <= yesterday:
        batch = latest.get(day.isoformat())
        if not batch or batch.get("batch_complete") is not True:
            missing.append(day.isoformat())
        day += timedelta(days=1)
    # shortcut: seven source dates per attempt; catch-up never creates past forecasts.
    selected = missing[:7]
    if yesterday.isoformat() not in selected and len(selected) < 7:
        selected.append(yesterday.isoformat())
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
    days, backlog = collection_dates(moment, read_ledger(Path(root) / "cache/t1/day_witnesses.jsonl", "verified_day"))
    for day in days:
        if not collection_open():
            break
        result = run("collect-day", day, root)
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
    status = {"schema_version": 1, "mode": "scheduled_attempt", "attempted_at": moment.isoformat(),
              "operating_window": ["2027-01-02", "2027-10-04"], "prior_date_backlog_before_attempt": backlog,
              "status": "partial" if any(a["status"] in ("not_ready", "source_unavailable") for a in attempts) else "observed",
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
                output = publish_assets(assets, wrangler)
                version = re.search(r"Current Version ID:\s*([a-f0-9-]{36})", output)
                if not version:
                    raise ValueError("Publisher did not return an identifiable version")
                verify(intent, assets, version.group(1), root)
        else:
            output = publish_assets(assets, wrangler)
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
            publish_assets(assets, args.wrangler, dry_run=True)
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
    commit_state("Preserve observed evidence before derived evaluation")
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
