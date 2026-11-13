# R3 ML focused acceptance addendum

**Original assessment preserved: 90/100. No rescoring or new full review.** The original rubric, deductions, report and limited-release recommendation remain unchanged. This addendum assesses only the requested training-boundary validation, secondary precision study, corrected lock documentation and lock supersession.

## Reviewed immutable identities

- MAIN: `8c0629b422073ccd6710d3d8627b8c6bad443b1e`, `/private/tmp/mlb-audit-r3-fixes-main`.
- OPERATIONS: `a6092fffa5024cd90b7e8d34271036e877b4330e`, `/private/tmp/mlb-audit-r3-fixes-ops`.
- Comparison release: `d76716fca7a7b529d4f44561808c2213d3090875`.
- New real, **unpublished** lock SHA-256: `90a572acda001ca8f1df8b1d01bf09cddd362e53d6d5f2c924ccc0a8c87ac33a`. Its event ID is `e31cc536e75d5c1ba07951e9e5dfd4fa61e21eec53cba50b6e602b5c483390c6`; it binds 26 files from `24ed905ade55b7cc9cf243620eb11b161b8803fb`.
- Original integrity-anchor lock SHA-256: `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`, retained earliest qualifying public receipt `2026-11-13T01:24:39.545Z`.

The scoped code and evidence files were independently compared between both new snapshots and match. The candidate is unpublished, and publication acceptance is expressly pending. The coordinator reports automation paused and the old release still live; I did not inspect external automation settings or freshly verify live bytes during this focused review.

## Acceptance decisions

| Requested item | Status | Basis and remaining limit |
|---|---|---|
| Canonical franchise validation at the training/game boundary | **Accepted** | Shared `validate_data` rejects unknown/noncanonical home or away keys before feature-state creation. Valid-data calculations and frozen outputs are unchanged. |
| Secondary development precision study responding to original F3 | **Accepted as a diagnostic response** | Predeclared 2023/2024-only design; exact numerical reproduction; adverse results retained; primary procedure unchanged. This does **not** close future precision or effectiveness uncertainty. |
| Corrected original-lock documentation | **Accepted** | Original published lock hash, receipt time and release identity match retained evidence; the text now distinguishes an original lock from a nonexistent actual primary checkpoint. |
| Supersession implementation and this actual candidate's lineage | **Accepted locally** | Actual 26-file bindings validate; original anchor is retained; numerical primary functions and policy are unchanged. Missing/new/late/tampered receipt and lineage cases are exercised. |
| Replacement lock's operational/publication acceptance | **Pending** | The candidate has no qualifying publication receipt. `load_lock` correctly rejects it, and candidate status is `lock_publication_unverified`, with promotion false. |
| A claim that these changes establish 2027 service reliability, interval validity or T1 superiority | **Not accepted** | No future evidence was supplied or created. Original F1/F2/F3/F4 limits remain as stated in the original review. |

## Evidence and interpretation

### Training boundary

`train_model.py:77` now checks both team columns against the collector's shared canonical franchise set. Existing callers include the historical feature builder, preseason feature builder and reset game validation. The new `test_model.py` case covers both columns and rejects `ZZZ`, the unnormalized alias `OAK`, numeric-string IDs, an empty string and a trailing-space variant; it also checks that refusal leaves the input frame unchanged. Preseason/reset fixtures now use canonical franchises instead of synthetic identifiers outside the production contract. This is a small shared-boundary fix; there is no new transform, parameter selection or model fitting behavior.

The original model artifacts, evaluated metrics and saved held-out replay bytes remain unchanged against `d76716f`. No full refit was needed for a validation-only change. Acceptance is specific to game-team membership validation; it is not a claim that every possible malformed data field has been exhaustively validated.

### Secondary precision study and original F3

Read `PRECISION_STUDY_PLAN.md`, `assess_precision.py`, `test_assess_precision.py`, `precision_study.json` and `PRECISION_STUDY_REPORT.md`. Git history independently shows predeclaration `62ea1a8939082df63820bead55b35fb89115478a` before implementation `ec9249e277c0ce7ad136e2fa3a6f1cc5475166a6` and reported results `52396fb11050107f9308981d1382623d3099d635`. The script binds the exact development input, plan and code hashes. The statistical input contains only 2023/2024 saved development predictions; 2025 is not reused by this new study.

I recomputed both first-1,000 development designs and all 12 conditional year/rho/mean scenarios in memory, using the full 2,000 replicates and 10,000 bootstrap draws. Every resulting design and scenario dictionary matched the saved JSON exactly. No output file or protected artifact was rewritten.

