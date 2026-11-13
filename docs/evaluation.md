# Evaluation

## Original 2025 test

Both original tracks used expanding chronological validation: train 2016–2022 /
validate 2023, then train 2016–2023 / validate 2024. Feature transforms fit only
training rows. Plans and selections were committed before either 2025 test was
opened. Final evaluated coefficients fit 2016–2024; 2015 supplied prior history.

The same 2,426 eligible 2025 regular-season games were used for both tracks.
Four completed-later games were excluded. Accuracy uses a fixed 0.5 threshold;
lower log loss and Brier score are better.

| Model | Accuracy | Log loss | Brier | ROC AUC |
| --- | ---: | ---: | ---: | ---: |
| Training home-frequency baseline | 54.25% | 0.689776 | 0.248316 | 0.5000 |
| Fixed Elo baseline | 56.14% | 0.687541 | 0.247097 | 0.5666 |
| Daily historical logistic | 56.31% | 0.680494 | 0.243844 | 0.5688 |
| Preseason logistic | 56.06% | 0.679575 | 0.243334 | 0.5758 |

These tests did not choose a champion between issuance contracts. The original
predictions, coefficients, selections and hashes remain in
[`model_metrics.json`](../model_metrics.json),
[`preseason_metrics.json`](../preseason_metrics.json) and their saved replay files.
[Complete tables and reproduction](model-results.md).

The daily model lost to the home-frequency baseline in June and July; preseason
lost in July. Aggregate improvement does not imply reliable performance in every
month or individual game. [Block uncertainty and calibration](uncertainty.md).

## Development reuse and T1

2023/2024 were already development seasons; 2025 was already opened when T1 was
introduced. Every T1 result on those years is development evidence. Its pooled
2023/2024 log loss was 0.680243 versus P0's 0.685256. On reused 2025 data, T1's
log loss was 0.679001 versus 0.679575; its fortnightly interval against P0 crossed
zero. No model was promoted or recalibrated from that table.
[Full challenger results and 2020-label sensitivity](daily-challenger-results.md).

The secondary [precision study](precision-study.md) found only six occupied
14-day blocks in each first-1,000-game development analogue. Its simulations
showed substantial undercoverage under their stated Gaussian/dependence assumptions.
Those findings are conditional sensitivity results, not measured MLB false-positive
rates or 2027 power. More bootstrap draws do not create independent information.

## Prospective 2027 endpoint

The models and numerical policy remain fixed. The operational lock needs a
public verification receipt for its exact committed bytes before
`2027-01-01T00:00:00Z`. The one evidence cutoff is
`2027-10-04T00:00:00Z`; later observations cannot enter that snapshot.

Use the first 1,000 completed eligible regular-season games ordered by resolved
official date, then ascending numeric game ID, independently of forecast availability.
Resolve all preceding dates and the entire boundary date. Include March 24
opening night and source-backed season extensions; the initial final date is
September 26. Complete witnesses run from January 1 through the final verified
regular-season date. Unresolved eligibility, missing mandatory evidence, an
unfinished extension or fewer than 1,000 games means insufficient evidence.

A timely pair requires genuine P0 and T1 public availability under the resolved
schedule revision at least 60 minutes before start. Missing forecasts remain
in the 1,000-game denominator. No reconstructed replacement P0 enters paired
scores. Integrity checks include all genuinely issued protocol records from the
original lock-publication anchor through cutoff, including excluded, rejected
and noncohort records. Late-but-prestart records miss timeliness without
necessarily being after-start or future-input violations.

The unchanged numerical criteria are:

- Joint timely P0/T1 coverage at least 99%.
- Zero known future-input or after-start issuance violations.
- Paired T1 log-loss improvement over P0 at least 0.001, with the 14-calendar-day
  bootstrap 95% upper bound below zero; 10,000 draws, seed 20261112.
- Brier worsening no greater than 0.001 and ECE worsening no greater than 0.01.

Passing permits independent assessment; it does not automatically replace a
model. One immutable checkpoint binds the source snapshot, ledger prefixes,
models, code, calendar, cohort and selected event IDs. Reproduction reuses it.
Later corrections are audit-only; material later integrity discoveries can
withdraw an unsupported conclusion without another primary significance test.
[Checkpoint implementation contract](checkpoint.md).

## Limits

Historical records include later source corrections and cannot establish exact
contemporaneous announcement, completion or publication timing. Date-cluster and
calendar-block intervals do not identify future-season or roster uncertainty.
The 2020-label sensitivity retained 2020's influence in subsequent prior-year
features. No completed 2027 prospective evaluation or betting-return result is
established. Preserve unavailable scores and unknown coverage as explicit states.
