# T1 seasonal-reset challenger — development report

T1 meets its prespecified 2023–2024 practical development criteria against the
fixed preseason comparator. The exploratory 2025 gain is much smaller and its
fortnightly interval against preseason includes zero. This supports experimental
shadow collection after operational checks; it does not establish superiority
for 2027, promote a model, or satisfy the failed 95-point project review gate.

**Every new result below is development evidence.** 2023/2024 were already used
for development, and 2025 was previously opened. Original v1 and preseason
plans, selections, coefficients, metrics and replay files remain unchanged.
The original five-review mean remains 82.6/100; no new score is claimed.

## Frozen method and decision sequence

Final plan [MODEL_RESET_PLAN.md](MODEL_RESET_PLAN.md), commit `fca6aeb`, superseded
an untrained five-feature/Elo draft. Only the final three-feature candidate was
fitted. Implementation commit `2c848e7` precedes the 2023/2024 fit; development
results and criteria were committed as `1f6bdc3` before the exploratory 2025 run.
No P1/P2, pitcher, Elo or hyperparameter tournament was performed.

The first two inputs are exactly P0's previous-full-season shrunk win rate and
run differential, home minus away. The third is home minus away of
`(current_RD - current_games*prior_RD)/(current_games+30)`, where
`prior_RD=(previous_RF-previous_RA)/(previous_games+30)`. It starts at zero each
season. Every game's inputs use strictly earlier eligible dates; doubleheaders
share frozen state. C=.01, training-only scaling, seed42 and [.01,.99] clipping
were fixed in advance. No probability recalibration was fitted.

## Matched results

All comparators use identical eligible games and label-training cutoffs. The v1
reference retains its original feature/specification; the P0 reference retains
its original preseason specification. Their 2025 predictions match all original
saved probabilities within 1e-12. No deployment refit is evaluated on its own
training season.

| Development season | Training games | Model | Games scored | Accuracy | Log loss | Brier | ECE |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 2023 | 15,456 | P0 preseason | 2,424 | 55.65% | 0.685274 | 0.246072 | 0.01505 |
| 2023 | 15,456 | Original daily v1 | 2,424 | 55.57% | 0.680272 | 0.243688 | 0.02044 |
| 2023 | 15,456 | T1 reset | 2,424 | 55.86% | 0.680280 | 0.243700 | 0.02011 |
| 2023 | 14,560 | T1 fit without 2020 labels | 2,424 | 55.78% | 0.680350 | 0.243731 | 0.02305 |
| 2024 | 17,880 | P0 preseason | 2,426 | 54.70% | 0.685238 | 0.246084 | 0.02241 |
| 2024 | 17,880 | Original daily v1 | 2,426 | 55.44% | 0.680998 | 0.244009 | 0.01562 |
| 2024 | 17,880 | T1 reset | 2,426 | 55.81% | 0.680206 | 0.243598 | 0.01358 |
| 2024 | 16,984 | T1 fit without 2020 labels | 2,426 | 55.65% | 0.680177 | 0.243582 | 0.01444 |
| 2025 | 20,306 | P0 preseason | 2,426 | 56.06% | 0.679575 | 0.243334 | 0.01215 |
| 2025 | 20,306 | Original daily v1 | 2,426 | 56.31% | 0.680494 | 0.243844 | 0.02016 |
| 2025 | 20,306 | T1 reset | 2,426 | 56.80% | 0.679001 | 0.243116 | 0.01803 |
| 2025 | 19,410 | T1 fit without 2020 labels | 2,426 | 56.80% | 0.679072 | 0.243154 | 0.01759 |

Pooled 2023/2024 T1 log loss **0.680243**, versus P0 **0.685256**
and v1 **0.680635**. T1's gain over P0 is 0.005013;
Brier change is -0.002429; ECE change is 0.001444
(0.144 percentage points). Its v1 improvement is small;
these data do not establish an independent generalization result.

Prespecified policy criteria (chosen engineering tolerances, not power calculations):

| Criterion vs P0 on 2023/2024 | Result |
| --- | --- |
| Pooled log-loss gain at least .001 | PASS |
| Neither season log loss more than .002 worse | PASS |
| Brier no more than .001 worse | PASS |
| ECE no more than .01 worse | PASS |

