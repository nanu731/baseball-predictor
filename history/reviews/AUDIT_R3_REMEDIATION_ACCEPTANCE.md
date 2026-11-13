# R3 remediation — focused acceptance, unpublished candidate

Checked November 12, 2026, America/New_York. **Original R3 scores and mean remain unchanged: 78, 85, 90, 81, 86; mean 84.0/100.** This is a focused acceptance addendum, not a rescore, new full review, release approval or UX-gate authorization.

## Fixed scope

- MAIN candidate: `8c0629b422073ccd6710d3d8627b8c6bad443b1e`, isolated detached checkout `/private/tmp/mlb-audit-r3-fixes-main`.
- OPERATIONS candidate: `a6092fffa5024cd90b7e8d34271036e877b4330e`, isolated detached checkout `/private/tmp/mlb-audit-r3-fixes-ops`.
- Candidate lock SHA-256: `90a572acda001ca8f1df8b1d01bf09cddd362e53d6d5f2c924ccc0a8c87ac33a`, binding 26 files from `24ed905ade55b7cc9cf243620eb11b161b8803fb`; **unpublished**.
- The coordinator reports the original `d76716f` release remains live and automation is paused. Those external configuration/publication claims were not independently rechecked during this code-focused addendum. The candidate must not inherit the old release's acceptance or receipt.

Three retained reviewers applied their original criteria to assigned fixes without changing rubrics or grades. Their full addenda are preserved unchanged: [Data](AUDIT_R3_DATA_ACCEPTANCE.md), [ML](AUDIT_R3_ML_ACCEPTANCE.md), [Technical release](AUDIT_R3_RELEASE_ACCEPTANCE.md). The technical reviewer also checked the P0 evidence-default fix. No new reviewer or numerical assessment was commissioned.

## Acceptance status

| Remediation | Disposition | Evidence / remaining requirement |
| --- | --- | --- |
| Unknown franchise rejection | **Accepted in code** | Collector normalizes only approved aliases and checks canonical membership; shared training boundary rejects malformed/noncanonical IDs. Eleven real historical archives reparse to the byte-identical frozen CSV. |
| Correction discovery and reconciliation | **Implementation accepted; release pending** | Bounded deterministic rotation includes older complete dates; controlled older-date correction preserves issued forecasts. Real temporary-Git tests verify actual reconciliation selection and prevent a later incomplete capture from being hidden by an older acknowledgment. Revised lock publication is still required. |
| Regression fixtures and complete release checks | **Accepted on both pins** | The two R3 failures are repaired without removing privacy/allowlist checks. Coordinator independently ran all 147 Python tests and five JavaScript scripts successfully on each exact pin. |
| P0 evidence/replay defaults and observed operation labels | **Accepted in candidate** | Technical reviewer verified local export/browser defaults, matching downloads, private-field filtering and no-attempt/partial/observed/unavailable statuses. Configuration is not represented as healthy or activated service. |
| Secondary development precision study | **Accepted as diagnostic response** | Retained ML reviewer reproduced both development designs and all twelve full simulation scenarios exactly. Adverse results remain visible. Actual future interval precision and effectiveness are not established. |
| Lock documentation and supersession | **Accepted locally; public acceptance pending** | Actual 26-file candidate bindings/lineage validate; original anchor `2026-11-13T01:24:39.545Z` remains intact. Primary numerical functions/policy/models/evaluation evidence remain unchanged. `load_lock` correctly rejects the candidate without its own timely receipt. |
| Complete season-scale operating envelope | **Not accepted** | Current benchmark measures one export and partial evaluation; production performs three independent export rebuilds plus reconciliation and further evaluation. New revision and complete measurement required. |
| Candidate publication and live identity | **Pending** | No candidate publication or activation was performed by audit. Require final immutable source, exact export, provider/receipt evidence and independently matching live bytes. |

## Material runtime measurement gap

The new nonempty fixture is meaningful: it exercises actual validators rather than mocking them. However, `benchmark_season.py:247–283` measures capture, `evaluate_root` and one export, then labels their sum `transaction_compute_seconds` and projects runner minutes from it.

The production sequence instead builds the same immutable source for the initial intent (`operate.py:443`), rebuilds it in `finish_publication` (`operate.py:376`), and rebuilds independently in the publication verifier (`verify_publication.cjs:20`). It also performs reconciliation through `evaluate_current` and additional post-receipt work. The coordinator independently read these paths and corroborated the retained reviewer's finding. The partial benchmark cannot establish the complete production compute/time envelope, even if it passes.

The earlier local standalone validation completed 2,423 forecasts in approximately 322.4 seconds at approximately 303 MB peak process RSS. Its older diagnostic subsequently timed out at a total 420 seconds while performing an additional export/validation. This is **not** a measured full production or hosted timeout; multiplying that local duration is an extrapolation, not an observed hosted result. Preserve the unsuccessful diagnostic and distinguish it from the current benchmark.

The coordinator has assigned a new runtime revision preserving integrity checks and the independent source rebuilds. No replacement commit was supplied for this addendum, so moving HEAD was not substituted into the reviewed candidate.

**Acceptance still required:** on the replacement exact pin, measure the complete non-network production sequence with all independent rebuilds, reconciliation/evaluation passes and realistic retained private history. Report elapsed time, peak memory, bytes, all excluded operations and honest scheduled-runner-minute projections. Exercise bounded failure and retained intent. Preserve the ten-minute and $0 constraints, or explicitly review a justified alternative. No synthetic forecast or receipt may become actual public history.

