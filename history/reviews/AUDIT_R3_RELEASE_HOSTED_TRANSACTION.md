# Hosted complete non-network transaction evidence

Same retained R3 technical release reviewer. **No regrade, publication acceptance or activation decision.** The `095…` lock remains unpublished in this review. Earlier scores/reports and cancelled measurements are preserved. No other reviewer grades were consulted.

## Disposition

**Accepted:** the missing complete non-network normal/recovery measurement now exists on hosted hardware, including immutable reconstructions, full evaluator/reconciliation passes, receipt persistence and controlled interruption/fresh-clone recovery. This supersedes the earlier partial benchmark as evidence for those phases. The repaired seed audit executes against the actual hosted fixture.

**Still pending:** a credible complete production ten-minute envelope after matched setup/check overhead and explicit network/provider allowance; integration of this result into the monthly scenario; fixed-checkpoint/bootstrap timing; final published source/lock/receipt/live parity. A successful isolated 15-minute benchmark job does not itself establish a successful 600-second production job.

## Exact source and evidence checked

- Hosted [run 43366371122](https://github.com/nanu731/baseball-predictor/actions/runs/43366371122), job `131691620416`, source **`a4bd6ed75dc323362933106d01b0523e348cf17e`**. I independently fetched its completed job summary and decoded logs; conclusion **success**.
- Independently compared this pin with accepted harness `ef95ba6…`: Python harness, Node adapter and tests are byte-identical. The isolated workflow changes its measured limit from 420 to **540 seconds**; the production 600-second limit is unchanged.
- `/private/tmp/mlb-hosted-43366371122-report.json` SHA-256 independently computed as **`dc2164b54d0b1956da1bf60c89a0707fad994c4cef729d43daaa97493a76e1a0`**.
- Retained `/private/tmp/mlb-hosted-43366371122.log` SHA-256 independently computed as **`5d9846699e8376d4e6738cd0065be0fdbfa4570f43c0a3170839a1151572a427`**. I parsed its report JSON and confirmed equality with the supplied report file; I also parsed the report from the independently fetched decoded job log and inspected its actual phase/result records.
- Reported harness hashes match the exact Git objects: Python `1a339c1b1fa84cd7abc53d96e848664accd5aea9aa6bcb6506c6593fb690165f`; Node `0f03ca4637b45f4add18cb833da78e1c276ecb59a5782f881e713bb1892d289d`.
- Read `31d98ec:history/reviews/MONTHLY_CAPACITY.md` and `de4600d:history/reviews/AUDIT_R3_BILLING_VERIFICATION.md`. The latter is the named Audit coordinator's direct observation, not my own browser execution.
- Independently fetched decoded logs for check run `43366184415`, job `131691034772`, for limited overhead context. No new test or benchmark run was performed by me in this continuation.

## Observed hosted measurement

Environment: Linux `7.0.0-1017-azure-x86_64-with-glibc2.39`, two CPUs, Python 3.13.18. Seven harness tests passed in **0.355 seconds** in the hosted log.

| Measurement | Actual result |
|---|---:|
| Complete measured recovery-plus-ordinary invocation | **475.598441533 s** |
| Recovery `finish_publication` span | **234.981325370 s** |
| Ordinary estimate (invocation minus recovery span) | **240.617116163 s** |
| Independent immutable rebuilds | **6** — three recovery, three ordinary |
| Full evaluator / reconciliation passes | **3 / 3** — one recovery, two ordinary |
| Actual Git archives | **12**, totaling **1,407,375,360 bytes** |
| Sampled peak descendant-process RSS | **1,079,406,592 bytes** |
| Exit / timed-out result | **0 / false** |

The ordinary value is explicitly a subtraction estimate that retains non-recovery entry/exit work; it is not a standalone ordinary production-job timing. Individual process high-water figures are separately reported as 609,026,048 bytes and must not replace the sampled concurrent tree RSS. Rebuilds range from 68.26 to 75.12 seconds and total 429.2543 seconds; nested stage timings must not be added again to whole-invocation time.

Actual final fixture state: **2,438 P0**, **2,438 T1**, **2,416 outcomes**, **5,533 witnesses**, **171 receipts**, no duplicate forecast IDs, no pending intent, clean checkout, preserved initial ledger prefixes, matching local/remote head, and current evaluation input hashes. Reconciliation reports **incomplete**, with two failed/incomplete refresh results retained; a successful transaction is not falsely presented as complete historical correction coverage.

The fixture began with 2,400 base games and 5,521 witnesses including 5,271 cadence-derived refreshes. Their refresh timestamps are compressed, explicitly not a chronological season simulation. The strengthened seed audit checked **168 constructed historical receipts**, source `f51b0337f8bdf2bf7dc25e4e48d84946f24f6b7c`, with body hashes, canonical events, full committed private-record equality and ledger-prefix checks all recorded true. These are real checks of constructed inputs, not actual historical public receipts or forecast-accuracy evidence.

## Termination, rejection and recovery observed

The preparation result records external SIGTERM **after actual local durable-intent push**, exit **-15**, and no remaining process group. The measured process starts from a fresh clone and its assertions verify retention of the original intent and receipt count. Original prefixes survive the successful run.

The actual verifier rejects a corrupted `/index.html` after an independent rebuild, then recovery republishes the original intended source through the isolated provider and verifies it. The log contains two new successful fixture receipt appends (178 and 179 served assets respectively) and final `publication_verified_and_persisted`. The source identities of the three recovery rebuilds agree; the ordinary rebuilds bind the subsequent ordinary source. Final assertions verify two added receipts and completion of the original intent.

All of these are **synthetic isolated provider transactions**. Their `2027-09-09T16:00:00.000Z` clock values and configured live-looking URL are fixture inputs; no synthetic content was published to the actual website. This demonstrates interruption durability at the tested boundary, not a naturally occurring ten-minute timeout or every possible crash point.

## H2 time accounting resolved through explicit scope

Independently read hosted timestamps:

- Checkout starts `04:34:14.707782Z`; preparation starts `04:34:31.420705Z`: approximately **16.713 seconds** for this benchmark's checkout/setup/dependency/input/harness-check interval. Starting at the first runner log instead gives approximately 17.379 seconds. Neither is matched production setup with pinned publisher installation/routine safeguards.
- Full hosted preparation step: `04:34:31.420705Z` to the next measurement-step start `04:37:00.265671Z`: **148.844966 seconds**.
- Raw `preparation_wall_seconds`: **98.377083048 seconds**, the **seed-worker-to-interruption span only**. It is not full preparation and is distinct from the base fixture/population marker's `prepare_seconds`.
- Fresh-clone setup is separately **0.212529 seconds**. The measurement shell step spans approximately 477.79 seconds, including work outside the 475.598-second worker timer.

The entire benchmark job runs from approximately `04:34:14` to `04:44:58`, about 10 minutes 45 seconds, including its extra fixture construction. That is compatible with the benchmark's 15-minute limit. Fixture construction does not belong in ordinary production runtime; it does count toward this one-off benchmark's actual runner usage. No unsupported conversion of these observations into a provider invoice is made.

## External inventory: use all 535 public responses

I independently counted the report's trace entries:

| Scope | Public responses | Response bytes | Git pushes |
|---|---:|---:|---:|
| Ordinary | **180** | **34,076,509** | **6** |
| Recovery | **355** | **61,216,288** | **2** |
| Combined | **535** | **95,292,797** | **8** |

Combined additional HTTP inventory: **12 source**, **3 provider-metadata**, **1 repository-metadata** requests. Source response bytes: **68,089**. The final directory contains 180 files including provider `_headers`, totaling 34,071,215 bytes. The failed recovery verification reaches `/index.html` late in its ordered verification; it is emphatically not a one-request failure.

These are substituted-transport counts/bytes, not observed internet latency/throughput. The monthly document's earlier local byte totals differ by 15 bytes overall; replace them with these hosted values when describing this exact run. No correctness defect is inferred from the small environment/state serialization difference.

## Production time envelope remains conditional

Compute alone leaves **124.4016 seconds** of a 600-second job for all production entry/setup/check and real external work. The check-run logs independently show dependency/publisher installation from `04:32:35.356695Z` to `04:33:02.657281Z` (**27.3006 s**); full validation spans about **18.5147 s**, with 151 Python tests in 15.672 s and five Node test files passing. Its actual `REQUESTED_MODE: check` ends with `validated_without_publication`, `durable_state_changed: false`. It is a small-archive check with full release checks, not the routine production `test_operate` path or a season-scale external latency measurement.

For transparent sensitivity only, reserving **56 seconds** for setup/check overhead leaves **68.4016 seconds** for **all** additional external work. This is an illustrative allowance informed by that separate observed check, not an exact matched production measurement or guaranteed upper bound.

| Assumed additional mean per public response | Ordinary estimate + 56 s overhead + public-response allowance | Recovery + ordinary + 56 s overhead + public-response allowance |
|---|---:|---:|
| 0.10 s | 314.62 s | **585.10 s** |
| 0.25 s | 341.62 s | **665.35 s** |
| 2.00 s | 656.62 s | **1,601.60 s** |

These illustrative totals still omit real source/Git/metadata/upload/CLI/provider work beyond the local substitutes. Even the 0.10-second recovery scenario leaves only **14.90 seconds** for that remaining work. With a 56-second overhead allowance, the public-response mean could be at most about **0.12785 seconds if all other external work cost zero**, which it does not. The measured CPU path therefore supplies useful evidence but not a demonstrated realistic recovery completion margin.

The read-only laptop probe in the monthly document (19 current small-site requests in 1.896 seconds) supports current reachability only. I did not execute that probe, and it is not a hosted 95 MB/535-response latency bound. No scenario that exceeds 600 seconds is reclassified as success; it represents a missed/failed collection with durable recovery required. An optimization may be considered based on these measurements, but I have not approved or presumed any particular change necessary. A defensible external allowance plus matched overhead, or a measured improvement preserving integrity, is the remaining acceptance question.

## Monthly/account evidence assessment

`MONTHLY_CAPACITY.md` at `31d98ec` correctly distinguishes four scheduled daily opportunities, guard-only jobs, 861 allowed attempts and four October checkpoint-only opportunities. Its 124-opportunity peak-month scenarios explicitly remain arithmetic rather than measured usage. The $12 shared monthly allowance and Linux two-core $0.006/minute rate were independently refreshed through Context7 resolve/query and then the exact official [included usage](https://docs.github.com/en/billing/reference/product-usage-included) and [runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing) pages. GitHub rounds each job to the next whole minute; the included amount is shared account compute, not reserved project minutes.

The independent Audit coordinator's committed direct-UI observation identifies account `nanu731`, Actions **$0 spent / $0 budget, Usage blocked**, GitHub Free, and loaded compute **$0.59 used / $12 included** at approximately `04:15–04:16Z`. I accept this as **separately attributed independent observer evidence**, stronger than an uncorroborated owner assertion; I do not claim my own UI access. My unavailable-IAB report remains accurate. The displayed arithmetic headroom was $11.41 at that observation, not $11.35 derived from gross usage, and not a guarantee after later jobs or reporting lag. Enforcement was not deliberately exhausted/tested.

The 31d98ec report remains incomplete as the final operating envelope: it still uses local transaction inventory pending hosted confirmation and has not integrated the actual 475.598-second combined result with a credible passing real-network/setup scenario. Its four-minute-per-job row is only an abstract comparison; ordinary measured compute already exceeds four minutes before production setup/network. Its ten/eleven-minute scenarios support affordability under stated assumptions, not successful completion. Add actual benchmark/manual/check/retry consumption and shared-use sensitivity without treating unavailable future usage as zero. The fixed-checkpoint/bootstrap cost remains separately unmeasured. These limits prevent full F2/capacity closure now, even though the underlying account arithmetic is transparent.

## Handoff and limits

Preserve this immutable hosted pass and its full fixture/report/log hashes. Accept the complete non-network phase, seed-audit and tested recovery evidence. Continue only the remaining overhead/external-envelope and final release evidence work; do not repeat this measurement merely to obtain a different number. Any subsequent optimization must be identified by its own pin, integrity checks and measured result.

No broad benchmark/test rerun, code change, dependency installation, credential access, activation, billing change or actual publication was performed by this reviewer. There is no future-outcome claim, no score change, and no final acceptance of unpublished lock `095…` in this report.
