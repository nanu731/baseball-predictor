# R0 run-distribution evaluation

Separate prior-season research model. No historical betting-return or 2027 performance claim.

| Season | Scope | Games | Joint log score R0 / reference | Margin RPS R0 / reference | Total RPS R0 / reference |
|---|---|---:|---:|---:|---:|
| 2023 | chronological_development | 2424 | 5.246051 / 5.275668 | 2.499961 / 2.536120 | 2.663405 / 2.669145 |
| 2024 | chronological_development | 2426 | 5.125973 / 5.141722 | 2.472906 / 2.496778 | 2.510683 / 2.508938 |
| 2025 | reused_development | 2426 | 5.246800 / 5.280408 | 2.540242 / 2.573221 | 2.625153 / 2.633992 |

Offline validation: **offline_validation_failed**. Value picks eligible: **false**.

The prior-season team features improve average score predictions relative to
the simpler reference, but the distribution is too narrow for these data.
This is a concrete calibration failure: R0 should not supply value picks.

Failed checks: 2023_margin_dispersion, 2023_margin_interval_coverage, 2023_total_dispersion, 2023_total_interval_coverage, 2024_margin_dispersion, 2024_margin_interval_coverage, 2024_total_dispersion, 2024_total_interval_coverage, market_calibration.

| Season | Margin residual ratio | Total residual ratio | Margin 90% coverage | Total 90% coverage |
|---|---:|---:|---:|---:|
| 2023 | 2.036 | 2.517 | 81.271% | 75.578% |
| 2024 | 1.811 | 2.049 | 82.152% | 77.617% |
| 2025 | 2.038 | 2.401 | 80.338% | 76.669% |

Largest populated diagnostic calibration-bin gap (2023/24): 17.150%.

The worst bin contains 133 games at the diagnostic total of 10.5: the model's
mean probability of the over losing is 81.060%, versus 63.910% observed.
These are model-diagnostic thresholds, not recorded bets or historical odds.

Paired pooled 2023/24 model-minus-reference intervals:

- 7-day blocks: {"joint_nll": [-0.03139323720332583, -0.014056760632146139], "margin_rps": [-0.04208924575786361, -0.01805802778471522], "total_rps": [-0.008481411656777052, 0.004472607725712719]}; valid draws 100.0%; blocks {"2023": {"calendar_blocks": 27, "occupied_blocks": 27}, "2024": {"calendar_blocks": 28, "occupied_blocks": 28}}.
- 14-day blocks: {"joint_nll": [-0.03128123369817876, -0.01406058877348234], "margin_rps": [-0.04224059371674304, -0.017184006862961308], "total_rps": [-0.008479776850156436, 0.004198256497745499]}; valid draws 100.0%; blocks {"2023": {"calendar_blocks": 14, "occupied_blocks": 14}, "2024": {"calendar_blocks": 14, "occupied_blocks": 14}}.

Lower log/ranked scores are better. Residual ratios compare squared errors with the conditional predicted variance.
The diagnostic line grid is not a historical odds archive. Month-level results, all fixed-bin counts,
market win/push/loss scores and fitted fold coefficients are retained in `run_distribution_metrics.json`.
Per-game evaluations are in `run_distribution_replay.json`; deployment-refit probabilities are separate.

The 870 exported 2027 matchup distributions use a separate refit through 2025 and actual 2026 aggregates.
Both marginals come from the same unequal-score joint PMF. Each exported truncation bound is <=1e-12.
No runtime/UI integration or primary P0/T1 change was made. Statistical failure is retained without retuning.

## Limitations

- Fixed prior-season team run rates; no current form, starters, roster, lineup or weather inputs.
- Conditional Poisson approximation; run dispersion, dependence and innings are not modeled mechanistically.
- 2023/2024 development and already-exposed 2025 confirmation; no fresh holdout or 2027 outcomes.
- No historical bookmaker quotes or settlement archive; no ROI or live value-pick validation.

Historical exclusions and date-only source availability differ from bookmaker settlement rules.
A genuinely issued forecast also needs game/start identity, actual quote observation time, named book,
line/price/rules, model version and verified publication. Missing inputs mean unavailable, not invented picks.

## Reproduction

Run `python run_distribution.py` using the pinned project environment after its focused tests.
The script records frozen plan, code, input and dependency hashes, optimizer results and preserved evidence.
Plan commit: `eed1f223fec5b51ad3362601b29bd37f9ed0f26c`. Code SHA256: `8d0b2a87a0ffc7b1fc4e0222c75cb786af2430ce3a42c34c397718d9954ea6a6`.
Source commit: `e0113aaf2fd21bfa065eaf9ad73942d9ec28a1c4`. No new dependency or data retrieval.

Verification completed: 22 focused R0/preseason/reset tests passed. All 870
exported matchup rates matched independent scalar coefficient inference;
reconstructed marginals matched within 1e-12, with maximum normalization error
3.33e-16. All 7,276 evaluation rows are retained. Twenty existing model, data
and protocol files matched their pre-run hashes. No shared runtime/UI was edited.
