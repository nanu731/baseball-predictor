"""Read-only, observed-date prospective diagnostics; never promotes a model."""

from collections import Counter
from datetime import date, datetime, timedelta, timezone
import json
import math
from pathlib import Path

from capture_forecasts import ROOT, digest, encoded, read_ledger, timestamp

P0 = "preseason_prior"
T1 = "experimental_shadow_t1"
SCHEDULE_KEYS = ("season", "official_date", "scheduled_start", "home_team_id", "away_team_id")


def same_schedule(a, b):
    return (str(a["game_id"]) == str(b["game_id"])
            and all(a.get(k) == b.get(k) for k in SCHEDULE_KEYS if k != "scheduled_start")
            and a.get("scheduled_start") is not None and b.get("scheduled_start") is not None
            and timestamp(a["scheduled_start"]) == timestamp(b["scheduled_start"]))


def validate_event(row, kind):
    if (row.get("kind") != kind or row.get("schema_version") != 1
            or row.get("event_id") != digest(encoded({k: v for k, v in row.items() if k != "event_id"}))):
        raise ValueError("Invalid event identity")


def scores(rows):
    """Fixed decile calibration and proper binary scores, with no empty-set estimates."""
    if not rows:
        return None
    n = len(rows)
    bins = []
    for index in range(10):
        group = [(y, p) for y, p in rows if min(int(p * 10), 9) == index]
        bins.append({"lower": index / 10, "upper": (index + 1) / 10, "n": len(group),
                     "mean_probability": sum(p for _, p in group) / len(group) if group else None,
                     "observed_home_win_rate": sum(y for y, _ in group) / len(group) if group else None})
    return {"n": n, "log_loss": -sum(y * math.log(p) + (1-y) * math.log1p(-p) for y, p in rows) / n,
            "brier": sum((y-p)**2 for y, p in rows) / n,
            "accuracy": sum(y == (p >= .5) for y, p in rows) / n,
            "calibration_bins": bins,
            "ece": sum(b["n"] * abs(b["mean_probability"] - b["observed_home_win_rate"])
                       for b in bins if b["n"]) / n}


