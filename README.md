# MLB Predictor

An experimental MLB win-probability project targeting the 2027 season. Local
Python training produces portable model artifacts for a dependency-free website.
External spending budget: $0.

Live site: [MLB Match Predictor](https://mlbpredictions.happybuddha1008.workers.dev/).
Hosted as static assets only; model/technical and final UX review gates are
tracked separately and publication alone does not mean those gates have passed.
The [first independent review round](AUDIT_ROUND_1.md) averaged **82.6/100**;
the [second independent round](AUDIT_ROUND_2.md) averaged **82.8/100**;
the [third independent round](AUDIT_ROUND_3.md) averaged **84.0/100**.
The [retained-reviewer follow-up](AUDIT_R3_FOLLOWUP.md) averaged **86.8/100**
under the original rubrics. It is not a fresh or blinded review round, and the
original reports remain unchanged. The requested 95-point gate remains unmet;
final UX review has not started.

The follow-up supports bounded, best-effort research collection under the
existing safeguards. The operator [recorded restoring the enabled setting](OPERATIONS_HOSTED_CHECKS.md)
at 2026-11-13 03:22:47 UTC; this is configuration evidence, not an observed
scheduled run. Complete production runtime, free-capacity coverage and actual
2027 performance remain unproven. The blocking $0 billing cap is operator-reported,
not independently inspected by audit.

## What the models do

- **Daily historical model:** five lagged team-strength, run-differential, form
  and rest features. It uses only earlier dates and a regularized logistic model.
  Its current state ends in 2025 and must not be presented as current 2027 data.
- **2027 preseason model:** two previous-season team-summary features with a
  learned home intercept. Verified 2026 team totals initialize preliminary
  2027 probabilities. These are preseason estimates, not pitcher-aware or
  continuously updated game-day forecasts.

Neither model includes starting pitchers, lineups, injuries, weather, bullpen
availability or offseason roster changes. The research discusses these inputs
and the historical availability needed to evaluate them honestly.

## Evaluation

Models and settings were selected using chronological 2023 and 2024 validation
folds. Separate plans and selections were frozen before either 2025 test was
opened. Both results are retained; the test did not select between the models.

| Model | 2025 games | Winner accuracy | Log loss (lower is better) | Brier score (lower is better) |
| --- | ---: | ---: | ---: | ---: |
| Daily historical | 2,426 | 56.31% | 0.680494 | 0.243844 |
| Preseason | 2,426 | 56.06% | 0.679575 | 0.243334 |

Saved held-out predictions use models trained before 2025. Deployment artifacts
are subsequently refitted through 2025 and must never regenerate the test replay.
Detailed baselines, calibration, intervals, hashes and monthly results are in
`model_metrics.json` and `preseason_metrics.json`. Accuracy is measured historical
performance, not a promise about 2027.

## Project records

- [Project objective and review gates](PROJECT_BRIEF.md)
- [Modeling research](MODEL_RESEARCH.md) and [data research](DATA_RESEARCH.md)
- [Pitcher-data follow-up](PITCHER_RESEARCH.md)
- [Data contract and source provenance](DATA_CONTRACT.md)
- [Daily experiment plan](MODEL_PLAN.md) and [preseason experiment plan](MODEL_PRESEASON_PLAN.md)
- [Complete results and uncertainty](MODEL_REPORT.md)
- [Product scope](PRODUCT.md) and [design decisions](DESIGN.md)

The collectors cache source downloads locally, validate source hashes and reject
invalid records. Training dependencies are pinned in `requirements.txt`; local
environments and downloaded datasets are ignored by Git. The collector runs
with the Python standard library. Model checks cover chronological leakage,
feature construction and exported inference parity. App checks cover data and
date validation, missing inputs and error states.

## Attribution

The information used here was obtained free of charge from and is copyrighted
by Retrosheet. Interested parties may contact Retrosheet at
[www.retrosheet.org](https://www.retrosheet.org/).

The 2026 team summary research snapshot and displayed schedules originate from
MLB Stats API; source restrictions and availability limitations are documented
in the data records. This project is not affiliated with or endorsed by MLB.
