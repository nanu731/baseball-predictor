"""Frozen prospective endpoint: read-only status and one private, immutable checkpoint."""

from datetime import date, datetime, timedelta, timezone
import fcntl
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

from capture_forecasts import ROOT, digest, encoded, event, read_ledger, schedule_games, timestamp
from evaluate_prospective import P0, T1, scores, validate_event

REQUIRED_LOCK_FILES = {
    "preseason_artifact.json", "reset_artifact.json", "requirements.txt",
    "capture_forecasts.py", "capture_shadow.py", "expected_schedule.py", "train_reset.py",
    "evaluate_prospective.py", "prospective_endpoint.py", "analyze_robustness.py",
    "publication_membership.py", "train_model.py", "train_preseason.py", "fetch_data.py",
    "MODEL_RESET_PLAN.md", "SEASON_CALENDAR_EVIDENCE.md", "PROSPECTIVE_COUNCIL_DECISION.md",
    "prospective_endpoint_policy.json", "operate.py", ".github/workflows/forecast.yml",
    "build_static.py", "deploy_static.py", "verify_publication.cjs", "publication_verification.cjs", "season_calendar.py",
}
FROZEN_PROTOCOL_DOCUMENTS = {"MODEL_RESET_PLAN.md", "PROSPECTIVE_COUNCIL_DECISION.md"}
LEGACY_LOCK_DOCUMENTS = FROZEN_PROTOCOL_DOCUMENTS | {"SEASON_CALENDAR_EVIDENCE.md"}
REQUIRED_LOCK_FILES_V2 = (REQUIRED_LOCK_FILES - LEGACY_LOCK_DOCUMENTS) | {
    "docs/model.md", "docs/evaluation.md", "docs/data.md", "docs/releases.md", "frozen_documents.py",
}
POLICY = json.loads((Path(__file__).parent / "prospective_endpoint_policy.json").read_text())
CUTOFF = POLICY["evidence_cutoff"]
CHECKPOINT_PATH = Path("cache/prospective/primary_checkpoint.json")


class LockNotPublished(ValueError):
    """Valid lock bytes exist, but no qualifying public receipt is available yet."""


def now():
    return datetime.now(timezone.utc)


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=os.environ.get("MLB_HISTORY_REPOSITORY", str(root)))


def missing_dates(complete_dates, through_date):
    end = date.fromisoformat(through_date)
    if end.year != 2027:
        raise ValueError("Primary coverage must be in 2027")
    start = date(2027, 1, 1)
    known = set(complete_dates)
    return [(start + timedelta(days=i)).isoformat() for i in range((end-start).days + 1)
            if (start + timedelta(days=i)).isoformat() not in known]


def first_1000(games, order_fields):
    """Ordering must be explicitly approved in the locked policy; there is no default."""
    allowed = {"official_date", "scheduled_start", "game_id", "completed_at", "first_observed_at"}
    if not order_fields or len(order_fields) != len(set(order_fields)) or set(order_fields) - allowed:
        raise ValueError("Cohort ordering must use explicit schedule/completion identity fields")
    if len({g["game_id"] for g in games}) != len(games):
        raise ValueError("Duplicate game in expected cohort")
    eligible = [g for g in games if not g["exclusion_reason"] and g["outcome_event_id"]]

    def key(game):
        values = []
        for field in order_fields:
            value = game.get(field)
            if value is None:
                raise ValueError("Cohort ordering evidence is unavailable")
            values.append(timestamp(value) if field.endswith("_at") or field == "scheduled_start" else
                          int(value) if field == "game_id" else date.fromisoformat(value))
        return tuple(values)

    ordered = sorted(eligible, key=key)
    if len({key(g) for g in ordered}) != len(ordered):
        raise ValueError("Cohort boundary needs an explicit tie-break rule")
    return ordered[:1000]


def _frozen_document_hashes(lock):
    # New prose cannot replace the protocol evidence inherited from verified historical sources.
    hashes = (lock["frozen_protocol_documents_sha256"] if lock.get("documentation_layout", 1) == 2
              else {name: lock["files_sha256"][name] for name in FROZEN_PROTOCOL_DOCUMENTS})
    if (not isinstance(hashes, dict) or set(hashes) != FROZEN_PROTOCOL_DOCUMENTS
            or any(not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value)
                   for value in hashes.values())):
        raise ValueError("Frozen protocol document identities are incomplete or invalid")
    return hashes


