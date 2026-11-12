"""One frozen seasonal-reset T1 challenger; all new scores are development."""
import argparse
import copy
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from analyze_robustness import PRESERVED, analyze_track
from train_model import (build_features, digest, export_model, fit, load_data, metrics,
                         predict, predict_export, validate_data, write_json)
from train_preseason import FEATURES as PRIOR_FEATURES, build_preseason, load_totals, team_features, validate_totals, TOTALS

FEATURES = [*PRIOR_FEATURES, "current_run_diff_adjustment_difference"]
PLAN = "MODEL_RESET_PLAN.md"
SPEC = dict(name="season_reset_T1_C0.01", family="logistic", columns=FEATURES, C=.01)
P0 = dict(name="preseason_logistic_C0.01", family="logistic", columns=PRIOR_FEATURES, C=.01)


def initialize_state(season, totals):
    validate_totals(totals)
    prior = totals[totals.season == season - 1]
    if len(prior) != 30 or prior.team_id.nunique() != 30:
        raise ValueError("Need exactly 30 previous-season team summaries")
    teams = {}
    for row in prior.itertuples():
        wp, rd = team_features(row)
        teams[row.team_id] = dict(prior_win_rate=float(wp), prior_run_diff=float(rd), games=0, run_diff=0)
    return dict(season=season, processed_through_date=None, teams=teams, seen_game_ids=[], excluded_games=[])


def state_features(state, home, away):
    if home == away or home not in state["teams"] or away not in state["teams"]:
        raise ValueError("Unknown or identical teams")
    def vector(team):
        return np.array([team["prior_win_rate"], team["prior_run_diff"],
                         (team["run_diff"] - team["games"] * team["prior_run_diff"]) / (team["games"] + 30)])
    return vector(state["teams"][home]) - vector(state["teams"][away])


def apply_date(state, on_date, games, excluded=()):
    """Shared counter update; operational callers must use the verified wrapper."""
    current = date.fromisoformat(on_date)
    expected = date.fromisoformat(state["processed_through_date"]) + timedelta(days=1) if state["processed_through_date"] else date(state["season"], 1, 1)
    if current != expected or current.year != state["season"]:
        raise ValueError("Date batch must advance exactly one day in the initialized season")
    ids = [row["game_id"] for row in games] + [row["game_id"] for row in excluded]
    seen = set(state["seen_game_ids"])
    permanent = {row["game_id"]: row["reason"] for row in state["excluded_games"] if row["reason"] != "postponed"}
    repeated_result = any(row["game_id"] in seen for row in games)
    conflicting_exclusion = any(row["game_id"] in seen and permanent.get(row["game_id"]) != row["reason"] for row in excluded)
    if any(not isinstance(gid, str) or not gid for gid in ids) or len(set(ids)) != len(ids) or repeated_result or conflicting_exclusion:
        raise ValueError("Duplicate, repeated or invalid game identity")
    if games:
        validate_data(pd.DataFrame(games))
        if any(row["official_date"] != on_date or int(row["season"]) != state["season"] for row in games):
            raise ValueError("Game date or season differs from batch")
        for row in games:
            state_features(state, row["home_team_id"], row["away_team_id"])
    if any(row["reason"] not in {"cancelled", "postponed", "suspended", "forfeit", "tie", "upheld_protest"} for row in excluded):
        raise ValueError("Unsupported exclusion reason")
    updated = copy.deepcopy(state)
    for row in games:
        margin = int(row["home_score"] - row["away_score"])
        for team_id, sign in [(row["home_team_id"], 1), (row["away_team_id"], -1)]:
            team = updated["teams"][team_id]
            team["games"] += 1
            team["run_diff"] += sign * margin
    # A postponed game can retain its identity when it is rescheduled.
    postponed = {row["game_id"] for row in excluded if row["reason"] == "postponed"}
    updated["seen_game_ids"].extend([gid for gid in ids if gid not in seen and gid not in postponed])
    updated["excluded_games"].extend([{**row, "official_date": on_date} for row in excluded])
    updated["processed_through_date"] = on_date
    return updated


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Observation/cutoff timestamps need an explicit timezone")
    return parsed


