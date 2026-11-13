# Secondary precision assessment — development information only

This study follows the committed `PRECISION_STUDY_PLAN.md`. It does not change the primary endpoint,
supply another promotion attempt, or establish 2027 power or real-world interval coverage.

## Observed development analogues

Each row uses the first 1,000 saved development games, ordered by date and historical string ID.
Differences are T1 minus P0 log loss. Negative values favor T1.

| Year | Date span | Calendar / occupied blocks | Count-effective blocks | Difference | 95% interval | Width | Valid draws |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| 2023 | 2023-03-30–2023-06-13 | 6 / 6 | 5.64 | -0.004281 | [-0.007058, -0.001538] | 0.005521 | 100.0% |
| 2024 | 2024-03-20–2024-06-11 | 6 / 6 | 5.70 | -0.007052 | [-0.011911, -0.002672] | 0.009239 | 100.0% |

Ten thousand resamples reuse these same few blocks; they do not create new independent information.
Count-effective blocks summarize unequal game counts only and do not estimate independence.

The observed widths are about 5.5 and 9.2 times the frozen 0.001 practical-gain
threshold. Although both development intervals favor T1, they describe already-used
development cohorts and do not establish fresh prospective skill.

## Conditional simulation scenarios

Two thousand Gaussian block-mean replicates per year/dependence scenario; fixed observed block counts.
Marginal block-mean SD is calibrated separately from each development year's occupied blocks.
Rho 0.5 is assumed adjacent-block dependence, not an estimated MLB correlation.
The full JSON includes counts, Monte Carlo SEs and Wilson intervals for all proportions.

| Calibration year | Assumed rho | Assumed true difference | Interval coverage (MC 95% interval) | Upper bound < 0 | Both loss conditions (MC 95% interval) | Median interval width |
| --- | ---: | ---: | --- | ---: | --- | ---: |
| 2023 | 0.0 | 0.000 | 85.4% [83.8%, 86.9%] | 7.3% | 7.2% [6.2%, 8.5%] | 0.005167 |
| 2023 | 0.0 | -0.001 | 85.4% [83.8%, 86.9%] | 19.2% | 19.1% [17.5%, 20.9%] | 0.005167 |
| 2023 | 0.0 | -0.005 | 85.4% [83.8%, 86.9%] | 90.7% | 90.7% [89.3%, 91.9%] | 0.005167 |
| 2023 | 0.5 | 0.000 | 61.0% [58.8%, 63.1%] | 20.2% | 20.1% [18.4%, 21.9%] | 0.004293 |
| 2023 | 0.5 | -0.001 | 61.0% [58.8%, 63.1%] | 31.8% | 31.7% [29.7%, 33.8%] | 0.004293 |
| 2023 | 0.5 | -0.005 | 61.0% [58.8%, 63.1%] | 85.8% | 85.8% [84.2%, 87.3%] | 0.004293 |
| 2024 | 0.0 | 0.000 | 86.3% [84.7%, 87.7%] | 7.0% | 7.0% [6.0%, 8.3%] | 0.008856 |
| 2024 | 0.0 | -0.001 | 86.3% [84.7%, 87.7%] | 12.3% | 12.2% [10.9%, 13.8%] | 0.008856 |
| 2024 | 0.0 | -0.005 | 86.3% [84.7%, 87.7%] | 54.0% | 54.0% [51.9%, 56.2%] | 0.008856 |
| 2024 | 0.5 | 0.000 | 60.9% [58.7%, 63.0%] | 18.4% | 18.4% [16.7%, 20.1%] | 0.007224 |
| 2024 | 0.5 | -0.001 | 60.9% [58.7%, 63.0%] | 24.9% | 24.8% [23.0%, 26.7%] | 0.007224 |
| 2024 | 0.5 | -0.005 | 60.9% [58.7%, 63.0%] | 59.1% | 59.1% [56.9%, 61.2%] | 0.007224 |

Both loss conditions means point difference <= -0.001 and interval upper bound < 0.
It omits Brier/ECE, forecast coverage and integrity gates; it is not a full promotion probability.
Monte Carlo intervals describe simulation sampling error conditional on this assumed model and fixed bootstrap draws,
not uncertainty in the development SD estimate or the applicability of Gaussian, stationary block errors to 2027.

The adverse result is limited conditional interval coverage: about 85–86% under
independent Gaussian block means, and about 61% under the assumed rho of 0.5,
rather than the nominal 95%. Under a true zero difference, both log-loss
conditions pass in about 7% of independent-block simulations and 18–20% of
correlated-block simulations. At a true -0.001 difference, the independent-block
condition frequency is only about 12–19%. Higher rejection frequencies in the
correlated scenarios accompany worse interval coverage; they are not stronger
evidence. These numbers are conditional sensitivity findings, not measured MLB
false-positive rates or 2027 power. They reinforce the need for independent
precision review after any numerical primary pass. The locked primary method,
cohort, cutoff and thresholds remain unchanged.

## Reproduction and limits

Predeclaration commit: `62ea1a8939082df63820bead55b35fb89115478a`. Input SHA-256: `d243fa99cc4e5d3f644a76fbb5a8e04a1242e7d447d69f8f15bdc8e8b73af05e`.
NumPy 2.5.4; 14-day blocks, 10,000 bootstrap draws, bootstrap seed 20261112;
innovation seed 20261113 + season, reused across rho assumptions. Run `python assess_precision.py` in the approved environment.
The JSON records script/plan hashes, all settings and all scenarios, including unfavorable results.
Only the 2023/2024 development prediction file was parsed for statistical inputs. Frozen artifacts were byte-hashed for preservation.
No model was refit and no 2025/2026/2027 outcomes were analyzed. These retrospective development analogues cannot certify future precision.
The actual primary result already reports calendar block count and valid-bootstrap fraction when a paired sample exists;
those unavailable quantities are not fabricated before future data arrives.
