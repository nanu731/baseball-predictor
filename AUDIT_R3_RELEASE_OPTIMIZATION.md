# Focused F2 optimization and runtime acceptance

Reviewed 2026-11-13 UTC. **Original rubric, 86/100 score, original report, and prior acceptance addendum remain unchanged.** This continuation assesses only the F2 runtime remediation and measurement scope. It does not rescore, approve protocol supersession, or grant publication/live acceptance.

## Exact candidates

- MAIN `fdbae0082ba5befb8760bdc10be79260ce8be7a2`: `/private/tmp/mlb-audit-r3-optimized-main`.
- OPS `03d603687e02e4c8f88acc9bccc82d5611c33b09`: `/private/tmp/mlb-audit-r3-optimized-ops`.
- Hosted workflow dispatch head: MAIN above; checked-out/benchmarked operational source: OPS above, independently identified in decoded logs.
- Candidates remain unpublished; automation paused per coordinator. I did not inspect or change activation settings. No moving HEAD was substituted.

## Disposition

| Acceptance component | Decision |
|---|---|
| Real nonempty archive validation at season scale | **Accepted**: 2,423 records validated in each of three independent hosted export processes; validators not mocked. |
| Targeted runtime optimization | **Accepted for measured runtime behavior**: meaningful hosted improvement and focused negative checks pass; separate data/ML review owns full integrity/lock acceptance. |
| Three-export benchmark correction | **Accepted**: production's three validation/export passes are now represented, with explicitly disclosed extraction/reconciliation exclusions. |
| Complete F2 production transaction / ten-minute envelope | **Pending; not accepted as fully closed**: production collection, immutable source reconstruction, two full evaluator/reconciliation calls and post-receipt work are not executed together in the measured large-fixture path. |
| Zero-spend operating envelope | **Pending**: partial compute projection is available; monthly account allowance, guard-only jobs, retries, other usage, and remaining stages are not included in that projection. |
| Deployment/live acceptance | **Pending**: hosted mode was `check`, not publish; candidate asset/receipt/live equivalence has not been established. |

The original concern is substantially reduced: there is now positive hosted evidence for the expensive nonempty validator, not merely a size-only fixture. This is not an observed ten-minute failure on the optimized candidate. Nevertheless the original F2 criterion was complete production-path evidence, so I am not silently replacing it with acceptance of the fastest measured subset.

## Independent checks performed

1. Read exact-pin diffs for `capture_shadow.py`, `test_capture_shadow.py`, `benchmark_season.py`, workflow and relevant production orchestration; compared MAIN/OPS optimization and benchmark files (identical).
2. Executed on OPS using the existing project Python:
   `python -m unittest test_capture_shadow test_reconciliation test_operate -q` — **32 tests passed in 1.964 seconds**. Printed temporary local Git push rejection is the expected conflict test, not a real production push. The checkout remained clean.