The included-2020 configuration was retained as frozen. Excluding 2020 training
labels changed pooled log loss by only 0.000020.
This diagnostic kept correctly timed feature history; it does not remove the
pandemic's influence on 2021 prior summaries. No training window was selected
from 2025 outcomes.

## Paired calendar-block uncertainty

10,000 resamples, seed20261112, nonoverlapping 7/14 calendar-day blocks anchored
at the first eligible game date in each season, final partial block retained.
Negative difference favors the left-hand model. Intervals describe reused
historical data; they do not create independence or measure future-season drift.

| Year | Comparison | Days/block | Blocks | Log-loss difference 95% | Brier difference 95% |
| --- | --- | ---: | ---: | --- | --- |
| 2023 | vs_preseason | 7 | 27 | [-0.008838, -0.001234] | [-0.004221, -0.000558] |
| 2023 | vs_preseason | 14 | 14 | [-0.008411, -0.000969] | [-0.004004, -0.000433] |
| 2023 | vs_v1 | 7 | 27 | [-0.001458, 0.001488] | [-0.000702, 0.000732] |
| 2023 | vs_v1 | 14 | 14 | [-0.001613, 0.001550] | [-0.000776, 0.000758] |
| 2023 | without_2020_vs_reset | 7 | 27 | [-0.000110, 0.000240] | [-0.000053, 0.000112] |
| 2023 | without_2020_vs_reset | 14 | 14 | [-0.000079, 0.000213] | [-0.000039, 0.000101] |
| 2024 | vs_preseason | 7 | 28 | [-0.007844, -0.002051] | [-0.003840, -0.001040] |
| 2024 | vs_preseason | 14 | 14 | [-0.008230, -0.001695] | [-0.004041, -0.000868] |
| 2024 | vs_v1 | 7 | 28 | [-0.001837, 0.000158] | [-0.000915, 0.000043] |
| 2024 | vs_v1 | 14 | 14 | [-0.001924, 0.000175] | [-0.000949, 0.000052] |
| 2024 | without_2020_vs_reset | 7 | 28 | [-0.000183, 0.000129] | [-0.000090, 0.000060] |
| 2024 | without_2020_vs_reset | 14 | 14 | [-0.000216, 0.000166] | [-0.000107, 0.000078] |
| 2025 | vs_preseason | 7 | 28 | [-0.004235, 0.003268] | [-0.001988, 0.001644] |
| 2025 | vs_preseason | 14 | 14 | [-0.004283, 0.003106] | [-0.002020, 0.001560] |
| 2025 | vs_v1 | 7 | 28 | [-0.002782, -0.000189] | [-0.001361, -0.000089] |
| 2025 | vs_v1 | 14 | 14 | [-0.003064, 0.000144] | [-0.001495, 0.000071] |
| 2025 | without_2020_vs_reset | 7 | 28 | [-0.000071, 0.000206] | [-0.000030, 0.000103] |
| 2025 | without_2020_vs_reset | 14 | 14 | [-0.000070, 0.000217] | [-0.000031, 0.000110] |

The 2025 fortnightly intervals overlap zero against both comparators. The
weekly interval against v1 is negative, illustrating that dependence choices
matter. Do not choose the more flattering interval or use 2025 to promote T1.

## Monthly reversals

Positive values indicate that T1 was worse than that comparator in that month.
These descriptive slices prompted no changes to coefficients or features.

