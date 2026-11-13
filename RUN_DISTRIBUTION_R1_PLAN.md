# R1: one shared run-dispersion parameter

Frozen before fitting, November 13, 2026. R0's conditional Poisson distribution
failed its dispersion, coverage and calibration guards. This separate follow-up
changes only the count family, adding one common dispersion parameter. R0's
source, specification, report and evaluated outputs remain preserved.

## Fixed model and fitting

Use exactly R0's input snapshots, eligibility, prior-season features, 30-game
shrinkage, log-mean equations and four mean coefficients. Each team's latent
score has a negative-binomial distribution with mean mu and variance
`mu + alpha*mu**2`; the same alpha applies to both teams and every game in a fit.
SciPy's parameterization is `n=1/alpha`, `p=n/(n+mu)`. Independent latent scores
are conditioned on unequal final scores. Compute that actual joint distribution
and derive both exported marginals from it. Alpha=0 reduces to R0's Poisson
distribution; never inflate an R0 PMF after fitting or choose alpha from residual
variance on evaluation seasons.

Jointly fit the four mean coefficients and log(alpha) by conditional maximum
likelihood using training rows only. Use L-BFGS-B, analytic gradients,
maxiter=2000, ftol=1e-12, gtol=1e-7, zero initial mean coefficients and alpha=.2.
Mean coefficient bounds remain [-5,5]; alpha bounds [1e-4,5] are numerical
guards. A bound-touching or nonconverged solution is an explicit failure, not
permission to change the fit. No grid, new predictors, calibrator or automatic
third family. Evaluate tie-normalizing sums with adaptively bounded tails;
numerical support budgets fail explicitly rather than clipping scores.

The matched reference has an intercept, home effect and its own single common
training-fitted alpha; it removes the two team-strength features. This compares
team features within the same family. Retained R0 results are additional
descriptive context, never another selectable candidate in this run.

## Chronology and unchanged guards

2015 supplies prior totals. Fit 2016–2022/evaluate 2023; fit 2016–2023/evaluate
2024; fit 2016–2024/evaluate 2025. **All three evaluation seasons are now reused
development**, because this family choice follows observed R0 failures. There
is no untouched confirmation and no new claim of independent model selection.
Keep 2025 outside the pooled 2023/24 decision and preserve all results.

Reuse R0's exact proper scores, diagnostic line grid, fixed calibration bins,
month/season slices, 7/14-day paired bootstrap, draws, seeds and frozen guardrails:
pooled joint-log-score interval upper bound <0 versus matched reference;
noninferior pooled margin/total ranked scores; both seasons' margin/total squared
standardized residuals in [0.8,1.25]; central 90% coverage in [0.85,0.95]; every
populated (n>=100) diagnostic market-outcome bin gap <=.05; all implementation
checks pass. No tolerance changes in response to R1 results. The tolerances
remain engineering checks, not statistical guarantees or validated betting rules.

If any guard fails, retain R1's failed research outputs and leave the production
artifact on its failed R0 status. If every guard passes, refit the same R1
specification on 2016–2025 and initialize 2027 with actual 2026 totals. Preserve
the original R0 artifact separately before publishing the R1 artifact alias.
An offline pass permits **experimental model–market comparisons only** when the
application also has fresh genuinely observed matched quotes and explicit
settlement rules. A positive expected-value calculation is an unvalidated
selection rule, not demonstrated profit or a guarantee. No historical ROI.

## Export, preservation and verification

Keep R0's 870-matchup PMF layout and signed home-minus-away margin. Set
`model_type=unequal_score_negative_binomial`, include `model.dispersion_alpha`,
and identify R1 explicitly. Per-matchup lambda fields retain their interface but
mean latent NB mu; conditional expected final runs are separate fields. Bound
conditional omitted mass <=1e-12, including the tie-normalizer error; no fixed
run cap. Keep push settlement and arbitrary straight-line semantics unchanged.

New owned files: `run_distribution_nb.py`, `test_run_distribution_nb.py`, this
plan, `RUN_DISTRIBUTION_R1_REPORT.md`, and
`run_distribution_r1_artifact.json`, `run_distribution_r1_metrics.json`,
`run_distribution_r1_replay.json`. Reuse unchanged R0 feature and reporting
helpers. Only if guards pass, copy original R0 artifact bytes to
`run_distribution_r0_artifact.json` and update `run_distribution_artifact.json`.
Record both code hashes and all prior evidence hashes. No P0/T1, endpoint,
runtime/UI, dependency or source-data changes.

Tests cover conditional likelihood gradients including log(alpha), Poisson
limit, latent NB mean/variance parameterization, tail bounds and conditioning,
training-only alpha/future-label invariance, source/feature parity, shared-alpha
identity, pushes/side complements, normalized exported marginals, optimizer
failure and unchanged guard decisions. Retain any failed run or numerical
correction explicitly; never hide an earlier result through a successful rerun.
