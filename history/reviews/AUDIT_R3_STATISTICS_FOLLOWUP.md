# Retained R3 statistics follow-up — unchanged rubric

Reviewed 2026-11-13 UTC. **Current score: 87/100, versus my preserved original 85/100.** This is a retained-review follow-up, not a fresh, blinded or new review round. The original report and score remain unchanged. The full objective remains useful, reproducible, free individual-game probabilities for 2027. Recommendation remains limited preseason research availability and prospective shadow collection, without claiming the full objective achieved or promoting T1.

## Identity, continuity and exposure limitations

Assessed source `0a328338f565166ab34c21e3aab5183605750002` in detached checkout `/private/tmp/mlb-audit-r3-followup`, public export `/private/tmp/mlb-audit-r3-followup-public`, and receipt `/private/tmp/mlb-audit-r3-followup-receipt.json`, associated with evidence commit `dbaf08397d59c8045a158ca4d2e1c7a4054ad720`. Receipt identifies deployment `970184f4-f503-4ad4-b108-1e4a09df8e4f`, version `238db27e-df4f-4056-84d1-570112050f02`, verified at `2026-11-13T03:06:47.727Z`; exact publication time is unknown. All 19 export file hashes match this receipt.

I retain my previous findings and original score. Original incidental numerical exposure was the 95-point project reference in RESET_MODEL_REPORT.md:7 and MODEL_RESET_PLAN.md:138 and the earlier aggregate 82.6/100 in RESET_MODEL_REPORT.md:12, after my original rubric had already been sent. During this follow-up, permitted operating-document inspection incidentally exposed OPERATIONS_HOSTED_CHECKS.md:70, which states a third-review mean of 84/100. I reported this exposure to the coordinator; it was not used to derive my score. Strict blindness cannot be claimed. I read no other reviewer report, follow-up report or individual reviewer grade. File names and references to review identifiers appeared in Git summaries/technical documents; they were not followed. The rubric and full-objective scope did not change.

## Unchanged weighted rubric and current score

| Original category | Original | Current | Evidence and remaining deductions |
|---|---:|---:|---|
| Chronological validity and leakage prevention | 23/25 | **23/25** | Canonical team validation now explicitly rejects unknown franchises at train_model.py:77–78; model/preseason/reset checks pass. Frozen model artifacts, original predictions and numerical protocol remain unchanged. The original 2-point deduction remains: historical inputs are reconstructed by official date, not actual historical pregame timestamps, and do not reconstruct all overnight/correction availability. A stronger input boundary does not remove that limitation. |
| Out-of-sample usefulness against credible baselines | 18/25 | **18/25** | Original P0/daily held-out evidence is preserved byte-for-byte. There are still five P0 forecasts, zero T1 forecasts and zero outcomes. The 5-point deduction for no fresh challenger/prospective evidence and 2-point deduction for limited future-season generalization remain. The new study supplies no new outcome evidence. |
| Probability calibration, scoring and uncertainty | 17/20 | **18/20** | +1 for a predeclared development-only precision study that reproduces exactly, states assumptions, and publishes unfavorable results. One of the original 2 precision-related deductions is now resolved. One remains because conditional simulations demonstrate substantial undercoverage of the unchanged nominal 95% interval, rather than validating its precision. The other original 1-point deduction remains for sparse calibration tails and Wilson-only primary calibration intervals. |
| Prospective endpoint integrity and reproducibility | 18/20 | **18/20** | Correction rotation, durable reconciliation reporting, revised-lock lineage and preserved original integrity anchor improve implementation; 124 targeted tests pass. Original 2-point deduction remains because no genuine T1 issued/outcome season cycle has occurred. Synthetic corrections and hosted publication do not close that evidence gap. |
| Honest 2027 applicability and statistical communication | 9/10 | **10/10** | +1: the stale claim that no real lock exists is corrected at PROSPECTIVE_CHECKPOINT_CONTRACT.md:3–10. Live evidence and replay default to the applicable preseason model, and operation configuration is distinguished from actual capture/service evidence. Existing limits remain explicit. |
| **Total** | **85/100** | **87/100** | **+2; original weights 25/25/20/20/10 unchanged.** |

This is credit for analysis and accurate disclosure, not an increase in demonstrated predictive skill. The adverse simulation findings are not suppressed or converted into an unsupported measured MLB error rate.

## What independently changed the assessment

### Development-only precision analysis: analysis gap closed, inferential limitation remains

Read PRECISION_STUDY_PLAN.md, PRECISION_STUDY_REPORT.md, assess_precision.py and precision_study.json. Pinned Git history places the predeclaration at `62ea1a8939082df63820bead55b35fb89115478a`, followed by implementation `ec9249e` and output/report `52396fb`. The plan uses only the hash-bound 2023/2024 development prediction file. It fixes first-1,000 cohorts, fourteen-day blocks, 10,000 bootstrap draws, 2,000 simulation replicates per year/rho case, rho assumptions 0 and .5, and true mean scenarios 0, -.001 and -.005. It changes no primary gate, threshold, cohort, seed or cutoff.