def _analysis_document_migration(original, revised):
    # Only these three edits are permitted at the documentation-layout transition.
    replacements = (
        (b"from pathlib import Path\n", b"from pathlib import Path\nfrom frozen_documents import read_frozen_bytes\n"),
        (b"return hashlib.sha256(Path(path).read_bytes()).hexdigest()",
         b"return hashlib.sha256(read_frozen_bytes(path)).hexdigest()"),
        (b'Path("ROBUSTNESS_REPORT.md").write_text(markdown_report(result))',
         b'Path("docs/uncertainty.md").write_text(markdown_report(result))'),
    )
    for old, new in replacements:
        if original.count(old) != 1:
            return False
        original = original.replace(old, new)
    return original == revised


def _validate_lock_source(root, content, as_of, *, current):
    """Historical revisions bind their own source, not today's runtime files."""
    root = Path(root)
    lock = json.loads(content)
    validate_event(lock, "prospective_lock")
    if content != encoded(lock) + b"\n":
        raise ValueError("Lock bytes must be canonical JSON with one trailing newline")
    source = lock["source_commit"]
    if not re.fullmatch(r"[a-f0-9]{40}", source):
        raise ValueError("Lock requires a full immutable source commit")
    layout = lock.get("documentation_layout", 1)
    if type(layout) is not int or layout not in (1, 2):
        raise ValueError("Unsupported lock documentation layout")
    if layout == 2 and ("supersedes" not in lock or "frozen_protocol_documents_sha256" not in lock):
        raise ValueError("Documentation migration requires inherited protocol evidence and a prior lock")
    if layout == 1 and "frozen_protocol_documents_sha256" in lock:
        raise ValueError("Legacy locks must bind their protocol documents directly")
    hashes = lock["files_sha256"]
    required = REQUIRED_LOCK_FILES_V2 if layout == 2 else REQUIRED_LOCK_FILES
    if not required <= set(hashes):
        raise ValueError("Lock omits model/runtime/protocol/decision evidence")
    frozen_documents = _frozen_document_hashes(lock)
    for name, expected in hashes.items():
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError("Lock paths must stay inside the repository")
        committed = git(root, "show", f"{source}:{name}")
        if digest(committed) != expected or (current and (root / name).read_bytes() != committed):
            raise ValueError(f"Frozen source identity changed: {name}")
    policy = json.loads(git(root, "show", f"{source}:prospective_endpoint_policy.json"))
    if policy != POLICY:
        raise ValueError("Endpoint policy differs from the approved decision")
    if policy["decision_evidence_path"] not in (frozen_documents if layout == 2 else hashes):
        raise ValueError("Protocol decision evidence is not locked")
    if lock["policy"] != policy:
        raise ValueError("Lock policy differs from the approved decision")
    if (timestamp(lock["recorded_at"]) >= timestamp(POLICY["public_lock_deadline"])
            or timestamp(lock["recorded_at"]) > timestamp(as_of)):
        raise ValueError("Operational lock must be recorded before 2027 and before validation")
    if lock["regular_season_end"] != POLICY["initial_regular_season_end"]:
        raise ValueError("Initial calendar endpoint differs from the approved lock")
    return lock


def _lock_receipt(root, content, lock, receipts, as_of):
    for receipt in sorted(receipts, key=lambda r: timestamp(r["verified_at"])):
        if (receipt.get("kind") == "verified_publication"
                and receipt.get("public_url") == "https://mlbpredictions.happybuddha1008.workers.dev"
                and receipt.get("public_assets_sha256", {}).get("/api/prospective-lock.json") == digest(content)
                and timestamp(lock["recorded_at"]) <= timestamp(receipt["verified_at"]) < timestamp(POLICY["public_lock_deadline"])
                and timestamp(receipt["verified_at"]) <= timestamp(as_of)):
            release = receipt["source_commit"]
            if not re.fullmatch(r"[a-f0-9]{40}", release):
                raise ValueError("Lock publication source must be immutable")
            if not re.fullmatch(r"[a-f0-9-]{36}", receipt.get("deployment_id", "")):
                raise ValueError("Lock publication lacks deployment identity")
            if git(root, "show", f"{release}:prospective_lock.json") != content:
                raise ValueError("Published lock differs from committed lock")
            return receipt
    raise LockNotPublished("No pre-2027 receipt binds these exact committed lock bytes")


