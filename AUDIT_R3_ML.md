# Round 3 independent ML methodology review

**Reviewer:** fresh delegated reviewer, ML methodology perspective. **Score: 90/100.**

**Recommendation:** Approve continued publication of the explicitly limited research/preseason product. Do not certify the full 2027 operational forecasting objective as achieved, promote T1, or claim a 95-point release gate from this review. The original preseason model demonstrates useful retrospective probability skill against its simple baseline; a reliable, prospectively useful 2027 service remains unproved. No demonstrated preprocessing leakage, same-date target leakage, evaluated/refit confusion, or numerical inference mismatch was found.

## Scope and independence

Reviewed immutable source `/private/tmp/mlb-audit-r3-d76716f`, commit `d76716fca7a7b529d4f44561808c2213d3090875`, and exact export `/private/tmp/mlb-audit-r3-public-final`. Separate publication evidence was read from commit `d99dc023e9d23fc264f0993c4db51a9fb6b0c9fe`. Its receipt identifies deployment `2c9afca1-592c-4363-a37a-ec0e1409d12b`, version `99ee3ab8-bb7a-4f46-84f7-9e93ca46a4cb`, and public availability observed at `2026-11-13T01:29:09.458Z`; exact publication time is unknown.

The assessment uses the full objective: useful, reproducible, free individual-game MLB probabilities targeting 2027, with the simplest model justified by measured out-of-sample results. I did not open earlier `AUDIT_*` reports, `R2_IMPLEMENTATION_CHECKS`, or `PROJECT_BRIEF`, or consult another reviewer's findings. Incidental exposure is disclosed explicitly: `README.md:9–12` showed prior round averages 82.6 and 82.8 and a requested 95-point threshold; `MODEL_RESET_PLAN.md:138` also mentioned an automatic 95 review score, and `OPERATIONS_HOSTED_CHECKS.md:64–65` said prior scores were unchanged without stating numbers. I did not follow the linked prior reports. None of these numbers determined the rubric, earned points, deductions or recommendation; references to the requested threshold are only a mechanical comparison after this independent assessment. An initial UI-text search used the workspace by mistake; its relevant observations were repeated against the immutable source before assessment. No recommendation relies on moving HEAD. Git was used read-only for historical experiment sequencing and immutable receipts. No release files, dependencies, credentials, publication settings, or other chats were changed.

## Rubric declared before inspecting the release

The following weights were sent to the coordinator before reading release code or artifacts. Scores assess earned evidence, not effort or future intentions.

| Criterion | Weight | Earned | Evidence and deductions |
|---|---:|---:|---|
| Leakage and temporal validity | 25 | 24 | Training-only scaling, previous-season joins, same-date freezing, season resets and future-label invariance are sound. Deduct 1 because historical archives do not establish true historical observation/correction timing (F4). |
| Out-of-sample usefulness and selection discipline | 25 | 20 | Plans and selections precede the original 2025 evaluation; useful original held-out probability scores reproduce. Deduct 3 for only one untouched original evaluation season and unproved transfer to 2027; deduct 2 because T1 has no fresh independent effectiveness evidence and its reused-2025 comparison does not establish superiority (F1). |
| Training/inference parity and reproducibility | 20 | 20 | Independently rebuilt both original held-out runs and deployment fits, all T1 development probabilities, exported vectors, and public metrics. Numerical agreement at 1e-12; frozen export hashes match retained publication evidence. No deduction. |
| Prospective evaluation and model governance | 15 | 14 | Public lock, fixed cutoff, independent denominator, explicit missingness, joint coverage, immutable checkpoint and no automatic promotion are implemented and tested. Deduct 1 for limited inferential information/power supporting the 1,000-game numerical gate (F3). |
| Delivered probability honesty, operational freshness and free reproducible access | 15 | 12 | Public data distinguishes issued forecasts, previews, historical replay, and unpromoted shadow. Static export and zero-spend guards exist. Deduct 3 because current real evidence is five P0 records, no T1 records, no outcomes, and no season-long coverage/reliability evidence (F2). |
| **Total** | **100** | **90** | **No score inflation for safeguards, future results, or rehearsals.** |

