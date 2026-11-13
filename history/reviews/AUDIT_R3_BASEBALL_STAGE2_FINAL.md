# Final Stage 2 retained baseball review

**Current earned score: 79/100. Delta from my own prior follow-up: 0.** The original 78/100 report and subsequent 79/100 report remain unchanged. This is an actual reassessment of the final published candidate, under the original weights and full objective of useful, reproducible, free individual-game probabilities for the 2027 MLB season. It is not a fresh or blinded review.

Final published source: **e26950ec9aff4059cb439e63a0710c67527ce82e**. Separate receipt/evidence state: **4d73f7560ddfaa7492a34157814077dca9598499**. Exact export: `/private/tmp/mlb-audit-r3-stage2-final-public-source/verified-static-export`. Receipt: `/private/tmp/mlb-audit-r3-stage2-final-receipt.json`. The reviewed checkout is the evidence state; I separately verified its source/runtime relationship rather than calling its HEAD the published source.

## Unchanged rubric and independently earned points

| Original category | Weight | Prior follow-up | Final earned | Remaining deduction and reason |
|---|---:|---:|---:|---|
| Out-of-sample predictive usefulness and calibration | 30 | 25 | **25** | **3** for the single historical final-test season and unmeasured 2026/2027 transportability; **2** for no independent evidence of T1's added usefulness. Exact reproduction confirms the old result, not a new test. No older-era study has been fitted. |
| Baseball/pregame information and timing integrity | 25 | 15 | **15** | **7** for no adaptation of the served estimate to current-season strength/personnel; **3** for unvalidated omission of starter/lineup/neutral-venue context. Model artifacts and served P0 selection are unchanged. The witness optimization strengthens execution without changing forecast information. |
| 2027 operational readiness and coverage | 20 | 15 | **15** | **3** for unobserved actual 2027 operation/T1 issuance; **2** because five P0 games on one date do not demonstrate timely population coverage under actual schedule changes. Hosted fixtures and genuine off-season publication are valuable readiness evidence but do not satisfy these empirical coverage deductions. |
| Probability communication/actionability | 15 | 15 | **15** | No deduction. Matching P0 evidence defaults and explicit recorded/preview/freshness/operations labels remain. Final public prospective status is truthful and current with its verified lock. |
| Reproducibility and $0 sustainability | 10 | 9 | **9** | **1 combined reservation remains**, now on the incomplete full operating envelope: final checkpoint/bootstrap is unmeasured, production network completion remains conditional and future shared capacity is unreserved. My raw-data reproduction gap is closed and is no longer a reason for withholding credit. There were no separate internal subweights to convert that partial closure into an automatic fractional award. |
| **Total** | **100** | **79** | **79 / 100** | **21 points remain deducted.** |

The zero numerical delta does not mean the new work lacked value. Exact raw-data reproduction, reduced witnessed validation work, corrected full-transaction accounting and independently corroborated spending controls make the release more defensible. The full-objective deductions principally concern game-day capability and real future evidence. I have not replaced those criteria with easier engineering gates or moved points between categories.

## What is newly established

### Original P0 reproduction: independently verified by this reviewer

My report `/private/tmp/AUDIT_R3_BASEBALL_REPRODUCTION.md` records an isolated reproduction from original evaluated source `5e32102bd01caf3adce001ab01d87cdbeef226b2`, against publication references at `76963ace805921c2b7c4064237fde165ac5a0489`.

I independently hashed all 28 supplied input/metadata files, checked eleven ZIP archives and the 2026 snapshot against source manifests, rebuilt both numerical CSV inputs exactly, and ran the frozen evaluation/refit path without reselection. The 2,426 held-out predictions and metric JSON matched byte for byte. All deployment numbers matched exactly; three publication-permission metadata fields differed between the evaluated source and later published artifact. Ten original tests passed. The original artifacts and workspace inputs were unchanged.

This closes my specific previous raw-data training/evaluation reproducibility gap. It does not add a new independent season, validate T1, or establish a current-game probability service. The final candidate retains the same original P0 model/metrics/replay bytes, so this evidence applies directly.

### Final source, live content and lock chain: independently checked

My checks on the final packet found:

