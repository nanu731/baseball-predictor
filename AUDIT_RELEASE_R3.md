# Third-round pinned release verification

Independent coordinating-auditor checks on November 12, 2026 (America/New_York; publication timestamps below use UTC). This is release-entry evidence, not a review score or acceptance decision.

## Exact evidence boundary

- Reviewed source: `d76716fca7a7b529d4f44561808c2213d3090875`.
- Separate receipt/evidence commit: `d99dc023e9d23fc264f0993c4db51a9fb6b0c9fe`.
- Manifest: `R3_RELEASE_MANIFEST.json`, recorded on the coordinating branch in `7371f17`; it is not a file in the separate receipt commit.
- Site: https://mlbpredictions.happybuddha1008.workers.dev/ . Recorded deployment `2c9afca1-592c-4363-a37a-ec0e1409d12b`, version `99ee3ab8-bb7a-4f46-84f7-9e93ca46a4cb`.
- Actual publication observation: `2026-11-13T01:29:09.458Z`; exact publication time remains unknown. The receipt records provider deployment creation separately.
- Isolated source archive: `/private/tmp/mlb-audit-r3-d76716f`; successful export: `/private/tmp/mlb-audit-r3-public-final`; detached test checkout: `/private/tmp/mlb-audit-r3-tests`.

## Independently reproduced

The source export requires immutable Git history for lock and shadow lineage validation. An initial archive-only attempt failed without history, and a subsequent attempt failed with history but without the required source identity. Supplying both `MLB_HISTORY_REPOSITORY` and `MLB_SOURCE_COMMIT` produced a successful export. Each attempt used a new empty output folder; no release files were changed.

All 19 exported files match the manifest exactly, including `_headers`. Browser requests independently returned HTTP 200 and matching SHA-256 bytes for all 18 public assets. Every response contained the exact required Content-Security-Policy, X-Content-Type-Options, Referrer-Policy and Permissions-Policy values; API responses additionally contained `Cache-Control: no-cache`. This establishes observed source/live identity, not future availability.

The actual protocol lock SHA-256 is `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`. All 25 bound file hashes independently match its recorded source `53329a24c704058e79ce3de0e17aaf03399ce9d3`. The lock is among the byte-matched live assets. Its governance and statistical adequacy remain subjects of independent review.

## Exact pinned test results

The five JavaScript test scripts passed: `test_app.mjs`, `test_static_schedule.mjs`, `test_public_contract.mjs`, `test_audit_schedule.mjs` and `test_publication_verification.cjs`.

An initial Python test run against the history-free archive returned eight history-related errors; this was not treated as a runtime defect. A fresh detached Git checkout of the exact source then ran all **126 Python tests: 124 passed and two failed**:

1. `test_build_static.StaticExportTest.test_export_is_static_and_has_real_both_model_results` has an expected export file set that omits the actual `api/prospective-lock.json` addition.
2. `test_shadow_export.EmptyShadowExportTests.test_clean_static_export_after_empty_validation_uses_system_python` asserts the archived operational source contains no `data` directory, but the selected operational commit includes one.

These are reproducible acceptance-test failures on the reviewed release. They do not by themselves show incorrect public probabilities, but the earlier all-tests-pass claim cannot be transferred to this exact pin. Audit made no test edits. Synthetic conflict tests intentionally exercise rejected pushes to temporary local repositories; those logs are not production failures.

## Independently read hosted execution evidence

The GitHub connector returned successful job conclusions for all three runs below. Audit read the job logs, distinguished the actual operator step from unit-test messages, and retained only relevant non-secret observations in this report.

- [Final publication](https://github.com/nanu731/baseball-predictor/actions/runs/43345153775), job `131622652146`: actual verification logged at `01:29:09.4593012Z`, reporting 18 verified assets and receipt time `01:29:09.458Z`; at `01:29:11.7651572Z`, the operator reported publication verified and persisted for the exact reviewed source.
- [Fresh-runner retained-intent rehearsal](https://github.com/nanu731/baseball-predictor/actions/runs/43344286510), job `131619745131`: actual operator step logged receipt observations at `01:22:05.079Z` and `01:22:23.458Z`, followed by publication verified and persisted. This supports the reported staged recovery exercise, not an actual production outage or a full season of reliable operation.
- [Outside-window refusal](https://github.com/nanu731/baseball-predictor/actions/runs/43345309794), job `131623180194`: the actual operator step logged `outside_operating_window` and `durable_state_changed:false` at `01:30:06.9469282Z`. An earlier identical message belongs to unit tests and was not counted as actual operation.

Audit did not independently reopen account billing settings or credential permissions, invoke a workflow, force a real outage, exhaust a quota or publish anything. Reported account configuration remains attributed to the operating evidence. No actual 2027 collection history or prospective performance is established by these checks.

## Independent review sequence

Three fresh agents began after the source/live entry check: `review_baseball_r3`, `review_statistics_r3` and `review_ml_r3`. Each supplied its own weighted rubric before inspecting the release. Two additional fresh agents will cover data/live inference and technical release as slots become available. Prompts contain neither earlier grades nor the desired numerical threshold, and do not supply another reviewer's findings.

All five assess the same source and public evidence. Reports and their numerical conclusions will be preserved without negotiation. Source/live identity will be checked again after review completion; no runtime, model or publication changes are authorized to audit.

## Completed-round recheck

After all five reviews completed, at `2026-11-13T01:54:52.773Z`, the coordinator again fetched all 18 served assets. Every response was HTTP 200 with matching source-manifest bytes and exact required security headers; all API cache headers matched. No live drift was observed. The full result, acceptance checks and incidental score-exposure limitation are preserved in `AUDIT_ROUND_3.md`. All five reports are byte-identical to their reviewer-authored originals; earlier reports and frozen original model evidence remain unchanged.
