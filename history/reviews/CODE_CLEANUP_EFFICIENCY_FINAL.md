# Independent efficiency and maintainability re-review

What this change does: The cleanup removes an unreachable publisher body, shares existing schedule definitions, makes the local preview serve the actual validated static export, and improves navigation while retaining historical evidence. The synthetic benchmark now exercises scheduled refresh-witness volume without changing forecast runtime or claiming a production speedup.

Reviewed candidate: `2b536bcf287f7fe5c53f0f9934f0080de1551872`, plus the test-only addition `7d3e5fb21ee239a62ba757ffd3cc913d38d7a2b8`. Original baseline: `e36621f1d7529509027935fe2f86ab0d38afc037`. Original review is preserved at `/private/tmp/mlb-clean-efficiency-review.md`; no other reviewers' reports or scores were read. No project files edited by this reviewer.

## Unchanged rubric

This is the original rubric established before implementation inspection. Intended load remains one serialized scheduled writer, ordinary static-site readers and approximately 2,430 MLB games per season; measurements account for the configured collection cadence rather than games alone.

| Criterion | Weight | Full-credit evidence |
|---|---:|---|
| Correctness and safe data handling | 30 | Main collection → inference → publication flow preserves trustworthy probabilities, handles malformed/empty/stale data, and cannot silently publish partial or mismatched data. |
| Efficiency at expected MLB load | 25 | No demonstrated avoidable high-cost repeated work, memory growth, or scaling failure; benchmarks measure relevant real paths and make limits clear. |
| Lean, maintainable implementation | 20 | Existing helpers reused, cohesive responsibilities, minimal duplicated business rules and speculative code; changes can be scoped without fragile coordination. |
| Verification and reproducibility | 15 | Meaningful tests cover operational branches and data boundaries; checks reproduce locally and preserve frozen evaluation evidence. |
| Navigation and operational clarity | 10 | Entrypoints, commands, ownership, archived evidence and current outputs are discoverable and unambiguous. |

## Resolved original findings

1. **Repeated-refresh benchmark coverage:** Resolved as a verification finding. `add_refresh_witnesses` derives visit volume using the existing `operate.collection_dates` selector and configured attempt times. It preserves existing witness bytes as a prefix and original forecast bytes; new refresh witnesses use actual archived synthetic source bodies. The compressed timestamps and excluded workloads are disclosed. The actual completed larger-fixture measurement supplies evidence; this is not just a documentation promise.
2. **Unreachable legacy publication body:** Removed with its unused imports/constants. The refusal to publish and inspection-only `--check` entrypoint remain. The connected guard test still checks that no HTTP publishing request occurs.
3. **Navigation:** README now provides current setup/checks/preview/operations routes. CODEBASE maps task entrypoints, matching tests, private sources, historical evidence and deliberate limits. Forty-seven historical reports were moved with a checked hash manifest; the root report referenced by frozen material remains in place. This addresses navigation without moving protected runtime.
4. **Duplicate schedule definitions:** `worker.mjs` now imports and re-exports the existing definitions from `static_schedule.mjs`, preserving caller compatibility. The legacy handler is explicitly labelled; the supported preview now builds and serves the actual public export.

## Independent verification

- Read the candidate diffs for benchmark, preview, cleanup, shared schedule exports, documentation and connected tests.
- Confirmed the retained `history/reviews/CODE_CLEANUP_BENCHMARK.json` equals the actual fixture's `benchmark_report.json`; its script hash equals the current benchmark script.
- Read and identity-checked all **5,521 witness records** and **2,423 shadow forecasts** in `/private/tmp/mlb-cleanup-refresh-season` using the repository's real ledger reader.
- Confirmed the original **250-witness prefix hash** and **2,408-forecast pre-capture hash** match the marker. Confirmed witness ledger size **11,056,060 bytes** and a retained pending publication intent.
- Independently hashed all files in the three completed export directories: **178 files are byte-identical** across the three builds.
- Confirmed all **36 protected files** are byte-identical to the original cleanup baseline: the 26 files named by the current protocol lock, plus the ten additional preserved-artifact paths named in `robustness_metrics.json`.
- Checked each of the **47 move manifest entries** against original Git bytes and current destination bytes; original/current hashes and `link_edits` flags agree. No other reviewers' report prose or grades were inspected.
- Targeted Python checks: the benchmark/build/preview group ran 11 tests; ten passed and the preview HTTP test initially failed because the restricted environment denied its loopback bind. The permitted preview rerun then passed both preview tests, including actual HTTP evidence/private-file exclusion checks and temporary-export cleanup. This was an environmental limitation, not a candidate defect.
- Independently inspected and passed the later test-only missing-interpreter regression: startup fails visibly and removes its temporary export. No runtime code changed in that follow-up.
- All **five Node test files passed** independently. The coordinator reports a complete 152-test Python pass; I did not repeat that entire suite and do not label it my own run.

