# R0: prior-season run distributions

Frozen before fitting, November 13, 2026. Separate research model for final
scores, run margins and totals. Existing P0/T1 models and their prospective
evaluation remain unchanged. No historical betting-return claim is supported.

## Inputs and model

Use the existing checksum-verified 2015–2025 eligible non-tied game scores and
2015–2026 full-season team totals. Preserve the existing exclusions for ties,
suspended/later-completed games, forfeits and upheld protests. Both sides of a
game stay in the same chronological fold. No market prices, win probabilities,
current-game outcomes, starters or target-season aggregates enter features.

For each preceding season, L is league runs scored / league team-games.
For team i, O_i=(RF_i+30L)/(GP_i+30), D_i=(RA_i+30L)/(GP_i+30).

```
log(lambda_home) = log(L) + b0 + b_home
                   + b_offense*log(O_home/L) + b_defense*log(D_away/L)
log(lambda_away) = log(L) + b0
                   + b_offense*log(O_away/L) + b_defense*log(D_home/L)
```

One four-coefficient model; no parameter grid, calibrator or feature selection.
Its joint distribution is independent Poisson mass conditioned on unequal
scores: Q(h,a)=Pois(h;lambda_home)Pois(a;lambda_away)/Pr(H!=A) for h!=a,
zero otherwise. Fit this same conditional likelihood. The two-coefficient
reference removes the offense/defense terms but retains the prior league
offset and home effect. Use SciPy L-BFGS-B with analytic gradients, maxiter=2000,
ftol=1e-12, gtol=1e-7; fixed coefficient bounds [-5,5], initial coefficients zero.
Bounds are numerical guards, not selected regularization. Nonconvergence,
nonfinite values or a solution touching a bound fail explicitly. No automatic
model-family fallback or refitting in response to evaluation failures.

The conditional distribution respects the non-tied target but does not model
innings, walk-offs, extra innings, shared scoring conditions or overdispersion
mechanistically. Its lambdas are latent Poisson parameters, not the conditional
expected final scores; report expectations calculated from Q.

## Chronological evaluation and decision

2015 supplies priors only. Fit 2016–2022 / evaluate 2023; fit 2016–2023 /
evaluate 2024. Separately fit 2016–2024 / evaluate 2025 as already-exposed
development confirmation, never a new holdout or selection criterion. Retain
all three results. No random game split, revised labels or deployment-refit
predictions presented as held out.

Report joint, margin and total negative log scores; margin/total ranked
probability scores (sum of squared CDF errors on integer support); expected-run
MAE; mean squared standardized residuals using Q's predicted variance; central
90% predictive-interval coverage for margin and total; monthly/season counts.
Compare against the matched two-coefficient reference. Retain per-game replay
with each fold's fitted coefficients and predictions.

Market diagnostics use home handicaps -3.5 through +3.5 and total lines 5 through
13, both in 0.5 increments. These are fixed diagnostic thresholds, not historical
bookmaker quotes. Report three-class win/push/loss Brier scores and fixed-decile
calibration for each outcome, including counts; bins below 100 are sparse.

Paired 14-calendar-day bootstrap intervals for joint log-score and margin/total
ranked-score differences use 10,000 draws, seed 20261113+season; seven-day blocks
are sensitivity. Anchor blocks at each season's first eligible date, keep paired
games together, retain empty blocks and final partial blocks. Pool 2023/24 by
combining independently resampled within-season sums/counts, not offseason
padding. Report block counts and valid-draw fractions. These conditional
intervals do not establish future-season or selection uncertainty.

The following development guardrails are frozen engineering tolerances, not
guarantees. All must pass on 2023/24 before R0 can be described as passing its
offline checks:

- Pooled joint log-score improvement with paired 14-day interval upper bound <0.
- Pooled margin and total ranked scores no worse than the reference.
- Each season's margin and total mean squared standardized residual in [0.8,1.25].
- Each season's central 90% margin and total interval coverage in [0.85,0.95].
- Pooled market outcome calibration gaps <=0.05 in every diagnostic bin n>=100.
- All chronology, probability-mass, source-identity and inference tests pass.

Any failure is reported and makes `offline_validation_passed=false`. Export
research distributions even on statistical failure, but `value_picks_eligible`
remains false. Passing alone also does not establish betting value or authorize
live picks: independent validation, genuine current quotes, explicit settlement
rules and timed forecast/publication evidence are separate requirements.
No numerical gate or distribution is changed after opening these results.

## PMF export and settlement

Refit the unchanged specification on 2016–2025 for a separate 2027 research
artifact using actual full-season 2026 summaries. Produce all 870 distinct
ordered franchise pairings. The parameters and matchup distributions remain
fixed preseason estimates; daily scheduling or price refresh is not adaptation.

Artifact interface: `schema_version=1`, `model_version`, `model_type`,
`input_season=2026`, `target_season=2027`, `trained_seasons`, `model`, `provenance`,
`validation`, `limitations`, and `matchups`. Each matchup has `home_team_id`,
`away_team_id`, `lambda_home`, `lambda_away`, `expected_home_runs`,
`expected_away_runs`, `home_win_probability`, `tail_mass_bound`, and
`margin`/`total` objects `{min: integer, probabilities: [...]}`. Array index i
represents integer min+i. Both marginals come from one Q, never from P0/T1.

Expand score support until the sum of the two unconditional Poisson tail
probabilities divided by Pr(H!=A) is <=1e-12. Normalize the retained joint mass
and preserve this omitted-mass bound; never silently cap games at 10/15 runs.
Use an explicitly bounded numerical approximation even for lines beyond support.

For signed home handicap s, win/push/loss are M+s >/=/<0, M=H-A. For an over
line t they are T >/=/<t, T=H+A; away/under reverse win/loss. Require a finite
numeric straight line and valid market/side. Noninteger lines have zero push
mass; quarter-line split-settlement products require another explicit contract.
Each outcome triplet sums to one. Decimal-price EV per unit, when genuine odds
are available, is p_win*(price-1)-p_loss; a push refunds the stake. Fair decimal
price is (1-p_push)/p_win. No inferred or invented prices or realized returns.

## Reproduction and scope

Owned files: this plan, `run_distribution.py`, `test_run_distribution.py`,
`run_distribution_artifact.json`, `run_distribution_metrics.json`,
`run_distribution_replay.json`, `RUN_DISTRIBUTION_REPORT.md`. Freeze and commit
the plan before fitting. Record plan/code/data/requirements hashes, optimizer
results and package versions. Preserve all existing model/data/protocol files
byte for byte. No runtime/UI integration or new dependency in this step.

Tests cover analytic gradients, conditional means, chronological/target-year
isolation, future-label invariance, missing/unknown/duplicate inputs, season
joins, normalized PMFs/no tied scores, signs/pushes/complements/extreme lines,
tail bounds and exported coefficient/PMF parity. Compare archive hashes before
and after. Historical source availability is reconstructed by date and lacks
authentic historical quote/announcement timestamps. No historical ROI,
closing-line value, live settlement performance or 2027 skill is established.
