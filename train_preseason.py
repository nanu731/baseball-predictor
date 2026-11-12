"""Separate, fixed preseason forecasts from previous full-season team totals."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from train_model import (digest, export_model, fit, intervals, load_data, metrics,
                         predict, predict_export, validate_data, write_json)

FEATURES = ["prior_win_pct_difference", "prior_run_diff_difference"]
TOTALS = Path("data/preseason_team_totals.csv")
PLAN = "MODEL_PRESEASON_PLAN.md"


def validate_totals(totals):
    columns = ["wins", "losses", "ties", "games_played", "runs_scored", "runs_allowed"]
    if totals.empty or totals[["season", "team_id"] + columns].isna().any().any():
        raise ValueError("Missing preseason totals")
    values = totals[columns].to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values < 0).any() or (values % 1 != 0).any():
        raise ValueError("Totals must be finite nonnegative integers")
    if totals.duplicated(["season", "team_id"]).any():
        raise ValueError("Duplicate team-season totals")
    if not (totals.games_played == totals.wins + totals.losses + totals.ties).all() or (totals.games_played <= 0).any():
        raise ValueError("Games must equal wins plus losses plus ties")
    for _, season in totals.groupby("season"):
        if len(season) != 30 or season.wins.sum() != season.losses.sum() or season.runs_scored.sum() != season.runs_allowed.sum():
            raise ValueError("Incomplete or unbalanced league totals")


def load_totals():
    manifest = json.loads(TOTALS.with_name("preseason_manifest.json").read_text())
    if digest(TOTALS) != manifest["csv_sha256"]:
        raise ValueError("Preseason dataset checksum differs from manifest")
    totals = pd.read_csv(TOTALS, dtype={"team_id": str})
    validate_totals(totals)
    if set(totals.season) != set(range(2015, 2027)):
        raise ValueError("Expected complete 2015–2026 preseason source coverage")
    return totals, manifest


def team_features(row):
    return np.array([(row.wins + 0.5 * row.ties + 15) / (row.games_played + 30),
                     (row.runs_scored - row.runs_allowed) / (row.games_played + 30)])


def build_preseason(games, totals):
    validate_data(games)
    validate_totals(totals)
    lookup = {(int(row.season), row.team_id): team_features(row) for row in totals.itertuples()}
    result = games.sort_values(["official_date", "game_id"]).reset_index(drop=True).copy()
    rows = []
    for game in result.itertuples():
        try:
            rows.append(lookup[(game.season - 1, game.home_team_id)] - lookup[(game.season - 1, game.away_team_id)])
        except KeyError as error:
            raise ValueError("Missing previous-season team totals") from error
    result[FEATURES] = np.asarray(rows)
    result["home_win"] = (result.home_score > result.away_score).astype(int)
    return result


def select():
    totals, _ = load_totals()
    games = load_data("data/games.csv")
    frame = build_preseason(games[(games.season >= 2016) & (games.season <= 2024)], totals[totals.season <= 2023])
    results = []
    for c in [0.01, 0.1, 1]:
        spec = dict(name=f"preseason_logistic_C{c}", family="logistic", columns=FEATURES, C=c)
        y, p, folds = [], [], {}
        for year in [2023, 2024]:
            train, validation = frame[frame.season < year], frame[frame.season == year]
            prediction = predict(spec, fit(spec, train), validation)
            y.extend(validation.home_win)
            p.extend(prediction)
            folds[str(year)] = metrics(validation.home_win, prediction)
        results.append(dict(spec=spec, validation=metrics(y, p), folds=folds))
        print(spec["name"], results[-1]["validation"]["log_loss"], flush=True)
    best = min(row["validation"]["log_loss"] for row in results)
    selected = next(row["spec"] for row in results if row["validation"]["log_loss"] <= best + 0.001)
    write_json("preseason_selection.json", dict(selected=selected, candidates=results, plan_sha256=digest(PLAN),
               totals_sha256=digest(TOTALS), games_sha256=digest("data/games.csv")))


def evaluate():
    selection = json.loads(Path("preseason_selection.json").read_text())
    if selection["plan_sha256"] != digest(PLAN) or selection["totals_sha256"] != digest(TOTALS) or selection["games_sha256"] != digest("data/games.csv"):
        raise ValueError("Frozen preseason experiment inputs changed")
    totals, manifest = load_totals()
    games = load_data("data/games.csv")
    frame = build_preseason(games[games.season >= 2016], totals[totals.season <= 2024])
    train, test = frame[frame.season <= 2024], frame[frame.season == 2025].copy()
    spec = selection["selected"]
    evaluated = fit(spec, train)
    p = predict(spec, evaluated, test)
    baseline = np.full(len(test), train.home_win.mean())
    result = dict(selected=spec, validation_candidates=selection["candidates"], holdout=metrics(test.home_win, p),
                  baselines=dict(home_frequency=metrics(test.home_win, baseline)),
                  confidence_intervals_95=intervals(test, p, baseline), monthly={},
                  evaluated_model=export_model(spec, evaluated), sample_sizes=frame.groupby("season").size().to_dict(),
                  split=dict(training=list(range(2016, 2025)), validation=[2023, 2024], holdout=[2025]),
                  plan_sha256=digest(PLAN), totals_sha256=digest(TOTALS), games_sha256=digest("data/games.csv"),
                  training_code_sha256=digest(__file__), shared_training_code_sha256=digest("train_model.py"),
                  requirements_sha256=digest("requirements.txt"), data_manifest=manifest,
                  prediction_type="fixed_preseason_prior")
    for month in sorted(set(test.official_date.str[:7])):
        mask = test.official_date.str.startswith(month)
        result["monthly"][month] = metrics(test.loc[mask, "home_win"], p[mask])
    test["home_win_probability"], test["baseline_home_probability"] = p, baseline
    replay_columns = ["game_id", "season", "official_date", "home_team_id", "away_team_id", "home_score", "away_score", "home_win", "home_win_probability", "baseline_home_probability"] + FEATURES
    write_json("preseason_holdout_predictions.json", test[replay_columns].to_dict(orient="records"))
    model = fit(spec, frame)
    exported = export_model(spec, model)
    np.testing.assert_allclose([predict_export(exported, row) for row in test[FEATURES].to_numpy()], predict(spec, model, test), atol=1e-12, rtol=0)
    current = {row.team_id: team_features(row) for row in totals[totals.season == 2026].itertuples()}
    matchups = [dict(home_team_id=home, away_team_id=away, features=(current[home] - current[away]).tolist(),
                     home_win_probability=predict_export(exported, current[home] - current[away]))
                for home in sorted(current) for away in sorted(current) if home != away]
    source = next(row for row in manifest["seasons"] if row["season"] == 2026)
    artifact = dict(schema_version=1, model_version="mlb-preseason-v1-" + digest(TOTALS)[:12], model=exported,
                    target_season=2027, input_season=2026, trained_seasons=list(range(2016, 2026)),
                    projection_status="preseason_prior", preseason_matchups=matchups,
                    source_fetched_at=source["fetched_at"], source_sha256=source["sha256"], totals_sha256=digest(TOTALS),
                    publication_status="derived_probabilities_only",
                    source_usage="Personal noncommercial fan project; raw MLB snapshot stays local; no broad license or MLB endorsement asserted.",
                    limitations=["Fixed preseason prior from 2026 totals; no 2027 results or game-day updates.",
                                 "No offseason roster, starting pitcher, lineup, injury, weather or bullpen adjustments.",
                                 "Only derived probabilities are published; raw MLB standings are not redistributed.",
                                 "Historical results do not guarantee 2027 accuracy."])
    write_json("preseason_artifact.json", artifact)
    write_json("preseason_metrics.json", result)
    print(json.dumps(dict(selected=spec["name"], holdout=result["holdout"], intervals=result["confidence_intervals_95"]), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["select", "evaluate"])
    args = parser.parse_args()
    (select if args.stage == "select" else evaluate)()
