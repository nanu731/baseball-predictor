"""Chronological MLB experiment. Run selection before the one-time evaluation."""
import argparse
import copy
import hashlib
import json
import platform
import subprocess
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss, confusion_matrix, log_loss, roc_auc_score
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from fetch_data import KNOWN_TEAM_IDS
from frozen_documents import read_frozen_bytes

FEATURES = ["elo_difference", "season_win_pct_difference", "season_run_diff_difference",
            "recent_run_diff_difference", "rest_days_difference"]
SEED = 42


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def digest(path):
    return hashlib.sha256(read_frozen_bytes(path)).hexdigest()


def load_data(path):
    manifest = json.loads(Path(path).with_name("manifest.json").read_text())
    if manifest["csv_sha256"] != digest(path):
        raise ValueError("Dataset checksum differs from collector manifest")
    if not all(season["published_season_archive"] for season in manifest["seasons"]):
        raise ValueError("Dataset includes an unverified season archive")
    return pd.read_csv(path, dtype={"home_team_id": str, "away_team_id": str})


def new_team():
    return dict(elo=1500.0, games=0, wins=0, run_diff=0, prior_win_pct=0.5,
                prior_run_diff=0.0, recent=[], last_date=None)


def offseason(state):
    for team in state.values():
        team["elo"] = 1500 + (team["elo"] - 1500) * 2 / 3
        team["prior_win_pct"] = 0.5 + 0.5 * ((team["wins"] / team["games"])
                                            - 0.5) if team["games"] else 0.5 + 0.5 * (team["prior_win_pct"] - 0.5)
        team["prior_run_diff"] = 0.5 * (team["run_diff"] / team["games"]
                                            if team["games"] else team["prior_run_diff"])
        team.update(games=0, wins=0, run_diff=0, recent=[], last_date=None)


def features(home, away, on_date):
    def team_values(team):
        rest = min(7, (date.fromisoformat(on_date) - date.fromisoformat(team["last_date"])).days) if team["last_date"] else 7
        return np.array([team["elo"],
                         (team["wins"] + 30 * team["prior_win_pct"]) / (team["games"] + 30),
                         (team["run_diff"] + 30 * team["prior_run_diff"]) / (team["games"] + 30),
                         sum(team["recent"]) / (len(team["recent"]) + 20), rest])
    return team_values(home) - team_values(away)


def validate_data(frame):
    required = ["game_id", "season", "official_date", "home_team_id", "away_team_id", "home_score", "away_score"]
    if frame.empty or any(column not in frame for column in required):
        raise ValueError("Missing game rows or required columns")
    if frame[required].isna().any().any() or frame.game_id.duplicated().any():
        raise ValueError("Null required values or duplicate game IDs")
    if not frame[["home_team_id", "away_team_id"]].isin(KNOWN_TEAM_IDS).all().all():
        raise ValueError("Game teams must be known canonical franchises")
    if (frame.home_team_id == frame.away_team_id).any():
        raise ValueError("A team cannot play itself")
    for column in ["season", "home_score", "away_score"]:
        values = pd.to_numeric(frame[column], errors="raise")
        if ((values < 0) | (values % 1 != 0)).any():
            raise ValueError("Scores and seasons must be nonnegative integers")
    if (frame.home_score == frame.away_score).any():
        raise ValueError("Tied games do not have a winner")
    for row in frame.itertuples():
        if date.fromisoformat(row.official_date).year != int(row.season):
            raise ValueError("Date and season disagree")
    if "home_win" in frame and not np.array_equal(frame.home_win.astype(int), (frame.home_score > frame.away_score).astype(int)):
        raise ValueError("Winner label disagrees with scores")


def build_features(frame):
    validate_data(frame)
    frame = frame.sort_values(["official_date", "game_id"]).reset_index(drop=True)
    state, rows, current_season = {}, [], None
    for on_date, games in frame.groupby("official_date", sort=True):
        season = int(games.season.iloc[0])
        if current_season is not None:
            for _ in range(current_season, season):
                offseason(state)
        current_season = season
        for row in games.itertuples():
            state.setdefault(row.home_team_id, new_team())
            state.setdefault(row.away_team_id, new_team())
        changes = []
        # Freeze the whole date, including doubleheaders, before any result update.
        for row in games.itertuples():
            home, away = state[row.home_team_id], state[row.away_team_id]
            x = features(home, away, on_date)
            win = int(row.home_score > row.away_score)
            probability = 1 / (1 + 10 ** (-(x[0] + 35) / 400))
            rows.append(dict(game_id=row.game_id, season=season, official_date=on_date,
                             home_team_id=row.home_team_id, away_team_id=row.away_team_id,
                             home_score=int(row.home_score), away_score=int(row.away_score),
                             home_win=win, **dict(zip(FEATURES, x))))
            changes.append((row, 20 * (win - probability)))
        for row, delta in changes:
            margin = int(row.home_score - row.away_score)
            for team_id, sign in [(row.home_team_id, 1), (row.away_team_id, -1)]:
                team = state[team_id]
                team["elo"] += sign * delta
                team["games"] += 1
                team["wins"] += int(sign * margin > 0)
                team["run_diff"] += sign * margin
                team["recent"] = (team["recent"] + [sign * margin])[-20:]
                team["last_date"] = on_date
    return pd.DataFrame(rows), state


