# R3 optimized runtime — focused acceptance

Checked November 12, 2026, America/New_York. **No rescore: original R3 mean remains 84.0/100.** The retained reviewers' original rubrics and reports remain unchanged. This record covers the optimized candidate and new observed hosted evidence, not final release acceptance.

## Fixed candidate and retained reviews

- MAIN `fdbae0082ba5befb8760bdc10be79260ce8be7a2`, `/private/tmp/mlb-audit-r3-optimized-main`.
- OPERATIONS `03d603687e02e4c8f88acc9bccc82d5611c33b09`, `/private/tmp/mlb-audit-r3-optimized-ops`.
- Replacement lock SHA-256 `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`, binding 26 files at `f7e566af40d5c924870942ffdb6511a0eb519cc6`.
- Unmodified retained-reviewer addenda: [Data](AUDIT_R3_DATA_OPTIMIZATION.md), [ML](AUDIT_R3_ML_OPTIMIZATION.md), [Technical release](AUDIT_R3_RELEASE_OPTIMIZATION.md).

## Accepted evidence and remaining scope

The prefix-hashing and strictly per-validation-call state reuse changes are accepted within the stable archived-input context. The key includes exact official date, issuance time and ordered witness IDs; per-record checks remain. Data independently exercised rehashed forged records, changed timing/witnesses/source/probabilities and changed raw bytes between calls. ML independently ran old and new validators on identical nonzero-state records: results and inference matched exactly, reconstruction count fell from two to one, and archived bytes stayed unchanged.

ML validated the actual new lock's 26 file bindings and original published integrity anchor (`59fadc...`, receipt `2026-11-13T01:24:39.545Z`). The discarded `90a572...` draft remains in Git and has no publication receipt. Numerical policy, endpoint functions, model outputs and precision-study bytes are unchanged. The new candidate correctly refused operational lock loading before its own publication receipt.

The coordinating auditor independently ran **149 Python tests and five JavaScript scripts on each exact pin**, all passing. Both Python runs took approximately 27 seconds. Original R3 reports and aggregate remain byte-identical to `aa26ac2`. No implementation edits or extra season benchmark were performed by audit.

## Independently verified hosted optimization result

The coordinator and retained technical reviewer separately retrieved GitHub summaries and decoded logs for [run 43355381293](https://github.com/nanu731/baseball-predictor/actions/runs/43355381293), job `131656074380`. It completed successfully on the exact OPERATIONS pin. The hosted release suite passed all **149 Python tests in 15.058 seconds**, plus five JavaScript scripts.

| Hosted synthetic stage | Wall seconds | Evidence |
| --- | ---: | --- |
| Fixture preparation, outside timed sequence | 59.1875 | Synthetic retained history and witnesses |
| Capture | 2.7705 | Fifteen additional records |
| Partial evaluator | 5.6269 | Existing `evaluate_root` path |
| Export 1 | 60.5164 | 2,423 records, actual validator |
| Export 2 | 60.4649 | Separate process, 2,423 records |
| Export 3 | 60.9236 | Separate process, 2,423 records |
| **Timed sequence** | **190.3038** | All stages passed |

Maximum reported stage process RSS was **402,735,104 bytes**. Each export produced 30,610,708 bytes across public assets. The synthetic pending intent remained retained. The actual final operator step was `REQUESTED_MODE: check`; at `2026-11-13T03:00:01.475Z` it reported `validated_without_publication` and `durable_state_changed:false`. That step checked the real candidate with an empty actual T1 ledger, not the full synthetic archive through `operate.main`.

This establishes substantial real hosted improvement over the preserved earlier single-export timeout. It does not measure a complete production transaction. The benchmark still excludes three immutable Git reconstruction wrappers, both complete evaluation/reconciliation calls, routine multi-date collection, receipt/post-receipt transitions, external work and fixed-checkpoint work. The separate 1.535-second local reconciliation sample is one component, not a combined hosted measurement.

**F2 remains partially resolved, not fully closed.** Its expensive validator and three-export multiplicity are accepted; complete production and recovery timing and monthly free-minute capacity remain pending. The 190.3-second subset must not be labeled total production runtime. The technical addendum preserves explicit exclusions and monthly versus season-wide accounting cautions; a blocking $0 guard is not independently reverified by this audit.

## Subsequent publication attempt — verification failure, then partial live observation

Audit independently read [publication run 43356113726](https://github.com/nanu731/baseball-predictor/actions/runs/43356113726), job `131658438539`. Release tests succeeded, but the actual publication/verifier step failed. At `2026-11-13T03:02:22.373Z`, `/api/model.json` returned the original R3 hash `92352db7176e7d493a149fe4f0e2b05d5923ae5b4c802466450ba87a7fa21700` rather than expected `e33fcd006b7156e0fb2bbaeb83f5393876cd4e28ec7113fb59e1644a40d8c86c`. The verifier command identifies source `ce2ee255c365afd5fda5f49e63b87f16bd32af49` and provider version `44195004-e158-4d26-a6e7-6222e0caf1d3`. This failure does not prove the new files were never deployed; it proves that verification did not pass at that observation.

At **`2026-11-13T03:05:03.508Z`**, the coordinating auditor independently fetched three assets in an isolated browser with cache bypass. All returned HTTP 200:

- `/api/model.json`: `e33fcd006b7156e0fb2bbaeb83f5393876cd4e28ec7113fb59e1644a40d8c86c`.
- `/api/prospective-lock.json`: `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`.
- `/app.mjs`: `906791525e70e47f01fba6f1c1053f605f4d81f700b3179b2f3a1a06ace3568d`.

The model now matches the failed run's expected bytes and the new lock is publicly observed. This is a **partial asset observation**, not a complete release rebuild/header/provider/receipt reconciliation and not an invented exact publication time. Audit did not append an operational receipt, retry publishing or activate automation. The failure's cause is not established solely by these observations; do not silently classify it as a harmless propagation delay.

## Authorized follow-up, held until final pin

The coordinator requested that, after final publication verification, the five retained R3 reviewers provide updated scores under their **original** rubrics in separate addenda. That will be labeled a retained-reviewer follow-up, not a fresh independent round or blinded review. Original scores and reports stay immutable. No updated score has been requested yet, and no target or requested score adjustment will be supplied to reviewers.

Await final source/evidence pins and successful complete live reconciliation before that follow-up. Preserve this candidate's local acceptance, the failed publication observation and any later successful recovery separately. No UX gate, T1 promotion or actual 2027 performance/coverage claim follows from these checks.
