# Independent technical release assessment — frozen R3

Reviewed 2026-11-13 UTC. Reviewer perspective: correctness, failure handling, privacy/security, core accessibility, free operation, reproducibility, and the full objective of useful individual-game probabilities for 2027.

## Independence and fixed rubric

Before inspecting the release I sent the parent this independently selected rubric: probability usefulness/evaluation validity 25; runtime correctness/failure handling 20; reproducibility/provenance 15; privacy/security 10; free operations/recovery 15; accessibility/honest communication 10; full-objective readiness 5. Total 100. I have not changed these weights.

I did not read historical AUDIT reports, R2_IMPLEMENTATION_CHECKS, PROJECT_BRIEF, README, other reviewers' findings, RESET_MODEL_REPORT, or MODEL_RESET_PLAN. **Incidental gate exposure:** reading technical operating limits exposed OPERATIONS_RUNBOOK.md:123, “workflow does not guarantee uptime, accuracy or either 95-point review gate.” This happened after choosing the rubric and most inspections; I notified the parent. That number was not used to select or calibrate this score. OPERATIONS_RUNBOOK.md:112–113 also mentions an earlier targeted review finding without a grade; I did not rely on that review's conclusion.

This is delegated primary-source research under the supplied Matt Pocock research and ECC deep-research instructions. No nested agents were used. Exa/Firecrawl were unavailable; I used Context7 resolve/query, official web documentation, local immutable source, Git history, GitHub's read-only connector, and an isolated live browser context. This is a focused release audit, not a 15–30-source landscape survey.

## Result

**86/100. Recommend retaining the published, clearly labeled preseason research beta, with release-check repairs and season-scale validation before claiming full 2027 operational readiness. Do not call the overall objective fully demonstrated.** No confirmed critical security flaw, public private-data leak, or current site outage was found. The simple preseason model has meaningful historical evidence; complexity is not justified merely to raise a score. Future results cannot be supplied by tests or prose.

| Fixed dimension | Earned / weight | Evidence and deductions |
|---|---:|---|
| Probability usefulness and evaluation validity | 22 / 25 | Chronological selection/evaluation code, saved evaluated coefficients, actual 2,426-game 2025 replay, baseline comparison, uncertainty and calibration tables. Independent arithmetic reproduces both tracks. Deduct 3 for limited transfer evidence: one final retrospective season, no completed prospective outcomes, and fixed prior-pair probabilities unable to respond to 2027 changes. This is not a demand to add pitchers or another model without validation. |
| Runtime correctness and failure handling | 18 / 20 | Live schedule/replay/results work; strict schedule contracts, model byte identity, forecast membership, cutoff expiry, private writer checks, durable intent recovery, and fail-closed publication are implemented. Deduct 2 for the unmeasured full-season path in F2; present small-archive success is not evidence of completing that path within its hard limit. |
| Reproducibility and provenance | 13 / 15 | All 19 export files reproduce byte-for-byte from the immutable source; all 18 public assets match; actual receipt/source/version chain corroborated. Deduct 2 for the reproducible full-suite failures in F1. |
| Privacy and security | 10 / 10 | Static allowlisted output, no server bindings, private-source paths return 404, browser receives restrictive CSP/nosniff/referrer/permissions headers, no third-party script/cookie/localStorage observed, strict input contracts, private repository independently verified. Full points for this bounded release's evidenced controls, not an unrestricted penetration-test certification. |
| Free operation and recovery | 11 / 15 | Actual hosted publish, actual retained-intent recovery, actual out-of-window no-op; default-branch schedule exists; pinned tools, private writer, durable Git state, no paid fallback, assets-only hosting. Deduct 1: billing hard-stop itself was not independently observable in my credential-free scope; env true is only attestation. Deduct 1: no actual scheduled 2027 execution/coverage yet. Deduct 2: no evidenced whole-season execution/minute envelope beyond the size-only rehearsal (F2). |
| Core accessibility and honest communication | 9 / 10 | Accessible names/status region, native controls, visible skip-link focus, responsive 390px layout, transparent preview/recorded/replay labels, explicit unavailable state and limitations. Deduct 1 for F3's hard-coded operating description as automation begins. No score penalty for a Lighthouse false-positive candidate discussed below. |
| Full-objective readiness | 3 / 5 | Useful reproducible free preseason site is real; January-to-October operating path and frozen prospective protocol exist. Deduct 2 because a sustained operating season and the experimental challenger remain unproven; five real preseason records on one date are not season coverage. This is a completion constraint, not a claim that a future outcome should already exist. |
| **Total** | **86 / 100** | Deductions concern distinct manifestations: runtime completion, cost envelope, truthful status, repeatable checks, and actual future evidence. |

