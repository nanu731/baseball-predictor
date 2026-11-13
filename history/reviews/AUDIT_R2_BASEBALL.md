# Round 2 — independent baseball forecasting review

Reviewer: `/root/review_baseball_r2`. Source: `6b3634d20bf3323414bbeb09cbb90322ef88c709`. Date: November 12, 2026. Score and findings preserved without coordinator adjustment; formatting condensed without changing conclusions.

**79/100.** Keep the release available as a transparent research/preseason-estimate product; do not declare the full season-long forecasting objective complete. Reviewed the pinned source, static export and live product against the original objective and previously fixed rubric.

| Fixed criterion | Earned / possible | Assessment |
| --- | ---: | --- |
| Baseball relevance and pregame validity | 14/20 | Identity, cutoffs and prior inputs defensible; fixed pairing estimates do not establish current-season adaptation or venue-specific validity. |
| Chronological evaluation and reproducibility | 18/20 | Joins, frozen daily state, splits and separate coefficient sets sound; all held-out features/probabilities reproduced. Historical revisions and exact availability remain reconstructed. |
| Demonstrated probability usefulness | 20/25 | Both original models improve matched proper scores; clear calibration/monthly/block uncertainty. One original test season and modest discrimination constrain conclusions. |
| Research and algorithm justification | 9/10 | Relevant primary research and measured comparisons justify simple logistic models; individual-input/current-game benefits incompletely measured. |
| Hosted forecast and replay product | 9/10 | Real browsing, both replays, recorded/preview distinctions and failure states work; mobile check passed; narrower scope clearly communicated. |
| Reliable operation within $0 | 9/15 | Static publication/archive/receipts/failures work; five manual forecasts do not demonstrate recurring coverage/publication/recovery through a season. |
| **Total** | **79/100** | |

Principles remain proper probability scoring, chronology and pregame information, not feature count: [Gneiting and Raftery](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf), [Hyndman and Athanasopoulos](https://otexts.com/fpp3/toolbox.html#time-series-cross-validation).

## Verified evidence

Rebuilt source features and independently applied saved coefficients: all 2,426 predictions per original track matched within 2.3e-16. Baseline/daily/P0 log losses: 0.689776/0.680494/0.679575; Brier: 0.248316/0.243844/0.243334. P0's fortnightly comparative interval stays negative against home frequency. Monthly weaknesses remain visible: P0 July log loss was 0.003793 worse than baseline; daily lost in June/July. These are descriptive, not causal findings (`ROBUSTNESS_REPORT.md:15,29`).

Verified five actual preseason records, eight corresponding observations and zero outcomes; record probabilities match committed artifact and schedule snapshot hashes match source bytes. Three receipts match the current model/ledger hashes with `published_at:null`, proving observed availability without invented exact publication times. Live display distinguishes five records and three previews. T1 has zero actual records, `not_ready`, no promotion and a future-horizon guard at `capture_shadow.py:229`; synthetic lifecycle success is not prospective performance.

## Findings and acceptance

1. **High — Deployed information does not establish useful adaptation throughout 2027.** Owner: Model Lab. `train_preseason.py:117` makes a fixed table from 2026 summaries; repeated pairings ignore subsequent results/personnel. This coherent preseason prior earns substantial credit but not proof of September adequacy. Other research models cannot supply missing deployed capability. **Remedy:** retain P0 as comparator; evaluate the smallest feasible updating alternative under frozen protocol or strengthen evidence that fixed estimates meet use. Do not add pitchers/lineups merely for feature count. **Acceptance:** inputs/cutoff, matched season-phase comparisons, calibration/coverage and reproducible operation; respect T1 development-only evidence and uncertain exploratory advantage (`RESET_MODEL_REPORT.md:95`).

2. **High — Real issuance exists but operating continuity is unproven.** Owners: Data/Runtime and release operator. Capture is manual (`capture_forecasts.py:227`), with five records on one date (`forecast_ledger.jsonl:1`). Browser refresh neither captures nor publishes forecasts, so missed operations can leave absent prospective coverage behind plausible previews. **Remedy:** explicit operator/cadence/coverage reconciliation; automation optional if manual process is demonstrably sustainable. **Acceptance:** repeated capture → export → publication verification, reschedule/retry recovery and missed-eligible-game reporting. Before 2027, use clearly labeled historical/synthetic rehearsals, not invented actual forecasts.

3. **Medium — Modest baseline evidence is stronger than broad superiority evidence.** Owner: Model Lab. One frozen holdout, used validation years, monthly reversals and sparse bands limit precision; within-season bootstrap cannot establish roster/year-change resilience (`ROBUSTNESS_REPORT.md:22`). **Remedy:** preserve artifacts and predeclare evaluation/monitoring. **Acceptance:** matched baselines, uncertainty, calibration and missing-game denominators on genuinely unused data when available. Today requires a credible frozen evaluation/operating plan, not nonexistent future outcomes.

4. **Medium — Designated home status substitutes for actual venue advantage.** Owners: Model Lab/Data. `train_preseason.py:49` uses home-minus-away features without neutral-venue adjustment; default Tokyo-opener replay illustrates administrative home versus ordinary advantage. **Remedy:** measure the slice before changing coefficients; flag unsupported neutral-site estimates or validate a minimal adjustment. **Acceptance:** neutral-site fixture preserves identity and intended limitation; any adjustment selected outside the final test.

Checks: 39 Python checks across chronology, validation, reset, capture and uncertainty; three JavaScript test files; real schedule and both replays; controlled source failure cleared cards and displayed error, normal fetch recovered; 390-pixel viewport without overflow; three current JSON hashes independently match export. Coordinator's complete hash/header check was supporting evidence, not claimed as reviewer-executed.

No source edits, retraining or production changes. Skipped complete accessibility/infrastructure review, long availability testing, full publication rollback and every historical provenance commit. Risk: valid historical probabilities and a functioning manual release do not yet demonstrate dependable season-long 2027 forecasting.