| Month | Games | T1-minus-P0 log loss | T1-minus-v1 log loss |
| --- | ---: | ---: | ---: |
| 2023-03 | 20 | 0.005731 | 0.007478 |
| 2023-04 | 405 | -0.005896 | 0.000124 |
| 2023-05 | 414 | -0.000341 | -0.002598 |
| 2023-06 | 390 | -0.006090 | 0.003220 |
| 2023-07 | 364 | 0.001578 | -0.002965 |
| 2023-08 | 410 | -0.014102 | 0.002466 |
| 2023-09 | 406 | -0.005264 | -0.000559 |
| 2023-10 | 15 | 0.001942 | -0.004252 |
| 2024-03 | 55 | 0.003783 | -0.001637 |
| 2024-04 | 397 | -0.004931 | -0.001036 |
| 2024-05 | 408 | -0.006275 | -0.000198 |
| 2024-06 | 400 | -0.002744 | -0.003032 |
| 2024-07 | 369 | -0.002623 | -0.000671 |
| 2024-08 | 412 | -0.008488 | 0.000012 |
| 2024-09 | 385 | -0.006068 | 0.000302 |
| 2025-03 | 67 | -0.001011 | 0.000475 |
| 2025-04 | 391 | 0.005132 | -0.005628 |
| 2025-05 | 410 | -0.008851 | -0.000986 |
| 2025-06 | 396 | 0.002392 | -0.001800 |
| 2025-07 | 368 | 0.002175 | 0.000748 |
| 2025-08 | 420 | -0.000808 | -0.001603 |
| 2025-09 | 374 | -0.002971 | 0.000165 |

## Calibration counts and uncertainty

Fixed decile bins are preserved. Wilson observed-rate intervals approximate
independent binomial outcomes; they do not account for baseball dependence.
Fortnightly block-gap intervals and valid resample fractions are also supplied
in each JSON comparison. Sparse bins (<100 games) are imprecise; no bins were
merged or probabilities adjusted after seeing these results. Full comparator
calibration/counts/ECE are in the JSON metrics.

| Year | T1 probability bin | Games | Predicted | Observed | Observed Wilson 95% | Block gap 95% | Sparse |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| 2023 | 20%–30% | 14 | 27.9% | 35.7% | [16.3%, 61.2%] | [-3.7%, 22.4%] | yes |
| 2023 | 30%–40% | 159 | 36.2% | 37.1% | [30.0%, 44.8%] | [-6.2%, 7.1%] | no |
| 2023 | 40%–50% | 677 | 45.9% | 46.7% | [42.9%, 50.4%] | [-2.7%, 4.6%] | no |
| 2023 | 50%–60% | 958 | 54.9% | 52.5% | [49.3%, 55.7%] | [-5.8%, 1.2%] | no |
| 2023 | 60%–70% | 549 | 63.8% | 60.7% | [56.5%, 64.7%] | [-6.8%, 0.6%] | no |
| 2023 | 70%–80% | 67 | 72.6% | 71.6% | [59.9%, 81.0%] | [-10.9%, 11.3%] | yes |
| 2024 | 30%–40% | 145 | 37.2% | 39.3% | [31.7%, 47.4%] | [-6.5%, 10.4%] | no |
| 2024 | 40%–50% | 681 | 46.1% | 45.8% | [42.1%, 49.6%] | [-5.4%, 5.0%] | no |
| 2024 | 50%–60% | 1136 | 55.0% | 53.4% | [50.5%, 56.3%] | [-5.0%, 1.3%] | no |
| 2024 | 60%–70% | 422 | 63.9% | 62.1% | [57.4%, 66.6%] | [-4.8%, 1.4%] | no |
| 2024 | 70%–80% | 42 | 71.0% | 66.7% | [51.6%, 79.0%] | [-21.2%, 9.0%] | yes |
| 2025 | 20%–30% | 5 | 27.5% | 40.0% | [11.8%, 76.9%] | [-29.8%, 71.0%] | yes |
| 2025 | 30%–40% | 113 | 36.0% | 33.6% | [25.6%, 42.7%] | [-9.4%, 4.8%] | no |
| 2025 | 40%–50% | 692 | 45.9% | 48.3% | [44.6%, 52.0%] | [-1.2%, 6.0%] | no |
| 2025 | 50%–60% | 1173 | 54.8% | 55.9% | [53.1%, 58.7%] | [-1.4%, 3.5%] | no |
| 2025 | 60%–70% | 392 | 63.6% | 62.2% | [57.3%, 66.9%] | [-6.5%, 3.8%] | no |
| 2025 | 70%–80% | 51 | 72.0% | 82.4% | [69.7%, 90.4%] | [0.2%, 20.3%] | yes |

## Coverage, initialization and operational boundary