def advance_verified_date(state, batch, cutoff_utc):
    cutoff = timestamp(cutoff_utc)
    if cutoff > datetime.now(timezone.utc):
        raise ValueError("Cannot certify a future issuance cutoff")
    required = {"official_date", "observed_at", "source_sha256", "source_total_games", "expected_game_ids",
                "completed_games", "excluded_games", "unknown_ids", "batch_complete"}
    if not required.issubset(batch):
        raise ValueError("Missing required date coverage witness")
    if batch.get("batch_complete") is not True or batch.get("unknown_ids") != []:
        raise ValueError("Date coverage is not verified complete")
    source_hash = batch.get("source_sha256", "")
    if len(source_hash) != 64 or any(c not in "0123456789abcdef" for c in source_hash):
        raise ValueError("Missing source snapshot SHA-256")
    games, excluded, expected = batch["completed_games"], batch["excluded_games"], batch["expected_game_ids"]
    actual = [r["game_id"] for r in games] + [r["game_id"] for r in excluded]
    if type(batch["source_total_games"]) is not int or batch["source_total_games"] != len(expected) or len(set(expected)) != len(expected) or set(expected) != set(actual):
        raise ValueError("Expected schedule identities do not reconcile with outcomes/exclusions")
    if any("observed_at" not in row for row in games):
        raise ValueError("Outcome lacks an observation timestamp")
    batch_observed = timestamp(batch["observed_at"])
    if batch_observed > cutoff or any(timestamp(r["observed_at"]) > batch_observed for r in games):
        raise ValueError("An outcome or batch was observed after the forecast cutoff")
    if date.fromisoformat(batch["official_date"]) > batch_observed.date() or any(
            date.fromisoformat(r["official_date"]) > timestamp(r["observed_at"]).date() for r in games):
        raise ValueError("Cannot certify a game/date before that calendar date was observed")
    if date.fromisoformat(batch["official_date"]) >= cutoff.date():
        raise ValueError("Cannot certify a current/future date as a prior-date batch")
    updated = apply_date(state, batch["official_date"], games, excluded)
    updated["last_batch_source_sha256"] = source_hash
    updated["last_batch_observed_at"] = batch["observed_at"]
    return updated


def score_state(state, model, home, away, official_date):
    target = date.fromisoformat(official_date)
    if target.year != state["season"] or state["processed_through_date"] != (target - timedelta(days=1)).isoformat():
        raise ValueError("Daily score unavailable: current-state coverage is not verified through yesterday")
    return predict_export(model, state_features(state, home, away))


def build_reset(games, totals):
    validate_data(games)
    output = []
    for year, season_games in games.groupby("season", sort=True):
        state = initialize_state(int(year), totals)
        by_date = {day: batch.sort_values("game_id").to_dict(orient="records") for day, batch in season_games.groupby("official_date")}
        current, end = date(int(year), 1, 1), date.fromisoformat(max(by_date))
        while current <= end:
            day = current.isoformat()
            batch = by_date.get(day, [])
            for game in batch:
                x = state_features(state, game["home_team_id"], game["away_team_id"])
                output.append({**game, **dict(zip(FEATURES, x))})
            # Complete historical archives verify empty dates; this is not a live observation timestamp.
            state = apply_date(state, day, batch)
            current += timedelta(days=1)
    return pd.DataFrame(output).sort_values(["official_date", "game_id"]).reset_index(drop=True)


def input_hashes():
    return dict(plan=digest(PLAN), games=digest("data/games.csv"), totals=digest(TOTALS), code=digest(__file__),
                v1_selection=digest("model_selection.json"), preseason_selection=digest("preseason_selection.json"),
                shared_model_code=digest("train_model.py"), preseason_code=digest("train_preseason.py"),
                robustness_code=digest("analyze_robustness.py"), requirements=digest("requirements.txt"))


def compare_years(max_year, years):
    totals, _ = load_totals()
    raw = load_data("data/games.csv")
    raw = raw[raw.season <= max_year]
    daily, _ = build_features(raw)
    frame = build_reset(raw[raw.season >= 2016], totals[totals.season < max_year])
    prior = build_preseason(raw[raw.season >= 2016], totals[totals.season < max_year])
    v1_spec = json.loads(Path("model_selection.json").read_text())["selected"]
    results, predictions = {}, []
    for year in years:
        train, test = frame[frame.season < year], frame[frame.season == year].copy()
        prior_train, prior_test = prior[prior.season < year], prior[prior.season == year]
        daily_train, daily_test = daily[(daily.season >= 2016) & (daily.season < year)], daily[daily.season == year]
        assert test.game_id.tolist() == prior_test.game_id.tolist() == daily_test.game_id.tolist()
        forecasts = dict(reset=predict(SPEC, fit(SPEC, train), test),
                         preseason=predict(P0, fit(P0, prior_train), prior_test),
                         v1=predict(v1_spec, fit(v1_spec, daily_train), daily_test),
                         reset_without_2020=predict(SPEC, fit(SPEC, train[train.season != 2020]), test))
        per_year = dict(n=len(test), training_n=len(train), excluded_2020_training_n=len(train[train.season != 2020]),
                        metrics={name: metrics(test.home_win, p) for name, p in forecasts.items()}, comparisons={},
                        coverage=dict(eligible_games=len(test), predicted_games=len(test), missing_inputs=0,
                                      fallback_count=0, historical_reconstruction=True))
        identity = ["game_id", "season", "official_date", "home_team_id", "away_team_id", "home_score", "away_score", "home_win", *FEATURES]
        for name, p in forecasts.items():
            test[name + "_probability"] = p
        saved = test[identity + [name + "_probability" for name in forecasts]].to_dict(orient="records")
        for label, candidate, comparator in [("vs_preseason", "reset", "preseason"), ("vs_v1", "reset", "v1"),
                                              ("without_2020_vs_reset", "reset_without_2020", "reset")]:
            per_year["comparisons"][label] = analyze_track([{**row, "home_win_probability": row[candidate + "_probability"],
                                                           "baseline_home_probability": row[comparator + "_probability"]} for row in saved])
        if year == 2025:
            for label, path in [("preseason", "preseason_holdout_predictions.json"), ("v1", "holdout_predictions.json")]:
                frozen = {row["game_id"]: row["home_win_probability"] for row in json.loads(Path(path).read_text())}
                np.testing.assert_allclose(forecasts[label], [frozen[gid] for gid in test.game_id], atol=1e-12, rtol=0)
            per_year["reference_replay_parity_verified"] = True
        results[str(year)] = per_year
        predictions.extend(saved)
        print(year, {name: round(score["log_loss"], 6) for name, score in per_year["metrics"].items()}, flush=True)
    return results, predictions, frame