I independently called development_design and conditional_simulation in memory, without invoking the file-writing entry point. Both design summaries and all twelve saved scenario objects reproduce exactly. Each development analogue has six occupied calendar blocks. Observed interval widths are .005521 and .009239, approximately 5.5 and 9.2 times the .001 practical threshold. The simulation conditions on the observed few-block variance estimates and fixed game counts; it does not model their uncertainty or guarantee a 2027 schedule/error distribution.

The study reports roughly 85–86% interval coverage for independent Gaussian block means and about 61% under assumed rho .5, compared with nominal 95%. At true mean zero, both log-loss conditions pass in about 7% and 18–20% respectively. These are conditional scenario frequencies, not actual baseball false-positive rates and not complete promotion probabilities: Brier/ECE, forecast coverage and integrity gates are omitted. PRECISION_STUDY_REPORT.md:45–60 makes that distinction accurately.

**Remaining P2 (Model/Evaluation; independent decision review):** numerical passage of the unchanged gate cannot by itself establish strong uncertainty control. Evidence: assess_precision.py:70–92; PRECISION_STUDY_REPORT.md:50–60; prospective_endpoint.py gate_scores retains the original percentile-block criteria. Observable acceptance: at the actual single checkpoint, report actual block count, coverage, sparse calibration and the unfavorable sensitivity findings alongside the primary result; independent review must address precision explicitly. Preserve the locked result and forbid an additional favorable primary attempt. Any alternative inferential method belongs to a separately declared future experiment, not a retroactive replacement.

### Revised lock and correction discovery preserve original issuance history

Inspected changed lock validation/checkpoint code and correction selection/reconciliation logic. Direct load_lock execution returns the revised lock hash `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8` with its own earliest qualifying receipt at `2026-11-13T03:06:28.998Z`; the preserved original integrity anchor is `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`, verified at `2026-11-13T01:24:39.545Z`. Current source validation, historical source hashes, prior receipts and unchanged model/numerical protocol checks are explicit (prospective_endpoint.py:132–173). Integrity scans use the original anchor, not the new publication time.

Correction polling selects at most seven historical dates, prioritizes yesterday and an old missing date, then rotates over remaining dates with actual attempt history (operate.py:145–157). The reconciliation report distinguishes actual successful observation, latest completeness, final-window refresh and durability acknowledgment (operate.py:229–285). It does not equate attempted fetches with successfully refreshed evidence. Existing issued forecasts retain their original witness references while later state can use subsequently observed corrections. This behavior is exercised in the synthetic correction tests, not demonstrated on genuine future games.

**Remaining P2 limit (Operations/Data):** bounded polling can miss corrections after a last successful visit. This is explicitly documented, not a newly discovered defect. Observable acceptance: preserve successful/failed attempt records and source-backed witnesses, publish final reconciliation incompleteness honestly, keep the cutoff fixed and treat later corrections as audit-only. Do not equate scheduled capacity with actual reconciliation success.

### Live statistical communication matches the available model

Opened my own isolated Chrome context and observed the live site at `2026-11-13T03:11:25.036Z`. Both evidence and replay defaults were `preseason`. The operation text read: scheduled collection is configured for 2027, activation/service availability is not confirmed here, and no scheduled capture attempt has been recorded. Freshness text stated five games on 2027-04-01, unrecorded previews excluded from scoring, 2026 totals only, and no roster/pitcher/lineup/2027-result updates.

Independently fetched `/api/model.json`, `/api/prospective-lock.json`, `/api/prospective-evaluation.json`, `/index.html` and `/app.mjs` through that browser. All five returned HTTP 200 and SHA-256 hashes exactly matching the final receipt/export. This is an actual live served-byte observation; I did not inspect provider account deployment state or exact publication time. Closed my isolated page afterward.

Original P3 stale-lock-document finding is closed. No new UI claim of actual daily operation or challenger superiority was observed in this targeted check.

## Remaining full-objective finding

**P1 — Demonstrated useful 2027 daily probabilities remain incomplete (Model/Evaluation, Data and Operations).** Current public prospective archive still has five P0 forecast records, zero T1 forecast records, zero outcome records and eight expected games. Original independent 2025 P0 usefulness against the constant home-frequency baseline remains intact; T1's reused 2025 difference and zero-crossing interval are unchanged. No new player features or paid sources are demanded to close this gap.

Observable acceptance remains genuine timely public P0/T1 pairs, independently complete expected-game/outcome records, the single frozen first-1,000 analysis with missing forecasts in the coverage denominator, and honest reporting at the fixed cutoff. No synthetic fixture, favorable simulation or retrospective backfill can substitute. A numerical primary pass still means independent-review eligibility, never automatic replacement.