def candidates():
    specs = [dict(name="home_frequency", family="baseline", columns=FEATURES),
             dict(name="elo", family="elo", columns=FEATURES)]
    for columns, subset in [([FEATURES[0]], "core"), (FEATURES, "full")]:
        for c in [0.01, 0.1, 1]:
            specs.append(dict(name=f"logistic_{subset}_C{c}", family="logistic", columns=columns, C=c))
    specs.append(dict(name="linear_probability", family="linear", columns=FEATURES))
    for family, sizes in [("tree", [2, 3]), ("forest", [3, 6]), ("boosting", [1, 2]), ("neural", [8, 16])]:
        for size in sizes:
            specs.append(dict(name=f"{family}_{size}", family=family, columns=FEATURES, size=size))
    return specs


def fit(spec, frame):
    family = spec["family"]
    x, y = frame[spec["columns"]], frame.home_win
    if family == "baseline":
        return float(y.mean())
    if family == "elo":
        return None
    if family == "logistic":
        model = make_pipeline(StandardScaler(), LogisticRegression(C=spec["C"], max_iter=2000, random_state=SEED))
    elif family == "linear":
        model = LinearRegression()
    elif family == "tree":
        model = DecisionTreeClassifier(max_depth=spec["size"], min_samples_leaf=200, random_state=SEED)
    elif family == "forest":
        model = RandomForestClassifier(n_estimators=200, max_depth=spec["size"], min_samples_leaf=100, random_state=SEED, n_jobs=1)
    elif family == "boosting":
        model = GradientBoostingClassifier(n_estimators=100, learning_rate=0.03, max_depth=spec["size"], min_samples_leaf=100, random_state=SEED)
    else:
        model = make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(spec["size"],), activation="tanh", alpha=10, solver="lbfgs", max_iter=2000, random_state=SEED))
    return model.fit(x, y)


def predict(spec, model, frame):
    x = frame[spec["columns"]]
    if spec["family"] == "baseline":
        p = np.full(len(frame), model)
    elif spec["family"] == "elo":
        p = 1 / (1 + 10 ** (-(frame.elo_difference.to_numpy() + 35) / 400))
    elif spec["family"] == "linear":
        p = model.predict(x)
    else:
        p = model.predict_proba(x)[:, 1]
    return np.clip(p, 0.01, 0.99)


def metrics(y, p):
    y, p = np.asarray(y), np.asarray(p)
    bins = []
    bin_ids = np.minimum((p * 10).astype(int), 9)
    for bin_id in range(10):
        lower = bin_id / 10
        mask = bin_ids == bin_id
        if mask.any():
            bins.append(dict(lower=float(lower), upper=float(lower + 0.1), n=int(mask.sum()),
                             mean_probability=float(p[mask].mean()), observed_home_win_rate=float(y[mask].mean())))
    return dict(n=len(y), accuracy=float(accuracy_score(y, p >= 0.5)), log_loss=float(log_loss(y, p, labels=[0, 1])),
                brier=float(brier_score_loss(y, p)), roc_auc=float(roc_auc_score(y, p)) if len(set(y)) > 1 else None,
                confusion_matrix=confusion_matrix(y, p >= 0.5, labels=[0, 1]).tolist(), calibration_bins=bins,
                ece=sum(b["n"] * abs(b["mean_probability"] - b["observed_home_win_rate"]) for b in bins) / len(y))