def _lock_chain(root, content, as_of):
    root = Path(root)
    receipt_path = root / "publication_receipts.jsonl"
    receipts = [json.loads(line) for line in receipt_path.read_text().splitlines()] if receipt_path.exists() else []
    chain, seen = [], set()
    while True:
        identity = digest(content)
        if identity in seen:
            raise ValueError("Lock supersession contains a cycle")
        seen.add(identity)
        lock = _validate_lock_source(root, content, as_of, current=not chain)
        receipt = None
        if chain:
            child = chain[-1]["lock"]
            retained = [json.loads(line) for line in git(root, "show", f"{child['source_commit']}:publication_receipts.jsonl").splitlines()]
            receipt = _lock_receipt(root, content, lock, retained, child["recorded_at"])
            if receipt not in receipts:
                raise ValueError("Original lock publication proof must remain in the receipt ledger")
            unchanged = {"preseason_artifact.json", "reset_artifact.json",
                         "prospective_endpoint_policy.json"}
            if (any(lock["files_sha256"][name] != child["files_sha256"][name] for name in unchanged)
                    or _frozen_document_hashes(lock) != _frozen_document_hashes(child)):
                raise ValueError("Lock supersession changed frozen model or numerical protocol")
            analysis = "analyze_robustness.py"
            if lock["files_sha256"][analysis] != child["files_sha256"][analysis]:
                if (lock.get("documentation_layout", 1) != 1 or child.get("documentation_layout", 1) != 2
                        or not _analysis_document_migration(
                            git(root, "show", f"{lock['source_commit']}:{analysis}"),
                            git(root, "show", f"{child['source_commit']}:{analysis}"))):
                    raise ValueError("Lock supersession changed frozen model or numerical protocol")
        chain.append({"lock": lock, "lock_sha256": identity, "receipt": receipt})
        if "supersedes" not in lock:
            break
        prior = lock["supersedes"]
        if (not isinstance(prior, dict) or set(prior) != {"lock_sha256", "source_commit"}
                or not isinstance(prior["lock_sha256"], str) or not re.fullmatch(r"[a-f0-9]{64}", prior["lock_sha256"])
                or not isinstance(prior["source_commit"], str) or not re.fullmatch(r"[a-f0-9]{40}", prior["source_commit"])):
            raise ValueError("Lock supersession requires prior full hash and immutable source commit")
        decision = "docs/releases.md" if lock.get("documentation_layout", 1) == 2 else "CORRECTION_DISCOVERY_DECISION.md"
        if lock.get("revision_decision_path") != decision or decision not in lock["files_sha256"]:
            raise ValueError("Lock supersession must bind its revision decision")
        content = git(root, "show", f"{prior['source_commit']}:prospective_lock.json")
        if digest(content) != prior["lock_sha256"]:
            raise ValueError("Superseded lock bytes differ from the declared prior hash")
    # Earlier public locks cannot silently disappear from the integrity history.
    for receipt in receipts:
        identity = receipt.get("public_assets_sha256", {}).get("/api/prospective-lock.json")
        if (identity and identity not in seen and receipt.get("kind") == "verified_publication"
                and receipt.get("public_url") == "https://mlbpredictions.happybuddha1008.workers.dev"
                and timestamp(receipt["verified_at"]) <= timestamp(as_of)):
            raise ValueError("Earlier published lock is missing from the supersession chain")
    return chain, receipts


def validate_lock_content(root, content, as_of):
    """Require historical publication proofs, but allow the current lock's first publication."""
    chain, _ = _lock_chain(root, content, as_of)
    return chain[0]["lock"]


def load_lock(root, as_of):
    """Keep this revision's receipt separate from the original integrity-window anchor."""
    root = Path(root)
    path = root / "prospective_lock.json"
    if not path.exists():
        return None
    content = path.read_bytes()
    chain, receipts = _lock_chain(root, content, as_of)
    lock = chain[0]["lock"]
    receipt = _lock_receipt(root, content, lock, receipts, as_of)
    chain[0]["receipt"] = receipt
    lineage = [{"lock_sha256": item["lock_sha256"], "lock_event_id": item["lock"]["event_id"],
                "source_commit": item["lock"]["source_commit"], "receipt": item["receipt"]} for item in chain]
    return {"lock": lock, "receipt": receipt, "integrity_anchor": lineage[-1], "lineage": lineage}


