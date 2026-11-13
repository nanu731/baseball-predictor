# Optimized hosted transaction and monthly envelope

Same retained R3 release reviewer. **No regrade, live-release acceptance or activation action.** This assesses exact hosted source `75b7459c5f310d3008071a340af54c90f2b31016`, runtime optimization `2147956e5ddc8ae825ebbe73ef1e9622f10141d2`, and monthly planning document `eda1bc3a83047c894f85faad55e7b3a4b31a6ee9`. The new `ff633439…` lock at `f75df5309fd762c011f9d7276479ea0349872a39` remains unpublished for this assessment. No other reviewer grades were read.

## Decision

**Accept the measured optimized ordinary/recovery compute path and the corrected explicit bounded best-effort production scenario.** With stated setup and external-service assumptions, combined recovery-plus-ordinary time is **529.767 seconds**, leaving **70.233 seconds** below 600. Ordinary time under its stated scenario is **303.328 seconds**, fitting the six-minute monthly planning allocation. This is meaningful headroom in a disclosed scenario, not a measurement or guarantee of real network latency.

**Accept the twelve-month arithmetic and its assumption labeling as a planning envelope.** It distinguishes collection, guard-only and checkpoint opportunities, reserves extra attempts, replaces rather than double-counts scheduled recovery, and leaves competing shared usage unknown. It does not guarantee future free capacity, successful checkpoint completion or season coverage.

Preserve the earlier **475.598-second hosted baseline** and its report. Do not replace it with the optimized number or reinterpret it as passing the corrected baseline external scenario. Final lock/source/publication/receipt parity remains required before regrade. Fixed-checkpoint/bootstrap timing is still separately unmeasured and is not closed by the daily/recovery scenario.

## Independent evidence checks