def intervals(frame, p, baseline):
    y = frame.home_win.to_numpy()
    loss = -(y * np.log(p) + (1 - y) * np.log(1 - p))
    base_loss = -(y * np.log(baseline) + (1 - y) * np.log(1 - baseline))
    values = pd.DataFrame(dict(date=frame.official_date.to_numpy(), accuracy=(y == (p >= 0.5)).astype(float),
                               log_loss=loss, brier=(y - p) ** 2, log_loss_difference_vs_baseline=loss - base_loss, n=1))
    grouped = values.groupby("date").sum().to_numpy()
    rng = np.random.default_rng(SEED)
    draws = grouped[rng.integers(0, len(grouped), size=(2000, len(grouped)))].sum(axis=1)
    limits = np.quantile(draws[:, :-1] / draws[:, -1:], [0.025, 0.975], axis=0)
    return {name: limits[:, i].tolist() for i, name in enumerate(values.columns[1:-1])}


def export_model(spec, model):
    family = spec["family"]
    result = dict(type=family, feature_names=spec["columns"], probability_clip=[0.01, 0.99])
    if family == "baseline":
        result["probability"] = model
    elif family == "elo":
        result.update(home_advantage=35, scale=400)
    elif family in ["logistic", "linear"]:
        if family == "logistic":
            scaler, estimator = model.steps[0][1], model.steps[1][1]
            coefficient = estimator.coef_[0] / scaler.scale_
            intercept = float(estimator.intercept_[0] - np.dot(coefficient, scaler.mean_))
        else:
            coefficient, intercept = model.coef_, float(model.intercept_)
        result.update(coefficients=coefficient.tolist(), intercept=intercept)
    elif family == "neural":
        scaler, estimator = model.steps[0][1], model.steps[1][1]
        result.update(mean=scaler.mean_.tolist(), scale=scaler.scale_.tolist(),
                      weights=[x.tolist() for x in estimator.coefs_], biases=[x.tolist() for x in estimator.intercepts_])
    else:
        estimators = [model] if family == "tree" else list(model.estimators_.ravel()) if family == "boosting" else model.estimators_
        trees = []
        for estimator in estimators:
            tree = estimator.tree_
            values = tree.value[:, 0, 0] if family == "boosting" else tree.value[:, 0, 1] / tree.value[:, 0, :].sum(axis=1)
            trees.append(dict(left=tree.children_left.tolist(), right=tree.children_right.tolist(),
                              feature=tree.feature.tolist(), threshold=tree.threshold.tolist(), value=values.tolist()))
        result["trees"] = trees
        if family == "boosting":
            prior = model.init_.class_prior_[1]
            result.update(intercept=float(np.log(prior / (1 - prior))), learning_rate=model.learning_rate)
    return result


def predict_export(model, feature_values):
    x = np.asarray(feature_values, dtype=float)
    if x.shape != (len(model["feature_names"]),) or not np.isfinite(x).all():
        raise ValueError("Features must match schema and be finite")
    family = model["type"]
    if family == "baseline":
        p = model["probability"]
    elif family == "elo":
        p = 1 / (1 + 10 ** (-(x[0] + model["home_advantage"]) / model["scale"]))
    elif family in ["logistic", "linear"]:
        p = model["intercept"] + np.dot(x, model["coefficients"])
        if family == "logistic":
            p = 1 / (1 + np.exp(-np.clip(p, -700, 700)))
    elif family == "neural":
        hidden = np.tanh(((x - model["mean"]) / model["scale"]) @ np.array(model["weights"][0]) + model["biases"][0])
        logit = float((hidden @ np.array(model["weights"][1]) + model["biases"][1])[0])
        p = 1 / (1 + np.exp(-np.clip(logit, -700, 700)))
    else:
        values = []
        # sklearn tree prediction first casts its inputs to float32.
        x = x.astype(np.float32)
        for tree in model["trees"]:
            node = 0
            while tree["left"][node] != -1:
                node = tree["left"][node] if x[tree["feature"][node]] <= tree["threshold"][node] else tree["right"][node]
            values.append(tree["value"][node])
        p = np.mean(values)
        if family == "boosting":
            p = 1 / (1 + np.exp(-(model["intercept"] + model["learning_rate"] * sum(values))))
    return float(np.clip(p, *model["probability_clip"]))


def select(data_path):
    raw = load_data(data_path)
    # No holdout labels enter feature construction or model selection.
    frame, _ = build_features(raw[raw.season <= 2024])
    results = []
    for spec in candidates():
        labels, probabilities, fold_metrics = [], [], {}
        for year in [2023, 2024]:
            train = frame[(frame.season >= 2016) & (frame.season < year)]
            validation = frame[frame.season == year]
            p = predict(spec, fit(spec, train), validation)
            labels.extend(validation.home_win)
            probabilities.extend(p)
            fold_metrics[str(year)] = metrics(validation.home_win, p)
        score = metrics(labels, probabilities)
        results.append(dict(spec=spec, validation=score, folds=fold_metrics))
        print(spec["name"], round(score["log_loss"], 6), flush=True)
    best = min(row["validation"]["log_loss"] for row in results)
    chosen = next(row for row in results if row["validation"]["log_loss"] <= best + 0.001)
    write_json("model_selection.json", dict(plan_sha256=digest("MODEL_PLAN.md"), data_sha256=digest(data_path),
                                          selected=chosen["spec"], candidates=results))
    print("Selected:", chosen["spec"]["name"])