## Frozen identity and observed delivery

- Source archive: `/private/tmp/mlb-audit-r3-d76716f`; detached test checkout: `/private/tmp/mlb-audit-r3-tests`; both assessed as `d76716fca7a7b529d4f44561808c2213d3090875`.
- Reference export: `/private/tmp/mlb-audit-r3-public-final`. My independent reconstruction: `/private/tmp/r3-release-independent-export`. All 19 relative paths and SHA-256 values agree, including `_headers`.
- Receipt evidence independently read from Git commit `d99dc023e9d23fc264f0993c4db51a9fb6b0c9fe`; this is evidence after publication, not the published source.
- Deployment `2c9afca1-592c-4363-a37a-ec0e1409d12b`, version `99ee3ab8-bb7a-4f46-84f7-9e93ca46a4cb`, public availability verified `2026-11-13T01:29:09.458Z`. Receipt has `published_at: null`; this verification is an upper bound on availability, not a fabricated exact publication time.
- At `2026-11-13T01:50:21.102Z`, my browser fetched all 18 public assets, checked each against the reference export, and found zero HTTP/hash/security-header-presence failures. `_headers` is provider configuration, hence 19 local files versus 18 served assets.
- Independent requests for `/.git/config`, `/operate.py`, `/data/preseason_team_totals.csv`, and `/api/not-real` returned 404, not homepage fallbacks.

## Prioritized findings and observable acceptance checks

### F1 — P2: the complete test suite fails on the exact published source

Locations: `test_build_static.py:56`, `test_shadow_export.py:77`, `.github/workflows/forecast.yml:77–79`.

`python -m unittest discover -q` ran **126 tests with two failures**. The static export test's exact allowlist omits `api/prospective-lock.json`. The empty-shadow test assumes `git archive HEAD` contains no `data` directory, but the pinned operational branch legitimately contains the seeded private data. These are stale assertions, not evidence that the exported site is broken. Nevertheless a reviewer cannot obtain a green full regression result, and the hosted release workflow runs only the 16 operator tests, so its green result does not cover the known failures.

Owner: technical/release owner (Brain). Acceptance: repair the tests to reflect the authorized public lock and distinguish source-only versus operational private input fixtures; rerun the full Python and JavaScript checks on the actual candidate; retain output with its source SHA. Do not just remove the assertions or describe the current suite as passing. A release validation entry point must exercise the complete applicable suite; keep expensive checks off repeated collection runs if necessary. Any alteration to frozen runtime/workflow bytes needs explicit protocol-aware handling rather than quietly invalidating the lock.

### F2 — P2: season-size rehearsal validates serialization size, not the bounded operational transaction

Locations: `test_export_size.py:13–34` (especially line 28), `capture_shadow.py:233–295`, `capture_shadow.py:96–130`, `.github/workflows/forecast.yml:30`.

The 2,400-record test mocks `validate_shadow_archive` and `read_ledger`. It proves sanitized output fits an asset budget; it does not prove the real validator/export/evaluator/publication path can finish. The real validator reconstructs prior-date state for every T1 record and rechecks witness/raw-source bytes. Rebuilds happen multiple times per transaction. The hosted job has a 10-minute limit. Current hosted evidence has zero T1 forecasts, so it bypasses that nonempty validation branch entirely. I did not observe a timeout and am not asserting one: the gap is missing operational evidence for an obvious scale-dependent path.

Owner: operations/technical owner, with data owner supplying a valid synthetic private fixture. Acceptance: clearly synthetic, isolated late-season ledger with real validation, full prior-date witnesses, realistic revisions/receipts, and no mocked integrity checks; measure the actual transaction's non-network stages on comparable hosted hardware and report total duration, peak memory, bytes, and projected scheduled runner minutes. Exercise failure near timeout without losing durable intent. Show enough margin below 10 minutes or make the smallest measured correction. Do not publish fixture rows or claim these are 2027 outcomes. This may also establish that no optimization is necessary.

