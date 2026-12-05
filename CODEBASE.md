# Codebase map

[Setup and preview](README.md) · [Documentation index](docs/README.md)

The project is a Python data/model pipeline and a static JavaScript application.
There is no web framework or npm build. Small task-named modules and their matching
tests remain colocated; published evidence also binds historical source paths.

## Find a component

| Task | Code | Documentation / evidence |
| --- | --- | --- |
| Collect historical inputs and validate franchises | [fetch_data.py](fetch_data.py) | [Data](docs/data.md), [contract](docs/data-contract.md), [test_fetch_data.py](test_fetch_data.py) |
| Original daily model | [train_model.py](train_model.py) | [Models](docs/model.md), [original results](docs/model-results.md), [test_model.py](test_model.py) |
| Preseason reference P0 | [train_preseason.py](train_preseason.py) | `preseason_artifact.json`, [test_preseason.py](test_preseason.py) |
| Seasonal-reset challenger T1 | [train_reset.py](train_reset.py) | [Challenger results](docs/daily-challenger-results.md), [test_reset.py](test_reset.py) |
| Score-distribution research | [run_distribution.py](run_distribution.py), [run_distribution_nb.py](run_distribution_nb.py) | [Poisson results](RUN_DISTRIBUTION_REPORT.md), [negative-binomial results](RUN_DISTRIBUTION_R1_REPORT.md); separate research artifacts |
| Private bookmaker quotes | [capture_markets.py](capture_markets.py) | Bounded free collection and verified raw evidence in `cache/markets/`; [test_capture_markets.py](test_capture_markets.py) |
| Saved daily selections | [daily_picks.py](daily_picks.py) | Price comparisons, first-game cutoff and private snapshots in `cache/picks/`; [test_daily_picks.py](test_daily_picks.py) |
| Prospective paper study | [paper_study.py](paper_study.py) | Fixed first-observation policy, explicit settlement and matched-market diagnostics; [test_paper_study.py](test_paper_study.py) |
| Pitcher/workload research | [train_pitcher.py](train_pitcher.py) | [Protocol](docs/pitcher-experiment.md), [results](docs/pitcher-results.md), `pitcher_research.json`; no deployed-model changes |
| Original experiment documents | [frozen_documents.py](frozen_documents.py) | Fixed historical source and hashes; no deleted document is recreated |
| Capture schedules, P0 forecasts and outcomes | [capture_forecasts.py](capture_forecasts.py) | Append-only `forecast_ledger.jsonl`, `game_observations.jsonl`, `outcome_ledger.jsonl` |
| Capture T1 and prior-date witnesses | [capture_shadow.py](capture_shadow.py) | `t1_forecast_ledger.jsonl`, private `cache/t1/`, [test_capture_shadow.py](test_capture_shadow.py) |
| Verify expected games and calendar | [expected_schedule.py](expected_schedule.py), [season_calendar.py](season_calendar.py) | [Data contract](docs/data-contract.md), corresponding tests |
| Evaluate collected forecasts | [evaluate_prospective.py](evaluate_prospective.py), [prospective_endpoint.py](prospective_endpoint.py) | [Evaluation](docs/evaluation.md), [checkpoint](docs/checkpoint.md), `prospective_evaluation.json` |
| Operate the durable private writer | [operate.py](operate.py), [.github/workflows/forecast.yml](.github/workflows/forecast.yml) | [Operations](docs/operations.md), [test_operate.py](test_operate.py), [test_reconciliation.py](test_reconciliation.py) |
| Verify public record membership | [publication_membership.py](publication_membership.py) | `publication_receipts.jsonl`, [test_publication_membership.py](test_publication_membership.py) |
| Validate and build the website export | [build_static.py](build_static.py), [validate_public_inputs.py](validate_public_inputs.py), [public_contract.mjs](public_contract.mjs) | [Deployment](docs/deployment.md), export/contract tests |
| Publish and verify exact bytes | [deploy_static.py](deploy_static.py), [verify_publication.cjs](verify_publication.cjs), [publication_verification.cjs](publication_verification.cjs) | Use through the [operator transaction](docs/operations.md) |
| Page, styling and interactions | `index.html`, `styles.css`, [app.mjs](app.mjs) | [Design](docs/design.md), application/browser checks |
| Server-side schedule normalization | [static_schedule.mjs](static_schedule.mjs) | [test_static_schedule.mjs](test_static_schedule.mjs), [test_audit_schedule.mjs](test_audit_schedule.mjs) |
| Public evidence identity | [evidence_identity.mjs](evidence_identity.mjs), [public_contract.mjs](public_contract.mjs) | [test_public_contract.mjs](test_public_contract.mjs) |
| Local preview | [dev_app.mjs](dev_app.mjs) | [test_dev_preview.py](test_dev_preview.py); validated temporary export on loopback |
| Uncertainty and precision | [analyze_robustness.py](analyze_robustness.py), [assess_precision.py](assess_precision.py) | [Uncertainty](docs/uncertainty.md), [precision](docs/precision-study.md) |
| Synthetic performance rehearsals | [benchmark_season.py](benchmark_season.py), [benchmark_transaction.py](benchmark_transaction.py) | [Fixtures](docs/benchmark-fixtures.md), [transaction](docs/transaction-benchmark.md), [measurements](docs/transaction-results.md) |

## Data flow

```text
source snapshots → chronological fitting → frozen artifacts + historical replays
                                ↓
MLB observations → P0/T1 capture → private ledgers + complete-date witnesses
                                ↓
              evaluator + immutable checkpoint
                                ↓
         validated public export → publication verification
                                ↓
              durable receipt → static website
```

[build_static.py](build_static.py) is the public export boundary. The browser reads derived JSON
and the public schedule; it cannot write private ledgers, train or publish.

## Where files belong

- `docs/`: guides, source definitions, methodology and recorded measurements.
- Root model JSON/CSV: fitted artifacts, saved predictions, selections, metrics
  and provenance. These are reproducibility evidence, not disposable build output.
- Root JSONL: observed schedules, forecasts, outcomes, operation journal and receipts.
  Preserve append-only history and model/source identities.
- `data/` and `cache/`: authorized private inputs, ignored on the development branch.
  Operational copies remain on the private writer branch; never serve them directly.
- `.github/workflows/`: bounded collection/publication and isolated benchmark jobs.
- `.venv/` and `__pycache__/`: local environment output.

The preview and publisher build outside the repository. Serving the repository
root would expose private inputs and is not the supported preview.

## Checks and legacy tooling

The [README](README.md#checks) lists the portable checks. Export/rebuild tests
also need private inputs and full Git history. Browser checks require an existing
browser runtime; some record release-specific schedule assumptions. Do not
represent them as executed unless run against their intended fixture.

[worker.mjs](worker.mjs) is a legacy handler retained for regression checks, not the deployed
site. [deploy_app.py](deploy_app.py) keeps legacy bundle inspection and refuses publication.
Actual releases use the [durable operator transaction](docs/operations.md).

Historical source records cannot prove intraday availability. Bounded polling
can miss corrections after the final successful visit. Changes to either contract
require explicit validation without rewriting old evidence or changing the
fixed endpoint in response to performance.
