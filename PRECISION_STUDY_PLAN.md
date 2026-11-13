# Predeclared secondary precision study — development data only

Declared November 12, 2026 (America/New_York), before running this study.
This plan is committed before executing any study calculations. It responds to
R3 statistics P2 / ML F3 and changes no primary cohort, cutoff, model, threshold,
bootstrap method or promotion rule. It cannot provide another promotion attempt.

## Inputs and descriptive cohorts

Only `reset_development_predictions.json`, SHA-256
`d243fa99cc4e5d3f644a76fbb5a8e04a1242e7d447d69f8f15bdc8e8b73af05e`,
may supply observations, dates or probabilities. Its inspected metadata contains
4,850 rows from 2023 and 2024 only. No 2025 rows, 2026 rows or 2027 outcomes are
used; 2025 reviewer commentary is already known but does not select this design.
The script must reject another input hash or any additional season.

Within each development year, sort by official date then Retrosheet string game
ID and take the first 1,000 eligible saved rows, without selecting on forecasts
or scores. Historical string IDs are not the numeric MLB IDs used in the actual
primary cohort; this is a secondary development analogue, not its replacement.
Compare saved `reset_probability` with `preseason_probability` on identical
binary outcomes; do not fit any model. Per-game difference is T1 log loss minus
P0 log loss, so negative means T1 is better.

Report date span, actual 14-calendar-day block count, occupied block count,
games per block, count-concentration effective blocks `(sum n)^2 / sum(n^2)`,
paired mean difference, the existing percentile interval, width and valid-draw
fraction. The effective-block quantity only describes unequal game counts; it
does not estimate temporal independence. Reuse `analyze_robustness.block_sums`,
14-day nonoverlapping blocks anchored at the earliest date, 10,000 multinomial
draws, seed 20261112 and default linear 2.5%/97.5% quantiles. Empty calendar
blocks remain in the block sampling frame, as in the existing routine.

## Fixed simulation scenarios

Each year calibrates a separate conditional scenario. Estimate one marginal
block-mean standard deviation as the sample standard deviation (ddof 1) of its
nonempty observed 14-day mean loss differences. This estimate itself is
uncertain with few blocks; it is not a known population parameter. Do not pool,
shrink, select a favorable year, or vary this estimate after seeing results.

Simulate 2,000 replicate block-mean vectors for each year and each of two fixed
adjacent-block dependence assumptions, rho = 0 and rho = 0.5. For K calendar
blocks, generate independent standard-normal innovations and set
`z[0]=epsilon[0]`, `z[j]=rho*z[j-1]+sqrt(1-rho^2)*epsilon[j]`.
The marginal simulated block-mean standard deviation is the development
estimate. All blocks share that variance regardless of their game counts;
within-block game noise is represented only by this block-mean model. Retain
the observed game counts as fixed weights. Empty blocks contribute zero games.
Normality, stationarity, fixed counts and this variance model are assumptions,
not established properties of MLB errors. Rho 0.5 is a sensitivity scenario,
not an estimate or claim about real serial correlation.

Use NumPy Generator seed `20261113 + season` for innovations. Reuse the same
innovations for the two rho assumptions within a year (common random numbers).
Use the same 10,000 bootstrap block-count draws from the frozen block routine
for all simulation replicates; batch 50 replicates to bound memory. This measures
conditional behavior of that finite bootstrap calculation, not uncertainty in
the calibration parameters or an independent error-control theorem.

Evaluate exactly three true mean loss-difference scenarios: 0, -0.001 and
-0.005. These represent a null, the existing practical-gain threshold, and a
larger illustrative effect. They are not model forecasts or new decision
thresholds. Use location shifts of the same simulated noise; no need to rerun
random sampling for each mean.

For each of the 12 year/rho/mean scenarios, report interval coverage of the
assumed true mean; frequency that the interval upper bound is below zero;
and frequency that BOTH the point estimate is <= -0.001 and the upper bound
is below zero. Report median interval width and its 5th/95th percentiles.
Show binomial Wilson 95% intervals for simulation proportions and their
Monte Carlo standard errors. These intervals describe finite simulation
sampling error conditional on the assumed model and fixed bootstrap draws.
At 2,000 replicates, the maximum Monte Carlo standard error is about 1.12
percentage points; it does not measure development-parameter uncertainty.

## Interpretation and preservation

Call these *conditional scenario frequencies*, not 2027 power guarantees,
measured real-world coverage, or full promotion probabilities. The simulation
models paired log-loss differences only: it does not simulate Brier/ECE gates,
forecast coverage, missingness, integrity failures, calibration uncertainty,
distribution shifts, neutral-site effects or a future schedule. Ten thousand
resamples do not create more independent calendar blocks. All unfavorable
results are retained. No result may alter the already-locked primary analysis.

Write a separate script/test, JSON and report. Record the plan commit, exact
input/code hashes, NumPy version, settings and assumptions. Check input and
frozen output bytes before/after execution. Original artifacts/results and the
actual primary checkpoint are not rewritten. No dependency additions, model
refits, 2025 retuning or actual future outcomes are needed.