### F3 — P3: public operating descriptions are permanently manual despite a scheduled writer

Locations: `build_static.py:89`, `capture_shadow.py:303`, `app.mjs:145`, `app.mjs:150`, `app.mjs:183`.

The exported capture mode and UI strings are fixed to manual selected-date capture, “no automated daily forecasting service,” and “Manual experimental capture.” The actual workflow is installed on the default branch and the runbook says bounded scheduling is enabled. At present, the real archive still is manually selected preseason evidence, so this is not a false claim of coverage. Once actual scheduled collection begins, these same strings will persist because nothing derives them from the actual operation journal/status. A visitor cannot distinguish “configured but not yet operating,” “last successful scheduled attempt,” and “stopped after failures.”

Owner: frontend owner plus operations owner. Acceptance: after an isolated synthetic scheduled attempt, public metadata truthfully names that attempt's mode and time; real pre-2027 release still says no actual 2027 operation observed. UI should show observed state and preserve the no-uptime-guarantee caveat. Do not assert healthy automation from configuration alone, and do not publish private journal/credentials to solve this.

### Full-objective constraint, not an immediately fixable future-data defect

`prospective_evaluation.json` records 5 P0 forecasts, 0 T1 forecasts, 0 outcomes, 8 games on one selected date, and `full_season_coverage: unknown`. The fixed cutoff has not arrived. It is appropriate to ship those honest states. It is inappropriate to call them proof of 2027 calibration, reliable season coverage, or T1 superiority. Owner: model/data owner and operations owner jointly. Acceptance: archive actual timestamped observations and public receipts as the season happens; report coverage denominators and failures; execute the frozen endpoint once at its fixed cutoff; retain unavailable/insufficient-evidence results if requirements are not met. Never fill the gap with synthetic futures or retune on the held-out season.

## Probability evidence checked independently

Saved replay rows produce preseason log loss **0.679575426435615** versus home-frequency **0.689776048135526**, on 2,426 games. Daily replay log loss is **0.6804941204530838**. Recalculating the logistic formula from saved evaluated coefficients and each replay's features gives maximum probability differences of approximately `1.11e-16` (preseason) and `1.67e-16` (daily). These are evaluated coefficients, not deployment-refit parameters.

`train_preseason.py:65–84` selects using earlier-season folds; `:87–113` evaluates 2025 and saves those predictions; `:114–132` refits afterward and builds 2027 pairing estimates from 2026 totals. The supplied descriptive 14-day blocked preseason log-loss-difference interval is `[-0.0159043260, -0.0039375800]`; I inspected this result, but did not independently rerun all bootstrap draws. Historical evidence supports modest probability usefulness relative to that baseline, not guaranteed game-specific accuracy or a betting edge. The experimental reset results are explicitly reused-development evidence, not a second untouched 2025 test.