def gate_scores(cohort, coverage_population, integrity_violations):
    """Frozen numerical criteria; caller must establish the single locked checkpoint first."""
    if (len(cohort) != 1000 or len({g["game_id"] for g in cohort}) != 1000
            or any(g["exclusion_reason"] or not g["outcome_event_id"] or g["home_win"] not in (0, 1) for g in cohort)):
        raise ValueError("Primary scoring requires exactly 1000 independently eligible games")
    if coverage_population not in {"t1", "joint_pair"}:
        raise ValueError("Coverage population must be explicitly approved")
    paired = [g for g in cohort if T1 in g["selected"] and g["paired_p0"]]
    n_t1 = sum(T1 in g["selected"] for g in cohort)
    coverage = (n_t1 if coverage_population == "t1" else len(paired)) / 1000
    p0 = scores([(g["home_win"], g["paired_p0"]["home_win_probability"]) for g in paired])
    t1 = scores([(g["home_win"], g["selected"][T1]["home_win_probability"]) for g in paired])
    result = {"cohort_n": 1000, "matched_n": len(paired), "timely_t1_n": n_t1,
              "coverage_population": coverage_population, "coverage": coverage,
              "paired_scores": {P0: p0, T1: t1}, "log_loss_difference_95": None,
              "criteria": {"timely_coverage": coverage >= .99, "zero_integrity_violations": not integrity_violations,
                           "log_loss_gain": False, "log_loss_interval_below_zero": False,
                           "brier_noninferiority": False, "ece_noninferiority": False},
              "promotion": False, "independent_review_eligible": False}
    if not paired:
        return result
    # Reuse the frozen block routine and seed; no optional bootstrap settings.
    import numpy as np
    from analyze_robustness import block_sums, wilson_interval
    differences = []
    for game in paired:
        y = game["home_win"]
        a, b = game["selected"][T1]["home_win_probability"], game["paired_p0"]["home_win_probability"]
        differences.append([1, -y*np.log(a) - (1-y)*np.log1p(-a) + y*np.log(b) + (1-y)*np.log1p(-b)])
    sums, blocks = block_sums([g["official_date"] for g in paired], differences, 14)
    valid = sums[:, 0] > 0
    interval = np.quantile(sums[valid, 1] / sums[valid, 0], [.025, .975]).tolist()
    result.update(log_loss_difference_95=interval, calendar_blocks=blocks,
                  valid_bootstrap_fraction=float(valid.mean()), bootstrap_draws=10000, bootstrap_seed=20261112)
    for track in (p0, t1):
        for bin_ in track["calibration_bins"]:
            n = bin_["n"]
            bin_["wilson_95"] = wilson_interval(round(bin_["observed_home_win_rate"] * n), n) if n else None
            bin_["sparse"] = n < 100
    result["criteria"].update(log_loss_gain=p0["log_loss"]-t1["log_loss"] >= .001,
                              log_loss_interval_below_zero=interval[1] < 0,
                              brier_noninferiority=t1["brier"]-p0["brier"] <= .001,
                              ece_noninferiority=t1["ece"]-p0["ece"] <= .01)
    result["independent_review_eligible"] = all(result["criteria"].values())
    return result


