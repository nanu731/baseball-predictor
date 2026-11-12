# Fresh reviewer preparation — round 2

Prepared November 12, 2026. These are independent reviewer-defined criteria, not release scores. Five new agent contexts were created specifically for this review; none is a first-round reviewer. No prompt supplied prior grades, a passing threshold, or other reviewers' results. No reviewer inspected the implementation or live site during preparation. Scoring must wait for the final runtime/integration deliverable and one pinned release.

The brief preserves the full user objective: useful individual-game MLB probabilities through 2027, researched inputs and justified algorithms, honest chronological evidence, a working hosted forecast/replay product, and reliable $0 operation. Reviewers must distinguish the deployed preseason baseline, historical rolling model and unpromoted updating challenger. Complexity is not intrinsically valuable; disclosure alone does not supply missing capability. Actual future 2027 outcomes are not demanded before they can exist.

## Reviewer 1 — baseball forecasting

New agent: `/root/review_baseball_r2`.

| Criterion | Weight |
| --- | ---: |
| Baseball relevance and pregame validity | 20 |
| Chronological evaluation and reproducibility | 20 |
| Demonstrated probability usefulness | 25 |
| Research and algorithm justification | 10 |
| Hosted forecast and replay product | 10 |
| Reliable operation within $0 | 15 |
| **Total** | **100** |

Requires correct identities/home designation/cutoffs, defensible season and schedule behavior, evaluation matching actual forecast horizon/update policy, fair proper-score/calibration/uncertainty comparisons, evidence-supported simplicity, usable accessible forecast/replay navigation, demonstrated refresh/failure/recovery and free capacity. Separate research does not establish deployed-model quality.

