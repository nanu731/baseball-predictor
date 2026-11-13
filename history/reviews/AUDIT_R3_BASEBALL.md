# Independent baseball forecasting and pregame usefulness review — R3

Reviewed source: `d76716fca7a7b529d4f44561808c2213d3090875`, immutable directory `/private/tmp/mlb-audit-r3-d76716f`. Reviewed public export: `/private/tmp/mlb-audit-r3-public-final`. Receipt evidence commit: `d99dc023e9d23fc264f0993c4db51a9fb6b0c9fe`. Perspective: useful, reproducible, free individual-game probabilities for the 2027 MLB season, assessed against the full objective rather than only the implementation's deliberately limited contract.

## Independent rubric and score

I sent the following weights to the coordinator before inspecting the release. No previous audit report, release review-status field, PROJECT_BRIEF, or other reviewer's findings informed this rubric or score. Incidental historical review conclusions embedded in technical reports were ignored.

| Criterion | Earned / weight | Evidence and deductions |
|---|---:|---|
| Out-of-sample predictive usefulness and calibration | **25 / 30** | Frozen 2025 predictions independently reproduce; preseason log loss 0.679575 versus 0.689776 home-frequency baseline, with calibration diagnostics and dependence-aware supplements. Deduct 3 for the single historical final-test season and unmeasured 2026/2027 transportability; 2 because the deployable daily challenger has only reused development evidence, not independent evidence of its added usefulness. |
| Baseball/pregame information and timing integrity | **15 / 25** | Honest pregame identity, prior-season features, no invented starters, conservative same-date state and clear unavailable conditions. Deduct 7 because the served estimate is fixed by home/away pairing for the whole season and cannot incorporate changing current-season team strength or personnel; 3 for unvalidated omission of starter/lineup/neutral-venue context at the individual-game decision point. These are capability deductions, not claims that adding every feature is necessary or would improve scores. |
| 2027 operational readiness and coverage | **15 / 20** | Bounded automated workflow, catch-up collection, locked evaluation policy, durable publication evidence and failure safeguards are concrete. Deduct 3 because there is no actual season-long operation or game-day T1 issuance evidence yet; 2 because five manually captured P0 games on one date cannot demonstrate intended timely population coverage or operational recovery under a real changing MLB schedule. Future outcomes cannot honestly be supplied today. |
| Probability communication/actionability | **14 / 15** | Per-card preseason/unrecorded/archive labels, complementary probabilities, timing, pitcher absence, freshness, calibration and no betting-edge claims are strong. Deduct 1 because the method/evidence selector defaults to the older daily model while current displayed forecasts are preseason P0; the initial evidence view does not directly validate the forecast the visitor is viewing. |
| Reproducibility and $0 sustainability | **9 / 10** | Pinned simple numerical model, inference parity, dated evidence, export hashes, fixed tooling and explicit no-paid-fallback controls. Deduct 1 for the remaining reproducibility/operating uncertainty: full raw-data retraining and actual future quota sufficiency were not demonstrated by this review. |
| **Total** | **78 / 100** | Useful transparent preseason research product; not a completed high-confidence 2027 game-day forecasting service. |

This is an earned capability score, not a retrospective code-quality score. The existence of a plan to collect missing future evidence does not earn the points reserved for that evidence. Conversely, absence of impossible future outcomes is not a software defect and does not justify fabricated results or additional tuning of the opened holdout.

## Research method and primary-source findings

Applied the Matt Pocock research workflow as the delegated independent research agent: primary-source investigation, trace consequential claims to source, and record findings in one Markdown report. Applied the ECC deep-research question/search/read/synthesis workflow. Firecrawl/Exa were unavailable; used the available web tool and Context7 instead. Scope was bounded to four questions: what counts as useful probability evidence; what baseball information is genuinely pregame; which 2027 calendar is relevant; and what the historical source can establish. Six web search queries, direct primary-source reads and Context7 resolve/query calls were used; this is a focused release review, not an exhaustive literature survey.

