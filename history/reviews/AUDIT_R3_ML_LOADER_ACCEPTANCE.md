# R3 ML — targeted loader repair acceptance, prepublication

**Local loader repair and proposed lock content: accepted on the inspected immutable pins. Actual publication, full-transaction acceptance and operational resumption on the repair remain pending. No regrade.** This is the same retained ML reviewer; prior reports and scores remain historical records. This report accepts a specific implementation repair, not future effectiveness or full-season reliability.

## Exact identity

- Loader/test source: `71a3762e85714443b5b78876a203f797ebf31f96`.
- Appended repair decision: `f20c9a28330a34a2bd3a1134a166e69eaba906ac`.
- Lock commit tested: `3a65bcd73e0dda59adff72d851bcf4d9c68d9f9e`.
- New lock SHA-256, independently computed: `095d2ae696a932c248b93131b1aa151ef3bb817f8da93befcc20682b10d6a107`.
- Lock source: `71a3762e85714443b5b78876a203f797ebf31f96`; actual recorded time in the lock: `2026-11-13T04:15:09.178049+00:00`.
- Immediate predecessor: published lock `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`, retrieved from `0a328338f565166ab34c21e3aab5183605750002`.
- Isolated detached test checkout: `/private/tmp/ml-r3-loader-acceptance`, at the lock commit above. The user's repository was read-only.

## Accepted repair behavior

I reviewed the exact loader commit: one runtime file and two test files changed. `capture_forecasts.load_artifact` now requires the paired history/source overrides, validates a full immutable commit, runs history queries in that repository, pins the artifact-history query to the specified source and compares extracted bytes with that source's artifact. It retains the artifact's own last relevant commit as `artifact_git_commit`, rather than substituting the source/export commit. Without overrides, the previous checkout behavior is retained.

This corrects the diagnosed failure: nonempty T1 archive validation can resolve P0 lineage from an extracted source tree with no `.git`. Invalid immutable context and artifact mismatch fail instead of falling back to current HEAD. No feature, probability, training, preprocessing or eligibility logic changed. The patch neither weakens the committed-byte comparison nor fabricates an artifact identity.

The appended decision accurately records the newly discovered failure and pending status, explicitly requires superseding the immediately published `713d...` revision, and preserves the original anchor. I did not follow its link to another repair report or rely on another reviewer's conclusions.

## Independently executed checks

Using the approved existing Python environment, I ran exactly:

`python -m unittest test_capture_forecasts.CaptureTests test_shadow_export.ImmutableShadowExportTests test_prospective_endpoint.LockSupersessionTests -v`

**22 tests passed in 21.390 seconds.** This was targeted testing, not a full-suite or full-transaction benchmark.

The new real-Git loader regression creates separate history and snapshot directories, records the original artifact, records a later source commit, then advances HEAD with a changed artifact. Loading the old snapshot using the old source succeeds and returns the original artifact commit, distinct from the source commit. Replacing its bytes with the later artifact is rejected. Missing one override, `HEAD`, an invalid-length identifier, a nonexistent commit and a history directory without Git are rejected. Expected negative-case Git errors appeared in the test output; they were asserted failures, not a failed test run.

The nonempty regression creates a synthetic archive using real repository history, commits it, extracts it using `git archive`, verifies no `.git` exists, and runs the real `build_static.build` with external history/source context. It exports **16 valid T1 records** and checks each paired P0 artifact commit against source-pinned history. The underlying forecast/witness validators run; the P0 loader and Git commands are not mocked. Synthetic clocks and cached fixture inputs are explicitly substituted. The fixture reports 91 base prior-date witnesses; none of its synthetic records or receipts were sent to the live service.

This regression closes the previously unexercised nonempty extracted-build path. It invokes the actual static builder after real extraction; it does **not** itself exercise the entire Node publication wrapper, external publication, remote pushes or full operator transaction. Those remain assigned to the transaction owner. I did not duplicate that benchmark or claim these 22 tests completed it.

The lock supersession tests use real Git history and cover three-lock lineage, original-anchor retention, current revision's own receipt, missing/invalid prior publication, silent-anchor-reset rejection, canonical historical lock bytes and rejection of changed model bytes.

