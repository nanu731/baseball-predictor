# Pitcher and workload development results

Measured 2026-11-16 under the [predeclared protocol](pitcher-experiment.md).
These are retrospective comparisons conditional on actual starters. All scored seasons
are development evidence; 2025 is reused. No model is promoted.

| Year | Model | Games | Accuracy | Log loss | Difference vs daily | Paired 14-day 95% interval |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 2023 | daily baseline | 2424 | 55.57% | 0.680272 | +0.000000 | +0.000000 to +0.000000 |
| 2023 | starter | 2424 | 56.60% | 0.677482 | -0.002790 | -0.006478 to +0.001483 |
| 2023 | bullpen | 2424 | 55.65% | 0.680321 | +0.000049 | -0.000007 to +0.000112 |
| 2023 | starter and bullpen | 2424 | 56.35% | 0.677567 | -0.002705 | -0.006399 to +0.001555 |
| 2024 | daily baseline | 2426 | 55.44% | 0.680998 | +0.000000 | +0.000000 to +0.000000 |
| 2024 | starter | 2426 | 56.88% | 0.679017 | -0.001981 | -0.003911 to +0.000110 |
| 2024 | bullpen | 2426 | 55.69% | 0.680983 | -0.000015 | -0.000083 to +0.000058 |
| 2024 | starter and bullpen | 2426 | 56.76% | 0.679008 | -0.001990 | -0.003912 to +0.000101 |
| 2025 | daily baseline | 2426 | 56.31% | 0.680494 | +0.000000 | +0.000000 to +0.000000 |
| 2025 | starter | 2426 | 55.89% | 0.680001 | -0.000494 | -0.002780 to +0.001730 |
| 2025 | bullpen | 2426 | 56.18% | 0.680415 | -0.000079 | -0.000220 to +0.000056 |
| 2025 | starter and bullpen | 2426 | 55.81% | 0.679949 | -0.000545 | -0.002835 to +0.001690 |

Starter history lowered log loss in each evaluated season, but every challenger
interval includes zero. Workload alone contributed little. The 2025 daily
baseline reproduces the original daily evaluation log loss. Accuracy did not
consistently improve; choosing a model after these comparisons would require
new prospective evaluation. None of these results establish betting profitability.

## Coverage and reproducibility

All retained games have two matched actual starters; summed pitching runs
reconcile to retained final scores. Two 2018 tiebreakers use Retrosheet’s
`playoff` label and are retained by their already-validated game IDs. No
postseason games were added. Same-date and future-data independence, window
expiry, missing starters and mismatched source scores have regression tests.

- 2023: 62 of 4848 starters had no earlier eligible batters faced in the 365-day window and used the prior.
- 2024: 74 of 4852 starters had no earlier eligible batters faced in the 365-day window and used the prior.
- 2025: 66 of 4852 starters had no earlier eligible batters faced in the 365-day window and used the prior.

Fixed eligible-2015 K−BB/BF prior: 0.12730566.

The [source report](input-research.md) covers licensing, actual-starter timing,
excluded-game workload, 2020 exposure, lineup deferral and live identity needs.
Machine-readable outputs and source/code/protocol hashes:
[pitcher_research.json](../pitcher_research.json). Existing dependencies suffice.

Reproduce after downloading the pinned Retrosheet pitching archive:

```sh
.venv/bin/python train_pitcher.py --pitching /path/to/pitching.zip
```

The script writes only its separate research output. It never refits or replaces
the deployed artifacts. Run-line and total recommendations remain withheld.
