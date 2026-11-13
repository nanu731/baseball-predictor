# Proposed bounded follow-up after independent review

Status: **proposal only; no training, evaluation, or model replacement authorized
by this document**. Written 2026-11-12 after reviews
[Baseball](history/reviews/AUDIT_R1_BASEBALL.md), [ML](history/reviews/AUDIT_R1_ML.md), and
[Statistics](history/reviews/AUDIT_R1_STATISTICS.md). Brain/council should approve or amend this
protocol before execution. Numerical gates below are proposed engineering
decisions, not measured findings or guarantees.

## Preserve the evidence

Keep both v1 plans, selections, coefficients, metrics, replay files and deployment
artifacts byte-for-byte unchanged. New analyses get separate files. The original
2025 evaluation remains the original frozen test; **2025 is now used data**.
Any new 2025 comparison is explicitly post-evaluation exploratory evidence.
2023/2024 are also previously used development seasons, not new untouched tests.
No score, review grade, or additional bootstrap makes these seasons untouched.

The reviewers independently reproduced the existing results and found no
numerical/model-leakage defect. The follow-up addresses evidence breadth and
operational usefulness; it does not repair an alleged invalid original result.

## A. Supplement existing evidence without fitting anything

Input: the two committed 2025 replay files and their saved baseline probabilities.
Produce one supplementary JSON/report, labeled post-evaluation diagnostics.

- Recompute paired model-minus-baseline log loss and Brier with nonoverlapping
  7- and 14-**calendar-day** blocks anchored at the first eligible game date.
  Keep all games in each block together, including the final partial block.
  Use 10,000 bootstrap draws, seed 20261112, aggregating sums/counts before dividing.
  Report dates, games, number of blocks and percentile 95% intervals.
- Report each month's paired baseline difference, and leave-one-month-out
  aggregate differences. These are sensitivity descriptions, not model selectors.
- Retain the original ten fixed probability bins. Add counts, observed-rate
  Wilson intervals explicitly labeled independent-binomial approximations, and
  14-day block bootstrap intervals for observed-minus-predicted gaps where
  resamples contain that bin. Report the valid-resample fraction; mark bins
  with fewer than 100 games as sparse. Do not merge bins after seeing outcomes.
- Do not refit coefficients, fit a calibrator, choose a model, or overwrite v1
  intervals. Explain that few fortnightly blocks and between-season changes
  remain unmeasured uncertainty. Both reviewers already found reassuring longer-
  block results; this step archives reproducible delivered evidence, not novelty.

## B. One matched retrospective development experiment

Follow-up advisor/peer-review preference narrows the immediate proposal to
**one new challenger, T1**, with P0 and frozen v1 as references. P1, P2 and S1
below are deferred descriptions, not an authorized search. Chairman/council
approval is still pending. Part A was separately authorized and completed in
`ROBUSTNESS_REPORT.md`; no challenger has been trained.

Use the existing eligible game labels and source hashes. Candidate forms and
constants are fixed below. No new family/grid/dependency search: every fitted
candidate uses the existing training-only scaler and logistic regression,
C=0.01, max_iter=2000, seed42, probability clipping [.01,.99].

With the three-year candidate deferred, compare on the existing training labels:
2016–2022 -> 2023, then 2016–2023 -> 2024. Report each fold and pooled scores.
The P0 reference and frozen v1 specification use identical eligible games; the
v1 daily reference remains historical because its 2027 Elo state is unavailable.
Include training home-frequency on the same rows. Keep new fit outputs separate
from v1 files. Do not alter v1's evaluated or deployed coefficients.

| ID | Fixed inputs | Purpose |
| --- | --- | --- |
| P0 | Existing one-year shrunk win-rate and run-differential differences | Refit reference matching the deployed preseason information contract |
| P1 (deferred) | Only the existing one-year shrunk run-differential difference | Test whether the second prior feature earns its complexity |
| P2 (deferred) | Three-year weighted win-rate and run-differential differences | Test a stronger history-based preseason alternative available at the same issuance time |
| T1 | P0 plus one current-season run-differential adjustment | Smallest genuinely updating team challenger without reconstructing missing 2026 Elo |
| S1 (deferred) | T1 plus one earlier-history starter-skill difference | Conditional starter experiment, subject to the data gate below |

