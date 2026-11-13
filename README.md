# MLB Predictor

An experimental MLB win-probability project targeting the 2027 season. Local
Python training produces portable model artifacts for a dependency-free website.
External spending budget: $0.

**Start here:** [Codebase map](CODEBASE.md) · [Private operations runbook](OPERATIONS_RUNBOOK.md)
· [Research/model results](MODEL_REPORT.md) · [Review history](history/reviews/README.md)

The separate [code-cleanup review](history/reviews/CODE_CLEANUP_SUMMARY.md) earned
**99/100** (100, 100, 97). This does not change the model acceptance status below.

Live site: [MLB Match Predictor](https://mlbpredictions.happybuddha1008.workers.dev/).
Hosted as static assets only; model/technical and final UX review gates are
tracked separately and publication alone does not mean those gates have passed.
The [first independent review round](history/reviews/AUDIT_ROUND_1.md) averaged **82.6/100**;
the [second independent round](history/reviews/AUDIT_ROUND_2.md) averaged **82.8/100**;
the [third independent round](history/reviews/AUDIT_ROUND_3.md) averaged **84.0/100**.
The earlier [retained-reviewer follow-up](history/reviews/AUDIT_R3_FOLLOWUP.md)
averaged **86.8/100**. The same five reviewers' [final remediation review](history/reviews/AUDIT_R3_STAGE2_FINAL.md)
averages **87.4/100**: baseball 79, statistics 87, ML 90, data 87, release 94.
The original rubrics and prior reports remain preserved; this is not a fresh or
blinded round. The requested 95-point gate remains unmet; final UX review has not started.

The review supports bounded, best-effort research collection under the existing
safeguards. The [published repairs](history/reviews/IMMUTABLE_HISTORY_FIX.md)
preserve the model weights and original integrity anchor. A complete hosted
recovery-plus-publication rehearsal passed in 369.267 seconds before external
services; the [capacity report](history/reviews/MONTHLY_CAPACITY.md) includes both
passing and over-limit network scenarios. Audit independently observed the
account's blocking $0 billing control. The operator's [enabled setting](OPERATIONS_HOSTED_CHECKS.md)
is configuration evidence, not an actual scheduled 2027 run. Season-sized real
network completion, fixed-cutoff execution, sustained coverage and 2027 predictive
performance remain unverified. No new predictive model was trained in this remediation.

## Develop locally

Use Python **3.13** and Node.js **24** (the checked local versions are 3.13.9
and 24.16.0). Python dependencies are pinned; JavaScript uses built-in modules
and browser APIs, with no npm installation. From the repository root:

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

An existing prepared workspace can reuse `.venv`. Export/rebuild checks also
require the authorized private `data/` and `cache/` inputs and full Git history.
A fresh development clone alone does not contain those ignored inputs. The
private operations branch retains the operational snapshots; see the runbook
before restoring them. Missing evidence should cause an explicit failure,
not a substitute download, synthetic result or refit.

Run the offline checks (the preview test briefly binds a loopback port):

```sh
.venv/bin/python -m unittest discover -p 'test_*.py' -q
node --test test_app.mjs test_static_schedule.mjs test_audit_schedule.mjs test_public_contract.mjs test_publication_verification.cjs
```

Preview the same validated public export used for publication:

```sh
node dev_app.mjs
```

Open `http://127.0.0.1:8787`. This builds into a new temporary folder, serves only
public files, and removes that folder when stopped with Ctrl+C. Restart after
edits; there is no hot reload. An optional port argument selects a different
port, and `MLB_PYTHON` can name an existing Python interpreter. Preview does not
publish, retrain, or collect forecasts. Viewing schedules in the browser still
uses MLB's public schedule service. The local standard-library server does not
emulate Cloudflare's `_headers` processing or production caching.

For real releases, use the durable transaction described in
[OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md). `deploy_static.py` is a lower-level
upload helper; `deploy_app.py` and `worker.mjs` are retained legacy inspection/test
tools. Neither is the supported application preview.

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
