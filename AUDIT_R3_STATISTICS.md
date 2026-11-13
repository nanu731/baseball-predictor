# Independent R3 statistical evaluation

Reviewed 2026-11-13 UTC. Reviewer perspective: chronological generalization, baselines, probability scoring, calibration, uncertainty, prospective endpoint integrity. Recommendation: **85/100; suitable as an explicitly limited preseason research site and for prospective shadow collection, not completion of demonstrated useful 2027 daily forecasting.** No statistical implementation defect that invalidates the reproduced 2025 P0 result was found in the inspected scope. Missing evidence and inferential limitations still prevent a 95-point/full-objective endorsement.

## Independence, fixed scope and rubric

I sent this independently chosen rubric to the coordinator before inspecting release files: chronological validity/leakage prevention 25; out-of-sample usefulness against credible baselines 25; probability calibration/scoring/uncertainty 20; prospective endpoint integrity/reproducibility 20; honest 2027 applicability/operational statistical communication 10. It totals 100 and was not adjusted after seeing results.

Source assessed: `/private/tmp/mlb-audit-r3-d76716f`, pinned to `d76716fca7a7b529d4f44561808c2213d3090875`. Export assessed: `/private/tmp/mlb-audit-r3-public-final`. Publication receipt independently read from `d99dc023e9d23fc264f0993c4db51a9fb6b0c9fe`: deployment `2c9afca1-592c-4363-a37a-ec0e1409d12b`, provider version `99ee3ab8-bb7a-4f46-84f7-9e93ca46a4cb`, verified at `2026-11-13T01:29:09.458Z`, exact publication time null. All 19 receipt export-file hashes match the supplied export. This is retained receipt verification, not my own live observation.

I did not read historical AUDIT reports, R2_IMPLEMENTATION_CHECKS, PROJECT_BRIEF, or other reviewers' findings. Incidental old review statements in methodology/operating documents were ignored. No other reviewer or project chat was contacted. No source, models, protocol, dependencies, production state or credentials were changed.

| Fixed category | Earned / weight | Evidence and deductions |
|---|---:|---|
| Chronological validity and leakage prevention | 23/25 | Explicit earlier-date features, frozen same-date batches, training-only scaling, prior-season-only P0 features, and separate evaluation/deployment fits; tests pass. Deduct 2 because historical data are retrospectively reconstructed, not actual timestamped pregame observations, and overnight/source-correction timing is not reconstructed (DATA_CONTRACT.md:66–80). This is disclosed, not a discovered target leakage bug. |
| Out-of-sample usefulness against credible baselines | 18/25 | P0 and original daily beat the training-home-frequency baseline on 2,426 held-out 2025 games; original daily also includes fixed Elo. Deduct 5: T1 has no untouched future/actual prospective outcome evidence, and its exploratory 2025 interval versus P0 crosses zero. Deduct 2: one untouched final season does not establish stability across future seasons or current roster conditions. No requirement to buy odds or add pitchers is implied. |
| Probability calibration, scoring and uncertainty | 17/20 | Correct log loss/Brier; fixed bins/counts; ECE limitations; Wilson and 7/14-day block diagnostics; independent score/parity checks. Deduct 2: prospective first-1,000 endpoint lacks a demonstrated precision/power or small-block coverage assessment; analogous 2025 cohort contains seven fortnightly blocks. Deduct 1: calibration tails remain sparse and fortnightly calibration-gap uncertainty is not included in primary gate output, which has Wilson intervals only. |
| Prospective endpoint integrity and reproducibility | 18/20 | Public lock, immutable identities, independently counted cohort, timely joint-pair denominator, one fixed cutoff/checkpoint, later corrections audited, no automatic promotion; focused adversarial tests pass. Deduct 2: no real T1 issued/outcome cycle or season-long coverage has occurred; staged recovery and synthetic tests do not establish it. This deduction is for unfulfilled full-objective evidence, not for a defect before the season begins. |
| Honest 2027 applicability and statistical communication | 9/10 | UI labels fixed priors, unrecorded previews, historical replay, unsupported daily state, and reused challenger results; excludes previews from scoring. Deduct 1: operational integration prose still says no real lock exists (PROSPECTIVE_CHECKPOINT_CONTRACT.md:4), inconsistent with the actual published lock/receipt. |
| **Total** | **85/100** | **15 points deducted; no score inferred from earlier reviews.** |

