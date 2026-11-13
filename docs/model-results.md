# Model results — frozen 2025 evaluation

The daily team model and the separately frozen preseason model both improved
held-out probability scores over the historical home-win-frequency baseline.
These are modest research baselines, not a claim of optimal MLB prediction,
betting profitability, pitcher awareness, or demonstrated 2027 performance.

## Final test results

All rows below use the same 2,426 eligible 2025 regular-season games. Lower log
loss and Brier are better; accuracy uses a fixed 0.5 threshold. The baseline
predicts the training home-win frequency (53.1567%) for every game, hence always
picks home. No model was chosen or retuned from these final-test results.

| Model | Accuracy | Log loss | Brier | ROC AUC | ECE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home-frequency baseline | 54.25% | 0.689776 | 0.248316 | 0.5000 | 0.0109 |
| Fixed Elo baseline | 56.14% | 0.687541 | 0.247097 | 0.5666 | 0.0423 |
| Daily team logistic | 56.31% | 0.680494 | 0.243844 | 0.5688 | 0.0202 |
| Fixed preseason logistic | 56.06% | 0.679575 | 0.243334 | 0.5758 | 0.0122 |

The preseason model's slightly lower 2025 log loss does not select it as a
champion over the daily model. They have different issuance contracts and both
were frozen before this test. The preseason track is the only one whose exact
inputs can currently be initialized with the available 2026 aggregate snapshot.

### Uncertainty

95% percentile intervals from 2,000 bootstrap resamples of complete game dates,
seed 42. The paired difference is model log loss minus baseline log loss:
negative favors the model. Resampling dates retains within-date dependence,
but does not resolve dependence across dates, selection uncertainty, or future
season/roster uncertainty. These are not confidence intervals for one game.

| Quantity | Daily team | Preseason |
| --- | ---: | ---: |
| accuracy | 54.37%–58.15% | 54.11%–58.01% |
| log_loss | [0.674127, 0.686863] | [0.674121, 0.685116] |
| brier | [0.240742, 0.246931] | [0.240637, 0.246059] |
| log_loss_difference_vs_baseline | [-0.014999, -0.003458] | [-0.015251, -0.005070] |

### Calibration and error slices

ECE is the count-weighted absolute gap in ten fixed probability bins, not a
standalone guarantee of calibration. Bins with few games are uncertain. The
constant baseline can have lower ECE while providing less useful discrimination.

| Model | Probability bin | Games | Mean predicted | Observed home wins |
| --- | --- | ---: | ---: | ---: |
| Daily | 20%–30% | 11 | 28.20% | 18.18% |
| Daily | 30%–40% | 104 | 36.26% | 36.54% |
| Daily | 40%–50% | 687 | 46.08% | 48.91% |
| Daily | 50%–60% | 1181 | 54.65% | 56.05% |
| Daily | 60%–70% | 402 | 63.53% | 61.19% |
| Daily | 70%–80% | 41 | 72.78% | 78.05% |
| Preseason | 30%–40% | 51 | 38.56% | 35.29% |
| Preseason | 40%–50% | 661 | 46.50% | 47.81% |
| Preseason | 50%–60% | 1393 | 54.58% | 55.06% |
| Preseason | 60%–70% | 321 | 63.10% | 66.98% |

Confusion matrices use rows actual away/home win and columns predicted away/home
win: daily `[[426,684],[376,940]]`; preseason `[[378,732],[334,982]]`. Thus the
respective false-home picks number 684 and 732; false-away picks 376 and 334.
The modest ROC AUC values show many genuinely uncertain matchups.

| 2025 month | Games | Daily accuracy | Daily log loss | Preseason accuracy | Preseason log loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2025-03 | 67 | 62.69% | 0.670946 | 65.67% | 0.672433 |
| 2025-04 | 391 | 59.34% | 0.668609 | 63.68% | 0.657849 |
| 2025-05 | 410 | 57.07% | 0.672413 | 55.37% | 0.680277 |
| 2025-06 | 396 | 52.78% | 0.696215 | 52.02% | 0.692024 |
| 2025-07 | 368 | 54.35% | 0.693149 | 51.90% | 0.691722 |
| 2025-08 | 420 | 57.86% | 0.681461 | 56.19% | 0.680666 |
| 2025-09 | 374 | 55.08% | 0.673306 | 55.35% | 0.676442 |

