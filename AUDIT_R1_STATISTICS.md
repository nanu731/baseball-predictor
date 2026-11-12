# Round 1 — independent statistical review

Reviewer: `/root/review_statistics_r1`. Source: `571b91990b21d470beecc41612c95c9c75799210`. Date: November 12, 2026. Report preserved from the independent review; no score adjustment by the coordinating auditor.

**83/100. Recommend retaining the site as an experimental preseason predictor and historical replay, but not declaring the complete 2027 forecasting objective finished.** The probability improvements are real and reproducible; the main release gap is a durable prospective forecasting and evaluation process.

I reviewed the pinned source, its static export, and the [live website](https://mlbpredictions.happybuddha1008.workers.dev/). I did not inspect other reviews or audit reports.

| Fixed rubric | Earned / possible | Assessment |
| --- | ---: | --- |
| Chronological validity and generalization | 23/25 | Correct date-frozen features, prior-season joins, training-only scaling, separate validation and final-test stages. Historical reconstruction and one final test season limit generalization evidence. |
| Probability quality against baselines | 18/20 | Both tracks improve proper scores over home-frequency and 50% baselines. Gains survive my time-block checks, but remain modest and occasionally reverse by month. |
| Calibration and resolution | 7/10 | Counts, fixed-bin estimates and ECE exist; probability variation is meaningful. Calibration uncertainty and readable public diagnostics are missing. |
| Statistical uncertainty and robustness | 7/10 | Correct paired date-cluster intervals and monthly reporting. Longer-block sensitivity is absent from delivered evidence; future-season and selection uncertainty remain unmeasured. |
| Justified inputs and model complexity | 4/5 | Sensible conservative inputs and validation-supported simplicity. Full-versus-core comparison supports the bundle, without establishing each additional feature's contribution. |
| Reproducibility and provenance | 10/10 | Frozen records, source hashes, evaluated coefficients, feature rows and deployment separation are unusually strong and independently reproducible. |
| Actual user-purpose delivery | 14/20 | Real hosted schedules, preseason probabilities and both replay tracks work. Prospective issuance records, operational evaluation and useful current daily forecasts remain absent. |
| **Total** | **83/100** | |

The fixed rubric remains grounded in [proper probability scoring](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf), [chronological forecast evaluation](https://otexts.com/fpp3/toolbox.html#time-series-cross-validation), and [the uncertainty/resolution trade-off in calibration diagnostics](https://www.jmlr.org/beta/papers/v23/22-0658.html). The weights, deductions and release recommendation are my judgments.

## Independent numerical checks

I independently recalculated these values from the 2,426 archived games per track:

| Forecast | Accuracy | Log loss | Brier |
| --- | ---: | ---: | ---: |
| Daily team | 56.3067% | 0.680494 | 0.243844 |
| Preseason | 56.0594% | 0.679575 | 0.243334 |
| Training home-frequency baseline | 54.2457% | 0.689776 | 0.248316 |
| Constant 50% | — | 0.693147 | 0.250000 |

Using 10,000 bootstrap resamples of nonoverlapping seven-calendar-day blocks, seeded `20261112`, the 95% intervals for model-minus-home-baseline log loss were:

- Daily: **[−0.01568, −0.00259]**
- Preseason: **[−0.01584, −0.00431]**

Fourteen-day intervals also remained negative: daily **[−0.01471, −0.00321]**, preseason **[−0.01609, −0.00395]**. Removing any single month retained an aggregate advantage for each track. These descriptive sensitivity checks strengthen the baseline-improvement claim; they do not establish future-season certainty or select a winner between tracks.

The daily model nevertheless lost to the baseline in June and July; preseason lost in July. That matters when translating aggregate skill into expectations about any particular game or month.

## Prioritized findings

1. **P1 — Prospective issuance and scoring are still an instruction, not an implemented capability.** Evidence: `MODEL_REPORT.md:237`, `static_schedule.mjs:11`, `app.mjs:15` in the pinned release. The browser joins a mutable schedule to fixed matchup probabilities, but no demonstrated process preserves issued game forecasts, schedule revisions and subsequently observed outcomes. The historical replay cannot substitute for this. **Owner:** App & Integration, Data & Live Feeds, Model Lab. **Fix:** Implement the smallest $0 durable issuance ledger, recording game identity, issuance time, schedule/model/input versions and probability; preserve revisions and score resolved outcomes separately. **Acceptance:** Demonstrate a scheduled-game record written before its outcome, a rescheduling revision that preserves the original, and a reproducible outcome-scoring step. Synthetic checks must remain clearly labeled until prospective outcomes exist.

2. **P2 — Calibration gaps are reported without uncertainty, and the public results view omits calibration entirely.** Evidence: `train_model.py:176`, `MODEL_REPORT.md:48`, `app.mjs:38`. For example, the daily 70–80% band contains only 41 games. My illustrative independent-binomial Wilson interval for its observed win frequency is roughly **63.3–88.0%**, showing why its point estimate cannot support a precise calibration conclusion; dependence would require additional treatment. **Owner:** Model Lab and App & Integration. **Fix:** Publish counts and uncertainty alongside a readable reliability table/plot, with explicit dependence assumptions and no post-test recalibration. **Acceptance:** Both tracks show their own diagnostic, sparse bins are visibly uncertain, and all values reproduce from saved predictions.

3. **P2 — Delivered uncertainty analysis stops at individual-date clustering.** Evidence: `train_model.py:192`, `MODEL_REPORT.md:29`. Consecutive dates share teams, series and evolving strength. Disclosure accurately acknowledges this, but does not measure its effect. My broader-block results are reassuring, so this is an evidence-completeness issue rather than evidence that the gains disappear. **Owner:** Model Lab. **Fix:** Archive a small, explicitly post-evaluation sensitivity report using paired weekly/fortnightly blocks and monthly baseline differences. Preserve the original evaluation unchanged. **Acceptance:** Deterministic results reproduce, conclusions acknowledge the small number of blocks, and no model or feature selection follows from 2025 results.

4. **P2 — Selecting preseason results leaves daily-track methodological copy and download behavior.** Evidence: `index.html:24`, `build_static.py:75`. In the live preseason results view, the shared text still describes the broad tree/forest/boosting/neural comparison, while “Download held-out replay” always targets the daily replay. A reader can therefore associate the displayed preseason results with the wrong experiment or download. **Owner:** App & Integration. **Fix:** Make the description and replay download follow the selected track. **Acceptance:** Switching tracks changes the methodology and download; the downloaded probabilities match the selected track's displayed replay and metrics.

I rebuilt every held-out feature from the local source data, reproduced probabilities within `2.3e−16`, verified all 870 deployment pairings per track, checked freeze-commit order and hashes, and tested target/future-outcome isolation. Live model and replay files matched the pinned export byte for byte. Both replay selectors and the January empty state worked. The preseason training-code hash difference was verified as publication-metadata-only.

Skipped retraining, exhaustive browser/security testing, billing-account inspection and other reviewers' materials; no files were changed. Risk: demonstrated historical skill and honest preseason labeling do not yet prove useful operational forecasts throughout 2027.