This distinction follows primary guidance that model selection must stay separate from test data and that Brier/log loss evaluate probability quality rather than prove calibration by themselves: [scikit-learn data leakage](https://scikit-learn.org/stable/common_pitfalls.html), [probability calibration](https://scikit-learn.org/stable/modules/calibration.html), and [log loss](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.log_loss.html). All were retrieved via Context7 resolve-library-id then scoped query-docs.

## Actual operating evidence, separate from tests

Read-only GitHub jobs and decoded logs corroborated:

1. [Final publication run 43345153775](https://github.com/nanu731/baseball-predictor/actions/runs/43345153775), job `131622652146`: actual operator step `REQUESTED_MODE: publish`; source commit advanced to `d76716f`; 18 assets verified at the receipt time; completion persisted through `d99dc02`. Its 16-test output is a separate earlier step.
2. [Recovery run 43344286510](https://github.com/nanu731/baseball-predictor/actions/runs/43344286510), job `131619745131`: before normal publication, a real prior source was verified at `01:22:05.079Z`. Git journal at `5662e8b…` contains pending intent `cb0db17a…` for source `54301c51…`; commit `582884a` adds completion of that same intent with the new actual time. This is a deliberate retained-intent recovery rehearsal against real public assets; it is not evidence of surviving every crash mode or an actual 2027 collection cycle.
3. [Outside-window run 43345309794](https://github.com/nanu731/baseball-predictor/actions/runs/43345309794), job `131623180194`: actual operator step `REQUESTED_MODE: operate` reports `outside_operating_window` and `durable_state_changed: false`. The same string also appears in the unit-test step; I did not confuse those occurrences.

Repository API confirms private=true and default_branch=main. The default-branch workflow was read and matches the configured schedule. GitHub documents that schedules can be delayed/dropped and only trigger from the default branch ([official scheduling documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)); Context7 corroborated both. The actual future scheduler and current activation variable were not directly independently verified through a configuration API.

`deploy_static.py:13–31` generates an assets-only config with no Worker main/bindings. Cloudflare documents static asset requests and storage as free; Worker-script execution is a different billing path ([official assets billing](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/)). This was researched through Context7 and the official page. The code and observed deployment support the intended free architecture. I did not access billing controls or credentials; the runbook's $0 hard-stop assertion and workflow variable cannot independently prove the account billing setting.

## Exact checks run and inspection limits

Executed against the pinned detached checkout:

- Existing project Python: `python -m unittest discover -q`: 126 tests, 124 passed, 2 failed as F1. The rejected local temporary-remote push printed during this run is an expected conflict test, not a production push failure.
- `node --test test_app.mjs test_static_schedule.mjs test_audit_schedule.mjs test_public_contract.mjs test_publication_verification.cjs`: five files passed; covers schedule validation, headers, contract parity, publication identity and failure responses.
- `capture_shadow.load_shadow()` with the existing environment: passed, initialized 30 teams. Operational seeded totals contain 30 teams for every 2015–2026 season. This check imports existing packages; no dependencies were added.
- Standard-library export with `MLB_HISTORY_REPOSITORY` and full `MLB_SOURCE_COMMIT`: rebuilt into a new temporary directory. Complete file/hash map equals reference export. All 18 receipt asset hashes also match.
- Independent standard-library probability/metric arithmetic described above.
- `git status --porcelain` on test checkout after checks: clean. No runtime/source edits, deployments, workflow dispatches, credentials, or third-party messages performed.

Live isolated context `r3-release-independent`:

- Schedule rendered eight real MLB games: five recorded preseason estimates, three unrecorded previews. Explicit source freshness, no current daily model, unknown pitchers/start times, and model limitations are present.
- Historical replay and model/results render; the saved replay is labeled retrospective with actual results.
- 390×844 mobile emulation: innerWidth=390, document scrollWidth=390 in schedule, method, and replay. Result tables intentionally scroll internally. An initial desktop window resize hit a browser 500px minimum; I corrected this using mobile viewport emulation and did not present the first result as a 390px test.
- Tab focuses “Skip to games” with a visible 3px outline and an on-screen rectangle. Accessibility tree exposes native date/filter controls, labeled navigation and live status. No real assistive-technology session or full keyboard traversal was performed.
- Lighthouse mobile snapshot: accessibility/best-practices/SEO scores 100; 33 passed, one experimental label-content-name-mismatch flag. Flag identifies the wordmark with visible “MLB Match Predictor” and accessible “MLB Match Predictor home”; that text is contained in the name, so I do not assert a WCAG failure from this automated result alone. Lighthouse is not a substitute for [WCAG 2.2](https://www.w3.org/TR/WCAG22/) manual evaluation. Report: `/var/folders/q5/1r8kn71n4m71__wrmmd7pmlw0000gn/T/chrome-devtools-mcp-KeEgDd/report.json`. An attempt to choose a /private/tmp report directory was rejected by the browser tool's path policy; its default temporary report succeeded.

Not run: full historical retraining/raw-source ingestion, independent bootstrap rerun, live outage injection, season-scale full transaction benchmark, external penetration testing, actual billing UI verification, Safari/Firefox/hardware screen-reader checks, or any future 2027 outcome evaluation. Existing synthetic failure tests were run; they are not actual operating coverage. I did not change the protocol or invent a result to close a missing-evidence state.
