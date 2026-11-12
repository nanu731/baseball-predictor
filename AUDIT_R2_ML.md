# Round 2 — independent machine learning review

Reviewer: `/root/review_ml_r2`. Source: `6b3634d20bf3323414bbeb09cbb90322ef88c709`. Date: November 12, 2026. Independent score and findings preserved without coordinator adjustment; formatting condensed without changing conclusions.

**86/100.** The pinned project is a credible, reproducible research baseline with working public forecasts and historical replay. It does not yet demonstrate reliable, season-long individual-game forecasting operations for 2027. Recommend retaining the explicitly labeled preseason release and proceeding with guarded T1 shadow preparation, without promoting T1 or claiming the full objective complete.

| Fixed criterion | Earned / possible | Assessment |
| --- | ---: | --- |
| Temporal integrity | 23/25 | Prior-year joins, chronological training, same-date freezing, seasonal resets and observation-time checks are sound. Historical availability/correction timing remain reconstructed. |
| Selection discipline and evidence independence | 20/20 | Plans/selections precede original test publication; chronological comparisons and separate evaluated/deployment coefficients; T1 explicitly labels reused development years. |
| Probability reliability and usefulness | 14/20 | Proper-score gains and diagnostics exist; one original test season and fixed team-pair probabilities limit season-long evidence. T1 lacks prospective performance evidence. |
| Reproducibility and provenance | 14/15 | Substantial source/configuration/artifact/forecast identity evidence reproduced; clean-machine source reacquisition was not established. |
| Training–serving parity | 10/10 | Original probabilities reproduce; checked public assets match; track identity preserved; no unsupported T1 forecasts served. |
| Actual forecast/replay and $0 operation | 5/10 | Public P0 issuance, receipts, schedules and replays work; manual operation, no actual T1 issuance/publication or sustained coverage. |
| **Total** | **86/100** | Weights unchanged. |

The reviewer inspected the pinned snapshot and live site, treating the later release manifest as separate verification evidence, not a replacement source. No other reviewers' conclusions were consulted.

## Independently checked evidence

Both 2025 feature sets were rebuilt and all 2,426 predictions per track reproduced from saved evaluated coefficients with maximum errors below 1e-15. Daily/P0 log loss: 0.680494/0.679575 versus home-frequency 0.689776; Brier: 0.243844/0.243334. These are historical, not prospective 2027 results.

All 7,276 T1 research feature rows across 2023–2025 were rebuilt, matching below 1e-15. Its exploratory 2025 fortnightly log-loss difference versus P0 is approximately [-0.004283, 0.003106], including zero. Reused-year gains justify observation, not superiority.

The live archive contains five P0 forecasts, eight observations and zero outcomes. All five were recorded at `2026-11-12T18:42:58.921836+00:00`. Three receipts establish subsequent observed public availability without claiming exact publication timestamps. The page separates five recorded estimates from three unrecorded previews; both replay controls work. The empty T1 ledger and actual `not_ready` status correctly reject future issuance without prior-day coverage; that is not an accuracy failure.

## Findings and acceptance

1. **Season-long operational capability remains unproven; T1 publication is not implemented in the reviewed public path.** References: `capture_shadow.py:200`, `build_static.py:82`, `build_static.py:123`, `verify_publication.cjs:37`. Manual T1 collection exists, while public forecast export and publication identity concern P0; T1 is research only. Synthetic tests do not establish publication, recovery or sustained coverage. **Owners:** Data & Live Feeds, Implementation, maintainer. **Remedy:** complete the chosen operational route with responsibilities, missed-run handling and publication evidence for forecasts used in prospective claims. Automation is optional if manual operation meets the contract. **Acceptance:** labeled end-to-end rehearsal covering capture, publication verification, rescheduling, failed publication, recovery and coverage accounting; actual eligible dates must later yield genuine timely records. Future outcomes are not required now.

2. **Deployed probabilities remain a preseason team baseline with limited demonstrated game specificity.** References: `MODEL_PRESEASON_PLAN.md:8`, `train_preseason.py:117`. Repeated ordered pairings receive identical probabilities despite season changes. Aggregate historical skill supports a baseline, not dependable game-day usefulness through 2027. **Owner:** Model Lab. **Remedy:** preserve P0 and operate the specified T1 experiment before adding complexity; no particular pitcher model is required. **Acceptance:** frozen prospective comparison, timely coverage and probability quality, genuinely new evidence for promotion; baseline labeling and unpromoted status remain until then.

3. **Historical timing is reconstructed, not contemporaneously observed.** Reference: `DATA_CONTRACT.md:78`. Official-date history cannot prove every original input existed unchanged at a precise issuance instant. No direct target-label leakage was found. **Owners:** Data and Model Lab. **Remedy:** retain historical qualifications and collect timestamped source witnesses, never fabricate past timestamps. **Acceptance:** future forecasts reconstruct from sources observed before issuance, including correction/suspension behavior; missing witnesses remain unavailable.

Bounded execution: 33 Python tests passed across preseason isolation, resets, archive lifecycle, shadow capture and uncertainty; JavaScript public-contract and schedule suites passed. Five fetched live evidence assets matched manifest hashes. Full-release hash/header verification was supplied by the coordinator, not independently repeated by this reviewer.

Principles: [Cawley and Talbot](https://www.jmlr.org/papers/v11/cawley10a.html), [Gneiting and Raftery](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf), [rolling-origin evaluation](https://otexts.com/fpp3/toolbox.html#time-series-cross-validation). Context7's [versioned scikit-learn guidance](https://github.com/scikit-learn/scikit-learn/blob/1.9.1/doc/common_pitfalls.rst) supports training-only preprocessing; [Cloudflare static-asset pricing](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/) supports the current architecture, not future prices or feed guarantees.

Skipped retraining, production mutations, full security/UX review and clean-machine source reacquisition. Risk: treating a reproducible preseason baseline and guarded shadow implementation as an already dependable season-long service.
