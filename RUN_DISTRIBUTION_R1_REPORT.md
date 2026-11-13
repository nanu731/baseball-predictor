# R1 negative-binomial evaluation

One common training-fitted dispersion parameter was added after the R0 Poisson failure.
All evaluation seasons are reused development. No fresh holdout, historical ROI or demonstrated 2027 skill.

| Season | Games | Alpha | Joint log score R1 / reference | Margin RPS R1 / reference | Total RPS R1 / reference |
|---|---:|---:|---:|---:|---:|
| 2023 | 2424 | 0.264255 | 4.864351 / 4.878135 | 2.461118 / 2.495227 | 2.580881 / 2.585802 |
| 2024 | 2426 | 0.264543 | 4.778070 / 4.785917 | 2.445702 / 2.468193 | 2.412831 / 2.411112 |
| 2025 | 2426 | 0.264449 | 4.825900 / 4.840971 | 2.502255 / 2.532075 | 2.528557 / 2.536742 |

Offline decision: **offline_validation_failed**. Failed checks: market_calibration.

| Season | Margin residual ratio | Total residual ratio | Margin 90% coverage | Total 90% coverage |
|---|---:|---:|---:|---:|
| 2023 | 1.002 | 1.201 | 91.130% | 89.563% |
| 2024 | 0.855 | 0.934 | 93.199% | 93.611% |
| 2025 | 0.992 | 1.129 | 92.003% | 90.643% |

Maximum populated 2023/24 diagnostic calibration-bin gap: 8.418%.

The worst bin is the push outcome at the diagnostic home handicap of −1:
265 games have a mean predicted push probability of 9.696%, versus 18.113%
observed. At the diagnostic total of 10/10.5, a 236-game win-probability bin
predicts 41.352%, versus 33.475% observed. Overall, 35 of 217 populated diagnostic
entries exceed the fixed five-percentage-point tolerance. These entries overlap
across thresholds/outcomes and are not 35 independent tests.

R1 substantially improves dispersion and interval coverage, but the remaining
market calibration failure still suppresses value picks. The original failed
R0 production artifact remains byte-for-byte unchanged. No tolerance was relaxed,
bin merged, market subset selected or additional model fitted to clear this gate.

Pooled paired 14-day intervals for model-minus-reference:
- joint_nll: [-0.014842, -0.006763].
- margin_rps: [-0.038609, -0.017560].
- total_rps: [-0.007011, 0.003552].

The reference also fits dispersion using training data only; it omits team-strength features.
Seven-day sensitivities, all fixed market bins, month-level scores and optimizer details are in
`run_distribution_r1_metrics.json`. Per-game evaluated predictions are in `run_distribution_r1_replay.json`.

The 870-matchup research artifact refits through 2025 and uses actual 2026 priors.
Its conditional margin/total PMFs share one NB joint distribution and retain push mass.
A passed offline check permits only experimental comparisons using genuine fresh matched quotes and rules;
positive model edge remains an unvalidated selection rule. A failure leaves the production alias unchanged.

## Limitations

- Fixed prior-season inputs; no current form, starters, roster, lineup, venue or weather adjustment.
- One common NB dispersion and unequal-score conditioning; no mechanistic innings or shared game-state process.
- Family chosen after R0 failure; 2023/2024/2025 are reused development, not independent confirmation.
- Positive model edge is an unvalidated selection rule; no historical ROI or demonstrated 2027 performance.

## Reproduction

Run `python run_distribution_nb.py` with the pinned project environment after focused tests.
R0 outputs and all P0/T1 evidence remain preserved. No new dependencies, features or source retrieval.
Plan commit: `b1a39b87b1cff2a9b35ffc2c11b8890b12f150f0`. Source commit: `956e6b556234f9722047de8c0a1dbb532cd17d20`.
Code SHA256: `46b91cddd8d3f13720dd8e6640a63a15dddc95ee46a30561d641d916510bc62f`.

The recorded fitting run used `OPENBLAS_NUM_THREADS=1`. All 29 focused
R0/R1/preseason/reset tests passed. Verification reconstructed all 870 exported
matchups from scalar coefficient inference and the shared training-fitted alpha;
all marginal probabilities matched within 1e-12. All 7,276 evaluation rows and
26 pre-existing model/data/protocol/source files were preserved, along with the
unchanged original R0 production alias. No shared runtime/UI was edited.