If separately approved later, P2 needs a new matched training-window decision
because 2015–2017 provide its first three years of history. Years S-1/S-2/S-3
have weights 3/2/1. First compute each year's two
shrunk rates using the existing 30-game formulas, then take their weighted mean
divided by six. This deliberately gives the shortened 2020 rate its existing
shrinkage rather than treating missing games as played. Do not tune weights.

For T1, let `r_prior=(previous_RF-previous_RA)/(previous_GP+30)`. For each team,
using only eligible games on strictly earlier dates in the current season:

`adjustment = (current_run_differential - current_games*r_prior)/(current_games+30)`.

Add home adjustment minus away adjustment to P0's two features. It is exactly
zero on opening day, and can be initialized from the actual 2026 summaries
without inventing Elo or recent-game history. Reset counters each season.
Freeze whole dates; no doubleheader game-one result enters game two. Exclude
ambiguous later-completed games consistently with v1. Live processing must
record actual completion/data-availability before updating the next date.

### B1. 2020 sensitivity, narrowly defined

For P0 and T1 only, repeat both development folds after removing **2020 labels
from fitting**, keeping the scaler fit restricted to retained training rows.
Features retain their correctly timed history, including 2020. This isolates
training-label sensitivity; it does **not** remove every pandemic influence,
particularly 2021 prior features. Also report performance by validation month.
Do not choose a training window from the 2025 result. A complete no-pandemic-
history experiment would require an additional protocol and is out of scope.

### B2. Selection limits

Publish all candidates and failed data gates. A candidate can earn **shadow
testing**, not a demonstrated 2027 superiority claim, if its pooled 2023/24 log
loss improves its matched reference by at least .001 and neither fold worsens
by more than .002. The immediate T1 comparison is with P0 on identical eligible
rows; frozen v1 is an additional historical reference. Prefer fewer inputs
within .001; no model may be chosen from
2025 comparisons. Sensitivity variants are diagnostic, not extra candidates.

After recording the development decision, optionally run each fixed candidate
once on 2025 with training through 2024 and label the entire table
**exploratory on an already-used season**. Preserve every result and do not
promote, retune or add features in response to this table. Existing frozen v1
probabilities remain the published original evidence.

## C. Pitcher gate and exact narrow feature hypothesis

Deferred from the immediate T1 experiment. Do not collect or train this extension
as part of approving T1 alone.

The subsequent [pitcher-source research](PITCHER_RESEARCH.md) verified a 2024
annual CSV with `gid`, `id`, `team`, `p_seq`, `stattype`, `p_bfp`, `p_w`, `p_k`,
`p_gs`, `date`, and `gametype`. Filter `stattype=value`, `gametype=regular`;
cross-check `p_seq=1` with `p_gs=1` for actual starters. Pitcher `id` persists
through trades. Game-log fields 102/104 provide an independent starter check.
The historical `pitching.zip` endpoint was reachable, but full archive integrity
and all required seasons still need verification. Chadwick's pinned
`key_retro`/`key_mlbam` bridge requires its ODC attribution for live joins.
Retrosheet 2026 endpoints returned 404; one successful MLB player game-log probe
does not establish a complete permitted bulk source. These findings narrow the
collector work; they do not lift any historical-announcement or current-data gate.

Research/Data must first verify the Retrosheet per-appearance pitching CSV
schema, coverage and definitions; no columns are assumed to exist merely from
their likely names. Required fields: stable pitcher/game IDs, official date,
role/start indicator, batters faced, strikeouts and walks, plus reliable joining
to game outcomes and suspension/completion exclusions. Validate duplicate rows,
nonnegative integer counts and reconciliation with documented source totals.
Record source hashes and licenses/attribution. No paid sources or packages.

If those fields are verified, define one transparent skill quantity for each
actual historical starter using all of their appearances on strictly earlier
dates in the preceding 365 days:

`skill = (strikeouts - walks + 100*league_prior_rate)/(batters_faced + 100)`.

`league_prior_rate` is the previous full season's league (SO-BB)/BF, computed
without target-season outcomes. The S1 added feature is home minus away skill.
The 100-batter pseudo-sample is fixed, not tuned. Exclude later-completed games
from appearance histories when true availability cannot be reconstructed.
Unknown prior history shrinks to the prior; missing identity or unavailable
source data uses the T1 fallback rather than an invented pitcher. Record each
fallback reason and exposure count. No ERA/FIP, lineup, bullpen or fatigue
features in this bounded round.