Grounding: [Gneiting and Raftery](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf) on proper scores/calibration/sharpness; [Hyndman and Athanasopoulos](https://otexts.com/fpp3/toolbox.html#time-series-cross-validation) on preceding-information rolling-origin evaluation; [MLB probable pitchers](https://www.mlb.com/probable-pitchers) explicitly subject to change, motivating cutoff/revision checks without requiring pitcher features.

Planned checks: source-to-display prediction trace; season boundaries, doubleheaders and postponements; independent metric/baseline reconstruction; model-mode separation and matching evidence; forecast/replay/mobile/keyboard/error behavior; actual refresh and recovery evidence.

## Reviewer 2 — statistical evaluation

New agent: `/root/review_statistics_r2`.

| Criterion | Weight | Reviewer subweights |
| --- | ---: | --- |
| Chronology and honest evidence status | 25 | Available information 10; chronological selection/frozen rules 8; distinct evidence statuses 7 |
| Proper scores and meaningful comparisons | 20 | Correct scores/denominators 7; identical-game references 7; stability/effect size 6 |
| Calibration, resolution, and uncertainty | 15 | Reliability/counts/uncertainty 6; justified probability separation 4; paired temporal uncertainty 5 |
| Researched inputs and algorithm choice | 10 | Primary-source rationale/availability 4; measured complexity and history treatment 6 |
| Reproducibility and traceability | 10 | Reconstructable release/configuration 5; metric recovery/display lineage 5 |
| Actual forecast usefulness and free operation | 20 | Real supported hosted forecasts 8; valid historical replay 6; refresh/failure/archive operation 6 |
| **Total** | **100** | |

Requires fair 50%, training-home-rate and existing-team-model comparisons; season evidence rather than a flattering pooled average; honest reused-year research; paired dependence-aware uncertainty; demonstrated forecast identity/freshness/coverage and archives. Team-only disclosure or polished documents cannot establish game-specific usefulness.

Grounding: [Gneiting and Raftery](https://doi.org/10.1198/016214506000001437) on proper scoring; [Gneiting, Balabdaoui and Raftery](https://academic.oup.com/jrsssb/article/69/2/243/7109375) on calibration plus sharpness (binary diagnostics are a stated application of its principle); [Tashman](https://www.sciencedirect.com/science/article/pii/S0169207000000650) on explicit origins, updates and test periods in forecast evaluation.

Planned checks: reconstruct chronology/cutoffs and season/schedule edge cases; independently score matching cohorts; keep all three model/evidence tracks distinct; inspect reliability and paired uncertainty; distinguish actual issued forecasts from reconstruction; trace hosted forecasts and archives to exact inputs/models; assess the delivered individual-game objective.

## Reviewer 3 — machine learning methodology

New agent: `/root/review_ml_r2`.

| Criterion | Weight |
| --- | ---: |
| Temporal integrity | 25 |
| Selection discipline and evidence independence | 20 |
| Probability reliability and usefulness | 20 |
| Reproducibility and provenance | 15 |
| Training–serving parity | 10 |
| Actual forecast/replay and $0 operation | 10 |
| **Total** | **100** |

Requires row-level availability and future-outcome isolation, explicit selection history and evidence independence, simple references and probability diagnostics, reconstructable artifacts, actual serving parity and identity, and an operational forecast/replay path. Reused-year gains cannot establish fresh generalization; complexity earns no independent credit.

Grounding: [Cawley and Talbot](https://www.jmlr.org/papers/v11/cawley10a.html) on model-selection overfitting; [Gneiting and Raftery](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf) on proper scores/reliability; [Hyndman and Athanasopoulos](https://otexts.com/fpp3/toolbox.html#time-series-cross-validation) on rolling-origin preceding-observation evaluation.

Planned checks: feature-timing and future-label perturbations; frozen choices and identical eligible comparisons; score/calibration/stability reconstruction; source/configuration reproducibility; exported/served fixed-example parity; forecast/replay timestamps, persistent records, free constraints and failure behavior.

## Reviewer 4 — data and live inference

New agent: `/root/review_data_r2`.

| Criterion | Weight |
| --- | ---: |
| Provenance and identity | 16 |
| Historical and live availability timing | 20 |
| Training/serving parity | 16 |
| Missing, stale, and failed-data correctness | 16 |
| Forecast, publication, and settlement lifecycle | 18 |
| Meaningful delivered usefulness | 14 |
| **Total** | **100** |

Requires source/identity lineage, outcome availability rather than original dates alone, genuine complete-day evidence, separate evidence/model tracks, robust failed/partial/stale response handling, durable issuance and publication evidence, preserved corrections and settlement. Assertions show intent; source inspection shows implementation; reproducible execution shows demonstrated behavior. Material defects are deducted under their primary criterion, with explicit reasons for any distinct additional consequences.

Grounding: [Google Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml/) on infrastructure tests, serving features, mutable joins and training-serving disagreement; [W3C PROV](https://www.w3.org/TR/prov-dm/) on distinct generation/usage/revision activities, without prescribing software adoption; [MLB suspended-game definition](https://www.mlb.com/glossary/rules/suspended-game) on later completion.

Planned checks: pin release/host identity; trace representative probabilities; verify row-level timing; challenge complete-day expected/received/excluded reconciliation; calculate parity; exercise stale/partial/malformed/failure/recovery; trace real forecast through publication and settlement or honestly labeled lifecycle fixtures; reconcile probability-evidence claims. Future outcomes are not required now, but simulation and actual operation support different claims.

## Reviewer 5 — technical release

New agent: `/root/review_release_r2`.

| Criterion | Weight |
| --- | ---: |
| Complete forecasting capability | 24 |
| Forecast, replay, and inference identity | 20 |
| Trust boundaries and failure handling | 18 |
| Security and accessibility | 12 (6 each) |
| Publication, receipts, and recovery | 12 |
| Reproducibility and release verification | 8 |
| Reliable operation within $0 | 6 |
| **Total** | **100** |

Requires a demonstrated source-to-forecast path and historical usefulness, exact inference/input identity, guarded state ingestion and validation, safe accessible actual journeys, publication/verification timing distinctions, exercised restoration, clean reproduction and hosted-byte matching, and evidenced free configuration/operator responsibilities. Unpromoted research is not delivered capability. Readiness can be demonstrated before future outcomes, but future accuracy cannot.

Grounding: [Cloudflare Static Assets billing](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/) distinguishes static requests from Worker invocation; [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) addresses transformation parity and test contamination; [WCAG 2.2](https://www.w3.org/TR/WCAG22/) provides keyboard/reflow/contrast/focus/status criteria. Platform and library documentation were also resolved and queried through Context7. No short review is represented as complete accessibility certification.

Planned adversarial checks: substituted/mixed model and source identities; independent ordinary/extreme inference; late/backdated outcomes; duplicate/out-of-order/corrected state updates; schedule/timezone ambiguity; failed/malformed/stale dependencies; receipt tampering and overclaimed timestamps; isolated failed-publication recovery; hostile external strings/private artifacts; keyboard/reflow/zoom/status behavior; actual free-operation configuration and manual steps.

## Preservation and readiness

The coordinating auditor verified that the five individual first-round reports and aggregate report still match their completed-round commit `754580f` byte-for-byte. They are not supplied as instructions or score anchors to these fresh reviewers.

No second-round scores exist. The remaining data capture/integration changes were uncommitted at this preparation checkpoint. Review will not begin against a moving or half-integrated target.