def primary_readiness(report, lock, calendar_end=None):
    """Deterministic prerequisites at the one approved cutoff, without running statistics."""
    result = {"status": "insufficient_evidence", "promotion": False, "required_completed_games": 1000,
              "policy_decisions_required": [], "evidence_cutoff": CUTOFF, "reason": "missing_operational_lock"}
    if lock is None:
        return result
    if lock["policy"] != POLICY:
        raise ValueError("Primary policy differs from the approved Council decision")
    if timestamp(report["evaluated_as_of"]) != timestamp(CUTOFF):
        return {**result, "reason": "fixed_evidence_cutoff_required"}
    end = calendar_end or lock["regular_season_end"]
    if date.fromisoformat(end) >= timestamp(CUTOFF).date():
        return {**result, "reason": "unfinished_calendar_extension"}
    missing = missing_dates(report["complete_result_dates"], end)
    if missing:
        return {**result, "reason": "incomplete_date_coverage", "missing_dates": missing}
    in_scope = [g for g in report["games"] if POLICY["coverage_start"] <= g["official_date"] <= end]
    known_exclusions = {"cancelled", "postponed", "suspended_or_resumed", "tie", "forfeit_or_protest"}
    if any(g["official_date"] > end and g["exclusion_reason"] not in known_exclusions for g in report["games"]):
        return {**result, "reason": "games_beyond_verified_calendar"}
    if (set(report["unknown_eligibility_game_ids"]) & {g["game_id"] for g in in_scope}
            or report["archive"]["outcomes_outside_expected_manifest"]):
        return {**result, "reason": "unknown_game_eligibility"}
    if any(not g["exclusion_reason"] and not g["outcome_event_id"] for g in in_scope):
        return {**result, "reason": "unresolved_expected_outcomes"}
    cohort = first_1000(in_scope, POLICY["cohort_order"])
    if len(cohort) < 1000:
        return {**result, "reason": "fewer_than_1000_eligible_games", "available_eligible_games": len(cohort)}
    return {**result, "status": "ready", "reason": "fixed_checkpoint_prerequisites_met",
            "calendar_end": end, "cohort_ids": [g["game_id"] for g in cohort]}


def verified_calendar(root, as_of=CUTOFF):
    """Reuse Data's timestamped source verifier, including a post-season final-date attestation."""
    from season_calendar import calendar_as_of
    result = calendar_as_of(root, as_of, require_final=True)
    if result["status"] == "verified":
        result["regular_season_end"] = result["witness"]["regular_season_end"]
    return result


def integrity_scan(root, public_lock_at, as_of=CUTOFF):
    """Scan all genuinely issued protocol records, including rejected and noncohort games."""
    root = Path(root)
    rows = read_ledger(root / "forecast_ledger.jsonl", "forecast")
    shadow = read_ledger(root / "t1_forecast_ledger.jsonl", "forecast")
    rows += shadow + [r["paired_p0"] for r in shadow]
    observations = read_ledger(root / "game_observations.jsonl", "schedule_observation")
    violations, checked, sources = [], set(), {}
    for row in rows:
        validate_event(row, "forecast")
        issued = timestamp(row["issued_at"])
        if row["event_id"] in checked or not timestamp(public_lock_at) <= issued <= timestamp(CUTOFF):
            continue
        if row["forecast_type"] not in {P0, T1}:
            raise ValueError("Unknown issued protocol record type")
        source_hash = row["schedule_sha256"]
        if not re.fullmatch(r"[a-f0-9]{64}", source_hash):
            raise ValueError("Issued record has an invalid schedule identity")
        if source_hash not in sources:
            paths = [root / folder / (source_hash + ".json") for folder in ("cache/forecasts", "cache/t1")]
            path = next((p for p in paths if p.exists()), None)
            if path is None or digest(path.read_bytes()) != source_hash:
                raise ValueError("Issued record lacks trusted archived schedule provenance")
            from urllib.parse import parse_qs, urlparse
            day = parse_qs(urlparse(row["source_url"]).query).get("date", [None])[0]
            if row["source_url"] != f"https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R&date={day}&hydrate=probablePitcher":
                raise ValueError("Issued record schedule source is not supported")
            sources[source_hash] = {str(g["game_id"]): g for g in schedule_games(json.loads(path.read_bytes()), day, allow_resumed=True)}
        game = sources[source_hash].get(str(row["game_id"]))
        if game is None:
            raise ValueError("Issued record is not in its asserted source snapshot")
        checked.add(row["event_id"])
        reasons = []
        if timestamp(row["recorded_at"]) > timestamp(as_of):
            reasons.append("recorded_after_durable_observation_cutoff")
        for key in ("source_fetched_at", "input_cutoff_at"):
            if row.get(key) and timestamp(row[key]) > issued:
                reasons.append("future_input")
        if timestamp(row["recorded_at"]) < issued:
            reasons.append("future_issuance_clock")
        if game.get("scheduled_start") and max(issued, timestamp(row["recorded_at"])) >= timestamp(game["scheduled_start"]):
            reasons.append("after_start_issue_or_recording")
        if any(str(o["game_id"]) == str(row["game_id"]) and o["state"] in {"started", "completed", "suspended"}
               and timestamp(o["recorded_at"]) <= issued for o in observations):
            reasons.append("after_observed_start")
        if row["forecast_type"] == T1:
            if (row.get("processed_through_date") is None or row["processed_through_date"] >= game["official_date"]
                    or date.fromisoformat(game["official_date"]) > issued.date()):
                reasons.append("future_or_unknown_state_horizon")
            witnesses = {w["event_id"]: w for w in read_ledger(root / "cache/t1/day_witnesses.jsonl", "verified_day")}
            for witness_id in row["witness_ids"]:
                if witness_id not in witnesses:
                    raise ValueError("Issued T1 record lacks its state witnesses")
                if timestamp(witnesses[witness_id]["recorded_at"]) > issued:
                    reasons.append("future_input")
        for reason in sorted(set(reasons)):
            violations.append({"event_id": row["event_id"], "game_id": str(row["game_id"]), "reason": reason})
    return {"checked_event_ids": sorted(checked), "violations": violations}


