# Remediation verification log

This log records bounded checks of fixes after round 1. It does not revise the preserved first-round scores or substitute for a fresh independent scored release review. Round 1 remains **82.6/100**, below the requested gate.

## Statistical supplement — e67b3f3

Verified November 12, 2026. Scope: `analyze_robustness.py`, `test_robustness.py`, `robustness_metrics.json`, `ROBUSTNESS_REPORT.md`; read the proposed follow-up protocol separately without executing or approving new fitting.

**Result: the delivered longer-block and calibration-uncertainty supplement is reproducible and preserves the original evaluation.** This addresses the missing delivered sensitivity analysis in the statistical review and the model-side uncertainty evidence. Public presentation of these diagnostics still requires verification on the revised hosted release.

Audit checks:

- Compared all 11 preserved plans, selections, model artifacts, original metrics and replay files against commit `76963ac`, remediation commit `e67b3f3`, and the current workspace: all are byte-for-byte identical.
- Exported `e67b3f3` to `/tmp/mlb-audit-robustness-e67b3f3`; executed the four robustness tests there: all passed.
- Ran the supplement in that isolated snapshot. Generated JSON and Markdown exactly matched their committed bytes. No shared evaluation files were overwritten and no model was fitted.
- Read the code's paired block aggregation, sum/count normalization, fixed-bin grouping, Wilson computation, valid-resample handling, source hashes and preservation check. The implementation retains whole nonoverlapping 7/14-calendar-day blocks and reports the small block count and limits explicitly.
- Confirmed the report labels these analyses as post-evaluation descriptions, preserves both tracks, distinguishes Wilson's binomial assumption from block gap intervals, and states that this is not future-season uncertainty or a model-promotion decision.

Reproduced output hashes:

| File | SHA-256 |
| --- | --- |
| robustness_metrics.json | fd39358294525ad75792a27fe39169471e911335908061c5d5db3f047298d8c8 |
| ROBUSTNESS_REPORT.md | 0902c05a6cf03ef996cd990a9fc6c7ecdff7c2eaae3adb17b9fd18c335cc6229 |

Both models' longer-block paired log-loss intervals remain below zero against the training-home-frequency baseline. This supports the original within-2025 comparative result; it does not establish superiority over untested challengers, prospective 2027 usefulness, or that 2025 is untouched for future experiments.

`MODEL_FOLLOWUP_PLAN.md` remains a proposal. Audit did not run challenger/2020-sensitivity/pitcher experiments, approve their proposed thresholds, or infer that actual historical starters were known at issuance. Forecast-issuance records, schedule/replay correctness, public artifact validation, deployment recovery and the broader operational objective remain separate review items.

## T1 laboratory evidence — 4a4210b / a37a970

Verified November 12, 2026 after the separately authorized laboratory experiment. This is a bounded evidence check, not a new score, model promotion or integrated release review. Runtime documentation in `812e1db` explicitly leaves authenticated complete-day inputs and actual T1 issuance/settlement integration outstanding.

Audit checks:

- Seven `test_reset` checks passed, including date/future isolation, season reset, zero-game initialization, atomic updates, required date coverage/observation cutoffs, permanent exclusions and postponed-ID reuse.
- Rebuilt all **7,276** saved 2023–2025 feature vectors from the retained source games/totals using the current T1 builder; they matched within 1e-12. Independently recomputed accuracy, log loss and Brier for all four saved comparison tracks in each year; they matched recorded metrics within 1e-12.
- Independently derived prior features from the actual 2026 totals and calculated the deployment logistic expression for all **870** initialization pairings. Features and probabilities matched; maximum probability difference was zero in this calculation.
- Verified 30 initialized franchises, zero 2027 game/run-differential counters, `processed_through_date:null`, `status:experimental_shadow_initialization_only` and `promotion:none`. The artifact runtime hash matches the hardened current adapter.
- Both development/exploratory result files' training-code hashes match `2c848e7`. Verified Git ancestry of frozen plan `fca6aeb` → implementation `2c848e7` → development record `1f6bdc3` → exploratory publication `4a4210b`. This supports the recorded sequence, not proof of every private data access.
- All 11 original v1/preseason plans, selections, metrics, artifacts and replay files still match `76963ac` byte-for-byte.

The exploratory 2025 fortnightly T1-minus-P0 log-loss interval is **[-0.00428265, 0.00310626]**, which includes zero. The report correctly distinguishes the stronger reused-2023/24 development comparison from this inconclusive later comparison and labels all new 2025 analysis exploratory. It does not claim promotion, an untouched replacement test, actual T1 issuance or prospective superiority.

Audit did not refit models, rerun selection, certify the remote-source witness, or verify an integrated hosted T1 capture. The model adapter checks supplied witness consistency/timing; a valid-looking hash alone is not source authentication. An actual connected input → state → immutable T1 receipt → separate settlement flow remains an integration milestone. Round 2 stays on hold until that complete deliverable and the other fixes are pinned together. First-round scores remain unchanged.
