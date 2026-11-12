# Frozen seasonal-reset daily challenger

Frozen 2026-11-12 after the follow-up council and Brain explicitly authorized
one challenger. Supersedes the three-feature T1 proposal for this experiment;
does not amend either original frozen plan. No pitcher/P1/P2 tournament.

## Prediction contract and exact features

Predict designated-home regular-season win probability using strictly earlier
official-date completed games. Use the existing eligible Retrosheet games and
full-season team summaries, with their frozen manifest checksums. Exclude tied,
suspended/later-completed or otherwise unsupported target games as before.
Full prior-year summaries can include later completions known by next preseason.

At EACH season start, for all 30 franchises:

- Elo = 1500, current games/wins/run differential = 0, recent history = empty,
  last game date = missing. No previous-season Elo is carried.
- Prior win rate = (previous wins + .5*previous ties + 15)/(previous games+30).
- Prior run differential = (previous RF-previous RA)/(previous games+30).

Five home-minus-away features, in this order:

1. Elo difference; K=20 and 35-point designated-home advantage in updates.
2. `(current wins + 30*prior win rate)/(current games+30)` difference.
3. `(current run differential + 30*prior run differential)/(current games+30)` difference.
4. Last 20 eligible games' run differential sum / (number of those games+20), difference.
5. Rest days capped at seven; use seven before the team's first game, difference.

This reuses v1's five signals and update constants, changing only the explicit
season reset and complete-summary initialization. Prior rates match the deployed
preseason feature definitions. Full-date state is frozen before all predictions
and Elo deltas; update after computing every game that date. Same-day game one
cannot affect game two. Never use current-game outcomes or updated standings.
Reset identically in EVERY historical and deployed season. 2026 totals initialize
2027 only; they cannot initialize a 2026 forecast.

Fit ONE StandardScaler + logistic regression with C=.01, max_iter=2000, seed42.
Fit scaling only on each training fold. Clip probabilities [.01,.99]. No feature,
regularization, window, calibration, or algorithm search after this freeze.

## Development comparison and sensitivity

Train 2016–2022 -> score 2023; train 2016–2023 -> score 2024. Refit 2016–2024
-> score 2025 **as already-used development data**. 2015 supplies prior history.
Reconstruct unchanged v1 feature/specification and P0 preseason specification
on exactly the same eligible games with identical training cutoffs; keep their
new comparison outputs separate from original artifacts. Match the 2025 reference
predictions to their original saved replay to prove reference fidelity.

Report all three models on all three development seasons: sample counts,
log loss, binary Brier, accuracy, AUC, confusion matrix, fixed-bin calibration
counts, ECE, Wilson observed-rate intervals and 7/14-calendar-day paired bootstrap
intervals versus BOTH comparators. Also report monthly differences/reversals.
Use the already-tested robustness routine, 10,000 draws and seed20261112.
Bootstrap significance on reused data does not establish independence.

2020 sensitivity: repeat the reset candidate's three fits with 2020 training
labels excluded, fit scaler only on remaining rows, keep correctly timed feature
histories unchanged. Report paired included-versus-excluded results as sensitivity,
not an extra selectable candidate. In particular, 2021 priors still reflect
2020; this is a label-inclusion check, not complete removal of pandemic influence.

Predeclared descriptive practical criteria, based ONLY on pooled 2023/24:
log loss at least .001 below same-information P0; neither season more than .002
worse than P0; Brier no more than .001 higher; ECE no more than .01 higher.
Report the same comparisons with v1, but do not require beating its unavailable
carried-Elo deployment inputs merely to collect shadow evidence. A pass is a
development result, not promotion or verified future skill. Publish failures.
2025 must not select, retune or promote the candidate. Do not fit a calibrator.

## Export, initialization and coverage

After development, fit the frozen included-2020 configuration on 2016–2025 for
an **experimental shadow** artifact. Initialize season2027 from actual2026
summaries with Elo1500 and no fabricated2026 individual game history. Export raw
linear coefficients, feature order, exact update constants, hashes, prior-derived
initial team state and inference vectors. No raw MLB standings redistribution.
Report that both deployed comparison coefficients stop at2025: no2026 labels
are available, even though2026 aggregate inputs are available.

Data owns calendar/completion coverage verification. The model's date update
accepts a complete verified date batch (including an explicitly verified empty
date), deduplicates/rejects repeat games, and refuses out-of-order or future
state use. Do not infer that a missing row means no game occurred. Require
coverage verified through the prior calendar date for operational scoring.
Initial state is marked through December31 before the target season; calendar
advancement to an actual forecast must be verified from schedule/results.
If current-state coverage, identity or prior-year inputs are unavailable, return
an unavailable daily score and an explicit reason; App may separately issue the
already-labeled P0 preseason fallback. Count fallback and missing forecasts.

Required checks: season reset, target/future-label invariance, date batch and
doubleheader behavior, complete-summary joins, repeat/missing/out-of-order batch
rejection, missing team rejection, honest2027 initialization, all evaluated and
exported probabilities matching independent inference. Zero known chronology or
parity failures. Frozen v1/preseason artifacts and review scores remain unchanged.
No live superiority claim follows from replay or synthetic feed/ledger checks.

## Frozen prospective evaluation rule

Primary comparator: the unchanged issued P0 preseason model, with exact version
and artifact hash recorded at launch. New reset model remains experimental shadow;
v1's stale scenario is not the operational comparator. Shadow can start after
feed, source-use, identity, schedule eligibility, initialization, parity and
immutable-ledger checks pass; a 2026 game-level test is NOT an additional mandatory
prerequisite. Any later 2026 analysis must disclose prior source/aggregate inspection.

Intended cutoff = 60 minutes before the then-scheduled first pitch; state uses
only completed earlier official dates. Freeze models before first2027 regular-
season game. Save intended cutoff, actual calculation/publication receipt,
schedule revision/status, input cutoff and hashes, both predictions and fallback
reason, model version, identity and any manual-capture disclosure. Late records
are late/missed, never backdated. Preserve rescheduling revisions; the primary
record is the last valid issue for the resolved schedule before its cutoff.
Starter scratches do not alter this team-only model. Append outcomes separately.

Primary endpoint: all eligible2027 games with official dates through **July31,
2027**, analyzed once after they settle. Minimum1,000 completed eligible games;
otherwise evidence is incomplete. Do not shorten or extend the date window in
response to scores. Include missed forecasts in coverage denominator; paired
scores use the clearly reported jointly timely-issued set, and report P0 over
the full eligible set as a missingness diagnostic. No retrospective imputed
prediction is counted as genuinely issued. Record coverage by month/team/status.

Proposed prospective promotion gates, frozen here: >=99% timely probability
coverage; zero known future-input/after-start violations; paired log-loss gain
>=.001 vs P0 with14-calendar-day bootstrap95% interval below zero; Brier at most
.001 worse; ECE at most .01 worse. Show sparse calibration bins and subgroup
coverage; these numerical tolerances are engineering choices, not a guarantee
of power or sample sufficiency. Gate failures mean no promotion. Passing enables
independent review, not automatic replacement or an automatic95 review score.
No optional stopping/repeated performance-based promotion decisions. Operational
integrity failures may stop shadow issuance; preserve all records and disclose.

## Scope and artifacts

One new seasonal-reset script/test module, separate metrics/replay/shadow artifact
and report; reuse existing scoring and robustness utilities. No new packages,
paid data, file moves, pitcher collection, broad parameter search or overwrite of
old evidence. All new retrospective results are development; actual future
issued forecasts are the source of fresh prospective evidence.