3. Independently retrieved step summaries and decoded logs for [optimized hosted run 43355381293](https://github.com/nanu731/baseball-predictor/actions/runs/43355381293), job `131656074380`, including the completed benchmark and final actual operator step.
4. Independently retrieved decoded logs for [earlier hosted baseline 43353544112](https://github.com/nanu731/baseball-predictor/actions/runs/43353544112), job `131650052806`; see the distinct failure below.
5. Read `benchmark_r3_local.json`, the separate reconciliation sample JSON and sample script. Verified local measured source/hash relationships using immutable Git objects. No expensive benchmark was rerun.

## What changed, and what remained checked

`capture_shadow.py:246–293` computes witness-prefix digests once and caches reconstructed state only within one `validate_shadow_archive` invocation. The cache key contains official date, exact issuance time, and ordered witness IDs. Rows still check model identity, schedule hash/content, cutoff/issuance identities, saved-state hash and equality, processed-through date, witness IDs/prefix membership, probability, and paired P0 identity. `score_state` reads state; it does not mutate it.

The added tests demonstrate reuse for identical inputs, separation for different issuance inputs, rejection of changed saved state/witness sets, rejection of unknown or insufficient prefixes, and rejection of changed source bytes on a later validation call. No process-persistent cache or unchecked “already validated” flag was added. This supports the measured optimization, without replacing the assigned independent integrity review.

`benchmark_season.py:247–273` launches five fresh worker processes: capture, evaluate, export, export_repeat_2, export_repeat_3. Each export calls `build_static.build`, whose `public_shadow` runs the real archive validator. Each output verifies all 2,423 records are retained. This corrects my prior one-export objection.

## Observed performance, separated by environment and scope

### Hosted baseline, unoptimized prior candidate

Exact source `a6092fffa5024cd90b7e8d34271036e877b4330e`; Linux Azure x86_64, Python 3.13.18. The actual logs show:

- Preparation: 61.3598 seconds.
- Capture: 2.4699 seconds; evaluator: 4.5747 seconds.
- Single export timed out after 412.9813 seconds.
- Timed sequence ended at **420.0275 seconds**, exit code 1; synthetic pending intent retained.
- Subsequent operator/publication step did not run.

This is a real hosted baseline failure, distinct from the earlier local diagnostic that duplicated standalone validation before export. It is a failure of that benchmark budget, not a measurement of the entire original production transaction.

### Local optimized evidence

`benchmark_r3_local.json` records source `f07bb9a64c9e03f6aaad05d11bda94e0ce1cb5a1`, macOS ARM, Python 3.13.9:

- Preparation: **29.2080 seconds**.
- Timed sequence: **80.1668 seconds**; stage sum 80.1443 seconds.
- Capture 1.7371; evaluator 2.7043; exports 26.4438 / 26.8265 / 22.4324 seconds.
- Each export validates 2,423 rows. Highest reported stage process RSS: 402,292,736 bytes.

I verified that this measured source's `capture_shadow.py`, `build_static.py` and `operate.py` bytes match the new OPS pin. The measured benchmark script hash `c849eb9b…` matches its Git object; the current script hash is `39f6e173…`. The only intervening benchmark difference is added scope/exclusion reporting, not the measured stage sequence. Therefore the local timing is related evidence, but it is not falsely attributed to the exact later source pin.

The separate local reconciliation result (`/private/tmp/mlb-reconciliation-scale-result-v3.json`) reports **1.5348 seconds**, 279,216,128 bytes peak RSS, 2,423 retained T1 records, 250 witnesses, 269 date rows and an **incomplete** report. Its synthetic setup includes two local Git snapshots/archives and synthetic acknowledgment; it is not remote-push proof, a hosted measurement, or two complete production calls. I inspected the result and sample script, not reran it.

### Hosted optimized candidate — exact new OPS pin

The completed hosted log identifies:

- Source `03d603687e02e4c8f88acc9bccc82d5611c33b09`.
- Benchmark script SHA-256 `39f6e173aa5e58a7be26428be3a29eae768b4821a258ca1b2cffe8dc7773986f`, matching this pin.
- Linux `7.0.0-1017-azure-x86_64-with-glibc2.39`, Python 3.13.18.
- **149 Python tests passed in 15.058 seconds**, followed by all five JavaScript test files passing. These are hosted log observations, not my local full-suite execution.
- Preparation: **59.1875 seconds**, producing 2,408 historical synthetic T1 records and 250 prior-date witnesses.

| Timed stage | Parent wall seconds | Peak process RSS bytes | Relevant result |
|---|---:|---:|---|
| Capture | 2.7705 | 316,690,432 | Added 15; 2,423 T1 records total |
| Evaluator | 5.6269 | 402,735,104 | 2,400 synthetic outcomes; 2,423 P0/T1 records |
| Export 1 | 60.5164 | 338,825,216 | 2,423 real-validator checks |
| Export 2 | 60.4649 | 338,669,568 | 2,423 real-validator checks |
| Export 3 | 60.9236 | 339,136,512 | 2,423 real-validator checks |

Timed sequence: **190.3038 seconds**, stage sum **190.3024 seconds**. Each export has 30,610,708 public bytes; the private T1 ledger is 34,277,653 bytes. The synthetic pending intent remains retained. These are actual hosted measurements; they are neither 80-second local extrapolations nor forecast-accuracy results.

The actual final operator step has `REQUESTED_MODE: check` and reports at `03:00:01.475Z`:
`validated_without_publication`, `durable_state_changed: false`.

It checks the retained real candidate, whose production T1 ledger is still empty. It does **not** run the large synthetic fixture through production `operate.main`. The overall hosted job completed successfully; no publication occurred.

## What the measured sequence still omits

Exact source references refer to the new OPS pin.

- **Three immutable-source reconstructions:** `operate.py:443`, `:376` and `verify_publication.cjs:20` use `publication_verification.cjs:16–27`, including `git archive`, extraction and subprocess build. The benchmark launches three fresh build processes against one existing fixture directory. The costly validator is represented three times, but the immutable reconstruction wrappers are not.
- **Two full evaluation/reconciliation calls:** production evaluates before publication (`operate.py:440`) and after receipt persistence (`:402`). `evaluate_current` (`:222–226`) runs both `evaluate_root` and `write_reconciliation`. The benchmark runs one `evaluate_root(include_primary=False)` and neither reconciliation call. `write_reconciliation` can archive both latest retained and acknowledged snapshots (`:288–322`).
- **Full routine collection:** production's `collect` may revisit seven dates, retrieve calendar state, and issue/check yesterday and today. The benchmark performs one cached issue stage. Source/network delays and repeated correction observations are absent.
- **Post-receipt work and durable transitions:** no actual receipt append, after-publication evaluator state, commit/push series, or their cumulative elapsed time is measured with the large fixture.
- **Primary endpoint work:** lock validation and fixed checkpoint/bootstrap are excluded. The single cutoff checkpoint is not an ordinary daily cost but must not be represented as covered by this benchmark.
- **Longer-lived history:** 160 dates/eight start-time revisions are a useful representative sample, not a worst-case history of repeated corrections or recovery. Separate export processes do not model a pending-recovery cycle followed by a normal new publication.

The new `scope` string and `projection_excludes` correctly acknowledge major omissions. `transaction_compute_seconds` still must be described as the **measured partial sequence**, not total production runtime. The name alone is broader than what is executed.

## Ten-minute and free-minute interpretation

The benchmark's 420-second allowance has **229.6962 seconds** left after the observed optimized sequence. Subtracting the same sequence from a 600-second job limit leaves **409.6962 seconds arithmetically**, but that is **not measured production headroom**: setup, collection, extraction, reconciliation, receipt/network work and retries must also fit. The actual hosted check succeeded in roughly five minutes while including fixture preparation and full tests; that is encouraging distinct evidence, not a substitution for a full large-fixture operating transaction.

The hosted report's projection is 2,730.84 unrounded minutes or 3,444 rounded minutes over 861 configured active collection attempts, using the same late-season sample every time. It is a scenario, not a measured bill. Earlier-season jobs may be faster; other omitted work increases duration.

GitHub provides account-dependent **monthly** included usage for private repositories, and rounds billed job time up to a minute ([official billing overview](https://docs.github.com/en/actions/concepts/billing-and-usage), [job execution time](https://docs.github.com/en/actions/how-tos/monitor-workflows/view-job-execution-time), retrieved through Context7). A season-wide 3,444-minute number must not be compared directly with a single month's allowance.

The schedule has at most 124 scheduled invocations in a 31-day month. Four rounded minutes for the measured subset alone would imply 496 minutes in such a month, **before excluded work**. The 861 active-attempt formula also excludes guard-only jobs: during the 81 early-window days, three extra scheduled jobs per day still start and check their window (243 guard-only invocations) if activation remains on. Out-of-window invocations, manual checks/retries and other account usage also matter. The blocking $0 cap protects spending only if actually configured; this review did not verify billing settings. No paid fallback is justified by these results.

## Remaining acceptance and recommendation

Accept the optimization and its hosted nonempty validation evidence. Retain the earlier hosted failure alongside the successful measurement. Do not claim a measured full transaction, a guaranteed ten-minute recovery envelope, or proven free-account capacity from this benchmark.

For complete F2 closure, the operations owner should retain a clearly synthetic, unpublished measurement of the actual non-network production sequence with three immutable rebuilds, two evaluator/reconciliation calls, realistic collection/receipt transitions, and their memory/time totals on comparable hosted hardware; account separately for bounded external work and monthly scheduled/guard/retry usage. Preserve all independent integrity checks and source identity. The task does not require publishing synthetic forecasts or a new runtime abstraction just to obtain this evidence.

No new demonstrated integrity defect was found in my focused check. No historical retraining, extra expensive season run, dependency installation, runtime edit, live mutation, or rescoring was performed. Final candidate deployment and live parity remain pending.
