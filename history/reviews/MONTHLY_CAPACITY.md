# Monthly free-capacity envelope

Observed 2026-11-13 UTC. Source configuration: `bee0133`, `.github/workflows/forecast.yml`. This is an accounting scenario, not evidence of future successful coverage. No billing setting was changed.

## Account evidence and current rules

The Brain inspected the authenticated GitHub billing UI at approximately 03:55–03:57 UTC. It displayed **GitHub Free, $0.00/month**, November gross metered usage **$0.65**, and included-usage discounts **$0.65**. The Actions budget row displayed **$0.00 spent / $0.00 budget, Usage blocked**. These are operator-observed account facts; independent reviewers did not necessarily inspect that screen. The total usage display is not a reservation of remaining capacity for this project, and can lag new runs.

At approximately **04:14 UTC**, the fully loaded Actions panel specifically displayed **Compute: $0.59 used / $12.00 included**, **Actions storage: 0 GB used / 0.5 GB included**, and **$0 billable usage**. Displayed compute headroom was therefore **$11.41**, before any reporting lag or subsequent work. This uses the compute field, not the distinct $0.65 gross total. The retained release reviewer could not open IAB in their context; these observations remain attributed to the Brain unless separately inspected by audit.

**Independent corroboration:** the Audit coordinator subsequently inspected the account directly at 04:15–04:16 UTC and observed the same budget, plan, compute and storage figures. See [the independent billing record](AUDIT_R3_BILLING_VERIFICATION.md). This is the coordinator's direct observation; the release reviewer must not represent it as their own browser execution.