The implemented weighting is consistent with the frozen block bootstrap: resampled block game counts weight the block means, and the mean-shift construction makes true-mean interval coverage invariant to the assumed mean. Common random innovations across dependence scenarios and fixed bootstrap weights are disclosed. Wilson intervals measure conditional Monte Carlo sampling error; they do not include uncertainty in the estimated block variance or assumed Gaussian/dependence model.

The study exposes, rather than hides, the limitation in F3. Both development analogues contain six calendar blocks. Their interval widths are approximately 0.005521 and 0.009239, versus the fixed 0.001 practical-gain threshold. Conditional interval coverage is approximately 85–86% under independent Gaussian block means and about 61% under assumed rho 0.5. Those are simulation findings under explicit assumptions, **not measured MLB error rates or 2027 power**. The report correctly says that both log-loss conditions omit Brier/ECE, coverage and integrity gates. No new promotion attempt or primary threshold change is introduced.

**F3 disposition:** the requested secondary precision assessment and disclosure are accepted. The original concern about sparse independent information remains substantive and now has a reproducible conditional illustration. At the actual fixed endpoint, independent reviewers must still inspect observed block count, valid-draw fraction, sample coverage, calibration sparsity and interval precision. The 90-point score does not change.

### Documentation and lock supersession

`PROSPECTIVE_CHECKPOINT_CONTRACT.md:4–10` now accurately records the original real publication and states that later runtime changes require their own complete lock and timely receipt. This is supported by the independently validated original receipt, not merely the prose.

`prospective_endpoint.py:131–196` validates each historical lock against its own committed source while requiring the current revision to match present runtime bytes. It verifies declared predecessor bytes, retained historical publication evidence and bound revision decision; compares frozen model/protocol hashes; and rejects silent disappearance of an earlier published lock. Current-revision publication is separate from the original integrity anchor. Downstream integrity scanning and checkpoint snapshots use that original anchor, and checkpoints retain the lineage.

For the **actual OPERATIONS candidate**, I independently verified the supplied SHA-256, all 26 committed/current file bindings and the two-lock chain. The original anchor resolves to the original hash and `2026-11-13T01:24:39.545Z`. `validate_lock_content` accepts the unpublished candidate for preparation; `load_lock` raises `LockNotPublished`. The saved prospective endpoint likewise reports `insufficient_evidence / lock_publication_unverified / promotion=false`. The original receipt cannot authorize the new bytes.

I compared parsed syntax trees for `first_1000`, `gate_scores`, `primary_readiness` and `integrity_scan` against the original release: all are identical. `prospective_endpoint_policy.json`, `MODEL_RESET_PLAN.md`, `analyze_robustness.py`, both relevant model artifacts and original held-out metrics/replays are byte-identical. Thus this specific revision preserves cohort selection, cutoff, numerical gates, bootstrap method and integrity criteria. This acceptance does not grant blanket approval for arbitrary future edits to numerical code.

## Checks executed

- `PYTHONDONTWRITEBYTECODE=1 .../.venv/bin/python -m unittest test_model test_preseason test_reset test_assess_precision test_prospective_endpoint`, from immutable MAIN: **44 tests passed**. Supersession cases use synthetic temporary Git repositories, including multiple revisions, unpublished/late receipts, altered historical proof, malformed lineage, changed model and unlocked runtime refusal.
- Full in-memory precision recomputation: **2 design objects and all 12 scenario objects exactly match** saved JSON, including rates, Monte Carlo uncertainties and interval widths.
- AST comparison of four primary functions; byte comparisons of original policy/method/model/evaluation artifacts: **passed**.
- Actual lock-content/lineage validation from immutable OPERATIONS using the read-only history repository and full OPERATIONS source pin: **passed**.
- Actual unpublished-lock refusal: **passed**, with original integrity anchor preserved.
- Scoped MAIN/OPERATIONS comparisons: **passed**. MAIN working tree remained clean after checks.

No new blocking defect was reproduced in this focused scope. There were no runtime edits, publications, dependency changes, credentials inspected, model refits or new review scores. No other reviewers' reports were consulted for this acceptance determination.

## Pending actions and boundaries

**Owner: Operations/release.** Before treating the replacement lock as operationally accepted, obtain and retain its own timely, exact public receipt through the authorized publication process; then verify `load_lock` accepts that revision while still returning the original integrity anchor. Until then, preserve the explicit unpublished state. This review does not authorize publication or resuming automation.

**Owner: Model/ML and independent statistical reviewers.** Preserve the diagnostic study and adverse results. At the frozen future endpoint, review actual precision without retuning the primary thresholds or generating another favorable test. Original effectiveness and operating-evidence gaps remain pending genuine prospective observations.

Skipped fresh live verification, account/automation inspection and full refits. Remaining risk: the candidate is unpublished, and its diagnostic simulations do not establish future accuracy, coverage, or valid nominal 95% uncertainty for real MLB outcomes.