- **19/19 export-file hashes** match the supplied final receipt.
- All **26 lock-bound files** match both final published source and measured source `75b7459c5f310d3008071a340af54c90f2b31016`.
- The final source differs from the preceding `7f153f1…` publication in only four evidence records: correction reconciliation, operation journal, prospective evaluation and publication receipts. Runtime/model checks transfer through byte identity.
- At **2026-11-13T05:19:44.098Z**, my own isolated Chrome context fetched `/index.html`, `/app.mjs`, `/api/model.json`, `/api/prospective-lock.json` and `/api/prospective-evaluation.json`: **all HTTP 200 and all five hashes matched the final receipt**. API responses showed `no-cache`; the two static files showed revalidation cache controls. The P0 evidence selector remained selected.
- The live prospective JSON says `insufficient_evidence`, `awaiting_fixed_cutoff`, `promotion: false`. It contains **5 P0 forecasts, 0 T1 forecasts and 0 outcomes**, with eight observed scheduled games. No future performance is implied.
- Independently executing `load_lock` in the final evidence checkout returned three published locks: `ff633439…` first verified **05:08:57.624Z**, `713d260e…` at **03:06:28.998Z**, and `59fadc23…` at **01:24:39.545Z**. The original integrity anchor remains **01:24:39.545Z**.

The final receipt identifies deployment **ca42ad78-53a9-40d9-a61c-89a099304dd9**, version **c20b7136-9454-4673-a980-4c60fe105a52**, verified **2026-11-13T05:16:14.007Z**. That is observed public availability, not exact publication time; `published_at` remains null. I checked content hashes, not provider-account identity directly. The coordinator separately reports a full 18-asset-plus-root/header/cache pass at 05:19:05.039Z; that broader check is attributed to the coordinator, not my browser execution.

The earlier publication's `lock_publication_unverified` status reflected the pre-receipt export. I held the identity conclusion while an ordinary follow-up publication exposed the actual receipt. The final public status resolves that stale bootstrap state without changing probabilities or the numerical protocol.

## Operating evidence and its limits

I read the explicitly authorized **technical, ungraded** records: billing verification at `de4600d`, optimized envelope acceptance at `1b6cd8b`, monthly capacity at `5a6a896`, and hosted transaction results at `f975621`. I did not read other final grades.

