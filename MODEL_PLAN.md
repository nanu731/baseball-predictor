# Frozen experiment plan — MLB game winner model v1

Frozen before model fitting or inspection of 2025 outcomes, 2026-11-12.

## Contract and scope

Predict the probability the designated home team wins a regular-season game.
The website serves a research forecast for fans, not a promised betting edge.
The decision owner is the project owner. $0 recurring cost; local CPU training.
Touch points: `train_model.py`, `test_model.py`, `requirements.txt`, this plan,
`MODEL_REPORT.md`, `model_artifact.json`, `model_metrics.json`, and
`holdout_predictions.csv`. Data collector and website remain separate owners.
No existing model/callers to migrate; no data is deleted or sent externally.

## Data and timing

Use normalized Retrosheet regular-season game logs, 2015–2025, with 2015 only
warming team history. Collector metadata must confirm 2025 full-season coverage
before evaluation. Exclude ties and suspended/resumed games whose final outcomes
cannot safely be attributed to the original date. Snapshot checksum is recorded.
All games on a date use state from strictly earlier dates, then that date's
results update state together. This sacrifices game-one information in a
doubleheader to make timing conservative. Scheduled or actual starter IDs are
excluded: reconstructed actual starters are not demonstrated pregame inputs.

## Candidate signals, fixed before evaluation

- Elo difference: start at 1500, K=20, home advantage 35 Elo, offseason retain 2/3
  of distance from 1500. Update all games using frozen start-of-date ratings.
- Season win percentage difference, with 30 pseudo-games at a prior equal to
  0.5 plus half of the previous season's deviation from 0.5.
- Season run differential per game difference, with 30 pseudo-games at half
  the previous season's run differential per game.
- Last 20 games' run differential difference, shrunk with 20 zero-difference
  pseudo-games. Reset recent form each offseason.
- Rest-days difference capped at 7, default 7 before a team's season begins.

Home field enters via a learned intercept, except fixed Elo's 35-point offset.
The core feature subset is Elo alone; the full subset is all five signals above.
No roster, injuries, lineups, park, weather, odds, bullpen, travel or pitcher claims.

## Splits, candidates and selection

Expanding validation folds: train 2016–2022 / validate 2023; train 2016–2023 /
validate 2024. Include 2020 as observed but report shortened-season limitations.
Fit scalers only on each fold's training rows. Never random-split games.
Pool out-of-fold validation predictions for model selection.

Fixed candidates (seed 42):

1. Historical training home-win frequency; fixed Elo probability.
2. Logistic regression: core and full features, C in {0.01, 0.1, 1}, max_iter=2000.
3. Linear probability regression: full features, ordinary least squares.
4. Decision tree: full features, max_depth in {2, 3}, min_samples_leaf=200.
5. Random forest: full features, 200 trees, max_depth in {3, 6}, min_samples_leaf=100.
6. Gradient boosting: full features, 100 trees, learning_rate=0.03,
   max_depth in {1, 2}, min_samples_leaf=100.
7. Neural network: standardized full features, one hidden layer with 8 or 16 tanh
   units, alpha=10, solver=lbfgs, max_iter=2000. No random validation early stopping.

Clip every model's probability to [0.01, 0.99], including linear regression.
Primary criterion is validation log loss. Among candidates within 0.001 of the
best log loss, prefer the simpler family in the order above; within family,
prefer fewer features then stronger regularization/smaller model.
No separate probability calibrator: limited validation data and regularization
favor the smaller solution. Report calibration instead of hiding it.

Freeze the selected candidate in a saved selection record before the holdout run.
Refit that candidate on 2016–2024 and evaluate once on 2025. Also evaluate only
the home-frequency and fixed Elo baselines on holdout. Never select or tune using
2025 metrics. Previous completed 2025 games may update feature state, as they
would during a season; no 2025 outcome trains the evaluated fitted coefficients.

## Evaluation, deployment and limits

Report accuracy at 0.5, natural-log loss, binary Brier score, ROC AUC, confusion
matrix, ten fixed-width calibration bins/ECE, per-month results and sample sizes.
Use 2,000 date-cluster bootstrap resamples (seed 42) for 95% intervals of accuracy,
log loss and Brier and paired log-loss difference against home-frequency baseline.
Intervals describe this season, not future-season uncertainty or selection uncertainty.

After the untouched evaluation, refit selected configuration on all 2016–2025
games for deployment. Export exact inference parameters, feature order,
preprocessing, frozen team state, and all ordered home/away team matchups for
2027 preseason projections. Apply offseason shrinkage for every elapsed season;
without 2026 logs, label all projections stale and hypothetical. Never fabricate
a 2027 schedule or starters. Do not advertise 2027 readiness until data refresh,
lineup/pitcher limitations and freshness are visible in the UI.

Promotion requires finite probabilities, source/split integrity, passing leakage
and exported-inference parity tests. If holdout underperforms, report it without
retuning; the artifact remains an experimental model. Fallback is an explicitly
labeled historical home-frequency baseline or an unavailable-state display.
Refresh dataset/state before real games; append new predictions before outcomes
and evaluate prospectively. Future feature/model experiments must not call 2025
an untouched holdout again. No guaranteed accuracy threshold is invented.
