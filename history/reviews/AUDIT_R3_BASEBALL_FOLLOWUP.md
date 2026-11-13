# R3 baseball forecasting follow-up — retained reviewer

This is a follow-up by the same reviewer under the original rubric, not a fresh or blinded review and not a new review round. The original `/private/tmp/AUDIT_R3_BASEBALL.md` and **78/100** assessment remain unchanged. The full objective remains useful, reproducible, free individual-game win probabilities for the 2027 MLB season.

Reviewed immutable source: **0a328338f565166ab34c21e3aab5183605750002**, detached checkout `/private/tmp/mlb-audit-r3-followup`. Public export: `/private/tmp/mlb-audit-r3-followup-public`. Separate receipt/evidence commit: **dbaf08397d59c8045a158ca4d2e1c7a4054ad720**, with receipt supplied at `/private/tmp/mlb-audit-r3-followup-receipt.json`.

## Original rubric, current earned points and deductions

| Original criterion, unchanged | Original | Follow-up | Evidence and remaining deductions |
|---|---:|---:|---|
| Out-of-sample predictive usefulness and calibration — weight 30 | 25 | **25 / 30** | Original evaluated metrics, saved predictions and all three model artifacts are byte-identical. The historical P0 improvement is preserved. Deduct the same 3 for a single historical final-test season and unmeasured 2026/2027 transportability, plus 2 for no independent evidence of T1's added usefulness. Infrastructure improvements and conditional simulations are not fresh forecast outcomes. |
| Baseball/pregame information and timing integrity — weight 25 | 15 | **15 / 25** | Better correction discovery and lock lineage strengthen timing controls. Served estimates still come from previous-year team summaries. Deduct the same 7 for no adaptation to current-season strength/personnel and 3 for unvalidated omission of starter/lineup/neutral-venue context. This does not require adding every feature: incremental predictive value must be demonstrated. |
| 2027 operational readiness and coverage — weight 20 | 15 | **15 / 20** | Verified hosted season-scale compute, actual publication recovery, correction reconciliation and durable lock lineage improve confidence in implementation. The original deducted evidence remains absent: 3 for unobserved actual 2027 operation/T1 issuance and 2 because five P0 games on one date cannot demonstrate timely population coverage under an actual changing season schedule. Those were the original deductions; they are not replaced with easier engineering gates. |
| Probability communication/actionability — weight 15 | 14 | **15 / 15** | Original P2 resolved: methods and replay now default to P0, confirmed on the live site. Separate operation status correctly distinguishes configured scheduling from activation and real capture evidence. No remaining deduction in this category under my original assessment. |
| Reproducibility and $0 sustainability — weight 10 | 9 | **9 / 10** | Exact public-byte identity and unchanged model artifacts verified. Season-scale benchmark reduces compute uncertainty, but excluded network/install/push/checkpoint costs and actual future shared quota availability remain unverified; full raw-data retraining was not rerun. The original one-point reservation remains. |
| **Total** | **78 / 100** | **79 / 100** | **+1**, entirely from verified resolution of the default-evidence mismatch. |

The unchanged categories do not imply the engineering work was unnecessary. They mean the remaining deductions in this particular baseball rubric concern capabilities and actual future evidence that those fixes do not create. I have not narrowed the objective to passing the implementation's tests.

## Fresh verification of changes

### Original P2 closed — matching evidence is the default

At `index.html:23` and `index.html:24`, both replay and evidence selectors explicitly select `preseason`; the older daily track is labeled historical research. The initial replay download also points to preseason. `app.mjs:168` renders metrics according to that selection.

In a new isolated Chrome context (`baseball-r3-retained-followup`) I loaded the live site and confirmed both selector values were `preseason`. Navigating to the methods tab showed the preseason model, 2,426 evaluated 2025 games, deployment refit through 2025, 2026 preseason input season, log loss 0.6796 and Brier 0.2433. This satisfies the original acceptance check. The older daily model remains separately accessible.

### Publication and operational evidence are stronger, with boundaries preserved