def evaluate(data_path):
    selection = json.loads(Path("model_selection.json").read_text())
    if selection["plan_sha256"] != digest("MODEL_PLAN.md") or selection["data_sha256"] != digest(data_path):
        raise ValueError("Plan or data changed after selection")
    raw = load_data(data_path)
    if set(raw.season) != set(range(2015, 2026)) or len(raw[raw.season == 2025]) < 2400:
        raise ValueError("Expected verified 2015–2025 coverage")
    frame, state = build_features(raw)
    train = frame[(frame.season >= 2016) & (frame.season <= 2024)]
    test = frame[frame.season == 2025].copy()
    spec = selection["selected"]
    fitted = fit(spec, train)
    p = predict(spec, fitted, test)
    baselines = {}
    for baseline_spec in candidates()[:2]:
        bp = predict(baseline_spec, fit(baseline_spec, train), test)
        baselines[baseline_spec["name"]] = metrics(test.home_win, bp)
    bp = np.full(len(test), train.home_win.mean())
    report = dict(selected=spec, data_sha256=digest(data_path), plan_sha256=selection["plan_sha256"],
                  evaluated_model=export_model(spec, fitted), training_code_sha256=digest(__file__),
                  requirements_sha256=digest("requirements.txt"),
                  data_manifest=json.loads(Path(data_path).with_name("manifest.json").read_text()),
                  split=dict(warmup=[2015], training=list(range(2016, 2025)), validation=[2023, 2024], holdout=[2025]),
                  sample_sizes=frame.groupby("season").size().to_dict(), validation_candidates=selection["candidates"],
                  holdout=metrics(test.home_win, p), baselines=baselines, confidence_intervals_95=intervals(test, p, bp),
                  monthly={}, python=platform.python_version(), sklearn=sklearn.__version__,
                  source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip())
    for month in sorted(set(test.official_date.str[:7])):
        mask = test.official_date.str.startswith(month)
        report["monthly"][month] = metrics(test.loc[mask, "home_win"], p[mask])
    test["home_win_probability"] = p
    test["baseline_home_probability"] = bp
    test.to_csv("holdout_predictions.csv", index=False)
    write_json("holdout_predictions.json", test.to_dict(orient="records"))
    deploy = fit(spec, frame[frame.season >= 2016])
    exported = export_model(spec, deploy)
    check = frame[frame.season == 2025]
    np.testing.assert_allclose([predict_export(exported, row) for row in check[spec["columns"]].to_numpy()],
                               predict(spec, deploy, check), atol=1e-7, rtol=0)
    projected = copy.deepcopy(state)
    for _ in range(2025, 2027):
        offseason(projected)
    matchups = []
    for home in sorted(projected):
        for away in sorted(projected):
            if home == away:
                continue
            x = features(projected[home], projected[away], "2027-03-01")
            selected_x = [float(x[FEATURES.index(name)]) for name in spec["columns"]]
            matchups.append(dict(home_team_id=home, away_team_id=away,
                                 home_win_probability=predict_export(exported, selected_x), features=selected_x))
    artifact = dict(schema_version=1, model_version="mlb-v1-" + digest(data_path)[:12], model=exported,
                    feature_names=FEATURES, data_through_date=str(raw.official_date.max()), trained_seasons=list(range(2016, 2026)),
                    target_season=2027, projection_status="stale_hypothetical_preseason", team_state=state,
                    projected_team_state=projected, preseason_matchups=matchups, data_sha256=digest(data_path),
                    limitations=["No 2026 results; refresh before 2027 use.", "No starter, lineup, injury, weather or bullpen inputs.",
                                 "Retrospective same-date-frozen team model; not a verified live prediction archive.",
                                 "Designated home field may not match actual advantage at neutral venues."])
    write_json("model_artifact.json", artifact)
    write_json("model_metrics.json", report)
    print(json.dumps(dict(selected=spec["name"], holdout=report["holdout"], intervals=report["confidence_intervals_95"]), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["select", "evaluate"])
    parser.add_argument("--data", default="data/games.csv")
    args = parser.parse_args()
    (select if args.stage == "select" else evaluate)(args.data)