def checkpoint_summary(checkpoint):
    return {**checkpoint["assessment"], "checkpoint_event_id": checkpoint["event_id"],
            "generated_at": checkpoint["generated_at"], "evidence_cutoff": CUTOFF,
            "evidence_commit": checkpoint["evidence_commit"], "promotion": False}


def read_checkpoint(root):
    path = Path(root) / CHECKPOINT_PATH
    history = Path(os.environ.get("MLB_HISTORY_REPOSITORY", str(root)))
    commits = []
    if (history / ".git").exists():
        commits = git(root, "log", "--first-parent", "--reverse", "--diff-filter=A", "--format=%H", "--", str(CHECKPOINT_PATH)).decode().splitlines()
    if not path.exists():
        if commits:
            raise ValueError("Retained checkpoint is missing locally; restore its exact bytes, never retest")
        return None
    content = path.read_bytes()
    checkpoint = json.loads(content)
    validate_event(checkpoint, "prospective_checkpoint")
    if content != encoded(checkpoint) + b"\n" or checkpoint["evidence_cutoff"] != CUTOFF:
        raise ValueError("Immutable checkpoint bytes or cutoff changed")
    if (checkpoint["report_sha256"] != digest(encoded(checkpoint["input_report"]))
            or timestamp(checkpoint["input_report"]["evaluated_as_of"]) != timestamp(CUTOFF)
            or timestamp(checkpoint["generated_at"]) < timestamp(CUTOFF)):
        raise ValueError("Checkpoint input identity or generation time is inconsistent")
    if commits and git(root, "show", f"{commits[0]}:{CHECKPOINT_PATH}") != content:
        raise ValueError("Checkpoint differs from its first retained immutable Git version")
    return checkpoint


def read_primary_status(report, root=ROOT):
    checkpoint = read_checkpoint(root)
    try:
        context = load_lock(root, report["evaluated_as_of"])
    except LockNotPublished:
        return {"status": "insufficient_evidence", "reason": "lock_publication_unverified", "promotion": False}
    if checkpoint is not None:
        if timestamp(report["evaluated_as_of"]) < timestamp(checkpoint["generated_at"]):
            return {"status": "insufficient_evidence", "reason": "checkpoint_not_yet_generated_as_of", "promotion": False}
        if context is None or context["lock"]["event_id"] != checkpoint["lock_event_id"]:
            raise ValueError("Checkpoint lock identity changed")
        result = checkpoint_summary(checkpoint)
        # Later discoveries can withdraw eligibility; never rerun the primary bootstrap.
        scan = integrity_scan(root, context["integrity_anchor"]["receipt"]["verified_at"], report["evaluated_as_of"])
        known = {(v["event_id"], v["reason"]) for v in checkpoint["integrity"]["violations"]}
        later = [v for v in scan["violations"] if (v["event_id"], v["reason"]) not in known]
        result["later_integrity_discoveries"] = later
        result["later_outcome_corrections"] = [g["game_id"] for g in report["games"]
            if g["game_id"] in checkpoint["outcome_event_ids"]
            and g["outcome_event_id"] != checkpoint["outcome_event_ids"][g["game_id"]]]
        original_games = {g["game_id"]: g for g in checkpoint["input_report"]["games"]}
        result["later_game_revisions"] = [g["game_id"] for g in report["games"] if g["game_id"] in original_games
            and any(g.get(key) != original_games[g["game_id"]].get(key) for key in
                    ("official_date", "scheduled_start", "home_team_id", "away_team_id", "exclusion_reason"))]
        calendar = verified_calendar(root, report["evaluated_as_of"])
        result["later_calendar_correction"] = (calendar if calendar.get("regular_season_end") !=
            checkpoint["calendar"].get("regular_season_end") else None)
        if later:
            result.update(independent_review_eligible=False, review_eligibility_withdrawn=True)
        return result
    if context is None:
        return primary_readiness(report, None)
    return {"status": "insufficient_evidence", "promotion": False, "policy_decisions_required": [],
            "evidence_cutoff": CUTOFF, "reason": "awaiting_fixed_cutoff" if timestamp(report["evaluated_as_of"]) < timestamp(CUTOFF)
            else "immutable_checkpoint_not_created"}