These deductions are distinct: F1 concerns predictive generalization; F2 concerns service delivery; F3 concerns inference at the future decision point; F4 concerns historical availability fidelity. No deduction is assigned merely because pitchers, weather, or a more complex algorithm are absent. Such additions require a demonstrated improvement.

## Independently established strengths and numerical evidence

1. `train_model.py:104` freezes every game's features for an official date before results update the state. `train_reset.py:126` resets counters each season and follows the same date batching. `train_preseason.py:46` joins only year-minus-one summaries. `train_model.py:149` fits `StandardScaler` inside the fitted logistic pipeline, on each training subset. Existing mutation tests establish target/future-label invariance and doubleheader isolation.
2. Read-only Git history shows original plan `45a4d69`, daily selection `cde092f`, preseason plan `3d6db03`, and preseason selection `5e32102` preceding evaluation publication `76963ac`. This supports the recorded sequencing, while Git history alone cannot prove that a human never inspected a result privately. No such undisclosed inspection was observed.
3. Both original models' 2,426 held-out 2025 probabilities were independently rebuilt from the manifest-verified historical game CSV and frozen summary CSV. Saved replay, accuracy, log loss, Brier, ECE, evaluated coefficients, deployment-refit coefficients and exported prediction parity all matched within 1e-12.

| Original 2025 evaluation | Accuracy | Log loss | Brier |
|---|---:|---:|---:|
| Training home-frequency baseline | 54.2457% | 0.6897760481 | 0.2483160125 |
| Daily historical logistic | 56.3067% | 0.6804941205 | 0.2438442598 |
| Preseason logistic P0 | 56.0594% | 0.6795754264 | 0.2433336900 |

P0's stored 14-day-block interval for model-minus-baseline log loss is `[-0.01590433, -0.00393758]`; the daily model's is `[-0.01473242, -0.00343793]`. Both use 14 calendar blocks for that season. These are useful historical comparisons, not future-season guarantees or evidence that one task should replace the other. P0's monthly comparison reverses in July, and the daily model's reverses in June and July. The public diagnostics preserve those limits.

4. T1 saved predictions independently reproduced for 2023 (2,424), 2024 (2,426), and 2025 (2,426). Its deployment coefficients and all 870 exported initialization vectors reproduced; all 870 P0 deployment matchup vectors reproduced. T1's same-season state is genuinely zero at initialization, not invented 2026 chronological history.
5. The standard-library `validate_inputs` independently recomputes public inference/metrics and checks original artifact hashes. The read-only prospective report recomputed exactly at `2026-11-13T01:28:53.568434+00:00`. The lock validated against committed bytes and its earliest qualifying retained receipt at `2026-11-13T01:24:39.545Z`. All 19 exact export files matched the hashes in the separate latest publication receipt.
6. `prospective_endpoint.py:186` requires complete independent date coverage and resolved eligibility; `:139` uses paired forecasts, 99% joint coverage and explicit quality/integrity criteria; `:354`–`:440` reconstructs the retained cutoff commit and makes one immutable checkpoint. Subsequent discoveries may withdraw review eligibility. These are substantive controls, not completed future evidence.

## Prioritized findings, owners and observable acceptance

### F1 — P1 objective limitation: fresh effectiveness remains unestablished; T1 must stay unpromoted

**Locations:** `train_preseason.py:94`, `train_preseason.py:117`, `train_reset.py:218`, `train_reset.py:235`, `prospective_evaluation.json:38`, `app.mjs:141`.

The original held-out-season evidence is real, but consists of one untouched 2025 evaluation after development on 2023/2024. Deployment uses 2026 aggregate inputs with coefficients trained only through 2025. T1's new 2023–2025 results reuse already exposed years. On reused 2025, T1 log loss is `0.6790012468` versus P0 `0.6795754264`: gain `0.0005741796`, below the protocol's descriptive `.001` gain threshold. The 14-day paired interval is `[-0.00428265, 0.00310626]`, crossing zero. This does not invalidate the original P0 evidence, but cannot establish superior or stable 2027 daily forecasting. The UI correctly discloses this.