The live page displayed five recorded P0 cards and three unrecorded previews for April 1. Each explicitly says it uses 2026 totals and is not updated for pitchers, lineups or 2027 results. The operation message stated that scheduling is configured, activation/service availability are not confirmed, and no scheduled capture attempt has been recorded. This matches the public JSON's `activation: unverified`, `capture_status: no_attempt_recorded`, and no continuous-service guarantee. Source: `app.mjs:132`.

I retrieved GitHub job summaries and decoded logs directly through the GitHub connector:

- [Hosted optimized benchmark, run 43355381293](https://github.com/nanu731/baseball-predictor/actions/runs/43355381293): successful job and isolated season benchmark. The logged synthetic transaction took **190.302 seconds**, with three exports of approximately **60.516, 60.465 and 60.924 seconds**. This is useful host-specific compute evidence, not actual MLB accuracy or an end-to-end future-season service guarantee.
- [Failed publication attempt, run 43356113726](https://github.com/nanu731/baseball-predictor/actions/runs/43356113726): complete-release tests passed, but publication verification failed with **“Public asset differs: /api/model.json”**. The failed attempt is retained; it is not counted as a successful release.
- [Recovery/publication, run 43356579265](https://github.com/nanu731/baseball-predictor/actions/runs/43356579265): successful complete-release tests and durable publication step. Logs record public verification at **03:06:28.998Z**, then **03:06:47.727Z**, and final `publication_verified_and_persisted` for the exact reviewed source. This is real recovery/publication evidence. It does not imply real 2027 forecast production.

The synthetic benchmark explicitly excludes installation, checkout/push, network fetch, publication and checkpoint bootstrap from its compute projection. The actual hosted recovery uses the small real archive. Neither should be represented as a season-sized production-network transaction. The preserved local diagnostic includes an earlier timeout, followed by optimized successful measurements; failures were not erased.

### Corrected state validation and correction discovery retain integrity

The shadow-archive validation optimization (`capture_shadow.py:278`) caches state by official date, issuance time and witness IDs; per-record saved-state identity and score checks remain in the inspected code. The collector (`operate.py:132`) now shares bounded polling across recent dates, missing dates and least-recently visited dates. Reconciliation (`operate.py:229`) distinguishes attempted visits from successful source-backed refreshes and requires actual durable acknowledgment. Bounded polling still cannot guarantee discovery of corrections after the last successful visit; the source states this limitation.

I executed `prospective_endpoint.load_lock` against the final checkout. It returned:

- Current lock SHA-256: **713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8**.
- First verified availability of that lock: **2026-11-13T03:06:28.998Z**.
- Original integrity-window anchor: **2026-11-13T01:24:39.545Z**.
- Two-entry lineage, preserving the original lock.

`prospective_endpoint.py:183` returns the current receipt and original anchor separately, and `:390` uses the original anchor for later integrity scans. The inspected lineage code requires unchanged frozen models and numerical protocol. This is appropriate: infrastructure revisions must not erase the earlier integrity window or turn a new lock into a new performance test.

## Remaining findings, priorities and acceptance checks

**P1 — Fixed P0 remains the served forecasting capability.** `train_preseason.py:44` and `:57` still derive only previous-year team-summary differences; `app.mjs:49` and `:63` still select P0 forecasts/previews. The current-game information limitation remains exactly as in the original review. Owners: Model Lab, Data & Live Feeds, App. Acceptance remains actual correctly timed T1 collection and the locked independent evaluation before promotion; any proposed player/venue enhancement needs a separately frozen incremental-value experiment. Do not retune the opened final test or add complexity without measured benefit.

**P1 — Actual 2027 timely coverage and daily usefulness are still unknown.** `prospective_evaluation.json:39`–`:41` and live public JSON still contain **5 P0 forecasts, 0 T1 forecasts and 0 outcomes**. Primary status remains `insufficient_evidence / awaiting_fixed_cutoff`. Owners: Operations/Brain and Data & Live Feeds for collection; Model Lab for evaluation. Acceptance remains the locked independent expected-game population, actual timely public receipts, honest missed/late/unsupported cases, original fixed endpoint and independent promotion review. Real games and observation time are required; no code or synthetic simulation can complete this now.

**P2 — Evidence selector mismatch: closed**, as described above. Owner: App. No further change requested for this finding.

No new release-blocking baseball defect was demonstrated in the inspected follow-up. The P1 items are full-objective capability/evidence gaps, not accusations that the release invents data.

## Executed checks and identity

- Verified detached checkout HEAD equals the final pin.
- Compared all **19** exported files against the final receipt: every SHA-256 matched.
- Independently fetched live `/index.html`, `/app.mjs`, `/api/model.json`, `/api/prospective-lock.json`, `/api/prospective-evaluation.json` through my isolated browser: **all HTTP 200 and all five hashes match the final receipt/export**. This closes my original direct-live-access limitation for those assets; it is not a full visual or device audit.
- Receipt identifies deployment **970184f4-f503-4ad4-b108-1e4a09df8e4f**, version **238db27e-df4f-4056-84d1-570112050f02**, verified **2026-11-13T03:06:47.727Z**. Exact publication time remains unknown (`published_at: null`). Browser byte checks confirm content, not independently queried provider identity.
- Compared original versus final daily/P0/T1 artifacts, both original held-out prediction files and both metric files: **all seven are byte-identical**. My original all-row inference/metric reproduction therefore continues to apply without a new model claim.
- Ran `python -m unittest test_model test_preseason test_reset test_capture_forecasts test_capture_shadow test_evaluate_prospective test_prospective_endpoint test_reconciliation test_operate -q`: **96 tests passed in 20.952 seconds**. Temporary Git conflict output was an intentional passing test case.
- Ran `node --test test_app.mjs test_static_schedule.mjs test_public_contract.mjs`: **three test files passed**.
- Read the relevant source diffs, benchmark artifact and actual hosted logs. Did not rerun the expensive season-scale benchmark or full raw-data fitting. No production writes, activation, dependencies or implementation edits were made.

## Research and independence limitations

Reused my original primary-source research because the probability-scoring and historical-availability questions have not changed: [Gneiting and Raftery's original scoring-rule paper](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf), [primary scikit-learn calibration documentation](https://github.com/scikit-learn/scikit-learn/blob/main/doc/modules/calibration.rst), and [Retrosheet's game-log description](https://www.retrosheet.org/gamelogs/index.html). The original Matt Pocock delegated-research and ECC question/search/read/synthesis approach remains applicable; unavailable Firecrawl/Exa were previously replaced by the available web tool and Context7. No new changing baseball calendar claim or library/API-methodology claim is asserted here. Synthetic timing and precision exercises are not future outcomes.

This reviewer retains the original context and remediation knowledge. Original incidental exposure included the 95-point gate and 82.6 historical aggregate in `RESET_MODEL_REPORT.md:7`/`:12` and the gate wording at `MODEL_RESET_PLAN.md:138`. In this follow-up, reading permitted operational evidence incidentally exposed **“mean 84/100” at `OPERATIONS_HOSTED_CHECKS.md:70`**. I notified the coordinator. I did not open other reviewer reports or updated scores, but this additional exposure must be disclosed; complete blindness and zero subconscious influence cannot be claimed. The original rubric remains fixed, and the one-point change is traceable to a verified, previously specified acceptance check.

## Independent release recommendation

Retain the clearly labeled preseason research website. The revised controls and verified recovery support the technical basis for bounded prospective shadow collection when authorized; this review does not activate it. Do not promote T1 or claim the full 2027 game-day forecasting objective complete. Preserve the fixed prospective rules, actual failures and original scores.

Skipped/not checked: full raw-data retraining, whole-device accessibility/visual testing, billing/account settings and actual 2027 service. Risk: fixed preseason probabilities still omit current-game conditions, and real timely coverage and future predictive usefulness remain unestablished.
