# Independent reviewer preparation — round 1

Prepared November 12, 2026, before a hosted release was supplied to audit. These are reviewer-defined rubrics, not project scores. Each agent started with a fresh context, no implementation history, no other reviewers' findings, and no requested numerical outcome. Agents were instructed to assess the full useful, free 2027 individual-game forecasting objective, not just documentation or conformance to a narrower implementation specification.

The rubric weights below are fixed for the first release review. Reviewers will receive the same pinned source/model artifacts and verified live URL. None inspected implementation during preparation. Their primary-source grounding supports review principles, not claims of project correctness or invented professional credentials.

## Reviewer 1: baseball forecasting

Agent: `/root/review_baseball_r1`.

| Criterion | Weight |
| --- | ---: |
| Baseball validity and pregame realism | 30 |
| Temporal evidence | 25 |
| Predictive utility | 25 |
| Real product operation | 12 |
| Transparent limits | 8 |
| Total | 100 |

Full-credit evidence includes meaningful inputs and early-season treatment; credible individual-game usefulness despite omitted pitchers, lineups and roster changes; separately valid evidence for each model; proper probability scores against home-field/team-strength baselines; uncertainty and seasonal stability; and real schedule/replay/error behavior. Disclosure cannot substitute for capability.

Grounding: [Tango's original Marcel description](https://www.tangotiger.net/marcel/) supports testing simple, regressed historical forecasts but does not validate this team model; [MLB expected statistics](https://baseballsavant.mlb.com/expected_statistics) distinguishes observed outcomes from underlying-performance summaries without proving any feature's incremental value here; [Gneiting and Raftery](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf) motivates proper probability scoring.

Release checks: trace forecast inputs/cutoffs; inspect doubleheaders and season boundaries; reconcile saved rows and scores; distinguish model tracks; examine calibration and season phases; exercise real games, replay and missing data; verify the free operating arrangement.

## Reviewer 2: statistical evaluation

Agent: `/root/review_statistics_r1`.

| Criterion | Weight |
| --- | ---: |
| Chronological validity and generalization | 25 |
| Probability quality against baselines | 20 |
| Calibration and resolution | 10 |
| Statistical uncertainty and robustness | 10 |
| Justified inputs and model complexity | 5 |
| Reproducibility and provenance | 10 |
| Actual user-purpose delivery | 20 |
| Total | 100 |

Requires training-only preprocessing/selection, separately frozen issuance contracts, no final-test-driven revisions or champion selection, common-game comparisons with 50% and training-estimated home-win baselines, calibration counts/uncertainty, dependence-aware paired comparisons, pinned evidence and usable live forecasts/replay. Documentation alone earns no correctness claim.

Grounding: [Gneiting and Raftery](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf) on proper scores and forecast properties; [Hyndman and Athanasopoulos](https://otexts.com/fpp3/toolbox.html) on forecast-time evaluation; [Arrieta-Ibarra et al.](https://www.jmlr.org/beta/papers/v23/22-0658.html) on reliability diagrams' resolution/confidence tradeoffs.

Release checks: reconstruct selected forecasts and freeze chronology; recompute scores/baselines/calibration/uncertainty; inspect reasonable time-block sensitivity without changing the model; compare hosted and archived probabilities; exercise stale/missing states; assess the credible 2027 operating path.

## Reviewer 3: machine learning methodology

Agent: `/root/review_ml_r1`.

| Criterion | Weight |
| --- | ---: |
| Timing and feature integrity | 25 |
| Experiment and selection discipline | 20 |
| Reproducibility | 15 |
| Training/inference/replay parity | 15 |
| Practical capability against the full objective | 15 |
| Probability quality, uncertainty, and limitations | 10 |
| Total | 100 |

Checks raw-to-feature timing and game identity; fair candidate comparisons; preserved experiment history; data/code/dependency identities; evaluated versus deployment coefficients; actual hosted inference and replay; probability quality and seasonal stability; the difference between working infrastructure and demonstrated future predictive success.

Grounding: [Kapoor and Narayanan](https://arxiv.org/abs/2207.07048) on leakage and reproducibility; [Roberts et al.](https://nsojournals.onlinelibrary.wiley.com/doi/10.1111/ecog.02881) on validation matching dependence and prediction objectives; [Gneiting and Raftery](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf) on proper scoring.

Release checks: trace time-dependent features; reconstruct validation selection and test chronology; verify hashes and reproduce metrics; check local/hosted fixed examples; assess usable genuine-game forecasts and historical replay; examine comparative uncertainty and coverage.

## Reviewer 4: data and live inference

Agent: `/root/review_data_r1`.

| Criterion | Weight |
| --- | ---: |
| Source provenance and game identity | 20 |
| Information available at prediction time | 25 |
| Training/deployment parity and probability integrity | 20 |
| Operational forecast lifecycle | 15 |
| Failure handling and freshness | 10 |
| Reproducibility and demonstrated usefulness | 10 |
| Total | 100 |

Requires source retrieval evidence, reliable identifiers/mappings, correct home/away orientation, no premature outcome updates, exact feature/inference parity, distinct model contracts, preserved forecast identity/timing, valid state transitions and honest stale/failed/empty behavior. Wrong-game predictions, fabricated freshness and evaluation/serving mismatch remain material findings regardless of score.

Grounding: [Retrosheet fields](https://www.retrosheet.org/gamelogs/glfields.txt) distinguish dates/game numbers and later completion from final full-game statistics; [Retrosheet downloads](https://www.retrosheet.org/gamelogs/index.html) establish published coverage and attribution; [event-file specification](https://www.retrosheet.org/eventfile.htm) documents identities, team references and missing-time conventions. Reviewer could not retrieve the MLB schedule endpoint during preparation and made no verification claim about its live behavior.

Release checks: trace one real scheduled game end-to-end; inspect doubleheader/reschedule identity; verify rolling-state freshness and fixed 2026 summary coverage; independently recompute probabilities; exercise temporal invariance and missing/malformed/stale inputs; inspect forecast-to-result lifecycle and reconcile held-out rows.

## Reviewer 5: technical release

Agent: `/root/review_release_r1`.

| Criterion | Weight |
| --- | ---: |
| Delivered user capability | 20 |
| Inference and replay correctness | 22 |
| Empirical usefulness and research | 18 |
| Trust-boundary validation and error handling | 12 |
| Security and accessibility of core flows | 10 |
| Free deployment and reproducibility | 10 |
| Freshness and operation | 8 |
| Total | 100 |

Requires working real-game forecast/replay, correct transforms and identities, convincing chronological evidence, validation of remote/saved/user inputs, safe rendering and accessible controls/status, a reproducible free deployment, and exercised refresh/recovery. Missing functionality is not supplied by an honest unavailable label; both matter separately.

Grounding: [Cloudflare pricing](https://developers.cloudflare.com/pages/functions/pricing/) and [limits](https://developers.cloudflare.com/pages/platform/limits/) distinguish free static requests from Functions accounting and define deployment limits; [scikit-learn evaluation documentation](https://scikit-learn.org/stable/modules/cross_validation.html) supports evaluating future observations under temporal dependence; W3C's [keyboard](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html) and [status-message](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) guidance supports checking core flows and dynamic announcements. Platform/library documentation was also retrieved through Context7.

Release checks: pin and rebuild source; compare deployed assets; exercise each model's forecast/replay and independently compute probabilities; inspect schedule edge cases and feature timing; recalculate metrics; test malformed data, failed/slow requests and rapid selection races; inspect routes for paid Functions/secrets/unsafe content; test keyboard/narrow screens/zoom/status; follow refresh and recovery instructions.

## Review status

No first-round scores exist. Real release inspection and scoring remain pending a verified hosted URL and pinned release evidence. Preparation does not establish future predictive usefulness, deployment correctness or acceptance.
