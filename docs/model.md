# Models

The target is the probability that the designated home team wins a regular-season
MLB game. Each model has a separate information cutoff and saved artifact. A
published schedule is not evidence of known starters, lineups or current team state.

## P0: preseason reference

P0 uses two home-minus-away previous-full-season team summaries and a learned
intercept. For each team:

- Win rate: `(wins + 0.5 * ties + 15) / (games + 30)`.
- Run differential: `(runs_scored - runs_allowed) / (games + 30)`.

The 30-game shrinkage is fixed. Training-only scaling and logistic regression
use `C=0.01`. Deployment coefficients fit 2016–2025; verified 2026 aggregates
supply 2027 inputs. Every repeated home/away pairing receives the same preseason
probability. Swapping home and away changes the venue assumption.

Artifact: [`preseason_artifact.json`](../preseason_artifact.json).

## Original daily historical model

The five inputs are home-minus-away Elo, shrunk season win rate, shrunk season
run differential, last-20-game run differential and capped rest days. Home field
enters through the intercept. All games on one official date use the same
state from earlier dates; doubleheader game one cannot affect game two.

The selected model is regularized logistic regression, `C=0.01`. Its saved team
state ends in 2025. Any 2027 scenario based on that state is stale/hypothetical.
Aggregate 2026 totals cannot reconstruct its chronological Elo or recent form.
Artifact: [`model_artifact.json`](../model_artifact.json).

## T1: seasonal-reset daily challenger

T1 retains P0's two features and adds one home-minus-away adjustment. For each team:

```text
prior_RD = (previous_runs_scored - previous_runs_allowed) / (previous_games + 30)
adjustment = (current_run_differential - current_games * prior_RD) / (current_games + 30)
```

Counters reset each season, so the adjustment is zero on opening day. The same
initialization and earlier-date update rule apply historically and operationally.
There is no Elo, pitcher, additional form window or hyperparameter search in T1.
Current state requires verified complete-day witnesses from January 1 through
the prior date, including explicitly verified empty dates. Missing coverage
produces unavailable status, not a fabricated daily forecast.

Artifact: [`reset_artifact.json`](../reset_artifact.json). T1 remains an
experimental shadow model; the [development report](daily-challenger-results.md)
does not establish 2027 superiority.

## Inference and scope

Exported scaler effects are folded into raw-feature coefficients. Inference is
`clip(sigmoid(intercept + coefficients · features), 0.01, 0.99)`. Evaluated
coefficients reproduce historical test predictions; deployment refits are
separate and cannot be scored on their own training labels.

These models do not use announced pitchers, lineups, injuries, bullpen availability,
weather, park/neutral-site effects or offseason roster changes. Historical actual
starters are not proof of announcements available at issuance. Win probabilities
alone do not define a run distribution or validate spread/total predictions.
See [evaluation](evaluation.md), [data availability](data.md) and
[modeling research](modeling-research.md).