def evaluate(manifest, observations, outcomes, p0, t1, memberships, identities, as_of):
    """Pure evaluator. Memberships and expected-game sources are independently verified upstream."""
    now = timestamp(as_of)
    if manifest["coverage_scope"] != "selected_observed_dates":
        raise ValueError("Only explicit selected-date coverage is currently supported")
    for kind, rows in (("schedule_observation", observations), ("outcome", outcomes),
                       ("forecast", p0), ("forecast", t1)):
        for row in rows:
            validate_event(row, kind)
    observations = [r for r in observations if timestamp(r["recorded_at"]) <= now]
    outcomes = [r for r in outcomes if timestamp(r["recorded_at"]) <= now
                and timestamp(r["observed_at"]) <= now]
    p0 = [r for r in p0 if timestamp(r["recorded_at"]) <= now]
    t1 = [r for r in t1 if timestamp(r["recorded_at"]) <= now]
    paired = [r["paired_p0"] for r in t1]
    for row in paired:
        validate_event(row, "forecast")
    forecasts = {r["event_id"]: r for r in p0 + paired + t1}
    public = {}
    for member in memberships:
        key = member["forecast_event_id"], member["forecast_type"], member["artifact_sha256"]
        verified = timestamp(member["verified_at"])
        if verified <= now and (key not in public or verified < timestamp(public[key]["verified_at"])):
            public[key] = member
    expected, histories = {}, {}
    for row in sorted(manifest["expected_games"], key=lambda r: timestamp(r["observed_at"])):
        if timestamp(row["observed_at"]) <= now:
            gid = str(row["game_id"])
            expected[gid] = row
            histories.setdefault(gid, []).append(row)
    for row in observations:
        histories.setdefault(str(row["game_id"]), []).append(row)
    # Append-only outcome corrections replace labels only in the as-of view, never on disk.
    resolved = {}
    for row in sorted(outcomes, key=lambda r: (timestamp(r["observed_at"]), timestamp(r["recorded_at"]))):
        home, away = row["home_score"], row["away_score"]
        if (type(home) is not int or type(away) is not int or min(home, away) < 0
                or row["home_win"] != (None if home == away else int(home > away))
                or row["state"] != "completed" or date.fromisoformat(row["official_date"]) > now.date()
                or (row.get("scheduled_start") and timestamp(row["scheduled_start"]) > timestamp(row["observed_at"]))):
            raise ValueError("Invalid completed outcome")
        resolved[str(row["game_id"])] = row
    rejected = []

    def eligible_forecast(row, game):
        reason = None
        track = row["forecast_type"]
        issued = timestamp(row["issued_at"])
        cutoff = timestamp(game["scheduled_start"]) - timedelta(minutes=60)
        identity = identities.get(track)
        member = public.get((row["event_id"], track, row["artifact_sha256"]))
        probability = row["home_win_probability"]
        if not identity or any(row.get(k) != v for k, v in identity.items()):
            reason = "wrong_model_identity"
        elif not same_schedule(row, game) or row.get("state") != "upcoming" or row.get("start_time_tbd"):
            reason = "superseded_or_ineligible_schedule"
        elif type(probability) not in (int, float) or not math.isfinite(probability) or not 0 < probability < 1:
            reason = "invalid_probability"
        elif issued > cutoff or timestamp(row["recorded_at"]) > cutoff:
            reason = "late_issuance_or_recording"
        elif timestamp(row["recorded_at"]) < issued or timestamp(row["source_fetched_at"]) > issued:
            reason = "future_input_or_invalid_clock"
        elif row.get("input_cutoff_at") and timestamp(row["input_cutoff_at"]) > issued:
            reason = "future_input_or_invalid_clock"
        elif track == T1 and (row.get("processed_through_date") !=
                               (date.fromisoformat(game["official_date"]) - timedelta(days=1)).isoformat()
                               or date.fromisoformat(game["official_date"]) > issued.date()
                               or timestamp(row["intended_cutoff_at"]) != cutoff):
            reason = "invalid_shadow_state_horizon"
        elif any(r["state"] in {"started", "completed", "suspended"}
                 and timestamp(r.get("recorded_at", r.get("observed_at"))) <= issued
                 for r in histories.get(str(game["game_id"]), [])):
            reason = "issued_after_observed_start"
        elif member is None:
            reason = "publication_unverified"
        elif timestamp(member["verified_at"]) > cutoff:
            reason = "late_publication"
        elif timestamp(member["verified_at"]) < issued:
            reason = "publication_precedes_issuance"
        if reason:
            rejected.append({"event_id": row["event_id"], "game_id": str(row["game_id"]), "reason": reason})
            return False
        return True

    games = []
    for gid, expected_game in sorted(expected.items()):
        outcome = resolved.get(gid)
        game = expected_game
        reason = None
        history = histories.get(gid, [])
        if game.get("missing_from_latest_snapshot"):
            reason = "missing_from_latest_snapshot"
        elif any(r["state"] == "suspended" or r.get("resumed") for r in history):
            reason = "suspended_or_resumed"
        elif game["state"] in {"cancelled", "postponed", "unknown"}:
            reason = game["state"]
        elif game.get("coded_game_state") in {"Q", "R"}:
            reason = "forfeit_or_protest"
        elif not game.get("scheduled_start") or game.get("start_time_tbd"):
            reason = "unknown_start"
        elif outcome and not same_schedule(outcome, game):
            reason = "outcome_schedule_mismatch"
        elif outcome and outcome["home_win"] is None:
            reason = "tie"
        selected = {}
        if not reason:
            candidates = [r for r in forecasts.values() if str(r["game_id"]) == gid and eligible_forecast(r, game)]
            for track in (P0, T1):
                matches = [r for r in candidates if r["forecast_type"] == track]
                if matches:
                    selected[track] = sorted(matches, key=lambda r: timestamp(r["issued_at"]))[-1]
        shadow = selected.get(T1)
        paired_p0 = shadow.get("paired_p0") if shadow else None
        paired_valid = bool(shadow and any(r["event_id"] == paired_p0["event_id"] for r in candidates)
                            and same_schedule(shadow, paired_p0)
                            and timestamp(shadow["issued_at"]) == timestamp(paired_p0["issued_at"]))
        games.append({"game_id": gid, "official_date": game["official_date"],
                      "scheduled_start": game.get("scheduled_start"),
                      "home_team_id": game["home_team_id"], "away_team_id": game["away_team_id"],
                      "state": game["state"], "exclusion_reason": reason,
                      "cutoff_passed": bool(game.get("scheduled_start") and now >= timestamp(game["scheduled_start"]) - timedelta(minutes=60)),
                      "outcome_event_id": outcome["event_id"] if outcome else None,
                      "home_win": outcome["home_win"] if outcome else None,
                      "selected": {k: {"event_id": r["event_id"], "home_win_probability": r["home_win_probability"],
                                       "verified_at": public[(r["event_id"], k, r["artifact_sha256"])]["verified_at"]}
                                   for k, r in selected.items()},
                      "paired_p0": {"event_id": paired_p0["event_id"], "home_win_probability": paired_p0["home_win_probability"]} if paired_valid else None})
    eligible = [g for g in games if not g["exclusion_reason"]]
    completed = [g for g in eligible if g["outcome_event_id"]]
    due = [g for g in eligible if g["cutoff_passed"]]

    def coverage(rows):
        return {"eligible_games": len(rows), **{track: {"timely_public_forecasts": sum(track in g["selected"] for g in rows),
                    "missing_forecasts": sum(track not in g["selected"] for g in rows),
                    "fraction": sum(track in g["selected"] for g in rows) / len(rows) if rows else None} for track in (P0, T1)}}

    matched = [g for g in completed if T1 in g["selected"] and g["paired_p0"]]
    paired_scores = {P0: scores([(g["home_win"], g["paired_p0"]["home_win_probability"]) for g in matched]),
                     T1: scores([(g["home_win"], g["selected"][T1]["home_win_probability"]) for g in matched])}
    groups = {}
    for dimension in ("month", "team", "status"):
        keys = sorted({v for g in eligible for v in ([g["official_date"][:7]] if dimension == "month" else
                       [g["home_team_id"], g["away_team_id"]] if dimension == "team" else [g["state"]])})
        groups[dimension] = {k: coverage([g for g in due if k in ([g["official_date"][:7]] if dimension == "month" else
                      [g["home_team_id"], g["away_team_id"]] if dimension == "team" else [g["state"]])]) for k in keys}
    return {"schema_version": 1, "evaluated_as_of": now.isoformat(), "status": "descriptive_only" if completed else "insufficient_evidence",
            "coverage_scope": manifest["coverage_scope"], "covered_dates": manifest["covered_dates"],
            "complete_result_dates": manifest["complete_result_dates"], "source_snapshots": manifest["source_snapshots"],
            "full_season_coverage": "unknown", "unobserved_dates": "unknown_coverage",
            "primary_endpoint": {"status": "not_assessed", "reason": "No verified full-season denominator and pre-opening schedule lock; no automatic promotion",
                                 "required_completed_games": 1000, "promotion": False},
            "archive": {"p0_forecast_records": len(p0), "t1_forecast_records": len(t1), "outcome_records": len(outcomes),
                        "resolved_game_outcomes": len(resolved), "expected_games": len(expected),
                        "outcomes_outside_expected_manifest": sorted(set(resolved) - set(expected))},
            "unknown_eligibility_game_ids": [g["game_id"] for g in games if g["exclusion_reason"] in
                                             {"missing_from_latest_snapshot", "unknown_start", "unknown", "outcome_schedule_mismatch"}],
            "observed_cohort": {"observed_games": len(games), "p0_timely_public_records": sum(P0 in g["selected"] for g in games),
                                "t1_timely_public_records": sum(T1 in g["selected"] for g in games),
                                "not_a_completed_game_coverage_rate": True},
            "known_eligible_cohort": coverage(eligible), "cutoff_passed_coverage": coverage(due),
            "completed_eligible_coverage": coverage(completed), "coverage_by": groups,
            "excluded_games": dict(Counter(g["exclusion_reason"] for g in games if g["exclusion_reason"])),
            "p0_available_completed_scores": scores([(g["home_win"], g["selected"][P0]["home_win_probability"])
                                                       for g in completed if P0 in g["selected"]]),
            "matched_game_ids": [g["game_id"] for g in matched], "paired_scores": paired_scores,
            "rejected_forecasts": rejected, "games": games}


