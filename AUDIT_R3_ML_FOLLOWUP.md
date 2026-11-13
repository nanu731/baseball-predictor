# R3 ML scored follow-up — final published release

**Current score: 90/100, unchanged from my original 90/100.** This is a retained-context scored follow-up under my original rubric, not a fresh or blinded review. Original reports and acceptance addenda remain intact.

**Independent recommendation:** Accept this exact published release as an honestly limited research/preseason probability product with a valid revised prospective lock. The previously pending publication condition is now satisfied. Do not promote T1, certify reliable full-season service or claim demonstrated 2027 effectiveness. Useful original historical probability evidence exists; the remaining limits require actual future observations rather than another local implementation round.

## Separate recommendation on bounded research collection

**From this ML-methodology review, bounded best-effort 2027 research collection may resume using the reviewed runtime and published lock.** I found no concrete correctness or safety blocker in the inspected model, timing, validation, publication-membership or lock-lineage paths that requires research collection to remain paused. This is separate from full-objective acceptance and is not a claim of 99% coverage, adequate statistical power, full-season reliability or T1 superiority. Collection is needed to obtain the missing evidence; requiring successful future outcomes before any research collection would be circular.

Conditions are preservation of the existing private single-writer/durable-archive path; the published `713d...` runtime lock and original `59f...` integrity anchor; experimental/unpromoted T1 status; truthful unavailable/missed-record reporting; the existing collection window and fixed cutoff; and a blocking $0 spending policy with no paid fallback. Runtime changes need their own governed validation/lock handling. Append-only actual state/receipt commits are expected; this recommendation does not require freezing future evidence at today's source commit.

The owner reports that the Actions account showed **$0 spent and a $0 blocking cap**, rechecked in the UI at approximately **03:10 UTC**. I did not independently inspect that account screen, billing settings, current activation variable or available shared free allowance. If those operational safeguards do not hold, this recommendation does not extend to spending or bypassing them. The partial hosted benchmark leaves full transaction duration and season-long free capacity uncertain; failures must stop or remain explicit rather than be represented as successful capture. No activation was performed by this review.

## Identity, scope and independence

The full objective remains useful, reproducible, free individual-game MLB win probabilities for the 2027 season using the simplest model justified by measured out-of-sample performance. I did not narrow that objective to passing tests or publishing a lock.

- Final source: `0a328338f565166ab34c21e3aab5183605750002`, detached checkout `/private/tmp/mlb-audit-r3-followup`.
- Rebuilt public export: `/private/tmp/mlb-audit-r3-followup-public`.
- Separate retained publication evidence: `dbaf08397d59c8045a158ca4d2e1c7a4054ad720`; supplied copy `/private/tmp/mlb-audit-r3-followup-receipt.json` independently matched a receipt in that immutable evidence commit.
- Deployment: `970184f4-f503-4ad4-b108-1e4a09df8e4f`; version `238db27e-df4f-4056-84d1-570112050f02`; public availability verified `2026-11-13T03:06:47.727Z`. Exact publication time remains unknown.
- Revised lock SHA-256: `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`; its first qualifying actual receipt is `2026-11-13T03:06:28.998Z`.
- Original integrity anchor: lock `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`, public receipt `2026-11-13T01:24:39.545Z`.

This reviewer retains the original 90-point assessment and prior acceptance work. Prior incidental numerical exposure remains disclosed: original `README.md:9–12` displayed earlier averages 82.6 and 82.8 and the requested 95-point threshold; `MODEL_RESET_PLAN.md:138` mentioned a 95 review score. Those numbers do not set the scores below. No other reviewers' reports, aggregate reviews or updated scores were read for this follow-up. The correction-policy document references another finding by label but I did not follow its audit-report link. No additional agents or other project chats were consulted.

## Original rubric and current earned points

Weights are identical to those declared before the original release inspection. Each deduction is assessed against the full objective.

| Criterion | Original weight | Original earned | Current earned | Change and present evidence |
|---|---:|---:|---:|---|
| Leakage and temporal validity | 25 | 24 | **24** | No change. Training-only preprocessing, prior-season joins and same-date freezing remain sound; canonical franchise validation is accepted. The one-point historical observation-time limitation remains. |
| Out-of-sample usefulness and selection discipline | 25 | 20 | **20** | No change. Original held-out P0/daily evidence remains reproducible and useful against home frequency. Three points remain withheld for one untouched original season and unproved transfer to 2027; two for absence of fresh T1 effectiveness evidence. No new independent outcomes exist. |
| Training/inference parity and reproducibility | 20 | 20 | **20** | No change. Previous independent replay/refit/vector checks transfer by proved byte identity or accepted validation-only change. Optimized validation preserves state/inference, and final exported/live bytes now independently match. This category was already fully earned. |
| Prospective evaluation and model governance | 15 | 14 | **14** | No change. The revised lock is genuinely published and preserves the original anchor and numerical rules. The secondary precision study addresses the diagnostic request but confirms, rather than removes, the one-point small-sample inferential limitation. |
| Delivered probability honesty, operational freshness and free reproducible access | 15 | 12 | **12** | No change. Live labeling, actual recovery and partial scale evidence are stronger and accepted. The same three-point gap remains: five P0 records, zero T1 records, zero outcomes, no actual full-season coverage/reliability or free-capacity evidence. |
| **Total** | **100** | **90** | **90** | **No new weights, score uplift for repeated checks, or substitution of rehearsals for future evidence.** |