## Independently reproduced results

I recomputed point estimates directly from saved rows using scalar arithmetic, not displayed report summaries:

| Track | Unique games | Accuracy | Log loss | Brier |
|---|---:|---:|---:|---:|
| Original daily, 2025 | 2,426 | 0.5630667766 | 0.6804941205 | 0.2438442598 |
| Fixed preseason P0, 2025 | 2,426 | 0.5605935697 | 0.6795754264 | 0.2433336900 |
| Constant training home-frequency baseline | 2,426 | Reported 0.5425; not separately recalculated | 0.6897760481 | Not separately recalculated |

I then reran the frozen block routine on saved rows. Daily-minus-constant 14-day log-loss interval: `[-0.0147324239, -0.0034379321]`; P0-minus-constant: `[-0.0159043260, -0.0039375800]`. These support modest retrospective probability usefulness against the constant baseline, not betting profitability or future-season certainty.

T1 exploratory 2025 log loss is `0.6790012468`; T1-minus-P0 is `-0.0005741796`, with 14-day interval `[-0.0042826495, 0.0031062568]`. Its gain is below the future protocol's .001 practical threshold and its interval crosses zero. The frozen report correctly calls this reused development evidence. It cannot independently validate the newly constructed challenger even if an interval were entirely favorable.

I independently applied each evaluated model's raw exported coefficients and logistic formula to every saved 2025 feature row: largest probability errors were `2.22e-16` (daily) and `1.11e-16` (P0). Both published replay JSON arrays exactly equal their source arrays. The public prospective evaluation differs from private JSON only by omission of `source_snapshots`; all shared fields agree. Public lock bytes exactly equal source lock bytes.

Read-only pinned Git history confirms the sequence of original plans, selection and test publication (`45a4d69`, `cde092f`, `3d6db03`, `5e32102`, `76963ac`) and challenger freeze/development/exploratory output (`fca6aeb`, `1f6bdc3`, `4a4210b`). This supports recorded sequencing; it is not independent proof of every human information exposure.

## Prioritized findings and observable acceptance checks

### P1 — Full-objective evidence is incomplete; keep T1 unpromoted

Evidence: `prospective_evaluation.json:31–44` records insufficient evidence, five P0 records, zero T1 records and zero outcomes; `app.mjs:140–142` explicitly says reused development evidence and no current T1 state; `MODEL_RESET_PLAN.md:120–140` specifies the actual future test. This is an evidence blocker for claiming demonstrated 2027 daily usefulness, not a request to fabricate future outcomes or to block honest public research access.

Owner: Model/Evaluation with Data and Operations.

Acceptance: retain frozen identities; collect actual timely public P0/T1 pairs and independently complete expected-game/outcome records; at the single fixed cutoff compute the exact first 1,000 eligible-game analysis with missing forecasts retained in the denominator. Report pass/failure and subgroup coverage. No revised historical labels, synthetic outcomes, previews or retrospective backfills count as prospective evidence. Existing historical P0 result remains valid within its stated scope.

### P2 — First-1,000 fortnightly inference needs a documented precision limitation

Evidence: `prospective_endpoint.py:139–182` bootstraps fourteen-day blocks and passes a gate if the interval upper endpoint is below zero; `analyze_robustness.py:32–44` resamples calendar blocks; `MODEL_RESET_PLAN.md:132–138` explicitly states tolerances are not a power guarantee. My calendar-only check on the first 1,000 eligible 2025 rows spans March 18–June 10 and seven fourteen-day blocks. This historical count is not a prediction of the 2027 count. Ten thousand resamples do not create ten thousand independent information units.