- Retrieved completed summary and decoded logs for [run 43368693077](https://github.com/nanu731/baseball-predictor/actions/runs/43368693077), job **131699107022**: **success**, exact source `75b7459…`.
- Parsed the complete transaction report from those logs; inspected phase counts, actual failure/recovery records, seed audit, termination assertions and final state.
- Independently hashed `/private/tmp/mlb-hosted-43368693077-report.json`: **`5b0e12700ce1fc1ba2aec41a6fd6efd1f1dfd2c4689915b1147dbbf62b83c8a0`**.
- Independently hashed retained `/private/tmp/mlb-hosted-43368693077.log`: **`853bd844fd6de851d7d0bf755c863457586f3360112384224a69f41dab93a772`**; parsed its report and confirmed exact object equality with the JSON artifact.
- Fixture manifest hash: `cd3ec543452381251308f1668ed05f6d46d284eed556a40f8efe6336e3c16475`.
- Confirmed harness/Node/tests/workflow bytes are unchanged from the previously reviewed `a4bd6ed…` benchmark configuration. Reported Python/Node harness hashes remain `1a339c1b…` / `0f03ca46…`. Production workflow is byte-identical to the `bee0133` configuration referenced by the monthly document.
- Read optimization `2147956…`: witness rows are validated once within an archive-validation call and reused for reconstruction; raw witness bytes are checked again before success. Public standalone state reconstruction continues to read/validate independently. I inspected the diff and negative tests; the separately assigned ML integrity acceptance is not represented as my execution. The coordinator's full 164-Python/five-Node result remains attributed, not my test run.
- Independently recomputed all twelve monthly rows using standard-library calendar/date arithmetic and compared every value with `eda1bc3`. No arithmetic mismatch.

No benchmark was launched by this reviewer. Earlier seven focused harness tests and the mutation probe transfer through identical harness bytes. The new hosted measurement is direct evidence, not a local speedup extrapolation.

## Actual optimized hosted result

Environment: **two CPUs**, Python **3.13.18**, Linux **7.0.0-1014-aws-x86_64-with-glibc2.39**. Seven hosted harness tests passed in **3.675 seconds**.

| Quantity | Observed value |
|---|---:|
| Full measured recovery-plus-ordinary invocation | **369.267382061 s** |
| Recovery span | **171.939111071 s** |
| Ordinary estimate, invocation minus recovery | **197.328270990 s** |
| Independent immutable builds | **6** |
| Full evaluator / reconciliation passes | **3 / 3** |
| Git archive calls / aggregate bytes | **12 / 1,408,307,200** |
| Sampled peak descendant RSS | **1,063,329,792 bytes** |
| Exit / timeout | **0 / false** |

Each recovery build uses the original intended fixture source; all three ordinary builds use the subsequent ordinary source. Rebuilds are approximately 52.36–53.64 seconds each. Ordinary and recovery counts retain all independent checks; no rebuild is traded away for speed. The ordinary figure is explicitly a subtraction estimate, not a separate real-network ordinary job.

Final state retains **2,438 P0 and 2,438 T1 records**, **2,416 outcomes**, **5,533 witnesses**, **171 receipts**, zero duplicate forecast IDs, unchanged initial prefixes, current evaluation inputs, clean checkout, equal local/remote head and no pending intent. Reconciliation remains honestly **incomplete**, with two failed/incomplete refresh results; success does not turn missing observations into complete coverage.

The repaired seed audit reports **168** constructed receipts at fixture source `f2ff168a5b30a1ff98a9fb3e380630e38e589431`, with body hashes, canonical-event/full-committed-record checks and ledger-prefix/member checks passing. Constructed seed chronology remains an explicit assumption, not historical actual verifier execution.

Controlled preparation termination reports SIGTERM return **-15**, process group gone and original intent durably pushed. Fresh-clone checks pass. The real verifier rejects the isolated corrupted `/index.html`; recovery verifies after simulated republishing, then the new ordinary transaction verifies and persists. Two new fixture receipt appends are visible. The synthetic September clock and live-looking fixture URL do not indicate actual public publication.

Compared with the independently observed 475.598441533-second baseline, this run is **106.331059472 seconds faster** (about **22.36%**). The ordinary estimate is 43.288845173 seconds lower. These are observed run-to-run differences, not a controlled hardware-normalized causal estimate: the baseline ran on an Azure image and this run reports AWS, both two-CPU hosted Linux. No stable speedup guarantee or future timing percentile is inferred from one run each.

## Time boundaries and H2

- Checkout starts `04:56:16.598797Z`; preparation starts `04:56:40.339771Z`: **23.740974 seconds** for this benchmark's checkout/setup/input/harness-check interval. The benchmark does not install the real publisher, so this is not substituted for production setup.
- Whole hosted preparation step: `04:56:40.339771Z` to measure-step start `04:58:51.340575Z`: **131.000804 seconds**.
- Raw `preparation_wall_seconds`: **78.686606803 seconds**, only the seed-worker/interruption span. It is neither the full preparation step nor the base-population marker's `prepare_seconds`.
- Fresh-clone setup: **0.214038431 seconds**, separately reported.
- First runner log is `04:56:14.262824Z`; final cleanup is `05:05:03.803739Z`, roughly **529.54 seconds** for this isolated benchmark including fixture construction. Provider billing may use its own job boundaries; under the documented whole-minute rule this visible elapsed span suggests nine rounded minutes, not a certified invoice.

Fixture construction is extra test work, excluded from ordinary production completion scenarios but included when accounting for benchmark usage. The workflow's 15-minute test limit and 540-second measured-worker limit do not replace production's 600-second boundary. H2 is resolved by these explicit scopes and whole-step timestamps, not by pretending the raw field was renamed.

## Corrected explicit external-work scenario

Trace inventory is unchanged: **535 public responses / 95,292,797 response bytes**, **12 source requests**, **3 provider-metadata requests**, **1 repository-metadata request**, **8 private Git pushes**, and **1 additional operator preflight Git fetch**. Ordinary contributes 180 public responses, six pushes and that fetch; recovery contributes 355 public responses and two pushes. Final directory: 180 files including `_headers`, 34,071,215 bytes.

I flagged the preflight fetch because checkout during job setup is a different operation. The coordinator confirms the scenario will include it. The corrected assumptions are:

- **32 seconds** production setup/checkout/install/teardown, derived from the separately observed small-archive manual check, plus an explicit **20-second routine-safeguard allowance**: **52 seconds**. The routine test's actual production timing is not independently measured by that check; this remains an allowance, not a bound.
- Public responses average **0.10 second including their full bodies**.
- Each source/metadata response, private push and the additional fetch is allocated **one second**.
- Each publisher upload/provider operation is allocated **15 seconds**: one ordinary, two combined. These replace the simulated provider boundary; no byte transfer time is added again to the same response allowance.

Combined external allowance: `535×0.1 + 12 + 4 + 8 + 1 + 2×15 = 108.5 seconds`.

Ordinary external allowance: `180×0.1 + 12 + 2 + 6 + 1 + 15 = 54 seconds`.

| Scenario | Calculation | Total / margin to 600 |
|---|---|---:|
| Optimized ordinary | 197.328271 + 52 + 54 | **303.328271 s / 296.671729 s** |
| Optimized recovery + ordinary | 369.267382 + 52 + 108.5 | **529.767382 s / 70.232618 s** |
| Preserved baseline recovery + ordinary | 475.598442 + 52 + 108.5 | **636.098442 s / −36.098442 s** |

The optimized ordinary scenario rounds to six billed minutes; the combined scenario rounds to nine, below its ten-minute planning slot. Those totals are **measured compute plus assumptions**, not actual observed provider latency. The current small-site laptop probe cannot validate the allowance for the 95 MB, 535-response case and is not used as an upper bound.

Sensitivity matters: with the other assumptions unchanged, **0.20 s** per public response yields **583.267382 s** combined, leaving 16.732618 s; **0.25 s** yields **610.017382 s**, exceeding the boundary. The break-even public-response mean is approximately **0.231276 s** under the other fixed assumptions. At two seconds per response, failure is unavoidable under this job boundary. Slower Git/install/upload can also consume the margin. These are explicit failed/missed-collection scenarios requiring truthful status and retained-intent recovery, not successful coverage claims.

The scenario is credible enough for **bounded best-effort collection** with measured compute headroom and demonstrated safe recovery, while leaving network/provider variability explicit. It does not establish a universal completion guarantee or waive the original failure controls. No further optimization is required solely to promise a target score; any proposed further change would need its own integrity and measurement evidence.

## Twelve-month accounting verified

Independently enumerated four daily scheduled opportunities, applying the actual date/time guard. Annual total: **1,460** opportunities; **861** past the guard, of which four are October checkpoint-only. October correctly separates **12 collection**, **4 checkpoint**, **108 guard-only** jobs.

Normal planning: six minutes per collection opportunity, ten per checkpoint, one per guard-only job, plus **83** extra monthly minutes. Degraded planning replaces `min(20, collection_count)` six-minute opportunities with ten-minute recovery-plus-ordinary jobs; it does not add the recovery work twice.

The extra reserve is exactly `4×2 + 2×10 + 4×10 + 1×15 = 83` minutes for checks, releases, separate failed/retry attempts and one isolated benchmark. The document explicitly prevents counting a retry both here and as scheduled recovery. These are planning quantities, not newly authorized schedules or guaranteed maxima.

| Month | Collection / checkpoint / guard | Normal minutes | Degraded minutes | Degraded compute / remaining before shared use |
|---|---|---:|---:|---:|
| January | 30 / 0 / 94 | 357 | 437 | $2.622 / $9.378 |
| February | 28 / 0 / 84 | 335 | 415 | $2.490 / $9.510 |
| March | 55 / 0 / 69 | 482 | 562 | $3.372 / $8.628 |
| April | 120 / 0 / 0 | 803 | 883 | $5.298 / $6.702 |
| May | 124 / 0 / 0 | 827 | 907 | $5.442 / $6.558 |
| June | 120 / 0 / 0 | 803 | 883 | $5.298 / $6.702 |
| July | 124 / 0 / 0 | 827 | 907 | $5.442 / $6.558 |
| August | 124 / 0 / 0 | 827 | 907 | $5.442 / $6.558 |
| September | 120 / 0 / 0 | 803 | 883 | $5.298 / $6.702 |
| October | 12 / 4 / 108 | 303 | 351 | $2.106 / $9.894 |
| November | 0 / 0 / 120 | 203 | 203 | $1.218 / $10.782 |
| December | 0 / 0 / 124 | 207 | 207 | $1.242 / $10.758 |

All values match `eda1bc3`. Peak degraded usage is **907 minutes / $5.442**, leaving **$6.558 minus unknown other shared use**. The eleven-minute-all-opportunities sensitivity is `124×11+83 = 1,447` minutes, **$8.682**, leaving **$3.318 minus shared use**. It is not a proven billing ceiling. The older four-minute comparison row is not the operative production plan; the explicit six/ten-minute table is.

Current primary sources, refreshed in my preceding hosted review, establish [GitHub Free's $12 shared monthly compute allowance](https://docs.github.com/en/billing/reference/product-usage-included) and [Linux two-core $0.006/minute with per-job rounding](https://docs.github.com/en/billing/reference/actions-runner-pricing). The separately attributed Audit coordinator UI record corroborates the current account-level $0 Actions spending block and loaded compute display. It is not my own UI execution, not a reservation of future capacity, and not evidence of unchanged 2027 pricing. Current displayed $11.41 headroom must not be inferred from the distinct gross-discounted figure or reused as next year's balance.

Checkpoint timing remains unmeasured: allocating ten minutes to each October checkpoint opportunity prices a scenario but does not establish completion. More manual/retry work, shared usage, cost/reporting lag or storage needs must be added when known. Quota-blocked or timed-out jobs remain missing coverage, with no paid fallback. The document does not hide those limits.

## Remaining release work and scope

Accepted for this exact runtime: full non-network ordinary/recovery work, corrected seed audit, tested interruption/fresh-clone recovery, and a disclosed external/overhead scenario under 600 seconds; monthly arithmetic is accepted as a conditional planning envelope. This supplies the previously missing evidence for the routine/recovery part of F2 without claiming guaranteed season coverage.

Still required before final regrade: actual publication of the fixed runtime/lock, receipt provenance, full lineage retaining published `713…` and original `59…` integrity anchor, and final live asset/header parity. The fixed-cutoff endpoint's compute cost remains a separately labeled limit. Actual scheduled 2027 operation, prospective usefulness and sustained coverage remain future evidence. No point allocation is made in this report.

No code change, dependency installation, additional benchmark, billing modification, activation or public deployment was performed by this reviewer. The prior 475.598-second baseline, failed/cancelled runs and unavailable-IAB history remain intact.