**Owner:** Model/ML, with independent promotion reviewers.

**Acceptance:** Preserve original plans, scores and replays. Collect genuinely issued, timely public P0/T1 pairs and separate observed outcomes under the frozen lock; at the approved fixed cutoff, report the complete independent first-1,000 cohort, missingness and all criteria. Do not call repeated 2025 analysis a fresh holdout. If the frozen gates fail or evidence is incomplete, keep T1 unpromoted. No immediate feature or model expansion is required.

### F2 — P1 objective limitation: operational intent has not yet become demonstrated full-season coverage

**Locations:** `prospective_evaluation.json:4`, `:29`, `:38`; `.github/workflows/forecast.yml:24`; `operate.py:149`; `OPERATIONS_HOSTED_CHECKS.md:58`; `app.mjs:183`.

Actual retained evidence has five P0 forecasts, zero T1 forecasts, zero outcomes, and one selected schedule date. The operator and hosted execution records are useful evidence that a transaction can run, but they do not demonstrate 99% timely joint coverage, successful continued state advancement, or a full season within shared free allowances. The existing report appropriately says insufficient evidence. A declared $0 variable plus documented account guards is not a measured season-long quota guarantee. No account/billing inspection was performed in this review.

**Owner:** Operations plus Data/Live Feeds; App for truthful status.

**Acceptance:** Retain actual 2027 run receipts, raw private source witnesses, complete verified prior-date coverage, exact public membership, and outcomes. Count missed/unavailable forecasts independently of successful issuance; preserve subgroup denominators. Confirm the free-budget guard at operation time and stop rather than spend when free capacity is unavailable. At release and during operation, keep the displayed coverage/service status consistent with observed records. Do not certify reliable daily service from November rehearsals.

### F3 — P2 statistical limitation: the first-1,000 test may have few independent calendar blocks

**Locations:** `prospective_endpoint.py:168`, `analyze_robustness.py:40`, `MODEL_RESET_PLAN.md:132`.

The frozen endpoint uses a nonoverlapping 14-calendar-day percentile bootstrap. The number of bootstrap draws is 10,000, but that does not create additional independent blocks. As a sample-design illustration, the first 1,000 eligible games in the already-used 2025 replay span March 18–June 10 and occupy only seven such blocks. This is not a forecast of the 2027 block count and was not used to retune the protocol. The reviewed materials do not establish power or finite-sample error control for a `.001` improvement at that block count. They explicitly acknowledge this and require independent review rather than automatic promotion, which materially reduces the risk.

**Owner:** Model/ML and independent statistical reviewer.

**Acceptance:** Preserve the locked primary analysis; report its actual block count, valid-bootstrap fraction, sparse calibration bins and exact paired sample. A numerical pass must be reviewed for precision and schedule dependence before any replacement claim. Any additional sensitivity study must be labeled exploratory and must not change the frozen primary result or select a more favorable cutoff. No post-result threshold optimization is acceptable.

### F4 — P2 evidence limitation: retrospective date chronology is weaker than observation-time chronology

**Locations:** `DATA_CONTRACT.md:78`, `train_model.py:104`, `train_reset.py:139`.

The historical reconstruction correctly excludes later-completed games and freezes same-date inputs. It nevertheless uses corrected retrospective archives without original observation timestamps or precise overnight completion timing. Therefore it cannot establish that every historical state was available at a real issuance timestamp. This is disclosed and should not be misrepresented as a live backtest defect discovered in the current collector: the prospective path separately requires recorded complete-day witnesses and cutoff checks.

**Owner:** Data/Live Feeds and Model/ML.

**Acceptance:** Keep historical results labeled reconstructed and date-granular. For prospective evidence, retain the raw source bytes, actual observation timestamps and witness IDs; demonstrate rejection when any witness/input was observed after issuance. Existing tests pass those rejection checks. Only actual prospective records can close the historical timing evidence gap; invented historical timestamps cannot.

