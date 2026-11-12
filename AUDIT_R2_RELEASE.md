# Round 2 — independent technical release review

Reviewer: `/root/review_release_r2`. Source: `6b3634d20bf3323414bbeb09cbb90322ef88c709`. Date: November 12, 2026. Independent score and findings preserved without coordinator adjustment; formatting condensed without changing conclusions.

**81/100.** The release is a credible experimental preseason predictor with reproducible historical evidence. Retain experimental labeling and complete forecast-evaluation/release-integrity safeguards before treating the full 2027 operating objective as delivered. Reviewed source/export/live application; separate manifest used only as deployment evidence.

| Fixed criterion | Earned / possible | Assessment |
| --- | ---: | --- |
| Complete forecasting capability | 18/24 | Real researched probabilities, evaluation and records; prospective scoring/coverage lifecycle incomplete. |
| Forecast, replay and inference identity | 18/20 | Coefficients and 870 matchup vectors reproduce; some public relationships asserted rather than validated. |
| Trust boundaries and failure handling | 13/18 | Strong schedule/duplicate/chronology/ledger checks; semantic gaps admit inconsistent forecasts/evidence. |
| Security and accessibility | 11/12 | Restrictive headers, safe rendering, filtered exports and accessible controls/status; bounded coverage. |
| Publication, receipts and recovery | 9/12 | Real verification/reproducible exports; receipt utility does not independently bind supplied source/deployment metadata. |
| Reproducibility and release verification | 7/8 | All 13 export files reproduce and live assets match; model-dependent execution limited by environment. |
| Reliable operation within $0 | 5/6 | Static configuration and browser source work; continuing manual operation/upstream availability remain dependencies. |
| **Total** | **81/100** | |

## Prioritized findings

1. **P1 — Finish prospective evaluation before operational completeness.** References: `capture_shadow.py:182`, `capture_forecasts.py:199`, `build_static.py:83`. Runtime captures forecasts/outcomes and T1 embeds paired P0, but no consumer selects eligible revisions, joins corrected outcomes, applies timing/publication eligibility and reports scores/missed-game coverage. Non-test references confirmed capture/export rather than evaluation. **Impact:** records alone do not deliver a reliably measurable service; selected-date operation lacks a full denominator. **Owners:** Model Lab with App/Data. **Remedy:** read-only ledger evaluator with revision, publication, cancellation, correction and missing-coverage rules; keep T1 unpromoted. **Acceptance:** labeled fixture covers rescheduling, late issuance, corrected outcomes, missing forecasts and paired comparisons; current actual archive reports five forecasts, zero resolved outcomes and insufficient evidence, not manufactured scores. No future outcomes are needed to implement this.

2. **P2 — Public validation accepts inconsistent probabilities and results.** References: `public_contract.mjs:18`, `build_static.py:21`. Independent mutations to preview probability, deployment intercept and reported holdout log loss all passed `validateEvidence`. Isolated browser response changing Boston preview from 61.1% to 99.0% displayed 99.0% normally; production was unchanged. Replay validation is stronger because it recomputes probabilities. **Impact:** malformed exports can display credible-looking values inconsistent with models; byte identity is not mathematical consistency. **Owners:** App/Model Lab. **Remedy:** before export, recompute matchups from raw artifact vectors/coefficients and reconcile aggregates with saved rows; bind artifacts to verified export identity. **Acceptance:** isolated probability, coefficient, metric or identity mutations fail export validation; valid export remains unchanged. Actual current artifacts passed independent numerical checks.

3. **P2 — Python capture accepts start time unrelated to official date.** Reference: `capture_forecasts.py:89`; compare `static_schedule.mjs:37`. Browser checks the relationship; Python merely parses timestamp. Fixture with official date April 1, 2027, start April 1, 2028 and capture April 2, 2027 appended one forecast and observation. **Impact:** malformed data makes an old official-date game eligible for new pregame capture. **Owners:** App/Data. **Remedy:** align supported timestamp/date semantics, retaining legitimate overnight/rescheduled cases. **Acceptance:** year-mismatch fails before append; valid late-night UTC starts and revisions continue to pass.

4. **P2 — Receipt provenance/header checks are too weak for their purpose.** References: `verify_publication.cjs:11,24,39`. Utility validates supplied commit/deployment-ID formats but does not prove export originated at that commit or deployment ID serves it. It checks a CSP substring and nosniff, not the complete intended header contract. **Impact:** operator error can attest valid bytes under a wrong recovery source; weakened CSP with required substring can pass. **Owner:** App/release. **Remedy:** rebuild supplied immutable commit and compare before receipt creation; validate available deployment metadata; compare all required headers precisely. **Acceptance:** wrong source/deployment identities and weakened required headers rejected. This is preventive; current receipt was not demonstrated false.

## Established evidence and execution

- All 13 export files reproduced byte-for-byte; twelve public assets matched, including homepage/index mapping.
- Current CSP, nosniff, referrer and permissions policies verified; worker, Git config and private artifact probes returned 404.
- Eight actual April 1 games displayed: five recorded estimates, three unrecorded previews; archive has eight observations and no outcomes.
- Three historical public receipts confirmed; current separate manifest reports deployment `503f619a-66a1-4daf-ab13-f63687f845cf`, verified `2026-11-12T20:27:52.763Z`; exact publication time appropriately unknown.
- Both 2,426-game replay metrics reproduced: daily/P0 log loss 0.680494120453/0.679575426436, matching Brier; all 870 P0 pairing probabilities reproduce exactly from vectors/coefficients.
- T1 unpromoted, reused-year research explicit, real ledger empty, status not_ready, exploratory comparison interval spans zero.
- Twenty-seven Python export/capture/collector tests and four JavaScript files passed. Malformed browser schedule fixture cleared all cards and displayed unavailability.
- Accessibility tree, keyboard-visible skip link and 320-pixel layout without overflow checked.

Sources retained from preparation: [Cloudflare static billing](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/), [scikit-learn inference/leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html), [WCAG 2.2](https://www.w3.org/TR/WCAG22/).

Skipped retraining, production mutations, full screen-reader testing and billing inspection. Model-dependent tests were interrupted during prolonged existing-dependency imports. Synthetic checks establish machinery, not prospective 2027 performance.
