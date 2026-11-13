# Independent efficiency and maintainability review

## Frozen rubric — established before implementation inspection

This rubric remains unchanged for candidate re-review. Maximum 100 points; award points only for observed evidence. Intended load: one scheduled forecast/publication job, ordinary static-site readers, approximately 2,430 regular-season games per season plus retained historical seasons.

| Criterion | Weight | Full-credit evidence |
|---|---:|---|
| Correctness and safe data handling | 30 | Main collection → inference → publication flow preserves trustworthy probabilities, handles malformed/empty/stale data, and cannot silently publish partial or mismatched data. |
| Efficiency at expected MLB load | 25 | No demonstrated avoidable high-cost repeated work, memory growth, or scaling failure; benchmarks measure relevant real paths and make limits clear. |
| Lean, maintainable implementation | 20 | Existing helpers reused, cohesive responsibilities, minimal duplicated business rules and speculative code; changes can be scoped without fragile coordination. |
| Verification and reproducibility | 15 | Meaningful tests cover operational branches and data boundaries; checks reproduce locally and preserve frozen evaluation evidence. |
| Navigation and operational clarity | 10 | Entrypoints, commands, ownership, archived evidence and current outputs are discoverable and unambiguous. |

## Inspection, findings, and earned score

Pending inspection. No score assigned yet.

## What this repo does

This repository collects MLB schedules/results, maintains an append-only evidence history, evaluates fixed forecast models and publishes a static website. Expected load is one serialized scheduled writer and ordinary static-site readers; the configured calendar allows 861 scheduled attempts and roughly 2,430 regular-season games. This is a code-quality review, not another model-accuracy or UX gate.

Inspected baseline: `e36621f1d7529509027935fe2f86ab0d38afc037`. Read AGENTS.md, PROJECT_BRIEF.md, Ponytail audit/review/debt instructions, README, workflow, dependency pins, operator, collector, shadow validator, evaluator, static builder, publication verification/membership, benchmark and connected tests. No project files edited. No other reviewers' reports read.

## Should fix

1. **The season benchmark misses repeated date-witness growth** (`benchmark_season.py:115`, `capture_shadow.py:103`, `capture_shadow.py:248`).
   - **What this is:** Each scheduled run can revisit seven historical dates. Every successful visit appends a new verified witness, even if its underlying schedule is unchanged.
   - **Problem:** The saved 2,423-forecast benchmark has only 250 witnesses. A read-only instrumented run of the actual validator passed in 21.4305 seconds but read/decoded/hashed that entire witness ledger 170 times. The configured collection cadence can create thousands of witnesses, so game count alone is an incomplete scale fixture.
   - **Fix:** First extend the isolated synthetic benchmark with successful refresh witnesses at the configured cadence, and report witness count/bytes alongside game count. If the resulting time fails the accepted budget, the smallest runtime candidate is to reuse the already checked witness rows within one `validate_shadow_archive` call when reconstructing states; keep standalone `verified_state` validation and all raw-source, timestamp, selected-ID, prefix and parity checks.
   - **If we skip it:** Existing benchmark success can coexist with much slower late-season validation. This is not evidence of a production outage or permission to change frozen runtime.
   - **Scope/callers/tests:** `benchmark_season.populate/measure/worker`; `capture_shadow.verified_state` is called by `run` and `validate_shadow_archive`, plus `test_capture_shadow.py`. `build_static.public_shadow` and `test_shadow_export.py` depend on archive validation. Reuse `read_ledger`, `verified_state`, and the existing within-call `states` dictionary. Keep tampering and distinct-cutoff tests; add one count-sensitive repeated-witness check. `capture_shadow.py` is protocol-locked: preserve bytes now and record deferred remediation unless the owner authorizes a valid superseding protocol.