## Research method and primary-source basis

Applied the requested Matt Pocock research workflow as the already delegated research agent and the ECC deep-research approach proportionately. No nested agents were used. Exa/Firecrawl were unavailable, so available web search/open tools were the fallback. Four questions guided the inspection: whether feature availability is defensible; whether preprocessing and selection preserve holdout independence; whether probability metrics support usefulness; and whether prospective evidence can support a future promotion claim.

- [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html): training/test separation and fitting preprocessing only on training data are central leakage controls. Context7 was used first: `resolve_library_id("scikit-learn", ...)`, then `query_docs` on `/websites/scikit-learn_stable`, scoped to training-only preprocessing. The actual fitted pipeline follows this guidance.
- [Cawley and Talbot, JMLR 2010](https://www.jmlr.org/papers/v11/cawley10a.html), with the [primary paper](https://www.jmlr.org/papers/volume11/cawley10a/cawley10a.pdf): optimization of finite-sample selection criteria can bias reported generalization. This supports preserving the original selection/evaluation boundary and treating later T1 reuse as development; it does not prove misconduct in this project.
- [Gneiting and Raftery, JASA 2007](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf): proper scoring rules assess probabilistic forecasts. This supports prioritizing log loss and Brier alongside calibration rather than treating winner accuracy alone as the objective.

The Retrosheet field-guide URL could not be opened through the available web tool. Its current external contents were not independently reverified; collector behavior, frozen manifests and local contract were inspected instead. The small-block caution is my statistical assessment of the implemented procedure and observed block count, not an assertion that this particular interval has measured undercoverage.

## Exact checks run and limitations

Executed from the immutable archive with `PYTHONDONTWRITEBYTECODE=1` and the existing approved Python environment:

- 67 tests: `test_model`, `test_preseason`, `test_reset`, `test_robustness`, `test_capture_forecasts`, `test_capture_shadow`, `test_evaluate_prospective`, `test_prospective_endpoint`: **pass**.
- 3 `test_publication_membership` tests with `MLB_HISTORY_REPOSITORY` set to the workspace and `MLB_SOURCE_COMMIT` set to the full release pin: **pass**.
- 42 tests: `test_validate_public_inputs`, `test_fetch_data`, `test_operate`, `test_expected_schedule`, `test_season_calendar`: **pass**. Operator conflict tests use temporary local bare repositories; expected rejected pushes are tested failure behavior, not a production event.
- `node --test test_public_contract.mjs`: **pass**, one test file containing actual-artifact and replay validation checks.
- Independent in-memory refits/replays and vector checks described above: **pass**. No training artifact was overwritten.
- Independent public validation, exact read-only prospective report recomputation, lock validation, and all 19 export-to-receipt hash comparisons: **pass**.

Initial harness attempts are preserved honestly: running all 70 first without history configuration produced one membership-test error because the archive has no `.git`; applying that environment globally then caused two temporary-Git endpoint tests to resolve their fixture commits against the wrong repository. Separating those test groups resolved the harness mismatch, and all 70 passed. This was not a release code fix. The membership tests also emit a Python 3.14 tar-extraction deprecation warning under the current Python 3.13 environment; no dependency change was made.

Direct live HTTP verification was attempted for model/replay/prospective/lock/UI assets. The web tool could not access the service and local HTTP requests failed DNS resolution in this environment. Thus I verified the exact export against retained immutable receipts, **not fresh live bytes**. This is an explicit verification limit, not evidence that the site is down. I did not independently inspect current hosted account permissions, billing, or scheduled-run settings; hosted run observations were read as retained operational evidence. No browser visual review was performed by this ML reviewer.

Skipped raw-source redownload, a complete retraining of every rejected candidate, and future-season effectiveness testing. Risk remaining: historical probability skill and tested safeguards do not guarantee 2027 accuracy, coverage, or free-capacity availability.