The unchanged total does not mean the remediation was ineffective. It closes specific implementation/publication acceptance conditions and increases confidence in the existing earned engineering credit. My original deductions chiefly concerned evidence that these changes cannot supply: future generalization, actual operation and statistical information. Retrospective date reconstruction also remains the same. I have neither added a new penalty for the retained publication failure nor removed the continuing limits merely because recovery succeeded.

## What is independently accepted now

### Final publication and lock provenance

All **19 local export files** matched the final receipt's `export_files_sha256`. In an isolated Chrome context at **`2026-11-13T03:11:27.588Z`**, I fetched all **18 listed public assets** with `cache: no-store`, computed SHA-256 using browser cryptography, and compared them with the final receipt. Every response was HTTP 200 and every hash matched, including model evidence, both held-out replays, forecast archives, publication membership, the revised lock, application code and styles. This closes my original environment limitation on fresh live-byte verification. The isolated page was closed afterward.

Calling `load_lock` against the final detached source now succeeds. Its current revision receipt is `03:06:28.998Z`; its separate original integrity anchor remains `01:24:39.545Z`; the validated lineage contains two locks. Thus publication of changed bytes has not reset the integrity window. The earlier discarded `90a572...` draft remains historical Git evidence and is not represented as a published anchor. The subsequent `03:06:47.727Z` receipt binds the final release, whose public prospective report incorporates the successful revised-lock publication.

Exact read-only recomputation of `prospective_evaluation.json` matches the saved final report. It says `insufficient_evidence`, `promotion=false`, `reason=awaiting_fixed_cutoff`. Counts remain five P0 forecasts, zero T1 forecasts, zero outcomes and eight observed expected games. The verified primary policy is unchanged: first 1,000 independently eligible games, fixed October 4 cutoff, explicit coverage/missingness and independent promotion review.

### Transfer of previously executed numerical checks

I proved byte equality between the final source and the previously inspected optimized candidate for **20 code/model/evidence files**: the three training scripts; shadow validator; endpoint and policy; robustness routine; precision script/plan/report/JSON; three model artifacts; two original metrics files; both held-out replays; and both T1 development/exploratory replay files. The final diff after the optimized candidate consists of retained private inputs and operational/publication evidence, not changes to those numerical paths.

Consequently the earlier checks transfer: original P0/daily 2,426-game replay and evaluated/refit coefficient reproduction to 1e-12; all T1 saved 2023–2025 predictions; 870 P0 and 870 T1 exported vectors; the complete secondary precision recomputation; and old/new validator agreement on a nonzero-state synthetic archive. The shared game validator's canonical-key restriction was separately accepted and does not alter valid-data feature values. I reran `validate_inputs` against the final source successfully; no new refit or unchanged precision simulation was needed.

### Observed hosted runs, including the failure

I used the GitHub connector to fetch job summaries **and actual job logs**, not solely project assurances:

- [Optimized check/benchmark run 43355381293](https://github.com/nanu731/baseball-predictor/actions/runs/43355381293), job `131656074380`: success. Logs report 149 Python tests, the JavaScript checks, and an isolated synthetic benchmark with capture `2.7705s`, evaluator `5.6269s`, and three independent exports `60.5164s`, `60.4649s`, `60.9236s`; benchmark total `190.3038s`. Final operation status was validation without publication. The benchmark source was the previously inspected OPERATIONS pin `03d603687e02e4c8f88acc9bccc82d5611c33b09`.
- [Failed publication attempt 43356113726](https://github.com/nanu731/baseball-predictor/actions/runs/43356113726), job `131658438539`: failure after validation passed. The publication verifier observed the old `/api/model.json` hash instead of the expected new hash and refused to certify it. The exact transport/cache cause is not established by these logs; the mismatch and failed status are established. This failure is retained, not relabeled a success.
- [Recovery/publication run 43356579265](https://github.com/nanu731/baseball-predictor/actions/runs/43356579265), job `131659930609`: success. Logs record actual verification at `03:06:28.998Z`, durable pushes, the next final release verification at `03:06:47.727Z`, and completion identifying source `0a328338f565166ab34c21e3aab5183605750002`.

The optimized benchmark is **partial season-scale compute evidence**, not a full operational transaction or service guarantee. Its declared scope excludes Git source extraction, operator reconciliation, tool installation, checkout/push, network collection, publication and primary checkpoint bootstrap. It uses synthetic games and injected clock/cached responses, not future outcomes. Three completed exports demonstrate a repaired compute bottleneck; they do not demonstrate 99% joint forecast coverage or available shared free allowances throughout 2027. The actual recovery run establishes one successful recovery/publication sequence, not uninterrupted operation.

### Delivered honesty

The live page I inspected distinguishes five recorded preseason estimates from three unrecorded previews; says daily forecasts are unavailable; identifies 2026-only inputs and excluded roster/pitcher/current-season updates; and says scheduled collection is configured while activation and service availability are unconfirmed and no scheduled capture attempt is recorded. Designated home status and absent neutral-site adjustments are disclosed beside matchups. These observations support the delivered-honesty credit without inventing service availability.

## Prioritized remaining findings and observable acceptance

### F1 — P1 objective limitation: fresh effectiveness and T1 superiority remain pending

**Locations:** `train_preseason.py:94`, `train_preseason.py:117`, `train_reset.py:235`, `prospective_evaluation.json:38`. **Owner:** Model/ML and independent promotion reviewers.

The original P0 held-out 2025 log loss remains `0.6795754264` versus home-frequency `0.6897760481`; this is real historical evidence, already reproduced. T1's reused-2025 gain over P0 remains `0.0005741796`, with 14-day paired interval `[-0.00428265, 0.00310626]`. No fresh effectiveness claim follows from the same scores or newly published software.

**Acceptance:** collect actual timely issued P0/T1 pairs and independent observed outcomes; at the locked cutoff, report all cohort/missingness/gate results without retuning or relabeling reused years as untouched data. Keep T1 unpromoted if incomplete or unsuccessful. No added feature or complex model is mandated merely to improve a review grade.

### F2 — P1 objective limitation: actual full-season operation and coverage remain unproved

**Locations:** `prospective_evaluation.json:38`, `app.mjs:195`, `benchmark_season.py:247`, `benchmark_season.py:286`. **Owner:** Operations and Data/Live Feeds.

Local/hosted checks and actual recovery now support implementation readiness better than before. Nevertheless no real T1 forecast or completed prospective outcome exists. The partial benchmark does not include all costly or failure-prone phases. The current correction-reconciliation report is explicitly incomplete before the future window; it is not a completed correction sweep.

**Acceptance:** preserve actual source witnesses, durable attempts/results, public membership and outcome corrections; report missed forecasts and subgroup coverage independently of successful issuance. Reconciliation and scheduling must be assessed from observed success, not planned capacity. Verify the $0 blocking controls during operation and stop rather than purchase a fallback. This review did not inspect current account billing or activation settings.

### F3 — P2 statistical limitation: diagnostics are accepted; small-block uncertainty remains

**Locations:** `assess_precision.py:26`, `assess_precision.py:70`, `prospective_endpoint.py:228`. **Owner:** Model/ML and independent statistical reviewer.

The reproducible development-only study uses six blocks in each 2023/2024 first-1,000 analogue. Its conditional Gaussian simulations show approximately 85–86% interval coverage for independent block means and about 61% under assumed rho 0.5, rather than nominal 95%. These are conditional sensitivity results, not MLB error-rate estimates. Publishing adverse results is correct governance; it does not establish sufficient information or valid future nominal coverage.

**Acceptance:** retain the locked primary analysis and report actual block count, valid-draw fraction and sparse calibration/coverage. Independently interpret precision after any numerical pass. Additional diagnostics must stay exploratory and cannot create another promotion attempt or tune the cutoff.

### F4 — P2 historical evidence limitation: reconstructed availability remains date-granular

**Locations:** `DATA_CONTRACT.md:78`, `train_model.py:106`, `train_reset.py:139`. **Owner:** Data/Live Feeds and Model/ML.

The historical reconstruction still lacks true archived observation/correction times. Same-date freezing and exclusion of later completions remain appropriate controls, but the release cannot retroactively make those inputs timestamp-verified.

**Acceptance:** preserve the reconstructed-history label; retain actual timestamps and raw witnesses for future records; reject inputs observed after issuance. Do not manufacture historical availability timestamps. No new leakage/parity defect was reproduced in this follow-up.

## Verification limits and research basis

This scored follow-up executed final publication/lock validation, all local export-to-receipt hash comparisons, all live public-asset hash comparisons, exact prospective report recomputation, public metric/inference validation and byte-identity transfer checks. The final working tree remained clean. Previous local test counts and refit/precision checks are explicitly transferred, not falsely described as rerun here. The hosted 149-test result was observed in connector logs rather than executed locally in this follow-up.

The original primary-source research still applies: [scikit-learn's preprocessing/leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html), previously retrieved through Context7 resolve then query; [Cawley and Talbot on selection bias](https://www.jmlr.org/papers/v11/cawley10a.html); and [Gneiting and Raftery on proper scoring rules](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf). No current library/API behavior changed in this follow-up, so no new API claim requires a documentation refresh. GitHub job outcomes and live HTTP/hash observations were obtained directly from their tools.

The browser inspection was limited to live bytes and visible probability/availability claims, not a complete UX, accessibility or security review. Provider deployment metadata is supported by the separately retained receipt and successful hosted verifier; I did not query Cloudflare account credentials or provider APIs independently. No runtime edit, install, publication, activation, model fit or future-evidence fabrication was performed.

Skipped repeated full refits, unchanged precision simulations, full transaction benchmarking and account/billing inspection. Remaining risk: verified publication, useful retrospective scores and recovery evidence do not guarantee 2027 accuracy, coverage, nominal interval validity or free-capacity availability.
