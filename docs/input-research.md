# Incremental pitcher, bullpen and lineup inputs

Research checked 2026-11-16. This report specifies a small historical experiment;
it makes no claim that an input improves forecasts. Source/schema confidence is
high for the published fields below. Incremental predictive value and live
availability remain unestablished.

## Decision

Use Retrosheet's free pitching table with the existing retained game logs. Test
one starter-quality feature and one recent bullpen-workload feature against the
same daily model, including their separate contributions. This needs no paid
feed, event parser, new dependency or live identity crosswalk. Defer lineup,
injury, weather and market models. Preserve the original models and prospective
P0/T1 protocol described in [evaluation](evaluation.md).

Retrosheet's current index lists player-by-game pitching, batting and team
tables through **2025**, including a direct
[pitching archive](https://retrosheet.org/downloads/pitching.zip). Its 2026
publication date does not establish coverage of the 2026 season. Retrosheet
permits reuse with prominent attribution and warns that records may be
corrected. Keep source hashes and the required attribution with derived data.
[Download index](https://www.retrosheet.org/downloads/csvdownloads.html),
[reuse notice](https://www.retrosheet.org/notice.txt).

## Source and identity contract

| Input | Verified source fields | Interpretation |
| --- | --- | --- |
| Pitcher appearances | `gid`, `id`, `team`, `p_seq`, `p_bfp`, `p_k`, `p_w`, `p_ipouts`, `date`, `gametype` | `p_seq == 1` identifies the actual starter. `p_ipouts` is outs recorded, not decimal innings. |
| Lineups | `teamstats.csv`: `start_l1` through `start_l9`; `start_f1` | Actual batting order and starting pitcher; no announcement timestamp. |
| Batter history | `batting.csv`: `id`, `b_seq`, `b_pa`, `b_h`, `b_w`, `b_hbp` | Earlier appearances could supply a later lineup experiment. |
| Suspended games | `gameinfo.csv`: `suspend` | Records the eventual completion date; original game date alone is insufficient. |

[Retrosheet field definitions](https://www.retrosheet.org/downloads/csvcontents.html).

Retain only `stattype == "value"`; other rows represent bounds or official
discrepancies, not extra appearances. Blank statistics mean unknown, not zero.
[Statistical-variant documentation](https://www.retrosheet.org/downloads/csvoverview.html).
The earlier [archive inspection](pitcher-data.md) found `p_gs`, `p_gf`, `p_cg`
where documentation says `gs`, `gf`, `cg`; validate actual downloaded headers
and cross-check starter indicators before fitting.

Implementation checks should require unique appearance keys, one starter per
retained team/game, consistent teams/dates/opponents, nonnegative integral
counts and reconciled coverage. Restrict both target games and historical state
updates to the existing eligibility contract. Reject malformed or ambiguous
joins; a legitimately new pitcher is a different case from missing source data.
Do not silently obtain a better evaluation sample by dropping difficult games.

Use native Retrosheet player IDs across trades. For a future MLB-connected
collector, prefer a pinned Chadwick register mapping `key_mlbam` to `key_retro`,
with uniqueness and missing-match checks; names are for display/manual review,
not automatic joins. The public register is periodically updated and licensed
under Open Data Commons Attribution. It does not certify announced starters or
resolve game identity. [Chadwick register documentation](https://raw.githubusercontent.com/chadwickbureau/register/master/README.md).

## Fixed small experiment

The following are project design choices, not literature-derived optimal
parameters. Freeze their exact implementation before fitting.

1. **Starter quality:** for each actual starter on date `d`, pool every retained
   pitching appearance on dates `d − 365` through `d − 1`, regardless of team or
   starting/relief role. Calculate `(K − BB + 100 × prior) / (BF + 100)`, using
   all walks in `p_w`. `prior` is pooled `(K − BB) / BF` from eligible **2015**
   appearances, fixed thereafter. Add home minus away rate as one feature.
   Zero-history pitchers receive that prior; report their frequency and BF
   support. Fit/score from 2016 onward, so the full 2015 prior precedes every
   scored row.
2. **Bullpen workload:** sum `p_ipouts` for relief appearances (`p_seq > 1`)
   for each team during the preceding **three calendar dates**, then take home
   minus away. This is retained-game relief workload, not measured fatigue,
   bullpen quality or a list of available relievers. Never select pitchers
   using who eventually appears in the target game.
3. **Comparison:** retain the original daily feature definitions and logistic
   regression with `C = 0.01`; compare baseline, starter-only, workload-only
   and both additions on identical games. Scaling fits training rows only.
   No search over windows, prior strengths, model families or interactions.
4. **Chronology:** use 2015 as warmup; train 2016–2022 / evaluate 2023, then
   train 2016–2023 / evaluate 2024. A 2016–2024 fit scored on 2025 is explicitly
   **reused development evidence**, because 2025 has already been inspected.
   Do not rename it a fresh holdout or use it to promote a model.

Construct every date's feature rows before updating any state with that date's
appearances. This preserves the project's morning-style statistical cutoff,
including doubleheaders. Append-future, target-statistic mutation, same-date,
window-boundary, trade-identity and missing-data checks should enforce this
contract. Forecast evaluation requires training information to precede the
forecast; a retrospectively fitted value is not itself a historical forecast.
[Hyndman and Athanasopoulos, rolling-origin evaluation](https://otexts.com/fpp3/toolbox.html#time-series-cross-validation).

Report log loss first, then Brier score, calibration bins with counts, accuracy,
coverage and paired uncertainty using the project's existing calendar-block
method. Compare each added feature with baseline and the joint model with each
single-feature model. Treat overlapping uncertainty or inconsistent seasons as
inconclusive. These are development diagnostics, not independent confirmatory
tests; existing [uncertainty limits](precision-study.md) still apply.

## Limits and next gate

- **Actual starter identity is retrospective conditional information.** These
  results answer what the model predicts conditional on the named pitchers
  actually starting; they do not reproduce historical morning announcements.
  Keep openers and short starts. Filtering by eventual innings would use future
  information. Operational use needs archived announced identities, observation
  and issuance timestamps, and explicit handling of scratches.
- **Workload is deliberately crude.** Outs miss effort in zero-out appearances,
  roster turnover and which relievers are rested. Excluded games also remove
  real workload. The fixed 2015 prior may age poorly, and the 365-day window has
  unusual exposure around 2020 and long absences. Disclose these limits before
  interpreting coefficient signs or aggregate gains.
- **Lineups come later.** Retrosheet supports historical actual-lineup studies,
  but this research verified no free archive of announcements at a fixed cutoff.
  A future separately locked study could average nine hitters' earlier shrunk
  on-base rates and add one home-minus-away feature. Do not implement or tune
  that extension now, infer a lineup from season-end rosters, or describe an
  actual-lineup backtest as issued forecasts.
- **Markets stay withheld.** This experiment estimates home-win probabilities,
  not a calibrated score distribution. It does not justify totals, spreads,
  player props, betting recommendations or profitability claims. Those require
  their own timestamped inputs, market-specific targets and prospective
  calibration evidence; even calibrated win probabilities alone are insufficient.

Research used current primary Retrosheet and Chadwick documentation plus the
author-maintained forecasting reference. Dedicated Firecrawl/Exa tools were not
available, so the available web reader was used. This report did not re-audit
full archive integrity, establish 2026 pitching coverage, verify historical
announcement timing or measure any model improvement. Implementation outputs
must separately establish parsed coverage and report actual experiment results.
