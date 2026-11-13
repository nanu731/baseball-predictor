# Entry verification for retained-reviewer R3 follow-up

Checked November 12, 2026, America/New_York. This verifies the published release used for the authorized retained-reviewer follow-up. It is not a score, full-objective approval or fresh/blinded review. Original R3 reports and mean remain unchanged.

## Exact reviewed release

- Live source: `0a328338f565166ab34c21e3aab5183605750002`.
- Separate final receipt/evidence: `dbaf08397d59c8045a158ca4d2e1c7a4054ad720`.
- URL: https://mlbpredictions.happybuddha1008.workers.dev/ . Recorded deployment `970184f4-f503-4ad4-b108-1e4a09df8e4f`, version `238db27e-df4f-4056-84d1-570112050f02`.
- Final actual receipt observation: `2026-11-13T03:06:47.727Z`. `published_at` remains null; no exact publication time is invented.
- Detached source: `/private/tmp/mlb-audit-r3-followup`; independent export: `/private/tmp/mlb-audit-r3-followup-public`; final receipt extracted directly from the evidence commit: `/private/tmp/mlb-audit-r3-followup-receipt.json`.

All **19 rebuilt files** exactly match the final receipt. At **`2026-11-13T03:08:51.983Z`**, an isolated browser independently retrieved all **18 public assets**: HTTP 200, matching SHA-256 bytes, exact required security headers and API `Cache-Control: no-cache`, with no failures. These are observations at a point in time, not an uptime guarantee.

## Recovery and protocol evidence

The coordinator independently retrieved successful [recovery/publication run 43356579265](https://github.com/nanu731/baseball-predictor/actions/runs/43356579265), job `131659930609`, and its decoded logs. The actual operator step was `publish`, separate from unit-test output. It first verified the retained pending source at `2026-11-13T03:06:28.998Z`, appended that receipt, then verified the ordinary next publication at `03:06:47.727Z`; completion identified the exact final source above. Both observations verified 18 assets. The earlier strict mismatch failure remains preserved in `AUDIT_R3_OPTIMIZATION_ACCEPTANCE.md`; its cause is not inferred solely from later success.

The actual final source's `load_lock` succeeds. Replacement lock `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8` has its own first qualifying receipt at `03:06:28.998Z`. Its two-entry lineage retains original published lock `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a` and original integrity start `2026-11-13T01:24:39.545Z`. The discarded unpublished draft does not reset that anchor.

Audit separately loaded the evidence commit's identity-validated operation journal through `pending_intent`; result **None**. This closes the observed pending-publication recovery, not every hypothetical recovery mode.

## Final-pin checks and boundaries

The coordinating auditor independently executed all **149 Python tests** on the final detached source, passing in 28.687 seconds, and all **five JavaScript test scripts**, passing. Expected temporary-local-Git conflict logs are tested rejection behavior, not production failures. Existing tar-extraction deprecation warnings do not invalidate the passing tests.

Only four operational evidence files differ between the previously measured optimized OPS pin `03d6036` and this final live source: correction reconciliation, operation journal, prospective evaluation and publication receipts. The runtime/benchmark code is unchanged; prior benchmark measurements retain their actual measured source identity and exclusions rather than being relabeled as a new full-operation measurement.

The actual archive remains five P0 forecasts, zero T1 forecasts and zero outcomes; the primary report says insufficient evidence / awaiting fixed cutoff, with promotion false. Automation remains paused according to the coordinator; audit did not independently inspect or change its activation variable. No real 2027 service, outcome performance, full production timing or account billing sufficiency is established by these checks.

The five retained reviewers will use their original weighted rubrics and provide independent updated earned scores in separate follow-up addenda. They may read their own earlier reports; they are instructed not to read other reviewers' findings or updated scores. No requested score, threshold pressure, category-weight change or scope narrowing is supplied. Retained contexts and earlier numeric exposure are explicitly disclosed; this is not a new five-fresh-agent review. Original grades/reports remain immutable, and no UX gate has begun.

## Completed follow-up recheck

After all five retained reports completed, at `2026-11-13T03:20:31.171Z`, the coordinator again verified all 18 live assets against the final receipt, including exact required security headers and API cache headers. All passed; no drift was observed. The unchanged original rubrics, updated scores, conditional research-collection recommendation and unresolved limits are consolidated in `AUDIT_R3_FOLLOWUP.md`. Original reports remain unchanged.