Historical reconstruction and sparse-tail calibration limitations from my original P2 finding remain. Model artifacts, saved historical predictions, model metrics, MODEL_RESET_PLAN.md, prospective_endpoint_policy.json and analyze_robustness.py have no changes between the two pinned releases. Accordingly I carry forward my original scalar metric/parity findings; I did not claim a new training experiment or redo unchanged full training.

## Exact checks, research and limitations

Executed from the detached final checkout with the existing Python environment:

- `python -m unittest test_model test_preseason test_reset test_robustness test_evaluate_prospective test_prospective_endpoint test_assess_precision test_capture_forecasts test_capture_shadow test_expected_schedule test_publication_membership test_reconciliation`: **90 passed** in 20.233 seconds. Existing tar extraction deprecation warnings appeared, without failure.
- `python -m unittest test_operate test_fetch_data`: **34 passed** in 2.258 seconds. A rejected push in a temporary local test repository is the expected conflict scenario, not a production push or failure.
- Exact in-memory reproduction of both precision development summaries and all twelve scenario objects; development-file hash assertion; original model/evidence/protocol preservation comparison across pinned commits; all 19 export hashes; actual lock-chain loading; five live route/body hashes and default model/status text.

Additional inspected portions: train_model.py canonical identity boundary, associated model/preseason/reset tests, changed capture_shadow.py witness-state reuse, prospective_endpoint.py lock lineage/readiness/checkpoint changes and tests, operate.py rotation/reconciliation/durability flow, test_reconciliation.py through execution, source/export app and index changes, PROSPECTIVE_CHECKPOINT_CONTRACT.md, CORRECTION_DISCOVERY_DECISION.md and operational-document evidence. I did not read linked other reviewer reports. Hosted success/failure summaries are operating evidence only; I did not independently fetch the three supplied Actions runs, inspect budget controls or rerun their full season benchmark. No production mutations, installs, publication, activation changes or credential access occurred.

Primary research from my original review remains applicable and is reused: [Gneiting and Raftery on proper scoring rules](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf), [Dimitriadis et al. on complementary calibration/discrimination/score diagnostics](https://arxiv.org/html/2301.10803v1), and [Cawley and Talbot on selection-induced evaluation bias](https://www.jmlr.org/papers/volume11/cawley10a/cawley10a.pdf). These support preserving proper scores and separating reused development evidence from fresh evaluation. The earlier Context7 checks of [training-only preprocessing](https://scikit-learn.org/stable/common_pitfalls.html) remain relevant; no changed library/API behavior is claimed here. This follow-up is empirical inspection/reproduction of project logic, not a refreshed broad literature review. The initial Matt Pocock/ECC primary-research workflow used available web fallback because Firecrawl/Exa were unavailable.

Confidence is high in reproduced numbers, checks and served bytes; moderate in future inferential/operational applicability. The small-block study exposes a substantive limit rather than proving future precision. Retained context and disclosed numerical exposures mean this is not blinded independent replication.

## Recommendation

Accept the precision documentation, corrected lock-status claim and improved protocol/operational safeguards as real progress. Retain the preseason research presentation and continue authorized preparation/collection under the unchanged frozen policy. Do not claim reliable 2027 daily performance or promote T1 before genuine evidence and independent uncertainty review exist. **87/100 is my current assessment under the original full-objective rubric; original 85/100 remains preserved.**

Skipped full model retraining, provider/budget inspection and independent hosted-run audit. Principal risk remains that a correctly executed, numerically passing small-block endpoint may still provide weaker evidence than its nominal 95% label suggests.

## Bounded research collection versus full-objective acceptance

From this statistical review, **bounded, best-effort 2027 research collection may resume on this exact fixed pin**, provided the authorized operator preserves the published revised lock and its original integrity anchor, the existing collection/time limits, durable records, explicit unavailable states, and hard $0 stop. I found no concrete correctness or safety blocker in the inspected statistical/collection scope that requires keeping research collection paused. Collecting genuine future evidence is the necessary next step; it is not model promotion or full-objective acceptance.

The coordinator relayed the owner's report that the Actions account showed $0 spent and a $0 blocking cap when rechecked in the UI at approximately 03:10 UTC. I did not independently inspect that account setting, activation state, quota headroom, or provider credentials. This recommendation is conditional on those operational controls being true and remaining enforced; there must be no paid fallback. Missed runs or exhausted free allowance remain missed coverage, and unavailable/late records must not be backdated. Bounded correction polling and best-effort scheduling cannot promise uninterrupted service or exhaustive correction discovery.

The unresolved small-block uncertainty, absence of actual T1/outcomes and limited historical generalization are evidence limitations for eventual performance claims and promotion. They do not justify inventing outcomes or preventing properly labeled research collection. This reviewer performed no activation. Scores and rubric above are unchanged.
