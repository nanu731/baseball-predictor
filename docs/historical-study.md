# Proposed historical transport study

Status: **not executed**. This records a bounded older-era P0/T1 study design,
not additional model results, production authorization or a fresh prospective
reserve. Existing specifications were chosen using 2016–2025 information;
fitting older coefficients cannot erase that later-era design exposure.

## Data and exposure prerequisites

The existing recorded game dataset covers 2015–2025 and team totals cover
2015–2026. Those years have already contributed fitting, selection, evaluation,
exploratory reuse or initialization. No retained 2005–2014 season archives or
complete pitcher-appearance table were found in the recorded local inventory.
The earlier 2024 pitching schema inspection establishes schema knowledge only;
no retained copy or complete multi-year appearance dataset was located.

A separate portfolio export contains 2010–2014 filenames. Their contents,
provenance and prior influence were not established. Unused-reserve status
therefore remains unknown across people, projects and machines. Classify prior
exposure before calling any older evaluation independent; unknown exposure
limits that claim without making a transparently labeled replay illegitimate.
No 2005–2014 outcome or performance analysis is recorded here.

Acquisition would require preserved raw archives, URLs, actual retrieval times,
hashes, attribution, complete season summaries and reconciled exclusions. The
production collector intentionally rejects pre-2015 inputs; use a separate
adapter and output location rather than weakening its guards. Validate the
Retrosheet `FLO` to `MIA` franchise continuity across 2012 while preserving raw
game IDs. The existing Oakland mapping alone is insufficient.

## Prespecified P0/T1 comparison

| Fold | Prior/history starts | Fitted label seasons | Evaluation season |
| --- | --- | --- | --- |
| 1 | 2005 | 2006–2011 | 2012 |
| 2 | 2005 | 2006–2012 | 2013 |
| 3 | 2005 | 2006–2013 | 2014 |

Run all three folds as one frozen batch. Do not inspect the first fold and alter
later choices. Refit both specifications only on each fold's earlier labels;
within a season, T1 state may update from strictly earlier eligible dates.
Reuse the exact two P0 features and third T1 adjustment, 30-game shrinkage,
training-only StandardScaler, logistic `C=0.01`, `max_iter=2000`, seed 42 and
probability clipping `[0.01, 0.99]`. No alternative model, feature, calibrator,
window or deployment-coefficient substitution belongs to this proposal.

Include a training-home-frequency baseline on identical rows. Report every
season, pooled game-weighted T1-minus-P0 log loss, Brier, fixed-bin calibration,
ECE, accuracy, AUC, monthly/team coverage, exclusions and unfavorable results.
Use paired 14-calendar-day block percentile intervals with 7-day sensitivity:
10,000 draws, season-specific blocks, seed `20261112 + season`, shared across
compared models and metrics. Keep offseasons out of within-season blocks.
Report occupancy, valid draws and sparse bins; do not tune after opening results.

The recorded descriptive tolerances are pooled loss difference <= -0.001, no
season worse by > 0.002, pooled Brier difference <= 0.001 and ECE difference
<= 0.01. Crossing-zero intervals leave directional uncertainty unresolved even
when point tolerances pass. These are engineering tolerances, not 2027 power
calculations or a replacement for the prospective endpoint. Preserve fitted
coefficients, transforms, predictions, exclusions and data/code/plan hashes.

## Conditional pitcher extension

This is a separate unexecuted proposal requiring complete 2005–2014 appearance
records and verified joins. Freeze its inclusion before scoring the reserve.
Starting it after seeing P0/T1 results makes the reserve development data for
that later choice.

For the eventual actual starter, sum all appearances on eligible earlier dates
in the preceding 365 days:

`skill = (K - BB + 100 * prior_league_rate) / (BF + 100)`

The prior is the previous full season's regular-season `(K-BB)/BF`; intentional
walks already present in BB are not counted twice. Add home-minus-away skill
to T1 using the same fitting settings. A genuinely known zero-history pitcher
gets the prior; missing identity/prior/coverage uses an explicitly recorded T1
fallback. Retain short starts, trade-stable player IDs and date-batch freezing.

Compare the extension with a T1 fit on identical available training rows and
identical usable test games. Also report the full-universe extension/fallback
mixture and all missing/usable counts. Verify actual CSV fields, `value` and
`regular` rows, K/BB/BF ranges, duplicate identities, starter-role agreement,
season totals and exclusion reconciliation. Name-only joins are insufficient.

Actual historical starters remain a conditional information assumption, not an
archived announcement available before issuance or a formal accuracy upper bound.
A 365-day live model also needs current pitcher histories and authentic issuance
records. Source schema knowledge alone cannot supply them.

## Interpretation

Older rosters, rules and run environments differ from 2027. Three historical
seasons cannot identify that future uncertainty; corrected historical records
also lack contemporaneous announcement, completion and correction timestamps.
This proposal changes neither original 2025 evidence nor the frozen prospective
cohort, cutoff, model or numerical policy. No retrieval, fitting or scoring is
performed by this document. [Pitcher sources](pitcher-data.md) ·
[Current model definitions](model.md) · [Evaluation](evaluation.md).
