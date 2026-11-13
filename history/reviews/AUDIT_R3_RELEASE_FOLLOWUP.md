# Retained-context R3 technical release follow-up

Reviewed 2026-11-13 UTC against the final published source. This is an authorized scored follow-up by the same reviewer, **not a fresh or blinded independent round**. The original 86/100 report and both acceptance addenda remain unchanged. The full objective remains useful, reproducible, free individual-game probabilities for 2027, using the simplest model with demonstrated out-of-sample usefulness.

## Independence and unchanged rubric

I reused my own original report and addenda, verified new evidence directly, and did not read other reviewers' reports, aggregates or updated scores. My original rubric was chosen before the original inspection and is unchanged. Original incidental numeric exposure remains disclosed: `OPERATIONS_RUNBOOK.md:123` mentioned “either 95-point review gate”; line 112–113 referred to an earlier targeted finding without a grade. Neither informed my scoring. This follow-up necessarily retains knowledge of my original 86 and its deductions. I did not seek a numeric target.

The prior primary-source research followed the requested Matt Pocock and ECC workflows using Context7 and official web sources because Exa/Firecrawl were unavailable. This continuation adds direct immutable-source, hosted-log, receipt and browser evidence; it does not expand the research landscape or make new library/API claims requiring another documentation lookup. No other reviewer conclusion is adopted as evidence.

## Result: 91/100

**Recommend the published research beta and permit bounded, best-effort 2027 research collection to resume on these reviewed runtime bytes, subject to the existing zero-spend block and operating safeguards.** No concrete correctness or safety blocker to that limited research activity was found. Full operational readiness and complete F2 acceptance remain unproven. This recommendation neither activates automation nor claims future accuracy, coverage, uptime or available account minutes.

| Original dimension | Original | Current earned / unchanged weight | Evidence and remaining deductions |
|---|---:|---:|---|
| Probability usefulness and evaluation validity | 22 | **22 / 25** | Historical evaluated artifacts and replay bytes are unchanged. Original independent arithmetic and chronological evaluation evidence transfer. Retain the 3-point deduction for limited transfer evidence: one final retrospective season, no completed prospective outcomes, and fixed prior-pair probabilities unable to respond to 2027 changes. No unvalidated extra factor is requested. |
| Runtime correctness and failure handling | 18 | **19 / 20** | Restore 1 point for measured hosted validation of 2,423 records in three independent exports, negative cache tests, and actual fail-closed publication/recovery on unchanged runtime bytes. Retain 1 point for the unmeasured complete season-scale transaction and recovery duration under the ten-minute boundary. |
| Reproducibility and provenance | 13 | **15 / 15** | F1 repaired; complete hosted Python/JavaScript validation observed, targeted final-pin checks pass, 19-file independent reconstruction matches, all 18 live assets match the actual final receipt, and lock lineage validates. Restore both prior F1 points. |
| Privacy and security | 10 | **10 / 10** | Static allowlist, required security headers, no observed storage/cookies, and private-path 404 checks hold on the final deployment. This bounded assessment is not a penetration-test certification. |
| Free operation and recovery | 11 | **12 / 15** | Restore 1 point for meaningful hosted scale evidence and actual retained-intent recovery. Retain 1 for billing blocking settings not independently observed by this reviewer, 1 for no actual scheduled 2027 coverage yet, and 1 for an incomplete full-transaction/monthly-minute envelope. |
| Core accessibility and honest communication | 9 | **10 / 10** | F3 repaired and verified live: configured scheduling is separated from unverified activation and absent observed scheduled attempts. Primary evidence and replay default to preseason; mobile layouts and honest uncertainty/coverage states hold. Restore the prior F3 point. |
| Full-objective readiness | 3 | **3 / 5** | The useful historical model and reproducible public site exist. Retain 2 points for sustained operating-season evidence and the experimental challenger's prospective usefulness remaining unproven. Five real P0 records and zero resolved outcomes do not establish that evidence. |
| **Total** | **86** | **91 / 100** | **+5**, entirely tied to the original findings and newly verified evidence. No weights or objective scope changed. |

## Exact published identity and observed parity

