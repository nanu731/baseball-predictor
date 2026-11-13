# Independent architecture and discoverability re-review

Candidate: `313276b19226775e04174e9dca40e6a00ec07d57` on `codex/code-cleanup`.
Baseline: `e36621f1d7529509027935fe2f86ab0d38afc037`.
Initial review and rubric remain preserved at `/private/tmp/mlb-clean-structure-review.md`.

What this change does: It provides a task-based repository map, separates dated historical reports from active guidance, and previews the actual validated static export. It removes unreachable legacy publishing code and duplicate browser-contract definitions without changing locked model/runtime sources. The benchmark also now creates schedule-derived repeated witness volume, explicitly labeled as compressed synthetic stress.

Assumed load remains a static public site and one serialized private operational writer. This is a code organization/maintainability review, not renewed model acceptance or assurance of production season capacity.

## Unchanged rubric and score

**99/100**, up from the independently recorded initial **84/100**.

| Fixed category | Weight | Earned | Reason |
| --- | ---: | ---: | --- |
| Responsibility boundaries and dependency direction | 25 | 25 | Supported preview now uses the sole public-export boundary; legacy handler/publisher roles are explicit. Existing model/collector responsibilities remain intact. |
| Discoverability and onboarding | 25 | 24 | README supplies safe environment, check and preview steps; CODEBASE maps tasks, owners, evidence and workflow; historical navigation resolves. One move-manifest flag incorrectly describes an actual link edit. |
| Simplicity and maintainability | 20 | 20 | Removed unreachable upload/credential logic; reused schedule validation and team exports. Preview uses the existing exporter and a standard-library server without introducing dependencies or a second API layer. |
| Correctness and operational safety | 20 | 20 | Preview exposes validated public files and actual archive IDs while rejecting private paths; operational publication guidance is prominent. Independently checked locked paths remain byte-identical. No regression established in inspected paths. |
| Verification and change confidence | 10 | 10 | Targeted Python checks, actual loopback preview integration, Node contracts and independent manifest/link/source-identity checks passed. Remaining validation limits are stated rather than converted into claims. |

The score follows the fixed categories and observed candidate. No points were restored for an unapproved future change, an unobserved benchmark result, model accuracy, or another reviewer's opinion. All five initial findings are resolved in the supported paths.

## Nice to have

1. **One move record falsely says no link was edited** (`history/reviews/CODE_CLEANUP_MOVES.json`, entry whose `from` is `AUDIT_ROUND_3.md`).
   - **What this is:** The manifest records original/current report hashes and whether navigation links changed during the approved move.
   - **Problem:** This entry has different original/current hashes but `link_edits: false`; the historical report's link to the root-retained data review was changed. The hashes themselves both match the actual files.
   - **Fix:** Set this entry's `link_edits` to `true`; no report, model or runtime bytes need changing.
   - **If we skip it:** The relocation audit remains reproducible, but its machine-readable summary misdescribes this one edit.

No must-fix issue was established in this re-review. Fixing the flag removes the remaining observed deduction; do not interpret that statement as a blanket guarantee beyond the inspected scope.

## Evidence checked independently

- Read the candidate changes to `dev_app.mjs`, `deploy_app.py`, `worker.mjs`, `test_build_static.py`, `test_dev_preview.py`, `benchmark_season.py`, `test_benchmark_season.py`, and the benchmark fixture contract.
- Read README, CODEBASE, current deployment guidance and the historical navigation index. Did not read the other cleanup reviewers' reports or scores.
- Verified all **47** relocation records: original bytes match baseline hashes and current bytes match current hashes. Checked local Markdown destinations in the four navigation documents; all resolve.
- Verified **27** prospective-lock-listed paths, including the lock itself, byte-for-byte against baseline. Also inspected the diff inventory; no model artifacts, prediction ledgers or held-out results changed. This reviewer independently checked those 27 paths rather than simply repeating a claimed 36-path count.
- Ran `.venv/bin/python -m unittest test_dev_preview test_benchmark_season test_build_static test_validate_public_inputs -q`. The initial restricted run passed all checks except the preview integration, which could not bind a loopback port (`PermissionError: Operation not permitted`). Reran `test_dev_preview` with the required local permission: **both tests passed**. Thus all **14 targeted tests** passed across the two runs; the first environment restriction is not concealed as a clean first-run pass.
- Ran the unchanged five-file Node test command documented in README: **all five scripts passed**.
- The preview test fetches real exported archive/model/date files, compares retained event IDs, checks private source/data paths return 404, and verifies temporary export cleanup after termination.
- The new benchmark test verifies expected configured attempts, valid refresh witnesses, retained forecast bytes and original witness-ledger prefixes. Its compressed refresh timestamps are clearly documented; it is not a full chronological operator simulation.

## File organization conclusion

The chosen layout is proportionate: active source stays at its evidence-bound paths; 47 dated reports move under a single history directory with provenance hashes; the task map supplies the conceptual grouping. Keeping `AUDIT_R3_DATA.md` at root avoids changing a link in a frozen decision. No further directory migration is needed for this task.

Verdict: Ship the cleanup candidate after correcting the small manifest flag; no deployment or model-gate advancement is implied.
Not checked: Full Python suite during this re-review, browser rendering, live provider/billing state, actual scheduled operation, retraining, or completed 160-day stress result. The preview intentionally does not emulate Cloudflare headers/caching; season capacity remains a separately measured limitation.

## Verified metadata-only follow-up

Reviewed `94c2e299d9e67d02ef5c5f3c69b2479aa9ab6cef`: its sole change sets the reported `AUDIT_ROUND_3.md` manifest flag to `true`. I independently checked the flag and the one-line diff. The remaining finding above is resolved; executable code remains the tested `313276b` candidate.

Final earned rubric score for **94c2e29: 100/100** (25 + 25 + 20 + 20 + 10). The 99-point assessment of 313276b is retained above rather than rewritten. All deductions in this review's fixed rubric now have concrete verified remedies. This means no unresolved finding in this architecture/discoverability review; it is not proof that the repository is bug-free or that the model/operational gates are satisfied. The untested scopes listed above remain untested by this reviewer.

Final verdict: Ship this cleanup within its reviewed scope. No additional reorganization or abstraction is warranted.