2. **The supported legacy guard carries unreachable deployment code** (`deploy_app.py:34`).
   - **What this is:** The retained legacy command deliberately stops before it can publish; its `--check` path only builds an old bundle for inspection.
   - **Problem:** Lines 34–59 can never execute because line 33 always raises. They still contain credential loading, HTTP publishing logic and account settings that readers must inspect to establish that the command is safe.
   - **Fix:** Keep the legacy command and `--check` behavior, but remove the unreachable publishing body and its now-unused imports/constants. The unconditional refusal stays.
   - **If we skip it:** Maintainers continue reviewing an inactive second publisher for no operational benefit.
   - **Scope/callers/tests:** Whole-tree search found `test_build_static.py` imports the module and patches `build_entry` plus `deploy_app.urllib.request.urlopen` in the guard test. Update that patch target when removing the import, preserve the explicit no-publication assertion, and keep `STATIC_DEPLOYMENT.md`'s explanation accurate. No caller needs the unreachable API. About 32 lines can go without moving files or changing active runtime.

3. **The README does not give a reliable route to today's operation and local checks** (`README.md:56`).
   - **What this is:** The root holds 175 files including 81 Markdown records, many intentionally retained historical reviews.
   - **Problem:** The README's project-record list omits the current operations runbook, benchmark contract, supported publishing record and runnable local check entrypoints. A new maintainer can readily find model history but must search other records or the workflow to find how the current code is checked and operated.
   - **Fix:** Add a short current-work map to the existing README with those links, the supported local entrypoint and exact existing check commands. Label historical review records as retained evidence. Keep the existing file layout and historical reports intact.
   - **If we skip it:** Readers repeatedly rediscover ownership and current commands in a directory dominated by historical evidence.
   - **Scope/callers/tests:** README only; link existing `OPERATIONS_RUNBOOK.md`, `STATIC_DEPLOYMENT.md`, `BENCHMARK_FIXTURE_CONTRACT.md`, `dev_app.mjs` and existing test commands. No new build system, dependency or file reorganization needed.

## Nice to have

4. **The local server duplicates the existing schedule date/team definitions** (`worker.mjs:2`).
   - **What this is:** The local research handler already imports schedule normalization from `static_schedule.mjs`, which also exports the same team map and date validator.
   - **Problem:** `worker.mjs` repeats the identical team map and validator. Its team map has no internal consumers; the validator must be kept in sync with the schedule module used by the browser and public contract.
   - **Fix:** Import `validDate` from `static_schedule.mjs` and preserve existing named exports with a re-export. Remove the duplicate definitions. Preserve the local server behavior.
   - **If we skip it:** A future date-validation fix may be applied to only one copy.
   - **Scope/callers/tests:** `dev_app.mjs` uses `createHandler`; `test_app.mjs` imports `validDate` from `worker.mjs`; `deploy_app.build_entry` imports `createHandler`. `test_static_schedule.mjs`, `test_audit_schedule.mjs`, and `public_contract.mjs` exercise the existing shared module. About four lines and one long duplicated map can be removed; no new abstraction required.

## Benchmark interpretation and non-findings

- Saved hosted evidence reports 190.30 seconds for capture, evaluation and three real separate exports, each validating 2,423 records. It explicitly excludes tool installation, Git extraction/push, network fetch/publication and final checkpoint work. Do not describe it as a complete production transaction or guaranteed free-tier capacity.
- Actual publication rebuilds three independent exports. That repetition is part of immutable-source/intent verification, not dead work to remove casually.
- `publication_verification.rebuildExport` buffers a Git archive with a 128 MiB limit; the retained synthetic durable state measures about 53.6 MB, and baseline tracked source about 10.9 MB. I have not demonstrated the limit is exceeded at expected load, so this is not a defect finding or reason to rewrite extraction now.
- `verifyPublicAssets` checks files sequentially with a per-request timeout. Network time is unmeasured; I did not invent latency or call it a measured bottleneck.
- The evaluator scans forecasts per expected game, but the saved hosted evaluation is about 5.63 seconds. This is not the dominant observed cost, so indexing/refactoring it is deferred.
- Full source/state verification, distinct issuance-cutoff keys, explicit unavailable states, serialized transactions, immutable-source checks and pending-intent recovery are useful safeguards and should remain.