Historical eligible coverage is 100%: 2,424 games in2023, 2,426 in2024 and2,426
in2025, no missing priors or fallback among those retained games. This is
reconstruction coverage, not real-time feed coverage. The existing target-game
exclusions remain: suspended/later-completed, tied and other unsupported games.
Source raw-versus-retained counts and caveats remain in DATA_CONTRACT.md.

`reset_artifact.json` is **experimental shadow initialization only**. Its fixed
configuration is refitted on2016–2025. Actual full2026 summaries initialize all
30 franchises for2027, with current game/run-differential counters zero and
`processed_through_date:null`. All870 opening-state matchup vectors are labeled
initialization fixtures, not actually issued daily forecasts. No2026 Elo or
missing individual history is fabricated; no pitcher feature exists.

Live score generation requires verified calendar coverage through the preceding
source official date. Complete-day witnesses must reconcile expected identities,
completed outcomes and explicit exclusions, including genuine empty dates. Every
outcome observation must precede its batch witness, which must precede the actual
forecast cutoff. Missing/unknown/unsettled data yields unavailable daily scoring;
App may issue the separately labeled P0 fallback. The model does not itself
verify a remote source merely because a caller supplies a SHA-256 string: Data
owns the archived-source/coverage witness validation.

Postponement history is preserved but allows the same event ID to complete once
when rescheduled. Suspended, cancelled, tied, forfeited and upheld-protest games
stay excluded. Re-observing the same permanently excluded identity on a later
resumption date records exclusion history without counting a result; conflicting
reclassification fails closed. Completed games cannot be applied twice. Earlier official dates
never authorize using an outcome before its actual recorded observation.
Current real2027 outcome coverage is **not available**. No operational T1 daily
forecast has been claimed, and no complete live-state pipeline is certified by
these unit checks. The existing fixed-preseason issuance ledger is separate.

## Verification and artifact lineage

Nine T1 checks pass for date/future isolation, identical-date state, reset,
zero-game initialization, atomic updates, strict calendar progression, explicit
coverage/observation cutoff, missing teams, permanent exclusions, and postponed
identity reuse. Deployment-model exported probabilities match sklearn on every
historical feature row within1e-12. Independent JavaScript reproduces all870
initialization vectors/probabilities. The two original2025 reference replays
match within1e-12. All11 original plans/selections/metrics/artifacts/replays match
publication commit76963ac byte-for-byte.

A post-training runtime guard fix permits postponed identity reuse and strengthens
frozen-reference checks; it does not change feature mathematics or coefficients.
All7,276 saved2023–2025 feature rows were rebuilt after that change and remained
exactly equal. Training hashes in the recorded result files identify the actual
code used for their fitting (`2c848e7`). The shadow artifact separately records
`runtime_source_sha256` for the hardened adapter. No model was retuned or refitted
in response to the runtime fix or2025 diagnostics.

Files: `reset_development.json`, `reset_development_predictions.json`,
`reset_exploratory_2025.json`, `reset_exploratory_predictions.json`,
`reset_artifact.json`, `train_reset.py`, `test_reset.py`, and the frozen plan.
The already-approved original-model uncertainty supplement remains separate in
ROBUSTNESS_REPORT.md/robustness_metrics.json. New scripts reuse existing free
Python dependencies; no paid data/services or packages were added.

## Prospective decision remains future work

The frozen plan specifies one primary comparison against actually issued P0
forecasts: first1,000 eligible completed2027 regular-season games after the model
lock, with the regular-season calendar endpoint fixed from the schedule at lock,
no score-driven extension or early stopping. Missed forecasts count against
coverage, paired scores show joint denominators, no substitutions are called
issued forecasts, and manual/late capture is disclosed. Models stay fixed;
only the prescribed earlier-date state updates are allowed.

Experimental shadow issuance requires source, feed, identity, schedule, parity
and immutable-ledger checks first. It need not wait for unavailable2026 data,
but it supplies no superiority claim before outcomes. Prospective promotion
criteria and the unchanged independent-review gates remain unfulfilled. The
first1,000 sample may still be underpowered; passing engineering criteria would
enable review, not automatically replace the deployed model or guarantee95/100.