def evaluate_root(root=ROOT, as_of=None, *, include_primary=True):
    from expected_schedule import expected_schedule_manifest
    from publication_membership import verified_membership

    root = Path(root)
    as_of = as_of or datetime.now(timezone.utc).isoformat()
    inputs = {name: (root / name).read_bytes() for name in (
        "forecast_ledger.jsonl", "t1_forecast_ledger.jsonl", "game_observations.jsonl", "outcome_ledger.jsonl",
        "publication_receipts.jsonl", "preseason_artifact.json", "reset_artifact.json")}
    identities = {track: {"artifact_sha256": digest(inputs[name]), "model_version": json.loads(inputs[name])["model_version"]}
                  for track, name in ((P0, "preseason_artifact.json"), (T1, "reset_artifact.json"))}
    result = evaluate(expected_schedule_manifest(root, as_of),
                      read_ledger(root / "game_observations.jsonl", "schedule_observation"),
                      read_ledger(root / "outcome_ledger.jsonl", "outcome"),
                      read_ledger(root / "forecast_ledger.jsonl", "forecast"),
                      read_ledger(root / "t1_forecast_ledger.jsonl", "forecast"),
                      verified_membership(root, as_of=as_of), identities, as_of)
    if any((root / name).read_bytes() != content for name, content in inputs.items()):
        raise ValueError("Inputs changed during evaluation; retry against a stable archive")
    result["input_sha256"] = {name: digest(content) for name, content in inputs.items()}
    result["model_identities"] = identities
    if include_primary:
        from prospective_endpoint import read_primary_status
        result["primary_endpoint"] = read_primary_status(result, root)
    return result


if __name__ == "__main__":
    result = evaluate_root()
    (ROOT / "prospective_evaluation.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "coverage_scope", "archive", "completed_eligible_coverage")}, indent=2))