def fixed_evidence_commit(root):
    """Use the latest retained first-parent commit made by cutoff, never an operator-chosen sample."""
    cutoff = timestamp(CUTOFF).timestamp()
    for line in git(root, "rev-list", "--first-parent", "--timestamp", "HEAD").decode().splitlines():
        committed_at, commit = line.split()
        if int(committed_at) <= cutoff:
            return commit
    raise ValueError("No durable evidence commit exists by the fixed cutoff")


def snapshot_inputs(root, evidence_commit):
    """Reconstruct private archived inputs; later local observations cannot enter the checkpoint."""
    with tempfile.TemporaryDirectory(prefix="mlb-primary-evidence-") as folder:
        snapshot = Path(folder)
        with tarfile.open(fileobj=io.BytesIO(git(root, "archive", evidence_commit))) as archive:
            archive.extractall(snapshot, filter="data")
        code = (
            "import json; from pathlib import Path; from evaluate_prospective import evaluate_root; "
            "from prospective_endpoint import integrity_scan, verified_calendar, CUTOFF; "
            "from capture_forecasts import read_ledger; "
            "root=Path('.'); "
            "print(json.dumps({'report':evaluate_root(root,CUTOFF,include_primary=False),"
            "'calendar':verified_calendar(root,CUTOFF),"
            "'integrity':integrity_scan(root,__import__('sys').argv[1],CUTOFF)},allow_nan=False))"
        )
        context = load_lock(root, CUTOFF)
        if context is None or (snapshot / "prospective_lock.json").read_bytes() != (Path(root) / "prospective_lock.json").read_bytes():
            raise ValueError("Durable evidence snapshot does not contain the verified lock")
        receipts = [json.loads(line) for line in (snapshot / "publication_receipts.jsonl").read_text().splitlines()]
        if any(item["receipt"] not in receipts for item in context["lineage"]):
            raise ValueError("Lock publication proof was not retained in the cutoff evidence commit")
        # The numerical code executed below must be the exact currently verified locked source.
        for name, expected in context["lock"]["files_sha256"].items():
            if digest((snapshot / name).read_bytes()) != expected:
                raise ValueError("Evidence snapshot runtime differs from the locked source")
        output = subprocess.check_output([sys.executable, "-c", code, context["integrity_anchor"]["receipt"]["verified_at"]], cwd=snapshot,
            env={**os.environ, "MLB_HISTORY_REPOSITORY": str(Path(root).resolve()), "MLB_SOURCE_COMMIT": evidence_commit,
                 "PYTHONDONTWRITEBYTECODE": "1"})
        result = json.loads(output)
        # Bind all retained source bytes, including raw caches, complete witnesses and ledger prefixes.
        result["private_file_sha256"] = {str(p.relative_to(snapshot)): digest(p.read_bytes())
            for p in sorted(snapshot.rglob("*")) if p.is_file()}
        return result


