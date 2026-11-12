"""Read-only primary endpoint building blocks; unresolved policy cannot run inference."""

from datetime import date, timedelta
import json
from pathlib import Path
import re
import subprocess

from capture_forecasts import ROOT, digest, encoded, schedule_games, timestamp
from evaluate_prospective import P0, T1, scores, validate_event

REQUIRED_LOCK_FILES = {
    "preseason_artifact.json", "reset_artifact.json", "requirements.txt",
    "capture_forecasts.py", "capture_shadow.py", "expected_schedule.py", "train_reset.py",
    "evaluate_prospective.py", "prospective_endpoint.py", "analyze_robustness.py",
    "publication_membership.py", "train_model.py", "train_preseason.py", "fetch_data.py",
    "MODEL_RESET_PLAN.md", "SEASON_CALENDAR_EVIDENCE.md",
    "prospective_endpoint_policy.json",
}
POLICY_GAPS = ["cohort_order", "checkpoint_and_corrections", "coverage_population", "integrity_population"]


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


def load_lock(root, as_of):
    """Verify exact committed lock bytes and a pre-opening public receipt; never create a lock."""
    root = Path(root)
    path = root / "prospective_lock.json"
    if not path.exists():
        return None
    content = path.read_bytes()
    lock = json.loads(content)
    validate_event(lock, "prospective_lock")
    source = lock["source_commit"]
    if not re.fullmatch(r"[a-f0-9]{40}", source):
        raise ValueError("Lock requires a full immutable source commit")
    hashes = lock["files_sha256"]
    if not REQUIRED_LOCK_FILES <= set(hashes):
        raise ValueError("Lock omits model/runtime/protocol/decision evidence")
    for name, expected in hashes.items():
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError("Lock paths must stay inside the repository")
        committed = subprocess.check_output(["git", "show", f"{source}:{name}"], cwd=root)
        if digest(committed) != expected or (root / name).read_bytes() != committed:
            raise ValueError(f"Frozen source identity changed: {name}")
    policy = json.loads((root / "prospective_endpoint_policy.json").read_bytes())
    if policy.get("status") != "approved" or not policy.get("decision_evidence_path"):
        raise ValueError("Endpoint policy requires an explicit approved decision")
    if policy["decision_evidence_path"] not in hashes:
        raise ValueError("Council decision evidence is not locked")
    if lock["policy"] != policy:
        raise ValueError("Lock policy differs from the approved decision")
    if lock["opening_schedule_path"] not in hashes:
        raise ValueError("Opening-night schedule evidence is not locked")
    opening_games = schedule_games(json.loads((root / lock["opening_schedule_path"]).read_bytes()), "2027-03-24")
    if not opening_games or any(not g["scheduled_start"] for g in opening_games):
        raise ValueError("Opening-night first pitch is not established")
    opening = min(timestamp(g["scheduled_start"]) for g in opening_games)
    if timestamp(lock["recorded_at"]) >= opening:
        raise ValueError("Operational lock must precede opening night")
    if lock["regular_season_end"] != "2027-09-26":
        raise ValueError("Calendar extension requires a separately reviewed policy implementation")
    receipts = [json.loads(line) for line in (root / "publication_receipts.jsonl").read_text().splitlines()]
    for receipt in receipts:
        if (receipt.get("kind") == "verified_publication"
                and receipt.get("public_url") == "https://mlbpredictions.happybuddha1008.workers.dev"
                and receipt.get("public_assets_sha256", {}).get("/api/prospective-lock.json") == digest(content)
                and timestamp(lock["recorded_at"]) <= timestamp(receipt["verified_at"]) < opening
                and timestamp(receipt["verified_at"]) <= timestamp(as_of)):
            release = receipt["source_commit"]
            if not re.fullmatch(r"[a-f0-9]{40}", release):
                raise ValueError("Lock publication source must be immutable")
            if subprocess.check_output(["git", "show", f"{release}:prospective_lock.json"], cwd=root) != content:
                raise ValueError("Published lock differs from committed lock")
            return lock
    raise ValueError("No pre-opening receipt binds these exact committed lock bytes")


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


def primary_readiness(report, lock, checkpoint=None, previous_analysis=None):
    """No inference until unresolved policy and one immutable checkpoint are supplied."""
    result = {"status": "insufficient_evidence", "promotion": False, "required_completed_games": 1000,
              "policy_decisions_required": POLICY_GAPS, "reason": "missing_operational_lock"}
    if lock is None:
        return result
    policy = lock["policy"]
    unresolved = [key for key in POLICY_GAPS if not policy.get(key)]
    result["policy_decisions_required"] = unresolved
    if unresolved:
        result["reason"] = "unresolved_endpoint_policy"
        return result
    if checkpoint is None:
        result["reason"] = "missing_immutable_single_checkpoint"
        return result
    validate_event(checkpoint, "prospective_checkpoint")
    snapshot_hash = digest(encoded({k: v for k, v in report.items() if k != "primary_endpoint"}))
    if (checkpoint["lock_event_id"] != lock["event_id"] or checkpoint["report_sha256"] != snapshot_hash
            or checkpoint["as_of"] != report["evaluated_as_of"]):
        raise ValueError("Checkpoint does not bind this exact lock and input snapshot")
    if previous_analysis is not None:
        validate_event(previous_analysis, "prospective_analysis")
        if previous_analysis["checkpoint_event_id"] != checkpoint["event_id"]:
            raise ValueError("A different primary checkpoint was already analyzed")
        return {**result, "status": "already_assessed", "reason": "reuse_archived_primary_analysis",
                "analysis_event_id": previous_analysis["event_id"]}
    if (date.fromisoformat(checkpoint["coverage_through"]) >= timestamp(checkpoint["as_of"]).date()
            or checkpoint["coverage_through"] > lock["regular_season_end"]):
        raise ValueError("Checkpoint coverage horizon must be complete and within the locked calendar")
    missing = missing_dates(report["complete_result_dates"], checkpoint["coverage_through"])
    if missing:
        return {**result, "reason": "incomplete_date_coverage", "missing_dates": missing}
    in_scope = [g for g in report["games"] if g["official_date"] <= checkpoint["coverage_through"]]
    if (set(report["unknown_eligibility_game_ids"]) & {g["game_id"] for g in in_scope}
            or report["archive"]["outcomes_outside_expected_manifest"]):
        return {**result, "reason": "unknown_game_eligibility"}
    if any(not g["exclusion_reason"] and not g["outcome_event_id"] for g in in_scope):
        return {**result, "reason": "unresolved_expected_outcomes"}
    cohort = first_1000(in_scope, policy["cohort_order"])
    if len(cohort) < 1000:
        return {**result, "reason": "fewer_than_1000_eligible_games", "available_eligible_games": len(cohort)}
    # Council must define a verifiable trigger/correction rule before this adapter can open inference.
    return {**result, "reason": "checkpoint_trigger_policy_not_implemented",
            "candidate_cohort_ids": [g["game_id"] for g in cohort]}


def read_primary_status(report, root=ROOT):
    lock = load_lock(root, report["evaluated_as_of"])
    return primary_readiness(report, lock)