## Actual benchmark interpretation

Recorded candidate source: `313276b19226775e04174e9dca40e6a00ec07d57`; later candidate changes only correct the move manifest flag and add the actual result record/documentation. The new fixture contains 756 planned attempts, 5,271 additional refresh witnesses and 5,521 witnesses in total. Preparation took 30.20 seconds separately. Capture, evaluation and three independent exports completed in **124.46 seconds** locally, under the stated 420-second measurement budget. Each export checked 2,423 forecasts; export times were 39.89, 39.81 and 39.04 seconds. Maximum reported stage process RSS was **468,074,496 bytes**.

The fixture models cadence-derived witness **volume**, with later compressed observation timestamps. It is not an exact chronological operator replay. The measurement excludes installation, Git source extraction/push, network capture/publication, operator reconciliation and final checkpoint work. It is local evidence, not hosted capacity or monthly free-budget proof. No speedup is claimed: the larger workload is now visible and bounded in this local test.

## Remaining finding / limit

1. **Repeated witness-ledger parsing remains a measured inefficiency** (`capture_shadow.py:103`, `capture_shadow.py:248`).
   - **What this is:** Archive validation already reads the witness ledger once, then state reconstruction reads/checks it again per distinct forecast state group.
   - **Problem:** My original unchanged-runtime probe counted 170 complete witness-ledger reads for 2,423 forecasts. This work is still present; the cleanup did not pretend to remove it.
   - **Fix:** No frozen-runtime edit is required by the current measured result. If a sufficiently representative scoped transaction fails the accepted time/resource budget, review a protocol-preserving change that reuses already validated witness rows within one archive-validation call, retaining standalone validation and all source, timestamp, prefix and parity checks. Its affected callers/tests are documented in the initial report.
   - **If we skip optimization now:** The extra read cost remains, but the new local volume measurement passes. Actual full hosted capacity remains unproven; do not infer that a failure already exists.

This is an explicit efficiency limit, not a newly proven correctness defect or a reason to bypass the runtime lock. The new fixture and completed result close the original missing-workload verification finding. The two deliberate source shortcut comments remain unchanged, with revisit triggers now documented in CODEBASE.

## Earned score

| Criterion | Initial | Final | Evidence for change |
|---|---:|---:|---|
| Correctness and safe data handling | 30/30 | 30/30 | No confirmed correctness regression; protected runtime unchanged, real public-only preview and its failure/cleanup checks pass. |
| Efficiency at expected MLB load | 19/25 | 22/25 | Representative witness-volume dimension now measured successfully; repeated parsing and unmeasured full hosted transaction prevent full credit. |
| Lean, maintainable implementation | 17/20 | 20/20 | Proven dead publisher body removed, existing schedule definitions reused, preview uses existing exporter and standard-library server without a new dependency. |
| Verification and reproducibility | 13/15 | 15/15 | New count-sensitive test plus actual larger-fixture evidence, source hashes, preserved prefixes, independent export equality and explicit scope limitations. |
| Navigation and operational clarity | 7/10 | 10/10 | Current entrypoints/checks/operations mapped, historical records separated with verified identity manifest, protected root-link exception explained. |
| **Total** | **86/100** | **97/100** | Same rubric and scope; no desired score used. |

Verdict: Ship this cleanup within its authorized scope. It resolves the concrete cleanup and verification findings without changing frozen forecast/evaluation behavior. This is a code-quality score, not the project model/technical or UX gate, forecast accuracy, or certification of complete production capacity.

Not checked: live publication or billing state, browser rendering/accessibility, retraining, new hosted season benchmark, or a complete final-checkpoint transaction. No additional expensive duplicate benchmark was run; actual retained evidence and identities were independently checked instead.