def build_checkpoint(inputs, context, evidence_commit, generated_at):
    """Build one result from frozen input evidence; persistence is owned by finalize_checkpoint."""
    report, lock = inputs["report"], context["lock"]
    readiness = (primary_readiness(report, lock, inputs["calendar"]["regular_season_end"])
                 if inputs["calendar"].get("status") == "verified" else
                 {"status": "insufficient_evidence", "reason": "final_calendar_unverified", "promotion": False})
    cohort = first_1000(report["games"], POLICY["cohort_order"]) if readiness["status"] == "ready" else []
    assessment = readiness
    if cohort:
        assessment = {**readiness, **gate_scores(cohort, "joint_pair", inputs["integrity"]["violations"]),
                      "status": "assessed", "reason": "single_frozen_primary_analysis"}
        assessment["p0_available_scores"] = scores([(g["home_win"], g["selected"][P0]["home_win_probability"])
                                                      for g in cohort if P0 in g["selected"]])
        joint = sum(T1 in g["selected"] and bool(g["paired_p0"]) for g in cohort)
        p0_n, t1_n = (sum(track in g["selected"] for g in cohort) for track in (P0, T1))
        assessment["coverage_counts"] = {"eligible": 1000, "p0": p0_n, "t1": t1_n, "joint": joint,
                                         "p0_without_joint_pair": p0_n-joint, "t1_without_joint_pair": t1_n-joint}
        assessment["coverage_by"] = {}
        for dimension in ("month", "team", "status"):
            grouped = {}
            for g in cohort:
                keys = [g["official_date"][:7]] if dimension == "month" else [g["home_team_id"], g["away_team_id"]] if dimension == "team" else [g["state"]]
                for key in keys:
                    counts = grouped.setdefault(key, {"eligible": 0, "p0": 0, "t1": 0, "joint": 0})
                    counts["eligible"] += 1
                    counts["p0"] += int(P0 in g["selected"])
                    counts["t1"] += int(T1 in g["selected"])
                    counts["joint"] += int(T1 in g["selected"] and bool(g["paired_p0"]))
            assessment["coverage_by"][dimension] = grouped
    return event("prospective_checkpoint", {
        "evidence_cutoff": CUTOFF, "generated_at": generated_at, "evidence_commit": evidence_commit,
        "lock_event_id": lock["event_id"], "lock_publication": context["receipt"],
        "integrity_anchor": context["integrity_anchor"], "lock_lineage": context["lineage"],
        "report_sha256": digest(encoded(report)), "input_report": report,
        "private_file_sha256": inputs["private_file_sha256"], "calendar": inputs["calendar"],
        "integrity": inputs["integrity"], "cohort_ids": [g["game_id"] for g in cohort],
        "outcome_event_ids": {g["game_id"]: g["outcome_event_id"] for g in report["games"]},
        "selected_forecast_ids": {g["game_id"]: {**{k: r["event_id"] for k, r in g["selected"].items()},
            "paired_p0": g["paired_p0"]["event_id"] if g["paired_p0"] else None} for g in cohort},
        "assessment": assessment})


def finalize_checkpoint(root=ROOT):
    """Idempotent operator entry point: create one private checkpoint, never replace or retest it."""
    root = Path(root)
    existing = read_checkpoint(root)
    if existing is not None:
        return checkpoint_summary(existing)
    generated = now()
    if generated < timestamp(CUTOFF):
        return {"status": "insufficient_evidence", "reason": "awaiting_fixed_cutoff", "promotion": False}
    try:
        context = load_lock(root, CUTOFF)
    except LockNotPublished:
        return {"status": "insufficient_evidence", "reason": "lock_publication_unverified", "promotion": False}
    if context is None:
        return {"status": "insufficient_evidence", "reason": "missing_operational_lock", "promotion": False}
    directory = (root / CHECKPOINT_PATH).parent
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "checkpoint.lock").open("a") as mutex:
        fcntl.flock(mutex, fcntl.LOCK_EX)
        existing = read_checkpoint(root)
        if existing is not None:
            return checkpoint_summary(existing)
        evidence_commit = fixed_evidence_commit(root)
        inputs = snapshot_inputs(root, evidence_commit)
        checkpoint = build_checkpoint(inputs, context, evidence_commit, generated.isoformat())
        # Exclusive hard-link publication is atomic and cannot overwrite an existing checkpoint.
        with tempfile.NamedTemporaryFile(dir=directory, prefix="pending-", delete=True) as temporary:
            temporary.write(encoded(checkpoint) + b"\n")
            temporary.flush()
            os.fsync(temporary.fileno())
            os.link(temporary.name, root / CHECKPOINT_PATH)
            descriptor = os.open(directory, os.O_RDONLY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
        return checkpoint_summary(checkpoint)
