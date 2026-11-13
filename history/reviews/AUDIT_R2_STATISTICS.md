# Round 2 — independent statistical review

Reviewer: `/root/review_statistics_r2`. Source: `6b3634d20bf3323414bbeb09cbb90322ef88c709`. Date: November 12, 2026. Score and findings preserved without coordinator adjustment; formatting condensed without changing conclusions.

**83/100.** Recommend continued publication as an explicitly experimental preseason/replay product, but not acceptance of the full reliable 2027 individual-game forecasting objective yet. The statistical foundation is credible and reproducible; the remaining shortfall is chiefly the capability and operating process actually delivered.

The reviewer inspected the pinned export and live product; the separate manifest's deployment `503f619a-66a1-4daf-ab13-f63687f845cf` and verification time `2026-11-12T20:27:52.763Z` did not change the source pin.

| Fixed criterion | Earned / possible | Assessment |
| --- | ---: | --- |
| Chronology and honest evidence status | 23/25 | Preserved chronological evaluation, separate deployment coefficients, honest reused-year research; historical completion/correction times remain reconstructed. |
| Proper scores and meaningful comparisons | 18/20 | Correct matched scores and home-rate/Elo references; modest aggregate discrimination with limited consistency/game-specific benchmarking. |
| Calibration, resolution, and uncertainty | 13/15 | Counts, sparse warnings, Wilson intervals, paired block uncertainty and monthly reversals; pooled bins do not settle subgroup/seasonal reliability. |
| Researched inputs and algorithm choice | 8/10 | Strong research and comparisons support simplicity; individual feature benefits and omitted-information consequences incompletely measured. |
| Reproducibility and traceability | 10/10 | Hashes, preserved artifacts, evaluated parameters, rows, forecast identities and receipts independently reconstruct. |
| Actual forecast usefulness and free operation | 11/20 | Working real schedules, recorded preseason estimates and replay; five forecasts on one date, no demonstrated recurring publication or actual T1 issuance. |
| **Total** | **83/100** | No automatic passing threshold applied. |

Prepared principles: [Gneiting and Raftery](https://doi.org/10.1198/016214506000001437), [Gneiting, Balabdaoui and Raftery](https://academic.oup.com/jrsssb/article/69/2/243/7109375), [Tashman](https://www.sciencedirect.com/science/article/pii/S0169207000000650). Weights/deductions/recommendation are the reviewer's judgments.

## Separate evidence tracks and numerical verification

All 11 original artifacts remain byte-identical to original publication; Git sequence supports untouched-at-original-selection, not still untouched. New T1 2023–2025 results are reused development evidence, and saved 2025 comparators exactly match original replays. The public archive has five April 1 records/eight observations, with three receipts and three explicitly unrecorded live previews. T1's real ledger remains empty and its future-date rejection is correct.

| Forecast on 2,426 games | Independently calculated log loss | Brier |
| --- | ---: | ---: |
| 50% reference | 0.693147 | 0.250000 |
| Training home-rate reference | 0.689776 | 0.248316 |
| Daily team | 0.680494 | 0.243844 |
| Fixed preseason P0 | 0.679575 | 0.243334 |
| T1 — reused 2025 research | 0.679001 | 0.243116 |

Independent 10,000-draw fortnightly bootstrap intervals for model-minus-home-rate log loss: daily approximately [-0.01471, -0.00321], P0 [-0.01609, -0.00395]. T1-minus-P0: [-0.00434, 0.00313]. Equivalent sampling implementations cause small endpoint differences from published intervals; conclusions agree. P0 ECE reproduced at 0.01215 versus constant baseline 0.01089; a smaller baseline ECE does not outweigh P0's better proper scores/discrimination. The P0 60–70% bin contains 321 games, 63.1% mean predicted/67.0% observed; this uncertain descriptive gap is not permission for post-test recalibration.

## Prioritized findings

1. **P1 — Recurring issuance-to-publication is not established.** References: `capture_shadow.py:200`, `build_static.py:82`, public forecast archive. Manual capture and public P0 ledgers do not demonstrate sustained coverage; T1 publication is unverified. **Owners:** Data with App/deployment. **Remedy:** owned repeatable capture, publication, receipt, settlement and missed-run process; automation optional. **Acceptance:** controlled multi-date rehearsal demonstrates retries, deadlines, rescheduling, unavailable inputs, immutable records, public receipt matching and full coverage accounting before real outcomes exist.

2. **P1 — Delivered probabilities remain fixed team-pair priors throughout the season.** References: `train_preseason.py:118`, `MODEL_REPORT.md:184`. Current form/personnel do not change public estimates. Historical average skill is real but does not fully establish individual-game usefulness. **Owners:** Model Lab/Data. **Remedy:** validate the updating path and bounded predeclared tests of feasible missing information, without automatically adding every factor. **Acceptance:** timely availability and measured incremental value or evidence supporting omission, using honestly labeled development comparisons; T1 stays experimental until separate promotion evidence exists. Disclosure alone does not close the gap.

3. **P2 — Historical replay lacks full timestamp-level availability.** References: `DATA_CONTRACT.md:78`, `MODEL_REPORT.md:129`. Earlier dates and suspension exclusions help but cannot reconstruct corrections/overnight timing. **Owners:** Data/Model Lab. **Acceptance:** keep retrospective claims narrow; operational observation timestamps and explicit late-result rejection must hold. Synthetic guards do not manufacture historical timestamps.

4. **P2 — Calibration evidence is broad rather than diagnostically complete.** Reference: `analyze_robustness.py:61`. Deciles/monthly scores can conceal early/late-season or matchup differences. **Owner:** Model Lab. **Remedy/acceptance:** small predeclared descriptive slices with counts/uncertainty; distinguish original-evaluation diagnostics from reused development analyses, report inconclusive results, never retune original models from them.

5. **P2 — Results summary mixes evaluation and deployment dates.** Reference: `app.mjs:106`. Daily results show “Held-out season 2025” beside “Training data through 2025-09-28” from the deployment artifact. Later explanation is correct but the summary can imply leakage. **Owner:** App. **Acceptance:** explicitly show evaluation fit through 2024 separately from deployment refit through 2025; verify both views against their own metadata.

Checks: every original saved probability reproduced within 2.3e-16; original and T1 features rebuilt from checksum-matching inputs; 22 non-training chronology/reset/capture/uncertainty tests passed; live schedules/replay/results/evidence inspected in an isolated browser.

Skipped retraining, selection, production changes, exhaustive UI testing and future outcomes. Risk: credible experimental evidence does not yet establish reliable season-long operation or stronger individual-game usefulness.