Pitching, lineup/roster/injury adjustments and full2020-history removal were
not attempted. The only new fitted candidate was T1. Prospective2027 performance,
real-time coverage and publication timing are still unmeasured.

## Independently testable runtime interface

`train_reset.initialize_state(season, totals)` builds a zero-game template from
validated previous-full-season summaries. `advance_verified_date(state, batch,
cutoff_utc)` returns a new state or raises `ValueError`; it never mutates the
input on failure. `score_state(state, model, home, away, official_date)` returns
one clipped home probability only when prior-date coverage is current. It raises
on unavailable state; callers must explicitly label any separate P0 fallback.
The lower-level `apply_date` helper is for verified historical reconstruction
and must not bypass the operational witness gate.

Required batch fields:

- `official_date`: source calendar label `YYYY-MM-DD`, not converted from UTC.
- `observed_at`, `cutoff_utc`: actual timezone-aware UTC timestamps; each completed
  outcome also has `observed_at`, no later than batch observation or cutoff.
- `source_sha256`: hash of Data's archived complete-day source response.
- `source_total_games`, `expected_game_ids`: explicit count and unique string IDs.
- `completed_games`: game ID, season, source official date, canonical Retrosheet
  home/away team IDs, nonnegative integer scores, consistent home_win, observed_at.
- `excluded_games`: game ID and reason, one of cancelled, postponed, suspended,
  forfeit, tie or upheld_protest. A postponed identity may later complete once;
  the other excluded identities and already-completed games cannot be applied.
- `unknown_ids`: must be empty; `batch_complete`: must be true.

Expected IDs must exactly match the disjoint completed/excluded union. An empty
calendar day needs explicit zero, empty IDs and a valid coverage witness; absence
of rows is not evidence. Dates advance one day at a time beginning January1.
Data must verify the underlying snapshot/status/completeness, not merely populate
these fields. The model validates witness consistency and timing, not network
source authenticity. The operational wrapper also refuses a future issuance cutoff and refuses to
certify a calendar date from an observation made before that date. Today's
2026 snapshot cannot certify a future January–March2027 prefix. Callers must
separately enforce scheduled-start/status and the documented60-minute issuance
policy, preserve actual publication receipts, and disclose missed/manual runs.
The model state scorer alone does not certify these issuance conditions.
Run `test_reset.py` for independently executable synthetic
coverage, late-observation, empty-day, reschedule and score-gate examples.

## Guarded capture integration verified after the model handoff

Data commit `ee3cade` adds runnable `capture_shadow.py`. It rebuilds date witnesses
from archived source bytes, checks hashes and exact schedule/result coverage,
requires every calendar date from January1, and uses the operational model
interfaces above. It verifies the committed artifact/runtime and initialization.
The manual issue path enforces a non-future target-date horizon, verified pregame
status, known start and the start-minus60-minute deadline. Eligible T1 records
embed an immutable P0 reference issued at the same recorded time. Outcomes append
separately through the shared archive; original P0 forecasts are not rewritten.

Model Lab inspected that code and independently ran15 capture/runtime checks,
all passing. These include synthetic issuance, a reschedule retaining identity,
final settlement, missing-date/result rejection, source-tamper rejection,
future-observation rejection, repeated suspended exclusions and missed deadlines.
Synthetic sources/clocks exist only in temporary test directories and are not
prospective forecasting evidence. Data reports38 combined collection/archive/
runtime checks; Model Lab's independently rerun subset is the15 stated here.

The recorded real attempt for2027-04-01 on2026-11-12 returned `not_ready` because
the target is beyond today's issuance horizon and lacks a verified prior-day
prefix. Model Lab inspected `t1_capture_status.json` and the zero-byte real
`t1_forecast_ledger.jsonl`: **zero real T1 forecasts**, processed date null and
publication verification false. No model or original result was changed by
this integration, and no2027 result request was made by that rejected attempt.

The remaining milestone is operating this guarded path on actual eligible dates,
retaining timely issuance/publication receipts and collecting future outcomes
under the frozen prospective plan. Manual executable integration is now present;
unattended operation, actual2027 feed coverage, public T1 publication and superior
prospective performance remain unverified. A public research summary is not a
claim that this runtime is already issuing forecasts.