Implication: the frozen gate can be mechanically implemented correctly while its nominal 95% interval remains a fragile indicator of future-season precision. This is especially relevant for a .001 gain and modest baseline improvement. No actual error rate or power has been established here.

Owner: Model/Evaluation; independent decision reviewers.

Acceptance: before claiming evidential strength, archive a prespecified simulation/precision assessment using only development information, state dependence assumptions, and disclose actual effective block count at the final checkpoint. Preserve the current locked primary analysis and any unfavorable result; any additional sensitivity analysis is explicitly secondary and cannot supply another promotion attempt. Passing remains eligibility for independent review, never automatic deployment.

### P2 — Historical and calibration evidence support a narrow claim

Evidence: `DATA_CONTRACT.md:66–80` describes date-granular reconstruction; `MODEL_REPORT.md:29–59` documents within-season intervals and sparse bins; `ROBUSTNESS_REPORT.md` documents 7/14-day diagnostics; `train_preseason.py:123–131` excludes roster/pitcher/current-season changes. The P0 30–40% band has 51 games. T1's exploratory 20–30% band has five. Sparse bands and one untouched season cannot substantiate precise individual-matchup probabilities in materially different future conditions.

Owner: Model/Evaluation and App.

Acceptance: preserve current limitations and bin counts in public evidence; characterize scores as historical research quality, and report actual prospective calibration and all coverage gaps at the locked endpoint. Do not fit a post-holdout calibrator or add unsupported factors just to obtain a higher review score. Supplemental future research must use a new frozen protocol and clearly separate reused from fresh data.

### P3 — Correct stale lock-status sentence in integration contract

Evidence: `PROSPECTIVE_CHECKPOINT_CONTRACT.md:4` says no real lock exists, while source/public `prospective_lock.json` and retained receipt prove a lock publication. The checkpoint has not yet occurred. No faulty score was observed from this documentation mismatch.

Owner: Operations/documentation.

Acceptance: distinguish published lock from future checkpoint and link the real lock identity/receipt. Avoid asserting exact deployment time; only the actual verification upper bound is available.

## Prospective integrity observations

`evaluate_prospective.py:92–130` rejects wrong model identity, malformed probabilities, schedule mismatch, late issue/publication, future inputs and issuance after observed starts. It requires the T1 prior-date state and paired P0 schedule/issue agreement. `prospective_endpoint.py:186–215` requires complete dates and resolved eligibility independently of forecasts; `399–437` stores the chosen cohort, paired scores, P0-available diagnostic and month/team/status counts. Coverage uses the joint pair; no absent forecast is removed from the 1,000-game denominator. Fixed policy cutoff is 2027-10-04T00:00:00Z and the primary checkpoint cannot be repeatedly regenerated.

The public report honestly has no completed eligible games. Its 5/5 known-upcoming P0 coverage is not prospective completed-game success and it separately labels that distinction. Hosted operating evidence describes genuine publication runs and staged recovery, but explicitly disclaims actual 2027 reliability. I treat those as operational evidence, not model outcome evidence.

## Checks executed and limits

Executed using the existing workspace Python environment from the pinned extracted source:

- `python -m unittest test_model test_preseason test_reset test_robustness test_evaluate_prospective test_prospective_endpoint`: **47 passed**. Initial run incorrectly set the history override globally, causing one fixture-history failure and one missing fixture commit error; rerunning without the override, as required by these self-contained temporary Git fixtures, passed. This was a test invocation issue, not an attributed product defect.
- `python -m unittest test_capture_forecasts test_capture_shadow test_expected_schedule test_publication_membership`: **27 passed** with `MLB_HISTORY_REPOSITORY` pointed at the workspace and `MLB_SOURCE_COMMIT` pinned. Initial no-override invocation had one missing-history error for the actual legacy archive; the corrected run passed. Existing tar extraction deprecation warnings were emitted; no failure was attributed to them.
- Scalar replay metric recomputation, evaluated-model coefficient parity across all 4,852 rows, source/public replay equality, public lock equality, shared evaluation-field equality, 14-day interval reproduction, first-1,000 historical calendar-block count, pinned plan/selection Git history, and all 19 retained receipt/export hashes.