def development():
    before = {path: digest(path) for path in PRESERVED}
    results, predictions, _ = compare_years(2024, [2023, 2024])
    scores = {name: metrics([r["home_win"] for r in predictions], [r[name + "_probability"] for r in predictions])
              for name in ["reset", "preseason", "v1", "reset_without_2020"]}
    candidate, baseline = scores["reset"], scores["preseason"]
    checks = dict(pooled_log_loss_gain=baseline["log_loss"] - candidate["log_loss"] >= .001,
                  no_fold_log_loss_harm=all(r["metrics"]["reset"]["log_loss"] - r["metrics"]["preseason"]["log_loss"] <= .002 for r in results.values()),
                  brier_harm=candidate["brier"] - baseline["brier"] <= .001,
                  ece_harm=candidate["ece"] - baseline["ece"] <= .01)
    assert before == {path: digest(path) for path in PRESERVED}
    write_json("reset_development.json", dict(status="reused_development_data", input_hashes=input_hashes(),
               frozen_artifact_hashes=before, years=results, pooled=scores, practical_criteria=checks,
               meets_practical_criteria=all(checks.values()), promotion="none; experimental shadow only after operational checks"))
    write_json("reset_development_predictions.json", predictions)
    print("Prespecified development criteria:", checks)


def exploratory():
    decision = json.loads(Path("reset_development.json").read_text())
    if input_hashes() != decision["input_hashes"]:
        raise ValueError("Frozen inputs/code changed after the development decision")
    before = {path: digest(path) for path in PRESERVED}
    if before != decision["frozen_artifact_hashes"]:
        raise ValueError("Original frozen artifacts changed after the development decision")
    results, predictions, frame = compare_years(2025, [2025])
    totals, manifest = load_totals()
    trained = fit(SPEC, frame)
    model = export_model(SPEC, trained)
    np.testing.assert_allclose([predict_export(model, x) for x in frame[FEATURES].to_numpy()], predict(SPEC, trained, frame), atol=1e-12, rtol=0)
    state = initialize_state(2027, totals)
    vectors = [dict(home_team_id=home, away_team_id=away, features=state_features(state, home, away).tolist(),
                    home_win_probability=predict_export(model, state_features(state, home, away)))
               for home in sorted(state["teams"]) for away in sorted(state["teams"]) if home != away]
    artifact = dict(schema_version=1, model_version="season-reset-t1-" + digest(TOTALS)[:12], model=model,
                    status="experimental_shadow_initialization_only", target_season=2027, input_season=2026,
                    trained_seasons=list(range(2016, 2026)), initial_state=state, initialization_vectors=vectors,
                    constants=dict(prior_pseudo_games=30, adjustment_pseudo_games=30),
                    state_contract="complete verified prior-date batches; no operational score until current coverage verified",
                    input_hashes=input_hashes(), runtime_source_sha256=digest(__file__), source_fetched_at=manifest["generated_at"],
                    promotion="none", source_usage="Derived inputs/probabilities only; raw MLB summaries remain local.")
    assert before == {path: digest(path) for path in PRESERVED}
    write_json("reset_exploratory_2025.json", dict(status="already_used_2025_development_not_untouched_test", years=results,
               input_hashes=input_hashes(), development_decision_sha256=digest("reset_development.json"), frozen_artifact_hashes=before))
    write_json("reset_exploratory_predictions.json", predictions)
    write_json("reset_artifact.json", artifact)
    print("Exported unpromoted shadow initialization; all original artifacts unchanged.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["development", "exploratory"])
    args = parser.parse_args()
    (development if args.stage == "development" else exploratory)()