1. **Probability scores are appropriate, but calibration and discrimination are distinct.** Strictly proper scores encourage reporting honest probabilities. The original paper distinguishes calibration from sharpness. This supports using the saved log loss/Brier evidence rather than accuracy alone. [Gneiting and Raftery, original paper](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf). Confidence: high.
2. **A lower Brier score alone is not proof of improved calibration.** Current primary scikit-learn documentation expressly discusses reliability, resolution and uncertainty together. Context7 resolved `/scikit-learn/scikit-learn`, then queried this single concept. The application's reliability tables and sparse-bin caveats appropriately supply additional context. [scikit-learn calibration source documentation](https://github.com/scikit-learn/scikit-learn/blob/main/doc/modules/calibration.rst). Confidence: high.
3. **Retrosheet records are historical game records, not announcement-time snapshots.** Its primary index identifies 161-field records including starters and other completed-game information, with published coverage through 2025. A final starter field does not establish what a forecaster knew before first pitch; omitting it without a timestamped archive is prudent. [Retrosheet game logs](https://www.retrosheet.org/gamelogs/index.html). Confidence: high for source contents; the availability implication is my inference. The field-guide fetch failed, so I do not claim an independently re-read field-level specification.
4. **2027 begins March 24 and ends September 26 in MLB's published schedule.** [MLB schedule announcement](https://www.mlb.com/news/mlb-2027-schedule-released). Confidence: high for the announced schedule, not future actual play.
5. **MLB labels its probable-pitcher information subject to change.** [MLB probable pitchers](https://www.mlb.com/probable-pitchers). Confidence: high. It does not quantify predictive benefit; I make no claim that a starter feature necessarily clears a validation threshold.

The substantive baseball inference is narrow: a model with only previous-year team summaries necessarily gives the same pairing essentially the same estimate despite changed players or current form. Whether a particular enhancement improves probability quality must be measured on correctly timed data. A sophisticated model is not intrinsically better than this simple baseline.

## Findings, owners and observable acceptance checks

### P1 — The product does not yet provide an adapting 2027 individual-game forecast

Evidence: `MODEL_PRESEASON_PLAN.md:8` explicitly freezes each pairing for the target season; `train_preseason.py:44` and `train_preseason.py:57` use only previous-year summary differences; `app.mjs:49` selects the pairing lookup; `app.mjs:63` serves recorded P0 or an unrecorded P0 preview. The per-card limitation at `app.mjs:65` is honest and important. Current game-day pitcher/lineup/roster/season changes do not affect the displayed probability. The separate old daily scenario is expressly stale (`model_artifact.json:47`), not a solution.

Impact: a fan can obtain a useful prior, but cannot interpret it as a probability conditioned on the known circumstances of that particular game. Late-season games still use preseason strength. This is a full-objective capability gap rather than an implementation violating its own stated P0 contract.

Owners: Model Lab for validation; Data & Live Feeds for timestamped inputs; App for appropriately labeled presentation.

Acceptance: preserve P0 and all opened-test evidence; operate the frozen T1 shadow with complete earlier-date state, preserve actual timely issued probabilities and assess the already locked prospective criteria. Before claiming pitcher/roster-aware usefulness, either demonstrate an incremental validated benefit under a separately frozen experiment or retain an explicit team-only product claim. Do not add a list of features merely to satisfy this review. A new untouched prospective result, not a rewrite of labels, closes the game-day usefulness evidence gap.

### P1 — Actual coverage and prospective usefulness remain unproven

Evidence: `prospective_evaluation.json:4` is `insufficient_evidence`, `:5` is selected observed dates, and `:39`–`:43` record 5 P0 forecasts, 0 T1 forecasts, 0 outcomes and 8 observed scheduled games. `t1_capture_status.json:1` is correctly `not_ready` because the target is beyond the actual issuance horizon. `OPERATIONS_RUNBOOK.md:3`–`:6` says scheduling is enabled but actual 2027 operation has not been observed. The workflow is genuine, bounded and serialized (`.github/workflows/forecast.yml:12`, `:19`, `:49`), which earns readiness credit but not coverage results.

Impact: this release supports a preseason publication and an intended future collection system. It cannot establish that the >=99% jointly timely issuance gate is met, or that the daily challenger improves predictions, from five future-date priors and successful synthetic checks. No 2027 final score exists here.

Owners: Operations/Brain and Data & Live Feeds for actual collection/publication; Model Lab for the single locked evaluation.

Acceptance: retain actual source-observation time, schedule revision, input state, public verification time and independent expected-game population through real operations. Count missing, late, postponed/rescheduled and unsupported games honestly. At the fixed endpoint apply the frozen 1,000-game and coverage criteria (`MODEL_RESET_PLAN.md:120`–`:138`, with the locked endpoint policy), report sparse/team/month coverage and uncertainty, and obtain independent promotion review. If evidence is insufficient or criteria fail, keep T1 experimental. This requires time and real games; no immediate code change can manufacture completion.

### P2 — Initial evidence view defaults to a different model from the served forecast

Evidence: `index.html:24` defaults `evidence-track` to `daily`; `app.mjs:156` follows that selection. The current cards use P0 (`app.mjs:49`, `:63`) and are labeled preseason. Both tracks are identified once selected, so this is not a false metric claim, but the visitor's first evidence view is less direct than it should be.

Impact: a reader can initially connect the older daily model's held-out statistics with the current preseason estimate.

Owner: App.

Acceptance: the first evidence view reached from a current P0 game should display P0's 2025 evaluation and 2026 input season, while preserving an explicit route to the daily research track. Check navigation from a current card and direct entry to the methods view. No model change is needed.

## Executed checks and results

- Compared 11 material source files against `git show d76716f...:<path>`: training scripts, capture scripts, evaluator, app, workflow, preseason artifact and both metric files all matched the pin. Moving HEAD was not assessed.
- Compared every exported file against the separate actual-publication receipt: **19/19 hashes match**. Receipt source is the pinned commit, deployment `2c9afca1-592c-4363-a37a-ec0e1409d12b`, version `99ee3ab8-bb7a-4f46-84f7-9e93ca46a4cb`. Its `verified_at` is `2026-11-13T01:29:09.458Z`, an upper bound from observed public availability; `published_at` is null. I did not turn it into an exact publication time.
- Independently recomputed all 2,426 rows per original held-out track using standard-library arithmetic and the saved evaluated coefficients. Maximum probability discrepancies: daily **1.67e-16**, preseason **1.11e-16**.
- Recomputed daily: log loss **0.680494120453**, Brier **0.243844259802**, accuracy **0.563066776587**. Preseason: log loss **0.679575426436**, Brier **0.243333690003**, accuracy **0.560593569662**. Common home-frequency baseline: log loss **0.689776048136**, Brier **0.248316012465**, accuracy **0.542456718879**. Saved claims match.
- Existing Python environment: `python -m unittest test_model test_preseason test_reset test_capture_forecasts test_capture_shadow test_evaluate_prospective -q`: **50 tests passed**. These include artificial boundary cases and do not count as real 2027 prediction evidence.
- `node --test test_app.mjs test_static_schedule.mjs test_public_contract.mjs`: **3 test files passed**, exercising dates, stale gating, missing pitchers, failures, contract validation and schedule mapping. These are code checks, not an independent visual/accessibility audit.
- Read selected source, technical plans, model/robustness results, data contract, operational runbook/workflow, frozen lock, public evidence summaries and actual receipt. No prior AUDIT reports were read, no release-status fields were used, no implementation changes were made.
- Live access: web fetch failed; initial local HTTP reads could not resolve the host; authorized network reads returned HTTP 403 for root/app/model/evaluation. This does **not** prove the site is down for ordinary visitors. It does mean this reviewer did not independently confirm current live bytes or rendered UI. The matching archived receipt is a separate evidence class.

## Independent release recommendation

**Keep available as a clearly labeled preseason research preview; permit the already bounded prospective shadow collection. Do not call the full 2027 game-day forecasting objective complete, do not promote T1, and do not claim a 95/100 release from this review.** The simple P0 model earns real credit for modest held-out probability improvement, honest labels and reproducibility. The remaining high-weight gaps concern actual game-day information and actual future operating/performance evidence, not a need for more elaborate code.

Skipped/not checked: full raw-data retraining, browser rendering, account billing settings, live provider state and real 2027 operations. Risk: published P0 estimates can become stale with changing teams; future usefulness and timely coverage remain unestablished.