For the fixture only, I copied `data/preseason_team_totals.csv` and `data/preseason_manifest.json` from immutable scored source `0a328...` into the ignored data directory of the isolated checkout, because the MAIN source excludes private inputs. Their SHA-256 values were respectively `382d874f5eea1af584832ffc3c71bd2ecffab35edbe20f3b63c9225147e19f43` and `00fa65a8ab5af839b621ce014e8953b5fc3bb26ab41c245e7ed4c1ae42892098`. This was test-input restoration, not a model/source change or publication. Dependencies were not installed.

## Model and protocol invariance

I checked all **26 lock bindings** against their committed bytes at `71a376...` and the detached lock checkout. Every binding matched. Relative to the previously scored release `0a328...`, the only changed bound paths are:

- `capture_forecasts.py`: immutable history lookup repair.
- `CORRECTION_DISCOVERY_DECISION.md`: appended repair/lineage decision.

The other 24 bound files are byte-identical, including both deployed model artifacts, all three training/scoring scripts, endpoint and policy, evaluator, robustness implementation, expected schedule, shadow validator, publication membership, operator, workflow and publication verification. I inspected the complete diff across the relevant loader, training, endpoint, evaluator and eligibility paths; only the declared loader block changes there.

An additional **15 protected evidence files** are byte-identical to the scored release: `MODEL_PLAN.md`, `MODEL_PRESEASON_PLAN.md`, `model_selection.json`, `preseason_selection.json`, `model_artifact.json`, `model_metrics.json`, `preseason_metrics.json`, `holdout_predictions.csv`, `holdout_predictions.json`, `preseason_holdout_predictions.json`, `PRECISION_STUDY_PLAN.md`, `PRECISION_STUDY_REPORT.md`, `precision_study.json`, `assess_precision.py` and `test_assess_precision.py`.

Consequently this repair does not change model selection, historical test results, primary sample, cohort order, loss thresholds, uncertainty rule, coverage population or cutoff. A repeated full model fit or precision study is unnecessary for this narrow repair. Broader support/documentation changes since the old scored release are not represented as globally byte-identical or comprehensively re-reviewed here.

## Actual new-lock content check

At `2026-11-13T04:18:33.420070+00:00`, I invoked the real `_lock_chain`, `validate_lock_content` and `load_lock` on the isolated candidate using retained real Git/receipt evidence.

`validate_lock_content` succeeded and returned source `71a376...`. The chain was:

| Lock | Retained qualifying receipt |
|---|---|
| New `095d2ae6...` | **None; unpublished** |
| Published `713d260e...` | `2026-11-13T03:06:28.998Z` |
| Original `59fadc23...` | `2026-11-13T01:24:39.545Z` |

`load_lock` then raised the expected `LockNotPublished`: “No pre-2027 receipt binds these exact committed lock bytes.” That is correct fail-closed behavior. It demonstrates that local content acceptance has not been misrepresented as public availability. The original integrity anchor remains recoverable and is not replaced by the new recording time. The abandoned unpublished draft is not inserted as a published ancestor.

## Remaining acceptance conditions

1. **Full transaction: pending.** Retain the original failed smoke and provide the actual corrected nonempty transaction result with immutable pin, stage outcomes and honest test-double/timing scope. Passing this focused builder regression alone is not full-operation acceptance.
2. **New-lock publication: pending.** Obtain a genuine exact-byte receipt for the new lock and corrected release, with `recorded_at <= verified_at < 2027-01-01T00:00:00Z`. Existing receipts authorize their old bytes only. Do not backdate, overwrite records or publish synthetic fixtures.
3. **Final release verification: pending.** Independently match final source/export/live hashes, validate the new receipt and three-lock lineage, and confirm the original `59f...` anchor and original receipt time remain unchanged. Confirm actual forecast/evidence counts and insufficient-evidence status; do not infer effectiveness from a repaired export.
4. **Operational resumption/regrade: not performed.** The concrete loader defect is locally corrected, but this prepublication report does not authorize running the repaired code under the old lock or claim that it is live. A final published candidate is required for the requested regrade. Existing $0/no-paid-fallback and honest unavailable/missed-record conditions remain in force.

No new numerical or provenance defect was found in the inspected patch. The regression's tar-extraction deprecation warnings concern future Python default behavior in synthetic test setup; they did not affect these results and are not evidence of a new production defect.

I retained prior review context and incidental numerical exposures previously disclosed. No other reviewers' reports/grades, aggregate assessments, project chats or agents were consulted. No new library/API claim needed refreshed documentation; this review concerns local control flow, real Git provenance and executed regressions. I made no runtime edit to the user repository, no fit, no publication, no activation and no scoring change.
