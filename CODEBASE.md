# Codebase map

Start with [README](README.md) for setup/checks and [PROJECT_BRIEF](PROJECT_BRIEF.md)
for the product objective. This is a small Python pipeline and a static JavaScript
site, not a web framework application. There is no npm build or package install.

## Find the code for a task

| Task | Start here | Connected files / checks |
| --- | --- | --- |
| Historical inputs and franchise IDs | [fetch_data.py](fetch_data.py) | [DATA_CONTRACT.md](DATA_CONTRACT.md), `test_fetch_data.py` |
| Historical daily model | [train_model.py](train_model.py) | `MODEL_PLAN.md`, `test_model.py` |
| Served preseason model (P0) | [train_preseason.py](train_preseason.py) | `MODEL_PRESEASON_PLAN.md`, `test_preseason.py` |
| Experimental daily model (T1) | [train_reset.py](train_reset.py) | `MODEL_RESET_PLAN.md`, `test_reset.py`; not promoted |
| Record observed schedules and P0 forecasts | [capture_forecasts.py](capture_forecasts.py) | `forecast_ledger.jsonl`, `game_observations.jsonl`, `outcome_ledger.jsonl`, `test_capture_forecasts.py` |
| Record prior-date witnesses and T1 forecasts | [capture_shadow.py](capture_shadow.py) | `t1_forecast_ledger.jsonl`, private `cache/t1/`, `test_capture_shadow.py` |
| Determine expected games / season boundary | [expected_schedule.py](expected_schedule.py), [season_calendar.py](season_calendar.py) | matching `test_*.py`; verified calendar witnesses |
| Evaluate actual collected evidence | [evaluate_prospective.py](evaluate_prospective.py) | `prospective_evaluation.json`, `test_evaluate_prospective.py` |
| Validate the locked experiment / final checkpoint | [prospective_endpoint.py](prospective_endpoint.py) | `prospective_lock.json`, `prospective_endpoint_policy.json`, `test_prospective_endpoint.py` |
| Run the private collection/publication transaction | [operate.py](operate.py) | [OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md), `.github/workflows/forecast.yml`, `test_operate.py`, `test_reconciliation.py` |
| Prove which forecasts were publicly available | [publication_membership.py](publication_membership.py) | `publication_receipts.jsonl`, `test_publication_membership.py` |
| Validate and build public files | [build_static.py](build_static.py) | `validate_public_inputs.py`, `public_contract.mjs`, `test_build_static.py`, `test_shadow_export.py`, `test_export_size.py` |
| Upload a supplied export / verify publication | [deploy_static.py](deploy_static.py), [verify_publication.cjs](verify_publication.cjs) | `publication_verification.cjs`, `test_publication_verification.cjs`; use through `operate.py` for real releases |
| Change the page / interactions | [index.html](index.html), [app.mjs](app.mjs), [styles.css](styles.css) | [DESIGN.md](DESIGN.md), browser checks below |
| Normalize live browser schedules | [static_schedule.mjs](static_schedule.mjs) | shared team IDs/date validation; `test_static_schedule.mjs`, `test_audit_schedule.mjs` |
| Verify downloaded public evidence | [public_contract.mjs](public_contract.mjs), [evidence_identity.mjs](evidence_identity.mjs) | `test_public_contract.mjs`; exporter generates the actual release hash |
| Preview locally | [dev_app.mjs](dev_app.mjs) | runs the real exporter, then serves only its temporary public folder on loopback; `test_dev_preview.py` |
| Analyze uncertainty without retraining | [analyze_robustness.py](analyze_robustness.py), [assess_precision.py](assess_precision.py) | `ROBUSTNESS_REPORT.md`, `PRECISION_STUDY_REPORT.md`, matching tests |
| Measure synthetic season-scale work | [benchmark_season.py](benchmark_season.py) | [BENCHMARK_FIXTURE_CONTRACT.md](BENCHMARK_FIXTURE_CONTRACT.md); synthetic inputs never become real forecast history |
| Rehearse the complete transaction and interrupted recovery | [benchmark_transaction.py](benchmark_transaction.py) | `benchmark_transaction_node.cjs`, `test_benchmark_transaction.py`, `.github/workflows/transaction-benchmark.yml`; isolated local Git and simulated external services only |

## Follow the active flow

```text
historical data → chronological training → frozen model artifacts + test replays
                                                   ↓
MLB observations → P0/T1 capture → private append-only ledgers + source witnesses
                                                   ↓
                          evaluation + locked checkpoint
                                                   ↓
                build_static → public-only export → exact-byte verification
                                                   ↓
                     durable receipt → derived status → static website
```

