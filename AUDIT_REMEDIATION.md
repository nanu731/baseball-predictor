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