Both models weakened in June/July. This is a descriptive slice, not proof of a
cause or a reason to retune on the test set. March has only 67 games. The daily
model's 60–70% bin overestimated its observed win rate; preseason's same band
underestimated it. No post-holdout calibration adjustment was made.

## What was selected before the test

The original daily plan was committed as `45a4d69` before fitting; its
[evaluation design](evaluation.md#original-2025-test) is summarized in the current guide.
Daily validation selection was committed as `cde092f`.
The original preseason plan was committed as `3d6db03` before either test opened;
preseason code/selection was committed as `5e32102`. Original plan bytes and
hashes remain available in Git history.
The additional track was frozen before 2025 evaluation.

Daily candidate comparison: 17 configurations across home-frequency, Elo,
logistic, linear probability regression, decision tree, random forest, gradient
boosting, and a small neural network. Every family received the same full
feature set except the explicitly labeled Elo-only logistic comparison.

| Candidate | Pooled 2023–2024 validation log loss |
| --- | ---: |
| home_frequency | 0.692507 |
| elo | 0.690526 |
| logistic_core_C0.01 | 0.683679 |
| logistic_core_C0.1 | 0.683712 |
| logistic_core_C1 | 0.683716 |
| logistic_full_C0.01 | 0.680635 |
| logistic_full_C0.1 | 0.680704 |
| logistic_full_C1 | 0.680719 |
| linear_probability | 0.680655 |
| tree_2 | 0.682660 |
| tree_3 | 0.682564 |
| forest_3 | 0.681168 |
| forest_6 | 0.681590 |
| boosting_1 | 0.681479 |
| boosting_2 | 0.681139 |
| neural_8 | 0.680982 |
| neural_16 | 0.681006 |

`logistic_full_C0.01` had the lowest validation log loss and met the preset
simplicity rule (choose simpler models within 0.001). The difference from linear
regression was tiny and is not evidence of universal algorithm superiority.
The full feature set improved on Elo-only logistic in validation, but there was
no individual feature ablation proving that recent form or rest independently
helps. Learned coefficients are predictive associations, not causal effects.

Preseason tested only logistic C values 0.01, 0.1 and 1 under its separate,
bounded predeclared plan. Their validation log losses were approximately
0.685256, 0.685257 and 0.685257; C=0.01 was frozen. This track did not repeat the
full algorithm comparison because it reuses the smallest supported family for
a different issuance contract.

## Timing and sample sizes

Daily: 2015 warms team state; training labels start in 2016. Validation folds
train 2016–2022 / validate 2023 and train 2016–2023 / validate 2024. Both scalers
fit training rows only. The final evaluated coefficients fit 2016–2024.
Within 2025, earlier completed dates may update daily features, but no 2025 label
refits those coefficients. Every game on one date sees the same frozen state,
including doubleheaders. Historical final corrections and exact overnight
completion times are not reconstructed.

Preseason: target-season features come solely from the preceding full season.
The same folds and final label-training window apply; 2025 predictions use
2024 summaries and remain fixed for the season. Completed-later games and ties
can enter previous-year totals because they were resolved by next preseason.
The v1 eligible target-game set stays unchanged in both experiments.

| Season | Eligible game labels |
| --- | ---: |
| 2015 | 2,425 |
| 2016 | 2,426 |
| 2017 | 2,430 |
| 2018 | 2,429 |
| 2019 | 2,425 |
| 2020 | 896 |
| 2021 | 2,421 |
| 2022 | 2,429 |
| 2023 | 2,424 |
| 2024 | 2,426 |
| 2025 | 2,426 |

Final fitted evaluation training: **20,306 games**. Pooled validation:
**4,850 games**. Final holdout: **2,426 games** out of 2,430 published 2025 rows;
four suspended/completed-later games excluded. Entire daily source: 25,157
retained of 25,193 raw rows, excluding 35 later-completed games and one tie.
2020 is shortened and retained as frozen; an exclusion sensitivity experiment
was not run. Rule/roster changes across these years remain limitations.

## Exports and 2027 status

- `model_metrics.json` / `preseason_metrics.json`: full metrics, evaluated
  coefficients, feature order, dataset/plan/code/dependency hashes and provenance.
- `holdout_predictions.json` / `.csv`, `preseason_holdout_predictions.json`:
  saved honest held-out predictions plus outcomes and pregame features.
- `model_artifact.json`: daily configuration refitted on 2016–2025; 2025 state
  rolled forward with two offseason shrinkages, explicitly stale/hypothetical.
- `preseason_artifact.json`: preseason configuration refitted on 2016–2025,
  initialized using actual 2026 full-season summaries for all 30 franchises.
  Its 870 ordered team pairings are preliminary fixed preseason probabilities,
  not 2027 game-day probabilities.

Never use either deployment refit to regenerate the historical test. The
separate `evaluated_model` parameters in metrics reproduce the saved replay.
Raw-feature inference is `clip(sigmoid(intercept + coefficients · features),
0.01, 0.99)`; scaler effects are already folded into coefficients. Home and
away probabilities are complements for the same scheduled game; swapping
home/away creates a different venue assumption.

2026 aggregate input: 2,429 games; 28 teams played 162 and Yankees/Orioles 161.
No missing game is fabricated. The source cannot reconstruct Elo, recent form,
pitcher workload, lineups or an honest 2026 game-level test. Neither model has
been tested on 2026/2027 game outcomes. Both ignore roster changes, starter skill,
lineups, injuries, bullpen availability, weather and park/neutral-site specifics.
No historical starter-announcement archive was verified; retrospective actual
starters were deliberately excluded. The preseason model needs no guessed
current-game inputs, but this does not establish it as the strongest possible
MLB model or a sufficient game-day forecasting product.

The project documented its publication decision after evaluation: publish derived
probabilities for this personal noncommercial fan project, keep raw 2026 MLB
standings local, and assert neither a broad source license nor MLB endorsement.
`preseason_artifact.publication_status` records `derived_probabilities_only`.
This metadata-only revision did not change models, predictions or results; metric
code hashes identify the original evaluated code in commit `5e32102`. This report
does not grant source rights. Retrosheet attribution is mandatory:

> The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".

## Verification and reproduction

Ten model unit checks pass: target/future label isolation, same-date freeze,
append-future invariance, ordering, bad records, checksum rejection, offseason
shrinkage, calibration boundaries, previous-year-only joins, and all model-family
JSON inference parity. Some checks share a test function. An independent Node
calculation matches all 2,426 saved probabilities and all 870 projected pairings
for each track within 1e-12; deployment exports also match sklearn.

The approved free dependencies are pinned in `requirements.txt`, installed in
isolated `.venv` under Python 3.13. Training uses CPU only, seed42; no paid APIs
or frontend dependencies were added for training. Recorded reproduction commands:

```sh
.venv/bin/python -m unittest test_model test_preseason -v
.venv/bin/python train_model.py select
.venv/bin/python train_preseason.py select
# Both selection records committed before these two test evaluations:
.venv/bin/python train_model.py evaluate
.venv/bin/python train_preseason.py evaluate
```

The frozen daily CSV SHA-256 is `09fe76e3b2b5112e521e67e80c9b6198bef97dad9262c49f9441796b957e10e2`.
Preseason totals SHA-256 is `382d874f5eea1af584832ffc3c71bd2ecffab35edbe20f3b63c9225147e19f43`.
Raw archive checksums and retrieval times are preserved inside metric artifacts.
A freshly downloaded corrected source may differ; fail checksum checks rather
than silently claiming it reproduces this experiment. 2025 has now been used
and must never again be called an untouched test for further tuning.

## Remaining work and promotion limits

Independent project audits, live UI verification and public-source deployment
conditions belong to the project release gate and are not certified here.
Before operational 2027 use, save issued predictions with their exact model,
input date and schedule identity, then evaluate prospectively after outcomes.
A data/inference failure must produce unavailable status, not invented numbers.
Do not silently substitute the daily stale scenario for the preseason model.

Any starter/roster/park improvements need a new frozen development experiment
and a genuinely untouched later or prospective test. No paid-data search,
exhaustive hyperparameter sweep, postseason model, betting-return test, drift
monitoring, or player-level model was implemented. These omissions limit the
claim to tested, transparent team-level research baselines.