Inspected source portions: train_model.py data validation/date batching/fitting/evaluation, train_preseason.py, train_reset.py initialization/date/state/feature construction, analyze_robustness.py, evaluate_prospective.py, prospective_endpoint.py readiness/scoring/checkpoint logic and test cases. Read methodology/evidence in MODEL_RESET_PLAN.md, MODEL_PRESEASON_PLAN.md, MODEL_REPORT.md, RESET_MODEL_REPORT.md, ROBUSTNESS_REPORT.md, DATA_CONTRACT.md, prospective policy/lock/evaluation, PROSPECTIVE_CHECKPOINT_CONTRACT.md, OPERATIONS_DECISION.md, OPERATIONS_HOSTED_CHECKS.md, and relevant app.mjs presentation. This is a targeted statistical review, not a full security/UI/provider audit.

Live tool attempts: web open of the site failed as inaccessible; shell HTTP retrieval failed DNS resolution. Therefore I do not claim an independently observed live page, current provider state or live bytes. The supplied export is tied to the retained receipt as described above. I did not rerun all model selection/training, redownload raw historical sources, inspect raw private MLB inputs, benchmark betting odds, or simulate endpoint power. No future result is inferred from tests.

## Primary-source research

Applied the requested Matt Pocock research and ECC deep-research workflows as the delegated research agent, without spawning more agents. Firecrawl/Exa were unavailable, so I used the available web search/open fallback and Context7. Targeted subquestions: which metrics establish probability quality; how reuse/model selection affects evaluation; what training-only preprocessing prevents. Three primary statistical papers were opened (two full PDFs and one full-text HTML); library documentation was resolved then queried through Context7. This was proportionate primary-source research, not the skill's broad 15–30-source survey.

1. [Gneiting and Raftery, Strictly Proper Scoring Rules, Prediction, and Estimation](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf): proper scores incentivize honest probabilities and evaluate forecasts against realized outcomes. This supports log-loss/Brier emphasis rather than accuracy alone.
2. [Dimitriadis et al., Evaluating Probabilistic Classifiers: The Triptych](https://arxiv.org/html/2301.10803v1): calibration, discrimination and overall predictive performance are complementary. This supports separate diagnostics and treating binned calibration cautiously; it does not require adding a new calibrator to this frozen experiment.
3. [Cawley and Talbot, On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation](https://www.jmlr.org/papers/volume11/cawley10a/cawley10a.pdf): finite-sample model selection can overfit evaluation criteria. This supports keeping reused challenger results separate from original held-out or future evidence.
4. [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) and [preprocessing documentation](https://scikit-learn.org/stable/modules/preprocessing.html), via Context7 `/websites/scikit-learn_stable`: fit preprocessing on training data and apply the fitted transformation to evaluation data. The inspected pipeline follows this pattern.

Confidence: high in arithmetic/parity and observed test outcomes; moderate in overall statistical robustness because no fresh challenger or prospective season outcome evidence exists; unverified live availability in this reviewer environment.

## Independent recommendation

Retain and operate the honest preseason research site and collect the locked shadow evidence. Do not declare the full 2027 objective achieved, do not promote T1, and do not replace missing future evidence with increasingly elaborate retrospective analysis. The smallest justified next statistical step is genuine prospective collection plus transparent final reporting, with the endpoint's limited block information explicitly acknowledged.

Skipped: full training rerun, live UI/provider verification and power simulation. Principal risk: historical modest skill and a correctly implemented gate still do not establish reliable 2027 daily performance.