I also independently retrieved the actual optimized benchmark job log, [run 43368693077](https://github.com/nanu731/baseball-predictor/actions/runs/43368693077), job 131699107022. It reports seven harness tests passing and **369.267382 seconds** for the synthetic recovery-plus-ordinary invocation, with **197.328271 seconds** for ordinary estimated by subtracting recovery. These are hosted observations from the exact bound runtime, not a local extrapolation. The report's six builds, three evaluation/reconciliation passes and preserved failure/recovery evidence support the measured computational path. The synthetic September receipts and future-looking dates in this log are fixture records, not actual publications or 2027 forecasts.

My read-only code diff inspection found the witness-reuse change at `capture_shadow.py:251` onward: one validated witness collection per archive check, state reconstruction keyed by date/issuance/witness identity, and a final raw-witness-byte comparison before success. Standalone `verified_state` still reads and validates its own ledger. I did not claim a separate exhaustive semantic proof beyond my inspected diff and executed tests.

I independently recalculated the current twelve monthly rows and the two important latency scenarios:

- Disclosed combined scenario: **369.267382 + 52 setup/safeguard allowance + 108.5 external allowance = 529.767382 seconds**, leaving **70.232618 seconds** below 600.
- Holding the other assumptions fixed but using **0.25 seconds per full public response** yields **610.017382 seconds**, exceeding 600 by **10.017382 seconds**.
- The busiest degraded monthly allocation is **907 minutes / $5.442 included compute**, leaving **$6.558 before other shared usage**. This is a scenario, not reserved capacity or observed 2027 use.

Current official [included-usage documentation](https://docs.github.com/en/billing/reference/product-usage-included) states a $12 monthly included-compute allowance for GitHub Free, shared by eligible compute. [Official runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing) lists Linux two-core x64 at $0.006/minute and rounds each job up to a whole minute. I refreshed these primary sources; future rules must still be rechecked.

The coordinator's separately documented authenticated billing observation shows the account's $0 Actions budget block and the dated included-compute display. I accept it as attributed account evidence and did not access the billing account myself. The block protects the no-paid-fallback constraint; it cannot guarantee free capacity, timely starts or completed forecasts.

The optimized compute path and explicit best-effort scenario are supported. They do not measure real season-sized publication transport, establish a latency distribution, or time the final fixed checkpoint/bootstrap. The 0.25-second adverse scenario is a plausible sensitivity, not an observed failure rate. The retained one-point operating reservation rests on incomplete completion evidence, not a demand for an impossible guarantee that external services never fail.

## Remaining findings and observable acceptance evidence

### P1 — Public forecast remains a fixed preseason prior

Evidence: unchanged `train_preseason.py:44`/`:57`, `app.mjs:49`/`:63`, and byte-identical P0 artifact. The estimate cannot respond to current-season strength, personnel or game-specific pitcher/lineup/venue circumstances. Honest labels reduce misuse but do not supply the missing capability.

Owners: Model Lab, Data & Live Feeds, App. Acceptance: measured incremental value under a separately frozen, correctly timed experiment; valid state and fallback behavior; independent inference parity; and verification of the actual authorized model served to users. Existing T1 promotion still requires its unchanged prospective contract. No requirement to add every possible feature, and no credit merely for adding one.

### P1 — Independent daily usefulness and actual 2027 coverage remain absent

Evidence: final public archive contains zero T1 forecasts and zero outcomes. Original P0 held-out improvement remains real but limited to the historical result; reproduction does not enlarge the test population. The historical prerequisites document is a source/exposure/protocol plan, not fitted evidence.

Owners: Model Lab for evaluation; Operations/Brain and Data & Live Feeds for collection. Acceptance: actual timely public P0/T1 records and an independent eligible denominator, honest missing/late/rescheduled/unsupported counts, fixed endpoint, calibration and dependence-aware uncertainty, and independent promotion review. Preserve the opened 2025 results and all failed attempts. Never retune the primary or change eligibility to improve a score.

Additional unused historical seasons, if established and correctly timed, can strengthen historical generalization evidence. Their exposure audit remains unresolved; older-era conceptual design and actual-starter conditional information must be disclosed. Such a study cannot establish actual 2027 service coverage or replace the locked primary. No new historical fitting occurred here.

### P2 — Complete operating envelope remains conditional

Evidence: final checkpoint/bootstrap timing is unmeasured; source/publication network work is substituted in the season-sized rehearsal; the 0.25-second response scenario exceeds the job limit; shared allowance is not reserved.

Owner: Operations/Brain. Acceptance: independently verifiable fixed-checkpoint resource evidence at representative scale, continued measurements of real ordinary/recovery transport and overhead, and a capacity plan that explicitly accounts for competing use and preserves the $0 hard stop. A failed/blocked run must remain missing coverage with retained recovery evidence. Do not weaken validation or enlarge spending to obtain a passing run. Complete bounded evidence can resolve this reservation; absolute future availability is not required.

The earlier P2 default-evidence mismatch remains closed. No new numerical model defect was found in this assessment.

## Checks actually executed and transferred

- Original P0 raw-data reconstruction, frozen fitting/evaluation, all-value comparison and ten original tests: my own completed Stage 2 reproduction, preserved separately.
- Final source/export hashes, 26 bound-file identities, original model/artifact identities, four-record-only follow-up diff, live five-asset identity/status/cache checks, three-lock lineage and twelve-month/scenario arithmetic: my own execution.
- `python -m unittest test_capture_shadow test_shadow_export test_prospective_endpoint -q`: **37 tests passed in 28.724 seconds** on the preceding candidate/evidence checkout; byte-identical runtime and relevant tests transfer to final publication. Temporary synthetic fixture output and Python tar-extraction deprecation warnings were observed; neither was presented as real season evidence.
- Direct provider-log reads verified the optimized hosted measurement and the preceding actual publication job 131703237004, which reported 153 tests and exact-source publication. The final follow-up publication is supported by the supplied receipt and my direct final live-byte check; I did not claim a separately executed final provider deployment query.
- Coordinator's full 164-Python/five-Node run, full live/header audit and authenticated billing checks remain attributed. I did not rerun a costly hosted benchmark or claim other reviewers' executions as mine.

## Independent release recommendation

**Retain the published, clearly labeled preseason research website and support bounded best-effort prospective shadow collection under its existing authorized controls. Do not declare the full useful-2027-game-day objective complete or promote T1.** The evidence now supports exact P0 reproduction and a materially better characterized operating path. The remaining full-objective gaps require new valid predictive/operational evidence, not a more flattering label or score.

No activation or publication action was taken by this reviewer. The reported score is **79/100 under the original rubric**, independently retained after assessing the new evidence, not copied from an aggregate.

## Continuity and limitations

I resumed the same original context and rubric, including my prior findings and tests. Incidental historical exposure remains disclosed: the 95-point gate and 82.6 aggregate in technical model documents, 84 in an operations record, and 86.8 plus target-grade wording in the specifically requested historical prerequisites document. No other new final grade report or aggregate was read for this reassessment. These exposures prevent a blinded-review claim, and zero subconscious influence cannot be guaranteed. None is evidence used to award category points.

Primary-source probability research from my original review remains applicable; current provider pricing was refreshed directly. The authorized technical acceptance document was used for operational evidence, not as a substitute grade. The full original objective and category weights remain unchanged.

Skipped/not checked: full-device accessibility, authenticated billing/provider inspection by me, real season-sized network timing and fixed-checkpoint compute. Risk: conditional runtime headroom and fixed preseason probabilities do not establish timely, adaptive or accurate 2027 game-day service.