## Hosted check status and independently executed checks

[Hosted check 43353544112](https://github.com/nanu731/baseball-predictor/actions/runs/43353544112), job `131650052806`, independently reports the complete release-candidate check step successful. The season benchmark remained in progress at the last read before `2026-11-13T02:45:39Z`; its final operator step was pending. This report claims no final hosted benchmark duration, pass or failure. The retained technical addendum likewise states its observation limit. A later result must be recorded separately, with its actual source identity and measurement scope.

Coordinator checks on **each** detached pin: `python -m unittest discover -q` passed all **147 tests** (approximately 27 seconds per concurrent run); the five Node test scripts all passed. Expected synthetic push-rejection logs came from temporary local conflict tests, not production. Existing tar-extraction deprecation warnings remain warnings, not test failures.

The coordinator also confirmed the actual candidate lock hash matches in both trees, each contains nine receipt rows, all eleven original evaluation artifacts still match `76963ac`, and all five original R3 reports plus their aggregate still match `aa26ac2`. Row counts are not a new certification of every receipt. The retained reviewers' addenda document their own executed checks separately; they do not claim the coordinator's full-suite runs as their own.

## Remaining boundaries and next evidence

The precision study uses previously selected development information and preserves unfavorable conditional results. It does not validate nominal 95% interval coverage on actual future MLB outcomes. The original limitations concerning future usefulness, timely coverage, historical observation fidelity and sustainable free operation remain open.

After runtime remediation, supply the replacement source pins and the complete benchmark evidence for a focused continuation. Any changed bound runtime requires a valid corresponding lock revision and its own actual pre-deadline publication receipt, retaining the original integrity anchor. Do not reuse this candidate's local lock acceptance for changed bytes.

Audit changed reports only. No implementation edits, model refits, production writes, publication, automation activation, rescoring or UX review occurred. Direct outbound chat routing remains unavailable under the earlier approval restriction; the coordinator can read these local reports. Unverified matters include final hosted timing, future deployment identity, billing settings and all actual 2027 performance/coverage.

## Supplemental local reconciliation measurement

The operating coordinator supplied `/private/tmp/mlb-reconciliation-scale-result-v3.json`, SHA-256 `f01fb247680022829923c8c3b11abc51199ffbb4ceebafdf15cb143f13522226`. Audit read the saved result and independently checked that the fixture's `operate.py` is byte-identical to the reviewed OPERATIONS candidate; its SHA-256 is `c6fc3efc9993e99837572f26fdfd54a87e48edc04a376cee6c2a28c9d3d2c40e`. Fixture Git HEAD is `103957d53ef211d7b9fbfd240b2990cbea42ccaa` at `/private/tmp/mlb-reconciliation-scale-20261113`.

The producer's measured **single local `write_reconciliation` call** took **1.534826541 seconds**, with **279,216,128 bytes peak RSS**, using 2,423 T1 records, 250 prior-date witnesses and 269 resulting date rows. The saved report explicitly says synthetic-only, two-snapshot local Git reconciliation, and `status: incomplete`. The coordinator identifies the acknowledgment/calendar lineage as synthetic and reports correcting fixture-clock and missing legacy-calendar-cache errors in earlier probes. Audit did not independently rerun this timing or reconstruct those earlier probes.

This narrows the cost evidence for one helper; it does not measure both normal-publication reconciliation calls, the three independent export rebuilds, remote pushes/network operations or checkpoint bootstrap. Summing or doubling component measurements is an estimate, not an observed full transaction. F2 remains unaccepted pending the replacement pin and complete measured sequence. No remote acknowledgment, actual future coverage, performance, grade change or publication acceptance follows from this supplement.

## Final hosted baseline result — failed, no publication

The coordinator independently retrieved the completed GitHub job summary and decoded job logs for run `43353544112`, job `131650052806`. Its actual benchmark identifies source **`a6092fffa5024cd90b7e8d34271036e877b4330e`**. The complete release-candidate step succeeded; the season benchmark failed; the subsequent capture/publication operator step was skipped. No publication is inferred or claimed.

| Observed hosted baseline stage | Result |
| --- | --- |
| Python release tests | 147 passed in 15.059 seconds; Node checks also passed |
| Synthetic fixture preparation | 61.359816979 seconds |
| Capture | Passed, 2.469896718 seconds wall time |
| Partial evaluation | Passed, 4.574742027 seconds wall time |
| Single export | Timed out after 412.981269961 seconds within the shared remaining budget |
| Total timed benchmark | 420.027546573 seconds; exit code 1 |
| Synthetic pending intent | Retained (`true`) |

The failed export therefore has no measured completion duration. This is now an observed **hosted partial-pipeline timeout**, distinct from the earlier duplicated local diagnostic. It does not measure the complete production transaction or prove the exact duration at which the export would finish. It strengthens the runtime blocker; it does not weaken the requirement to include all three production rebuilds and reconciliation in subsequent measurement.

The supplied local log `/private/tmp/mlb-hosted-baseline-43353544112.log` was read and hashed: `41e3a9a924dbf7bb9807f222953881f12aad9c064929092768d7b293b6efd486`. Independently fetched GitHub logs corroborate the source, stage timings, timeout and retained intent. Subsequent optimization `809b543` and benchmark revision `c10a520` were reported by the coordinator but are **not assessed by this acceptance record**. F2 and replacement-lock/publication acceptance remain pending a new fixed candidate and complete evidence. Original grades are unchanged.