`operate.py` coordinates the private writer; `build_static.py` is the only public
export boundary. The browser reads derived JSON and the public schedule. It
cannot write private ledgers, retrain a model or publish a release.

## File layout and evidence ownership

- **Root Python/JavaScript files:** small task-named modules and colocated matching
  `test_*.py` / `test_*.mjs` / `test_*.cjs` checks. Root paths are retained because
  published locks, historical rebuilds and fixtures bind them; directory churn
  would need a protocol-aware migration. Use the task table rather than guessing.
- **Root model JSON/CSV:** fitted artifacts, saved selections, held-out predictions,
  diagnostics and their provenance. These are evidence, not disposable build output.
- **Root `*.jsonl`:** append-only observed records/receipts. Never rewrite them to
  improve coverage or a score. The operations branch is the durable writer.
- **Root plans/contracts/runbooks:** current decisions and operating guidance.
  [MODEL_REPORT.md](MODEL_REPORT.md) explains results; [DATA_CONTRACT.md](DATA_CONTRACT.md)
  explains source fields. [CHAT_SETUP.md](CHAT_SETUP.md) maps specialist ownership.
- **[history/reviews/](history/reviews/README.md):** dated expert reports, past release
  checks and review aggregates. They describe the specific source/version named
  within each report, not necessarily today's checkout. Original source references
  and scores are retained; relative navigation links follow their new locations.
  `AUDIT_R3_DATA.md` stays at root because a frozen decision links to that exact
  path; the history index links to it without changing that decision's bytes.
- **`.github/workflows/forecast.yml`:** bounded scheduled job; no pull-request deploy.
- **`.github/workflows/transaction-benchmark.yml`:** isolated rehearsal on the same runner type, with read-only repository access and no deployment credentials. Its extra fixture/interruption work is separate from the measured production transaction.
- **`data/`, `cache/`:** private local source snapshots and verified witnesses;
  ignored on the development branch. Authorized operational copies live on the
  private `codex/operations` branch. Never upload them as website assets.
- **`.venv/`, `__pycache__/`:** local environment/interpreter output; not source.
- **Temporary static export:** generated outside the repository by the preview or
  publisher, so a directory server cannot expose the repository by accident.

## Checks and fixture boundaries

The README lists the normal Python and Node checks. Most Python fixtures are
small in-memory records or temporary Git repositories; negative tests intentionally
print rejection messages. A passing safety test can contain a failed synthetic push.
Export and historical-rebuild checks also need the authorized private source caches
and complete Git history. Preserve those inputs; do not fetch replacement data or
rewrite recorded results simply to make a test green.

`test_*browser.cjs` and `test_*_browser.cjs` are separate browser checks requiring
an already available Playwright/browser installation. Some are historical
release-specific checks with fixed schedule/count assumptions. They are not part
of the portable five-file Node suite and must not be represented as all passing
without being run against their intended fixture. No browser dependency is installed
automatically. `test_dev_preview.py` checks the current local preview's real HTTP
responses and private-file exclusions without a browser dependency.

The synthetic benchmark imports fixture constructors from `test_capture_shadow.py`;
that dependency is intentional and never enters the browser export. Read the
benchmark contract before interpreting timings: synthetic compute measurements
are not actual 2027 observations or a full hosted service guarantee.

## Historical tooling and deliberate limits

`worker.mjs` remains a **legacy handler used by regression checks**, not the live
site or supported preview. `deploy_app.py` retains its legacy bundle inspection
(`--check`) and refuses publishing. Its unreachable credential/upload implementation
has been removed. For actual publication, follow `OPERATIONS_RUNBOOK.md`; direct
low-level upload omits durable intent/receipt coordination.

The Ponytail debt scan found two source markers. Their frozen source comments remain
unchanged; these explicit revisit triggers clarify the decisions without revising
the locked experiment:

| Marker | Deliberate limit | Revisit trigger |
| --- | --- | --- |
| `fetch_data.py:144` | Date-only historical logs cannot prove intraday availability; features use prior dates. | A timestamped pregame source with usable history becomes available, followed by a separately frozen incremental-value experiment. |
| `operate.py:154` | Bounded polling can miss a correction after the final successful visit. | Measured missed corrections or incomplete reconciliation require an independently reviewed change within the free budget; preserve the current cutoff and old evidence. |

There are two markers, both lacking an explicit trigger *in their original comment*.
The table records triggers; it does not silently change the frozen behavior.
