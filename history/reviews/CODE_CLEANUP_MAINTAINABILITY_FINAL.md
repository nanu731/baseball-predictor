# Independent maintainability re-review

What this change does: It makes the supported local preview serve the real validated public export, removes unreachable legacy publishing code and duplicate schedule rules, and supplies current setup/navigation guidance. Historical review files move with a recorded identity manifest; frozen runtime/evidence paths stay in place.

Reviewed runtime candidate: `313276b19226775e04174e9dca40e6a00ec07d57`. Also verified the subsequent move-manifest flag correction at `94c2e29` in the shared checkout. No other code-quality reviewer's report or score was read. Initial report remains unchanged at `/private/tmp/mlb-clean-maintainability-review.md`.

## Unchanged rubric

- Correctness and trust-boundary validation: 25 points.
- Maintainability and duplication: 25 points.
- Tests, fixtures and configuration consistency: 20 points.
- Contributor navigation and workflow: 15 points.
- Error handling, operational clarity and efficiency: 15 points.

These are the same categories, weights and standards written before initial implementation inspection. Assumed load remains one private serialized writer, static visitors, and local contributors. This is not a new scientific-model or UX gate.

## Findings resolved

1. **Current local preview now includes retained evidence.** `dev_app.mjs` invokes `build_static.py` and serves only the newly created public temporary directory on loopback. There is no second evidence serializer. The independent HTTP regression checked the actual ledger event IDs, recorded-count summary, per-date archives and exported browser bytes; private Git/source/data paths returned 404. Normal shutdown removed the temporary export.
2. **Unreachable dynamic publishing machinery is gone.** The legacy bundle inspection and publication refusal remain; dead credential handling, account constants and upload code are removed. The updated refusal regression passes.
3. **The legacy handler shares the existing calendar/team implementation.** `worker.mjs` imports/re-exports `static_schedule.mjs` definitions, preserving compatibility while removing the duplicate rules. Existing date/schedule regressions pass.
4. **Current contributor workflow is discoverable.** README now provides runtimes, environment setup, complete checks, supported preview, private-input limitations and operational entry points. CODEBASE maps tasks to implementation/tests, distinguishes frozen evidence from generated output, and labels historical browser tests and legacy tooling honestly. Checked local navigation links resolve. No additional source-directory restructure is needed.
5. **Debt is explicit without changing frozen behavior.** CODEBASE provides concrete revisit triggers for both original shortcut markers while preserving the original source comments and experiment policy.

## Remaining small improvement

1. **Persist the preview's launch-failure cleanup check** (`test_dev_preview.py`, `dev_app.mjs:20-37`).
   - What this is: The new preview wrapper handles interpreter launch failure and removes its temporary output.
   - Problem: The committed tests cover successful serving/shutdown and invalid port input, but not a failed interpreter spawn after the temporary directory is created. I exercised that branch independently with a nonexistent `MLB_PYTHON`; it correctly returned a nonzero status, printed an explicit failure and left no preview directory. This is a regression-coverage gap, not a demonstrated runtime defect.
   - Fix: Add that small isolated missing-interpreter case to the existing preview tests, using a private temporary `TMPDIR` and asserting nonzero exit, readable error and no `mlb-preview-*` residue. No new helper, dependency or runtime option is needed.
   - If skipped: A later change could weaken failure cleanup without the normal committed suite detecting it. This does not block shipping the checked candidate.

## Independent validation

- `node --test test_app.mjs test_static_schedule.mjs test_audit_schedule.mjs test_public_contract.mjs test_publication_verification.cjs`: all five entry points passed.
- `.venv/bin/python -m unittest test_dev_preview test_build_static test_benchmark_season -q`: 11 tests passed in 4.214 seconds with permission to bind a temporary loopback test server.
- An initial restricted run of the preview regression failed specifically with operating-system `PermissionError` on socket bind. The permitted rerun above resolved that environmental restriction; it is not hidden or counted as an application failure.
- Independent missing-interpreter failure check passed, including temporary export cleanup.
- Independently checked all 47 manifest source hashes against their baseline Git bytes, destination hashes against current files, and changed/link-edit flags against actual byte equality.
- Independently checked README, CODEBASE, STATIC_DEPLOYMENT and historical index Markdown navigation targets; no missing local targets found.
- Root reported the complete 152-test Python suite passed in 26.45 seconds. I did not duplicate that full run; the initial independent 149-test baseline and this independent focused rerun cover the original and newly changed paths.
- Read the repeated-refresh benchmark implementation and its new test. The fixture preserves earlier witness prefixes and forecast bytes, labels compressed timestamps as synthetic volume stress, and uses the actual collection selector and validators. I did not independently run the full 160-day measurement or use its still-running result to raise this score.

## Score

| Original category | Initial | Re-review | Evidence |
| --- | ---: | ---: | --- |
| Correctness and trust-boundary validation | 22/25 | 25/25 | Demonstrated local parity defect fixed; real export and private-path HTTP checks pass. |
| Maintainability and duplication | 21/25 | 25/25 | Dead publishing block removed; schedule rules shared; current and historical entry points clearly distinguished. |
| Tests, fixtures and configuration consistency | 18/20 | 19/20 | Focused real-preview regression closes the original gap; one launch-failure branch remains checked manually rather than in the committed suite. |
| Contributor navigation and workflow | 10/15 | 15/15 | Current setup/check/preview guidance and source map are complete for this repository's retained-input constraints; links and move manifest verified. |
| Error handling, operational clarity and efficiency | 14/15 | 15/15 | Normal and failed-start cleanup independently verified; failures explicit, no new dependencies, deliberate limits and synthetic benchmark scope clearly recorded. |
| **Total** | **85/100** | **99/100** | Earned within the unchanged code-quality rubric; does not replace model/technical or final UX assessments. |

Verdict: Ship this cleanup candidate. The remaining point is a small regression-test opportunity, not a runtime blocker.

Not checked: live deployment, browser interaction, fresh dependency installation, full 160-day benchmark timing, or future 2027 operation. The local server deliberately does not emulate production headers/cache behavior; that limitation is documented. No project edits, publication or operational-state changes were made by this reviewer.

## Verification addendum — 7d3e5fb

The preceding 99/100 assessment is preserved unchanged. I independently inspected the added `test_missing_interpreter_reports_failure_and_removes_temporary_export` regression. It runs the actual preview with a nonexistent interpreter inside its own temporary directory, bounds execution to ten seconds, and verifies a nonzero exit, readable failure and an empty temporary directory after cleanup. This implements the sole remaining request without changing runtime behavior or adding dependencies.

Independent check: `.venv/bin/python -m unittest test_dev_preview.PreviewTests.test_missing_interpreter_reports_failure_and_removes_temporary_export -q` passed one test in 0.030 seconds. My first invocation used an incorrect test-method name and failed during test lookup; the corrected invocation above exercised the added test successfully. No full-suite/browser/benchmark run was repeated.

Under the original unchanged rubric, **Tests, fixtures and configuration consistency rises from 19/20 to 20/20** because its identified regression-coverage gap is now closed. Other categories remain 25/25, 25/25, 15/15 and 15/15. **Final earned code-quality score: 100/100 for this reviewed cleanup scope.** There are no remaining actionable findings from this review. This does not assert perfection outside the inspected scope or satisfy the separate scientific-model, deployment or UX gates.

Verdict: Ship the checked cleanup. All earlier verification limits remain applicable; live service, browser interaction and full-season timing were not reassessed. No project file was changed by this reviewer.