- Final source: `0a328338f565166ab34c21e3aab5183605750002`, independently verified detached checkout `/private/tmp/mlb-audit-r3-followup`.
- Supplied exact export: `/private/tmp/mlb-audit-r3-followup-public`.
- My independent export: `/private/tmp/r3-followup-release-independent-export`, built with the existing project Python and final checkout. All **19 relative paths and SHA-256 values match** the supplied export and final receipt, including provider `_headers` configuration.
- Actual receipt copy: `/private/tmp/mlb-audit-r3-followup-receipt.json`; independently confirmed as an exact object in `dbaf08397d59c8045a158ca4d2e1c7a4054ad720:publication_receipts.jsonl`. This later commit contains receipt evidence, not the source that was deployed.
- Deployment `970184f4-f503-4ad4-b108-1e4a09df8e4f`; version `238db27e-df4f-4056-84d1-570112050f02`; provider creation timestamp in receipt `2026-11-13T03:06:43.060113Z`; verified availability `2026-11-13T03:06:47.727Z`.
- `published_at` remains null. The verified availability timestamp is an upper bound, not an invented exact publication time. Provider identity is corroborated through the retained verifier receipt and hosted execution; I did not separately access the provider account.
- At **2026-11-13T03:15:37.575Z**, an isolated browser context fetched all **18 public assets** from [the live site](https://mlbpredictions.happybuddha1008.workers.dev). Every response was 200 and every SHA-256 matched the final receipt. Exact required CSP, nosniff, referrer-policy and permissions-policy values were present throughout; API responses had `Cache-Control: no-cache`.
- `/.git/config`, `/operate.py`, `/data/preseason_team_totals.csv` and `/api/not-real` each returned **404**. Cookies were empty and localStorage had zero entries in the isolated context.

## Actual failure and recovery, separated from unit tests

I independently retrieved decoded logs and job summaries for both runs using the read-only GitHub connector.

[Failed publication run 43356113726](https://github.com/nanu731/baseball-predictor/actions/runs/43356113726), job `131658438539`, completed its 149 Python tests and five JavaScript test files, then entered the actual `REQUESTED_MODE: publish` operator step. It pushed the immutable source and intent before failing at `03:02:22` because `/api/model.json` returned hash `92352db7…` while `e33fcd00…` was expected. The verifier threw and the job failed; it did not record a successful receipt for that observation. The logs alone do not establish the underlying delivery/cache cause, so I do not invent one.

[Recovery run 43356579265](https://github.com/nanu731/baseball-predictor/actions/runs/43356579265), job `131659930609`, checked out the retained pending intent. Its full validation shows **149 Python tests passed in 11.274 seconds**, followed by **five JavaScript test files passed**. The actual operator step, separate from those unit-test logs, then:

1. Verified 18 assets and appended the retained-intent receipt at `03:06:28.998Z`.
2. Pushed receipt and derived-state commits, then created the final source `0a328338…` and its new durable intent.
3. Verified another 18 assets and appended the final receipt at `03:06:47.727Z`.
4. Pushed through evidence commit `dbaf083…` and returned `publication_verified_and_persisted` for `0a328338…` at `03:06:49.989Z`.

These are actual hosted operations, not the temporary local Git pushes printed by unit tests. The real archive still has zero T1 records; this successful recovery/publication is **not** a full-season recovery benchmark. The operator step spans about 28.6 seconds on that small archive, while the complete job also includes setup and tests. Neither number is substituted for season-scale timing.

## Lock and transferable evidence

I executed `prospective_endpoint.load_lock` against the final checkout and inspected its source/lineage validation. It validates **26 bound files**, a two-lock lineage, and the current lock's first actual receipt at `2026-11-13T03:06:28.998Z` for source `ce2ee255c365afd5fda5f49e63b87f16bd32af49`. The integrity anchor remains the original lock `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`, actually verified at `2026-11-13T01:24:39.545Z`. The live current lock hash is `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`.

The final export correctly changes the endpoint reason from unpublished lock to `awaiting_fixed_cutoff`, retaining `insufficient_evidence`, `promotion: false`, and the fixed `2027-10-04T00:00:00Z` cutoff. This is publication acceptance of the current lock, not proof of 2027 statistical success. The focused endpoint tests also passed; I did not rerun model training or duplicate the separate comprehensive statistical review.

Git comparison from optimized OPS `03d603687e02e4c8f88acc9bccc82d5611c33b09` to final source changes only four state files: correction reconciliation, operation journal, prospective evaluation and publication receipts. **Runtime, workflow, benchmark and test bytes are identical.** Thus my prior 32 focused operator/reconciliation/capture tests and independently read optimized hosted benchmark apply to the current runtime; the benchmark's synthetic data are not claimed to equal today's real state.

I also confirmed unchanged bytes from the original R3 source for `preseason_artifact.json`, `preseason_metrics.json`, `preseason_holdout_predictions.json`, `holdout_predictions.json` and `reset_artifact.json`. Historical arithmetic/replay findings transfer on that basis. `app.mjs` changed since original R3, so I rechecked the final live behavior; its final bytes, `index.html`, stylesheet, and F1 test fixes match the previously accepted fixes candidate.

## Current acceptance and remaining findings

**F1 — accepted.** On the final checkout I ran `python -m unittest test_build_static test_shadow_export test_prospective_endpoint -q`: **33 tests passed in 20.307 seconds**. The checkout remained clean. Deprecation warnings about future tar extraction behavior did not fail the pinned runtime. The hosted complete validation above is independently observed, not claimed as my local full-suite run. The coordinator's separate final 149+5 result is additional reported evidence, not necessary to disguise as mine. `.github/workflows/forecast.yml:81–88` now separates full release validation from routine operator safeguards.

**F3 and P0 default — accepted on the final live deployment.** The schedule states that collection is configured, activation/service availability are not confirmed, and no scheduled attempt has been recorded. This matches actual evidence. Both model-results and replay selectors default to `preseason`. The held-out download is `/api/replay-preseason.json`; replay loads 2,426 games and clearly labels them retrospective estimates. The results show the preseason model, 2025 held-out metrics and 2026 input season for 2027 estimates. At 390×844, schedule, results and loaded replay each have document width and scroll width of 390 pixels. The prior synthetic operation-label checks transfer through identical UI bytes. No claim of complete accessibility certification follows.

**F2 — P2, partly remediated; complete acceptance remains pending.** Owner: operations/technical owner, with data owner providing the isolated valid fixture. Current references: `benchmark_season.py:247–287`, `operate.py:376`, `:402`, `:440–447`, `publication_verification.cjs:16–27`, and `.github/workflows/forecast.yml:34`.

The independently verified optimized hosted run [43355381293](https://github.com/nanu731/baseball-predictor/actions/runs/43355381293) measured **190.3038 seconds** for capture, one evaluator and three independent exports. Each export passed real validation of **2,423 synthetic archived records**; highest reported stage process RSS was **402,735,104 bytes**, with **30,610,708 public bytes** per export. Preparation was separately **59.1875 seconds**. The prior unoptimized hosted run actually timed out at **420.0275 seconds**; it is retained, not erased by the improved result.

The new partial sequence is useful positive evidence, but it omits immutable-source extraction wrappers, both complete evaluation/reconciliation calls, the whole routine collection loop, receipt/postreceipt transitions and cumulative external work. Recovery followed by new publication is not measured with the large fixture. The isolated 1.5348-second local reconciliation sample is neither a hosted transaction nor proof that all omitted work costs that amount. The `transaction_compute_seconds` field must be described with the explicit partial scope, not used as total production time.

Observable closure: retain an unpublished, clearly synthetic hosted measurement of the actual non-network production sequence, with three immutable rebuilds, both full evaluation/reconciliation passes, realistic history and receipt transitions; record total elapsed time, peak memory, sizes, timeout/retained-intent behavior, and separately bound external work. The ten-minute limit remains in force. Do not publish synthetic rows or weaken integrity checks to make the benchmark pass.

**Zero-spend and monthly envelope — evidence limit, pending.** Owner: operations/account owner. The coordinator reports that the account UI was rechecked at 03:10 UTC and showed $0 spent, $0 budget and usage blocked. **I did not independently inspect that account UI.** The workflow variable is an attestation, not independent billing proof. Preserve the blocking budget and private-repository requirement, with no paid fallback. Included private-runner usage is account/month dependent and billed job durations round up ([official billing overview](https://docs.github.com/en/actions/concepts/billing-and-usage), [job execution time](https://docs.github.com/en/actions/how-tos/monitor-workflows/view-job-execution-time); primary sources used in my prior same-day research).

The benchmark's season projection of 3,444 rounded minutes covers a partial compute sequence over 861 active attempts, not the complete bill or a monthly allowance comparison. At most 124 scheduled invocations in a 31-day month would imply 496 minutes for four rounded partial-compute minutes each, before omitted stages, guard-only jobs, retries and other account use. This arithmetic is a scenario, not measured capacity. The missing envelope remains material even with a hard spending block, because collection can stop without spending money.

**Full-objective evidence — remains incomplete.** Owner: model/data and operations owners. Five actual P0 records, zero T1 records and zero outcomes remain available; full-season coverage is unknown. No new prospective result or model superiority follows from synthetic rehearsal, repaired provenance or successful publication. Acceptance requires actual future observations, coverage/failure reporting and the frozen endpoint execution when due, with unavailable/insufficient states retained whenever warranted.

## Independent recommendation on resuming research collection

**Yes: bounded best-effort research collection may resume on the reviewed fixed runtime, notwithstanding unclosed F2, under the existing controls.** The evidence gap concerns scale, completion time and coverage reliability. I found no demonstrated path that turns a timeout or failed public verification into a falsely verified receipt, permits unvalidated forecasts through the new cache, or spends beyond a correctly enforced blocking $0 cap. Actual mismatch rejection and retained-intent recovery strengthen that judgment. This is a qualified research-collection recommendation, not production-service certification or a statement that all review findings are closed.

Conditions and unknowns:

- Keep the reviewed model/protocol/runtime bytes fixed; new observational state commits are expected, but runtime changes need appropriate revalidation and lock handling.
- Keep the private single-writer guard, immutable intent, strict asset verification, ten-minute termination boundary and blocking $0 budget. If the owner-reported spending block cannot be maintained, this recommendation no longer applies; no paid fallback is authorized.
- Keep the existing 2027 operating window. Resuming configuration in November must not be treated as permission to invent future captures or bypass the guards. Current activation is not independently verified here.
- Treat unavailable inputs, timeouts and failed publications as missing/failed collection; preserve durable evidence and recover the original pending intent. Retain honest coverage/status labels and make no uninterrupted-service or 2027-usefulness claim.
- Inspect actual failures and elapsed time as genuine state grows. If repeated attempts exhaust the boundary or available free minutes, pause/reduce activity through the existing operator process and resolve the measured cause; do not loosen validation, silently drop records or purchase capacity. Complete F2 before claiming a demonstrated season-scale operating envelope.

An unknown future performance result is not itself a reason to prohibit collecting the observations needed to assess it. Conversely, permission to collect does not erase the remaining evidence limits or raise this score beyond earned points. This reviewer made no activation change.

## Exact checks and limits

Performed this follow-up: fixed-commit identity and diffs; exact receipt membership in evidence commit; source-to-export reconstruction and all 19 hashes; 18 live asset hashes and required headers; four private/missing path responses; isolated mobile schedule/results/replay inspection; 33 focused Python tests; lock-source/lineage validation; complete actual failed-publication and recovery job logs. Reused prior optimized benchmark and tests only after confirming identical runtime bytes. No credential values were accessed; hosted logs expose masked credential fields only.

Skipped: duplicate expensive season benchmark, local full-suite rerun, historical retraining, full penetration test, comprehensive accessibility audit, direct billing/provider-account inspection, and future 2027 outcomes. Those limitations are explicit; no owner or coordinator execution is represented as mine. The complete transaction runtime and zero-spend capacity envelope remain the principal release evidence risks. No runtime edit, dependency installation, publication, activation or production-state mutation was performed by this reviewer.