Current [GitHub included-usage documentation](https://docs.github.com/en/billing/reference/product-usage-included) specifies **$12/month included compute** for GitHub Free, shared with other eligible account compute, plus 500 MB Actions storage. Current [runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing) gives Linux two-core x64 **$0.006/minute**, rounding each job up to a whole minute. The monetary allowance is included usage, not authorization to spend cash. Other repositories, manual runs, failed jobs and retries compete for it. Recheck provider rules before 2027 operation; this report cannot freeze future pricing.

## Schedule accounting

There are four scheduled job opportunities per UTC day. The guard runs before checkout/install: January 2–March 23 allows only the 12:17 job; March 24–October 4 allows all four. Outside that window, the scheduled job still executes its guard if automation remains enabled. Of October's 16 allowed jobs, **12 are collection opportunities and four are checkpoint-only**. Delayed/dropped scheduling can reduce actual executions and coverage; the table does not assume all opportunities succeed.

| 2027 month | Scheduled opportunities | Allowed past window guard | Guard-only opportunities |
| --- | ---: | ---: | ---: |
| January | 124 | 30 | 94 |
| February | 112 | 28 | 84 |
| March | 124 | 55 | 69 |
| April | 120 | 120 | 0 |
| May | 124 | 124 | 0 |
| June | 120 | 120 | 0 |
| July | 124 | 124 | 0 |
| August | 124 | 124 | 0 |
| September | 120 | 120 | 0 |
| October | 124 | 16 | 108 |
| November | 120 | 0 | 120 |
| December | 124 | 0 | 124 |

Enumerated with Python's standard-library calendar and date arithmetic; checked that opportunities sum to 1,460 and never exceed 124/month. No extra scheduling or dependency was added.

For the busiest month, conservatively charge every opportunity the same duration, including guard-only jobs:

| Assumed billed minutes/job | Monthly billed minutes | Included compute consumed | Remainder of $12 before other usage |
| --- | ---: | ---: | ---: |
| 4 | 496 | $2.976 | $9.024 |
| 10 | 1,240 | $7.440 | $4.560 |
| 11 | 1,364 | $8.184 | $3.816 |

Formula: `124 × billed_minutes × 0.006`. Ten minutes is the configured job timeout, not a measured duration. Eleven minutes is an overhead/rounding sensitivity scenario, **not a proven hard billing bound**. Each extra ten-minute manual or retry job consumes $0.060 of included capacity. At the eleven-minute scenario, the remaining $3.816 corresponds to 636 Linux minutes for all competing usage, assuming no other charges against the allowance. Current observed usage cannot predict those future competitors.

## External work and limits

### Measured baseline and separately stated overhead

The corrected [full hosted transaction](TRANSACTION_HOSTED_RESULTS.md) at `a4bd6ed` passed: **240.617 seconds ordinary estimate; 475.598 seconds recovery plus ordinary**. Recovery is already included in the latter; do not add it again. The job itself lasted 647 seconds because it also constructed the fixture and interrupted an earlier transaction. This separate rehearsal consumes **11 rounded Linux minutes / $0.066 included compute** under current pricing, not eight minutes. The earlier cancelled rehearsal consumes four minutes / $0.024. Neither duration is a production-job measurement.

Operations extracted whole-second provider timings for [check run 43366184415](https://github.com/nanu731/baseball-predictor/actions/runs/43366184415), job `131691034772`: job setup 1 second, checkout 2, pinned installation 27, full Python/Node release validation 19, check-mode dry run 5, teardown 2; total **56 seconds** (`04:32:32Z`–`04:33:28Z`). Its displayed 59 seconds includes queue time. The routine safeguard test was skipped in that manual check, so its cost is not measured there. For a production scenario, use the nonoverlapping **32 seconds setup/checkout/install/teardown**, plus an explicit **20-second allowance** for routine safeguards, rather than adding the whole 56-second manual check. Both overhead and allowance can vary; 52 seconds is a scenario, not an enforced bound.

With the baseline combined computation, that leaves only **72.402 seconds** of a 600-second job for external work. One explicit sensitivity scenario charges each full public response 0.1 second, each source/metadata response, private push and the one additional preflight fetch one second, and each of two publisher uploads/provider operations 15 seconds. It adds `535×0.1 + 12 + 4 + 8 + 1 + 2×15 = 108.5 seconds`; total **636.098 seconds**, a **36.098-second shortfall**. The corresponding ordinary-only scenario is `240.617 + 52 + 180×0.1 + 12 + 2 + 6 + 1 + 15 = 346.617 seconds`, rounded to six billed minutes. These assumptions include response bodies; do not add byte transfer time again to them. They are not measured hosted latencies. The demonstrated recovery headroom concern motivated the bounded witness-validation optimization, whose separate result is reported below.

The non-network benchmark must include actual collectors/validators, immutable Git extraction, full evaluation and reconciliation, all three ordinary publication builds, receipt persistence and postreceipt evaluation. Recovery followed by ordinary publication adds work and is reported separately. Fixture setup is not a production transaction and must be timed separately.

External work remains: runner setup and pinned dependency installation, GitHub preflight and real private pushes, up to one calendar plus seven historical-date plus four P0/T1 schedule fetches, publisher upload/provider processing, provider metadata and sequential public asset verification. Source reads have 30-second socket timeouts; public verification uses 20-second per-request aborts. These are not an end-to-end completion bound. Verification makes one request per public asset plus the root page, so its request count grows with exported date pages. Package installation, Git transport and publisher overhead must also fit inside the actual job limit.

The corrected and optimized hosted fixtures confirm the same request inventory initially measured locally at source `d946475`. Its ordinary envelope made 180 public requests (34,076,509 response bytes), 12 source requests, one provider metadata request, one repository metadata request and six private pushes plus one preflight fetch. Recovery added 355 public requests (61,216,288 response bytes), two provider metadata requests and two private pushes. The combined **535 public responses / 95,292,797 bytes** include a late failed verification followed by republishing and fresh verification; treating failure as one request would materially undercount work. These are substituted-network counts, not observed internet throughput. A two-second mean per public response alone adds 1,070 seconds to the combined transaction and cannot fit a 600-second job.

A separate read-only laptop probe at `2026-11-13T04:41:00.782Z` verified all 18 currently live assets plus the root page against actual receipt source `0a328338f565166ab34c21e3aab5183605750002`, including required security/cache headers: **19 requests, 2,192,595 bytes, 1.896 seconds**. The detailed probe is retained locally at `/private/tmp/mlb-network-probe.json`. This supports only current small-site reachability and identity. It is neither hosted timing nor proof that the much larger archive's transfer will behave similarly; no capacity acceptance uses this probe as an upper bound.

The account's $0 blocking control prevents an authorized paid fallback; it does **not** guarantee available minutes, timely starts, successful publication or season coverage. No paid runner, enlarged allowance, artifact storage or new cache was enabled. Quota-blocked, failed or missed attempts must remain missing coverage. Full-season runtime, provider latency, actual future scheduling and the fixed endpoint cost require their own evidence; passing this arithmetic does not close them.

## Optimized measured computation and network sensitivity

The optimized [hosted run 43368693077](TRANSACTION_HOSTED_RESULTS.md#optimized-candidate--completed-hosted-repeat) passed at source `75b7459`: **197.328 seconds ordinary estimate; 369.267 seconds recovery plus ordinary**. It retained all integrity assertions and the same external request inventory. The complete rehearsal job lasted **535 seconds**, including fixture construction/interruption and checks: **nine rounded Linux minutes / $0.054 included compute**. This is not a production-job duration. The corrected baseline, cancelled attempt, optimized repeat and previously measured manual check together account for `11 + 4 + 9 + 1 = 25` observed rounded minutes / $0.150 included compute; this is a scoped subtotal, not the account's whole bill or every project run.

The subsequent actual [repair publication 43369982458](https://github.com/nanu731/baseball-predictor/actions/runs/43369982458) succeeded. Provider job timestamps are `05:08:02Z`–`05:09:01Z`: **59 runner seconds**, one rounded minute / $0.006 under current pricing. The UI's 63-second duration includes queue time and is not used to round runner usage. Installation took 20 seconds, the manual full release checks 16, and the actual publish transaction 18. This increases the above scoped subtotal to **26 minutes / $0.156**. It verifies publication of the actual small archive with 18 public assets, not season-sized upload/recovery or routine safeguards timing; no result here replaces the explicit network scenarios.

The [follow-up status publication 43370774829](https://github.com/nanu731/baseball-predictor/actions/runs/43370774829) included the first lock receipt in the public evaluation. Its job ran `05:15:02Z`–`05:16:18Z`: **76 seconds**, two rounded minutes / $0.012. The resulting scoped subtotal is **28 minutes / $0.168 included compute**. No model/runtime/lock or collection change was made; this real extra publication cost is retained rather than hidden in the first run.

Reuse the separately stated 52-second setup/routine-safeguard allowance. For a combined recovery transaction, other assumed external work is 12 seconds for source responses, four for metadata responses, eight for pushes, one for the preflight fetch and 30 for two upload/provider operations: **55 seconds**. Initial checkout is already in setup. The following public-response assumptions include full bodies, so no second transfer allowance is added:

| Mean seconds per complete public response | Combined public-response allowance | Total combined seconds | Margin below 600 seconds |
| --- | ---: | ---: | ---: |
| 0.10 | 53.50 | 529.767 | 70.233 |
| 0.15 | 80.25 | 556.517 | 43.483 |
| 0.20 | 107.00 | 583.267 | 16.733 |
| 0.25 | 133.75 | 610.017 | **−10.017 (shortfall)** |
| 0.50 | 267.50 | 743.767 | **−143.767 (shortfall)** |

Ordinary work uses 180 public responses, 12 source responses, two metadata responses, six pushes, one preflight fetch and one assumed 15-second upload/provider operation. At 0.10 seconds per public response it totals **303.328 seconds**; at 0.25 it totals **330.328 seconds**. Both round to six minutes including all stated allowances. The combined 0.10–0.20 scenarios round to nine or ten minutes; the monthly table conservatively uses ten. The retained release reviewer accepts this as a **bounded best-effort envelope**, not observed full-season internet latency or guaranteed coverage. Actual provider/upload/checkout time, routine safeguards or transport can exceed any of these assumptions, including when a request never reaches its individual timeout. Treat an overrun as failed/missing coverage with retained recovery intent. No runtime limit or validation was weakened.

## Monthly planning scenarios including extra attempts

The following **planning allocations**, informed by the qualified optimized scenarios above, charge six rounded minutes for each ordinary collection opportunity, ten for each recovery-plus-ordinary opportunity, ten for each of October's four checkpoint opportunities, and one for each guard-only job. The degraded scenario replaces up to 20 ordinary opportunities per month with recovery opportunities; it does not add recovery twice. An actual job can exceed these assumed billed costs or fail to finish. The checkpoint's full computation is not measured by this rehearsal; allocating ten minutes does not establish that it completes.

Every month additionally reserves **83 Linux minutes**: four manual checks at two minutes, two manual releases at ten, four separate failed/retry attempts at ten, and one isolated benchmark at fifteen. These are explicit scenario quantities, not new scheduled work or guaranteed limits; a retry that is already one of the scheduled recovery jobs must not also be counted in the extra-attempt pool. Retain failed-attempt cost even when no forecast is published. Existing measured small-site check cost is one rounded minute; two here is an allowance. No hosted artifact upload/storage was added for these reports.

| Month | Normal minutes | Normal included compute | Degraded minutes | Degraded included compute | Remainder before other shared usage |
| --- | ---: | ---: | ---: | ---: | ---: |
| January | 357 | $2.142 | 437 | $2.622 | $9.378 |
| February | 335 | $2.010 | 415 | $2.490 | $9.510 |
| March | 482 | $2.892 | 562 | $3.372 | $8.628 |
| April | 803 | $4.818 | 883 | $5.298 | $6.702 |
| May | 827 | $4.962 | 907 | $5.442 | $6.558 |
| June | 803 | $4.818 | 883 | $5.298 | $6.702 |
| July | 827 | $4.962 | 907 | $5.442 | $6.558 |
| August | 827 | $4.962 | 907 | $5.442 | $6.558 |
| September | 803 | $4.818 | 883 | $5.298 | $6.702 |
| October | 303 | $1.818 | 351 | $2.106 | $9.894 |
| November | 203 | $1.218 | 203 | $1.218 | $10.782 |
| December | 207 | $1.242 | 207 | $1.242 | $10.758 |

The last column is **not reserved capacity**. If other account-shared eligible usage consumes `S` dollars of the included allowance, actual remaining capacity under that scenario is the displayed remainder minus `S`, and negative means a shortfall. Unknown future shared use is not zero. For the busiest degraded month, other use above $6.558 would exhaust the $12 included allowance in this scenario. Jobs blocked by the zero-dollar cap remain missing coverage; no paid fallback is authorized. Current independently observed November compute balance ($11.41 at 04:15–04:16 UTC) is a separate dated observation, not a forecast of any 2027 month.

For schedule/timeout overhead sensitivity, charging all 124 monthly scheduled opportunities eleven minutes, plus the same 83 extra-attempt minutes, consumes 1,447 minutes / **$8.682**, leaving **$3.318** before competing usage. Eleven minutes is an assumed billing-overhead scenario, not a proven provider billing ceiling. More manual work, retries or checkpoints must be added explicitly; neither this table nor the blocking control proves timely season coverage.
