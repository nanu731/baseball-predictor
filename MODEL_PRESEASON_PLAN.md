# Frozen preseason experiment — 2026-11-12

Council-approved distinct prediction task, frozen before inspecting either model's
2025 test results. This does not amend MODEL_PLAN.md or its selected model.

## Issuance and inputs

Estimate regular-season designated-home win probabilities before the season,
using only the previous FULL season's final team aggregates. The forecast stays
fixed for a home/away pairing throughout the target season. It does not claim
game-day, lineup-aware, pitcher-aware, or roster-adjusted forecasting.

Two features, each home minus away:

1. Prior win rate = (wins + 0.5 * ties + 15) / (games_played + 30).
2. Prior run differential = (runs_scored - runs_allowed) / (games_played + 30).

Thirty pseudo-games shrink toward .5 and zero; retain actual shortened-season
sample sizes. A learned intercept represents designated home advantage.
Use complete Retrosheet 2015–2025 totals, including games resumed later in their
season because results were available by the following preseason. Keep tied
games in aggregates with half-win credit; retain v1's eligible non-tied game
labels and exclusions unchanged. Do not read target-season totals as features.

Require 30 unique franchises per source season; canonical ATH includes OAK.
Games must equal wins+losses+ties; league wins must equal losses and runs scored
must equal runs allowed. Final 2026 summaries come from one separately hashed
MLB standings snapshot, not reconstructed game histories. Two 161-game teams
are permissible if source metadata verifies cancellations; do not invent games.
Check collector manifest checksums and final-season status before fitting.

## Selection and evaluation

Train 2016–2022, validate 2023; train 2016–2023, validate 2024. Pool validation
predictions. Logistic regression with training-only StandardScaler, C in
{0.01, 0.1, 1}, max_iter=2000, seed=42. Select smallest C within .001 of lowest
validation log loss. Clip probabilities to [.01,.99]. No extra feature search,
calibration fitting or other algorithms in this bounded follow-up.

Commit this plan, then commit the chosen preseason candidate before unsealing
2025. Fit selected configuration on 2016–2024 and evaluate once on 2025 using
2024 totals. Also report the training home-frequency baseline. Publish both
this result and frozen v1 result regardless of relative performance; never
choose a champion or change either model from test-season results. Report
accuracy, log loss, Brier, ROC AUC, fixed calibration bins/ECE, monthly slices,
confusion matrix, sample sizes and 2,000 date-cluster bootstrap 95% intervals,
including paired log-loss difference against home-frequency baseline (seed42).

## Deployment and checks

Refit the chosen configuration on 2016–2025 labels, then generate 2027 preseason
probabilities from actual final 2026 aggregates. Export separate
`preseason_artifact.json`, `preseason_metrics.json`, and
`preseason_holdout_predictions.json`. Preserve evaluated coefficients separately
from deployment coefficients. Website must not recompute heldout predictions
with the deployment refit. Record exact dataset, plan and code hashes.

Test prior-season join isolation, team/aggregate integrity, missing-year failure,
and exact exported inference parity. Source failures yield unavailable forecasts;
they must not prevent completing v1's already-frozen evaluation.

This is a preliminary preseason baseline. It ignores offseason transactions,
player aging, injuries, starters, lineups, bullpen, venue/weather, and current
season form. A whole-season retrospective test is not proof of game-day skill
or stability for 2027. Date-cluster intervals do not capture across-date,
across-season, selection or roster uncertainty. 2020 and later rule changes are
not separately adjusted. No betting edge, accuracy guarantee, or operational
readiness claim follows automatically.

Public source conditions: Retrosheet attribution is required. The separate MLB
summary snapshot was obtained for individual noncommercial research; public
access does not establish redistribution rights. Public release/use of its
derived projections remains conditional on the project owner's documented
source/publication decision. Raw MLB responses stay local, not in site assets.
