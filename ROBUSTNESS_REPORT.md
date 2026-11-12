# Post-evaluation robustness supplement

These are descriptive analyses of the already-opened 2025 predictions. No model
was trained, selected, recalibrated or replaced. Original metrics and artifacts
remain unchanged. Negative paired loss differences favor the model over the
training home-frequency baseline. Both tracks contain the same 2,426 games.

## Weekly and fortnightly uncertainty

Nonoverlapping calendar blocks begin on the first eligible date, 2025-03-18.
The last partial block is retained. Resample complete blocks with replacement,
10,000 draws, seed 20261112, and divide summed losses by summed game counts.
Intervals are percentile 95% bootstrap intervals, not future-season guarantees.

| Track | Calendar days/block | Blocks | Paired log-loss difference 95% | Paired Brier difference 95% |
| --- | ---: | ---: | --- | --- |
| daily | 7 | 28 | [-0.015757, -0.002444] | [-0.007586, -0.001169] |
| daily | 14 | 14 | [-0.014732, -0.003438] | [-0.007113, -0.001638] |
| preseason | 7 | 28 | [-0.015884, -0.004316] | [-0.007762, -0.002100] |
| preseason | 14 | 14 | [-0.015904, -0.003938] | [-0.007789, -0.001907] |

These broader blocks preserve more schedule dependence than individual-date
resampling. The small number of fortnightly blocks limits precision; neither
method estimates year-to-year, roster-change or model-selection uncertainty.
No model promotion is decided from these intervals.

## Monthly baseline comparisons

| Track | Month | Games | Model-minus-baseline log loss | Model-minus-baseline Brier | Log-loss difference excluding month |
| --- | --- | ---: | ---: | ---: | ---: |
| daily | 2025-03 | 67 | -0.010044 | -0.004955 | -0.009260 |
| daily | 2025-04 | 391 | -0.013762 | -0.006633 | -0.008421 |
| daily | 2025-05 | 410 | -0.020881 | -0.010071 | -0.006923 |
| daily | 2025-06 | 396 | 0.002668 | 0.001293 | -0.011613 |
| daily | 2025-07 | 368 | 0.005220 | 0.002609 | -0.011875 |
| daily | 2025-08 | 420 | -0.010372 | -0.005134 | -0.009054 |
| daily | 2025-09 | 374 | -0.017443 | -0.008315 | -0.007795 |
| preseason | 2025-03 | 67 | -0.008558 | -0.004216 | -0.010247 |
| preseason | 2025-04 | 391 | -0.024522 | -0.011957 | -0.007449 |
| preseason | 2025-05 | 410 | -0.013017 | -0.006393 | -0.009628 |
| preseason | 2025-06 | 396 | -0.001524 | -0.000763 | -0.011893 |
| preseason | 2025-07 | 368 | 0.003793 | 0.001908 | -0.012703 |
| preseason | 2025-08 | 420 | -0.011166 | -0.005465 | -0.009998 |
| preseason | 2025-09 | 374 | -0.014307 | -0.006987 | -0.009452 |

## Calibration uncertainty

Wilson intervals approximate independent binomial outcomes within each fixed
probability bin. Baseball outcomes are dependent, so these are reference
intervals, not dependence-adjusted guarantees. The accompanying fortnightly
bootstrap interval describes the observed-minus-mean-predicted gap; resamples
with no games in that bin are excluded and their valid fraction is reported.
A gap above zero indicates underprediction of home wins within that bin.
Sparse bins (<100 games) cannot support precise calibration conclusions.

| Track | Bin | Games | Predicted | Observed | Observed Wilson 95% | Gap block 95% | Valid draws | Sparse |
| --- | --- | ---: | ---: | ---: | --- | --- | ---: | --- |
| daily | 20%–30% | 11 | 28.2% | 18.2% | [5.1%, 47.7%] | [-29.3%, 34.8%] | 99.2% | yes |
| daily | 30%–40% | 104 | 36.3% | 36.5% | [27.9%, 46.1%] | [-8.3%, 9.0%] | 100.0% | no |
| daily | 40%–50% | 687 | 46.1% | 48.9% | [45.2%, 52.6%] | [-0.4%, 6.2%] | 100.0% | no |
| daily | 50%–60% | 1181 | 54.7% | 56.1% | [53.2%, 58.9%] | [-1.3%, 3.7%] | 100.0% | no |
| daily | 60%–70% | 402 | 63.5% | 61.2% | [56.3%, 65.8%] | [-7.7%, 3.3%] | 100.0% | no |
| daily | 70%–80% | 41 | 72.8% | 78.0% | [63.3%, 88.0%] | [-6.1%, 15.4%] | 100.0% | yes |
| preseason | 30%–40% | 51 | 38.6% | 35.3% | [23.6%, 49.0%] | [-11.8%, 5.5%] | 100.0% | yes |
| preseason | 40%–50% | 661 | 46.5% | 47.8% | [44.0%, 51.6%] | [-3.1%, 5.4%] | 100.0% | no |
| preseason | 50%–60% | 1393 | 54.6% | 55.1% | [52.4%, 57.7%] | [-2.1%, 3.4%] | 100.0% | no |
| preseason | 60%–70% | 321 | 63.1% | 67.0% | [61.7%, 71.9%] | [-1.6%, 9.2%] | 100.0% | no |

The original fixed bins and forecasts were retained. No reliability curve was
used to adjust probabilities. JSON also includes log-loss, Brier and accuracy
block intervals, exact point estimates, source hashes and the preserved-artifact
checksums. Run `.venv/bin/python analyze_robustness.py` to reproduce these files.

Checks cover hand-computable calendar grouping, paired-identical forecasts,
determinism, interval/count validity and rejection of malformed replay rows.
This supplement does not perform 2020 training sensitivity, fit challengers,
validate pitcher availability or establish prospective 2027 performance.