**Historical actual starters are a conditional information assumption.** Report
S1 separately as “assuming the eventual starter was known”; it is not a verified
historical announced-starter backtest or a formal upper bound on accuracy.
Its increment can establish an association under that assumption, not actual
live incremental benefit. Compare conditional S1 and T1 on identical games,
and report the full-universe fallback mixture and coverage separately.

Do not initialize 2027 pitcher histories from stale 2025 appearances. Current
2026 individual histories must be verified before S1 can run as a current
365-day-history model. Otherwise keep it an offline conditional experiment and
serve/shadow T1. A current-season-only cold start would be a different training
contract and is not silently substituted. Source/data gate failure does not
block A, B's P/T candidates, or the prospective archive.

## D. Actual deployment-matched prospective contract

App/Data own a durable, append-only forecast ledger and status eligibility.
Model Lab supplies the scorer/version and a read-only outcome evaluation.
Use a fixed intended issuance cutoff **60 minutes before scheduled first pitch**
for the comparison; state features use only completed earlier official dates.
Archive both frozen P0/reference and each approved shadow prediction at that
same cutoff, for the same game, with cutoff and actual creation timestamps,
source snapshot hashes, features/fallback reason, model hash, schedule revision,
scheduled start and status. A late run is recorded as a missed cutoff, never
backdated. Synthetic tests must be labeled synthetic and excluded from results.

Record probable starters as observed at issuance. Never rewrite a forecast when
the starter changes. A genuine postponement/reschedule creates a revision and
preserves the original. Define the primary prediction as the last valid issued
revision before the rescheduled game's cutoff, based only on known schedule
changes, not outcomes. Suppress cancelled/postponed actionability, distinguish
started/final archived forecasts, and append final results separately. Same-day
pitcher changes are evaluated as forecast-input errors, not retrospectively fixed.

Lock the chosen shadow configuration before the first 2027 regular-season game.
Primary prospective checkpoint: the first 1,000 completed eligible regular-
season games after that lock, counted independently of whether the challenger
successfully predicted them. Report missed-cutoff/data coverage over that full
denominator; paired metrics use the explicitly reported jointly available set.
Do not move the checkpoint based on performance. If fewer games are available,
report incomplete evidence. Keep coefficients fixed through that checkpoint;
team/pitcher history may update only by the approved online rule.

Proposed promotion gates at that checkpoint: >=99% timely probability coverage;
zero known future-input/after-start issuance violations; log-loss improvement
>=.001 over matched P0, with paired 14-calendar-day bootstrap 95% interval below
zero; Brier no worse by more than .001. Report calibration/counts and full failure
coverage even if a gate fails. S1 also needs >=200 games with both genuine
announced starters and valid history, and its comparison with T1; otherwise its
increment remains inconclusive. These thresholds are policy proposals, not a
power calculation or a promise that 1,000 games will settle the question.
Do not repeatedly inspect performance to choose when to promote. An operational
safety issue may stop serving; preserve issued forecasts and record the stop.

## What can actually be established now

- **Today without new fitting:** reproduce longer-block and calibration
  uncertainty from saved forecasts; verify ledger behavior with labeled fixtures.
- **Today after approval and available data checks:** compare fixed retrospective
  alternatives and 2020-label sensitivity; assess conditional pitcher signal
  if source fields/coverage pass. These remain exploratory development evidence.
- **Today operationally:** implement and verify an updateable T1 state path
  and archive actual preseason issuances; this demonstrates machinery, not
  realized forecast quality. Live-source permissions/availability remain a gate.
- **Only after future games:** establish prospective timing/coverage, starter
  announcement fidelity and relative out-of-sample probability quality. Neither
  the currently available team summaries nor an 82.6/95 review score supplies
  that evidence. 2026 has also been explored in research; do not casually relabel
  it an untouched replacement holdout if game-level data later arrive.

## Proposed scope and deliverables after approval

Reuse `train_model.py` scoring/metrics and `train_preseason.py` joins as read-only
helpers. New `analyze_robustness.py` + small deterministic tests produce separate
supplementary artifacts. One new bounded challenger script/tests produces
separate candidate manifests, predictions and report; no changes to v1 outputs.
Data owns the pitcher collector/contract, App/Data own the ledger and live-state
feed, Model Lab owns inference parity and retrospective/prospective scoring.
No file moves, new packages, paid services, deep models, new broad search,
postseason extension or betting evaluation. Council approves execution first.