## Verification

- 45 relevant Python tests passed: shadow capture, static build, export size, operator, reconciliation and publication membership. The expected local fixture push rejection is part of a passing safety test, not a real remote failure.
- Five Node test files passed: application handler, static schedule, audit schedule, public contract and publication verification.
- The default system `python3` lacked NumPy; reran the read-only measurement with the existing approved `.venv/bin/python`, without installing anything.
- The real existing 2,423-forecast validator passed, unchanged, in a read-only clock-substituted fixture with 170 witness-ledger reads.

## Shortcut debt

- `operate.py:154`: bounded polling may miss corrections after the last visit; no upgrade trigger is stated (`no-trigger`). Preserve current polling behavior; document the decision/upgrade trigger outside the frozen file.
- `fetch_data.py:144`: date-only logs cannot establish intraday availability, so use prior dates only; no explicit upgrade trigger is stated (`no-trigger`). Preserve the conservative lag and frozen file; a future richer timestamped source is the natural decision point, not a present permission to change modeling.

2 markers, 2 without explicit triggers. Neither is a newly demonstrated defect at the reviewed scope.

## Additional measured witness-growth evidence

An isolated probe retained all original 2,423 forecasts and 250 original witnesses, then supplied a temporary append-only ledger with 5,750 additional correctly hashed successful refresh witnesses (6,000 total; 22,497,521 bytes). The later witnesses reused an existing archived final schedule and had actual synthetic later observation times; no forecast probabilities, source files, production ledgers or frozen runtime files changed. The validator itself and its event-identity checks ran unchanged; only the witness-ledger path and fixture clock were substituted.

Result: all 2,423 forecasts passed in **59.2464 seconds**, with **170 full witness-ledger reads**, compared with **21.4305 seconds** for the existing 250-witness fixture. This is about 2.76× this local validation-stage time, not an end-to-end hosted timing. The added refreshes intentionally stress witness count rather than simulate their exact calendar distribution. The script is retained at `/private/tmp/mlb-efficiency-probe.py`. It demonstrates repeated ledger work, not a proven ten-minute production timeout. A realistic cadence fixture remains the next smallest verification step.

## Earned score under the unchanged rubric

| Criterion | Earned / possible | Reason |
|---|---:|---|
| Correctness and safe data handling | 30 / 30 | No confirmed correctness failure in inspected paths; explicit boundary validation, immutable identities, source parity and tested failure recovery are preserved. This does not certify uninspected modeling or production operation. |
| Efficiency at expected MLB load | 19 / 25 | Previous dominant slowdown fixed and real hosted stage evidence retained; repeated witness parsing remains measured, and the existing season fixture understates the configured refresh history. |
| Lean, maintainable implementation | 17 / 20 | Existing shared helpers and bounded within-call caches are appropriate; one proven unreachable deployment block and duplicated date/team definitions remain. |
| Verification and reproducibility | 13 / 15 | Relevant safeguards pass, unsuccessful benchmarks remain archived, and measurements state exclusions; repeated-refresh scale coverage is missing from the checked benchmark. |
| Navigation and operational clarity | 7 / 10 | File names and ownership are meaningful, but current entrypoints/checks/runbook are not mapped in the README amid 81 Markdown records. |
| **Total** | **86 / 100** | Code-quality score only; does not replace project model/technical/UX gates. |

Verdict: Fix the dead code/shared definitions/navigation first; extend the isolated scale evidence before claiming season-capacity completeness. Keep frozen files unchanged unless a specifically authorized protocol revision is undertaken.

Lean: approximately 36 lines and one repeated long team map can go; 0 dependency additions needed. No existing directories or files need moving.

Not checked: live publication, current hosting/billing state, browser rendering/accessibility, retraining, full final-checkpoint workload, all historical review reports, and a full configured-cadence hosted transaction. No production capacity, model-quality or 2027 outcome guarantee is made.
