# Pitcher and bullpen challenger v1

Fixed before fitting on 2026-11-16. This is a separate research experiment;
P0, T1, their artifacts and the prospective endpoint remain unchanged.

Use the existing eligible Retrosheet games and a hash-pinned pitching download.
2015 supplies warmup and the fixed league strikeout-minus-walk / batters-faced
prior. Fit and score only 2016 onward. Actual starters are retrospective facts;
this is conditional on those pitchers starting, not a recreation of morning
announcements. Require a unique, matching starter for both teams; fail closed
on incomplete eligible-game pitching data instead of silently changing cohorts.

Compare the existing five-feature daily logistic model (C=0.01) with:

1. One starter feature: home minus away trailing-365-calendar-day K−BB/BF,
   shrunk with 100 BF toward the fixed 2015 prior. Include all earlier eligible
   appearances, including relief, by pitcher identity across team changes.
2. One workload feature: home minus away relief outs over the previous three
   calendar dates. This is workload, not a claim of actual bullpen availability.
3. Both additions, with the same fixed regularization and model family.

Freeze state for every game on a date, including doubleheaders. No current-game
statistics update that date's features. Keep openers and short starts. Use a
prior-only starter estimate when no previous appearance exists and report its
frequency. Workload has no injury, roster or reliever-quality adjustment.

Fit through 2022, score 2023; fit through 2023, score 2024; fit through 2024,
score 2025. All three are development comparisons: 2025 was already inspected.
Use identical games for each model, log loss/Brier/accuracy, fixed-band
calibration and paired 14-day block differences against the daily baseline.
No hyperparameter sweep or automatic promotion. Keep input hashes, versions,
coverage, missing-history rates and results. A favorable development result
still needs timestamped live inputs and a separately frozen prospective test.

Lineup features need identity/announcement evidence and a separate experiment.
Run lines and totals remain withheld under the existing failed calibration
checks. These win-model experiments cannot validate those markets.

Source reconciliation before fitting: two 2018 regular-season tiebreakers are
labeled `playoff` in the pitching table. Retain them only because their game IDs
are already in the validated regular-season cohort; accept regular/playoff rows
joined to that exact cohort. This adds no postseason games. Require complete
starter coverage and summed pitching runs to match every retained final score.
