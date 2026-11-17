# MLB betting decisions: evidence and proposed safeguards

Research date: 2026-11-13. Scope: MLB moneyline, run line and game totals.
This is a research proposal, not a validated betting system or a change to the
existing models or prospective evaluation.

## Prospective recording implementation

`paper_study.py` implements the separate `moneyline-paper-v1` observation policy.
The first observed pregame snapshot fixes one decision per game: choose the
highest positive calculated P0 moneyline EV, with bookmaker key then side as
deterministic tie-breaks, or pass if no verified positive offer exists. Later
snapshots remain observations and cannot replace that decision. This is a
flat-one-virtual-unit experimental benchmark, not the qualification method
proposed below. Actual money committed is zero. No historical backfill is made.

The collector preserves source snapshots, model identities, observed offers and
pass reasons under `cache/paper/`. The operational writer retains these records
before publication. Reports recheck the source schedule, quote capture, model
hashes, timing and selection rule. Missing observations remain missing.

Settlement is separate: an operator must explicitly attest the result,
applicable jurisdiction, rules URL, outcome evidence URL and review timestamp.
The program validates the record and payout arithmetic; it does not independently
verify the legal interpretation of those links. Unresolved selections never
produce profit. Reported ROI divides net virtual units by one unit for every
attested settled selection, including refunded stakes; unresolved stakes are
excluded and counted separately. Drawdown follows settlement-review order.
These are quoted-price paper results, not accepted wagers or demonstrated profit.

`python paper_study.py` reports the retained record; `--settlement PATH` appends
an explicit settlement JSON through the same validated interface. Conflicting
settlements are rejected rather than overwriting earlier work.

Recommendation: separate forecasting from bet qualification. Start with a
moneyline-only paper study; keep run lines and totals withheld until their own
probabilities pass validation. Confidence is high in the payout mathematics,
moderate in the proposed safeguards, and insufficient to claim that this
project's betting policy is profitable. No NBA-specific evidence is used.

## What the probability comparison actually establishes

For a one-unit, no-push bet at decimal odds `d`, net expected value is
`EV = p * (d - 1) - (1 - p) = d * p - 1`. Therefore the executable
break-even probability is `1 / d`.

If the available odds really are 10.00 and the true win probability really is
20%, expected net profit is one unit per unit staked, despite an 80% chance of
losing that particular bet. The arithmetic is favorable; the unsupported step
is treating a model's 20% estimate as the true probability. Ten independent
such bets still have a `0.8^10 = 10.74%` chance of all losing. At a true
probability of 8%, the same offer has EV of minus 20%.

Distinguish three quantities: the model estimate, the offered price's break-even
probability, and a market probability estimated after removing bookmaker margin.
For a two-sided market, simple proportional normalization is
`q_i = (1 / d_i) / sum_j(1 / d_j)`; it is a modeling assumption, not recovered
truth. Compare forecasts with `q_i`, but calculate profit from the actual
offered `d_i`. Exceeding a normalized 10% market estimate does not establish
value without the actual offer. The offer already includes the sportsbook's
margin: do not subtract that margin again. Account separately for applicable
fees and execution deterioration.

## Five primary sources and their limits

1. **Gneiting and Raftery, March 2007**, *Strictly Proper Scoring Rules,
   Prediction, and Estimation*. The paper develops probability-scoring theory,
   including logarithmic and Brier scores, and distinguishes calibration from
   sharpness. Its weather illustration uses January–July 2000 Pacific Northwest
   data; it establishes no MLB returns. Use it to justify evaluating complete
   probabilities, not just which team crosses 50%. Calibration alone is
   insufficient: a constant base-rate forecast can be calibrated while missing
   useful distinctions between games. Compare candidates on identical games.
   [Full paper](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf).

2. **Nutaro, 17 May 2023**, *Prospect Theory and the Favorite Long-Shot Bias in
   Baseball*. Studies 30,510 games from 2010–2022 with opening moneylines and
   preceding run-differential summaries. Finds longshot overvaluation at extreme
   values of that proxy, while discussing conflicting earlier MLB findings.
   Its suggested strategy also uses 1901–2022 results, explicitly without odds
   for that longer window. Consequently that extension cannot demonstrate
   executable historical betting profit. The findings are conditional on the
   proxy, odds source, period and bookmaker-behavior assumptions; they do not
   justify always backing favorites or always rejecting longshots. The paper's
   public odds dataset has not been independently audited here.
   [Full paper](https://www.mdpi.com/2227-9091/11/5/95).

3. **Baker and McHale, 2013**; inspected manuscript dated 21 March,
   *Optimal Betting Under Parameter Uncertainty: Improving the Kelly Criterion*.
   Develops stake shrinkage for estimated probabilities. Its tennis archive
   spans 2005–2011; the described experiment fits 2005–2008 and forecasts 2009.
   Shrinkage improves utility in its experiments, but does not establish
   statistically significant bookmaker-beating profit. The authors warn that
   coefficient standard errors understate uncertainty when the model is wrong.
   Their estimate splitting model–market disagreement equally between the two
   is explicitly crude, so it should not become an MLB uncertainty estimator.
   [Publication](https://doi.org/10.1287/deca.2013.0271),
   [author manuscript](https://www.researchgate.net/profile/Rose-Baker-6/publication/262425087_Optimal_Betting_Under_Parameter_Uncertainty_Improving_the_Kelly_Criterion/links/54abd3ea0cf2ce2df669133d/Optimal-Betting-Under-Parameter-Uncertainty-Improving-the-Kelly-Criterion.pdf).

4. **Sun and Boyd, manuscript dated 8 December 2018**, *Distributional Robust
   Kelly Gambling*. Chooses allocations by their worst expected log growth over
   a specified set of plausible outcome distributions. The numerical example
   is a constructed horse-race setting, not a historical MLB study. It supports
   making uncertainty explicit, but does not supply an empirically valid MLB
   uncertainty set. Its joint payoff formulation accommodates overlapping bets;
   multiplying separately estimated marginal probabilities does not.
   [Full manuscript](https://web.stanford.edu/~boyd/papers/pdf/robust_kelly.pdf).

5. **Busseti, Ryu and Boyd, Fall 2016**, *Risk-Constrained Kelly Gambling*;
   manuscript dated 19 March. Develops a drawdown constraint and compares it
   with fractional Kelly in numerical experiments, not historical MLB betting.
   Its guarantees rely on the stated distributional assumptions, including
   independent, identically distributed repetitions in the analyzed setting.
   A fractional stake is a risk-control choice, not a guarantee against large
   drawdowns or a cure for a negative edge.
   [Publication record](https://web.stanford.edu/~boyd/papers/kelly.html),
   [full manuscript](https://stanford.edu/~boyd/papers/pdf/kelly.pdf).

## Proposed decision procedure — not yet validated

**First validate the target and the information.** Record event ID, side, market,
line, sportsbook, both prices, capture time, forecast issuance, and settlement
rules. A full-game forecast cannot price a first-five-innings offer. A forecast
at an earlier cutoff cannot silently use later lineups or closing odds. Missing
or stale required information produces no bet; an unusually large disagreement
triggers a data and model review rather than automatic confidence.

**Estimate whether model disagreement contains information.** As a minimal
research candidate, use `p_blend = (1 - w) * q_market + w * p_model`, with
`0 <= w <= 1`. Fit the weight using only earlier, out-of-sample predictions
and contemporaneous market probabilities; compare it with the market-only
baseline on later dates. This convex blend is a proposed starting point, not
a literature-proven MLB rule. Do not choose a universal 50/50 weight. A model
that merely repeats market information has no demonstrated incremental value.
Calibrate and assess the final forecast, not just its components.

**Check the regions where bets would be selected.** Report log loss, Brier
score and reliability plots with counts and uncertainty, including predeclared
odds bands, disagreement bands and the selected-bet subset. Overall calibration
can hide failures among longshots. Sparse extreme bands mean insufficient
evidence, not a free opportunity. Preserve a future evaluation period: searching
many bands and thresholds then reporting only profitable ones is development.

**Require value that survives uncertainty.** A proposed conservative gate for
no-push bets is `d * p_lower - 1 - c > 0`, where `c` represents additional
per-unit execution costs and `p_lower` comes from an explicitly justified
uncertainty procedure. For bets with pushes, use
`EV = p_win * (d - 1) - p_loss`, with push return zero, and minimize that EV
over coherent win/push/loss scenarios. Do not call an arbitrary haircut a
confidence interval. Assess calibration error, temporal shifts, missing
baseball inputs and price sensitivity; resampling alone cannot capture all
model misspecification. Abstain when those uncertainties are not supportable.
No numerical threshold is validated by this note.

For a binary market, a candidate's minimum acceptable decimal price is
`(1 + c) / p_lower`; require an offer strictly above it. A changed run line or
total changes the event itself, so recalculate its probability rather than
applying the old price threshold. Research uncertainty scenarios using earlier
forecast errors and chronological block resampling of the entire fitted
procedure, then stress omitted information and temporal drift separately.
This does not produce a guaranteed individual-game confidence interval.
Agreement between several models is not sufficient evidence of accuracy.

Do not make the blend or a newly invented uncertainty formula prerequisites
for starting the paper log. First record the existing model and market-only
baseline honestly. Add either candidate only as a separately tested revision;
neither can repair missing information merely by producing a cautious number.

**Size only after eligibility.** For an isolated no-push bet the unconstrained
Kelly fraction is `(d * p - 1) / (d - 1)`, with zero allocation if negative.
Research fractional stakes and explicit game/day exposure limits under stressed
probabilities before considering live use. This is separate from shrinking
probabilities toward the market: the first changes exposure, the second changes
the estimated edge. For a single bet, integrating ordinary expected utility
over uncertain `p` depends only on its mean; a variance penalty or lower-bound
gate is an additional robust/risk preference, not an automatic Bayesian result.

Avoid independently sizing a team's moneyline, its run line and a related total
as if they were independent. The smallest conservative initial policy is at
most one position per game plus a total outstanding-exposure limit; a later
joint-score scenario model can evaluate combined payoffs. No particular Kelly
fraction or bankroll percentage has been validated here.

## MLB markets and game-day information

For each FanDuel and DraftKings offer, evaluate its own line and price:

| Market | Required probability | Common mistake |
| --- | --- | --- |
| Moneyline | Winning the game under the wager's rules | Treating the most likely winner as the best-priced bet |
| Run line | With margin `M = selected runs - opponent runs` and handicap `h`, win if `M+h>0`, push if zero | Inferring cover probability from average predicted margin |
| Total | For total runs `T` and line `L`, over wins if `T>L`, pushes if equal; under reverses the inequalities | Treating a one-run projected difference as a universal betting edge |

For integer lines, paired no-vig prices describe a conditional non-push
benchmark; they do not estimate push probability. Pair opposite prices only
from the same book, line, period and snapshot. Over 8 and Under 8.5 are not a
valid pair. Compare each book's EV separately, then select an available offer
without counting identical wagers as independent opportunities.

Proposed pregame information checks cover starter identity/status, expected
innings, lineup availability and handedness, bullpen workload, injuries/roster
changes, venue, scheduled innings, weather and roof status where relevant.
Record what was known at issuance; later confirmed information cannot enter an
earlier prediction. MLB expressly marks probable pitchers as subject to change.
These are candidates for data checks and model research, not established
coefficients or a mandate to add every variable. Promote inputs only when they
improve later-game probability estimates. [MLB probable pitchers](https://www.mlb.com/probable-pitchers/).

Use park effects with their actual information cutoff. Statcast's comparison
controls for batter/pitcher identity and handedness; a descriptive park index
is not a guaranteed adjustment for a specific game. A later full-season index
would leak information into an earlier historical forecast.
[Statcast park factors](https://baseballsavant.mlb.com/leaderboard/statcast-park-factors).

Record game ID, doubleheader number, book, jurisdiction, market, period,
selection, line, price, retrieval time, source update time, scheduled start and
applicable settlement-rule version. Missing or stale required information
means unavailable, not an invented neutral input. Pitcher or lineup changes
invalidate the old assessment until it is recomputed or its uncertainty is
explicitly supported.

Settlement differs by book and jurisdiction. As verified examples, FanDuel's
October 2026 New Jersey rules default full-game moneylines to action while
also permitting listed-pitcher conditions; shortened-game moneyline rules
differ from run-line/total rules. DraftKings' September 2026 Kansas rules
also distinguish moneyline completion from other full-game markets. Their
suspension windows are not interchangeable. Both address extra innings and
exceptions for already determined results. These examples are not a finding
of the user's jurisdiction: use the rules attached to the actual offer and
preserve push and void outcomes separately.
[FanDuel NJ rules](https://policies.fanduel.com/SB/NJ/2026-10-15T12-42-58.html),
[DraftKings Kansas rules, baseball pp. 33–36](https://boothillcasino.com/wp-content/uploads/2026/10/KS-DKE-House-Rules-v13.0-EN-CLEAN-9.2.26.pdf).

## Decision output and worked examples

Proposed labels, applied in this order:

1. **Unavailable:** cannot verify the price, contract or required information.
2. **Research only:** a probability/selection method lacks adequate validation,
   or the candidate falls outside its supported range. Raw EV may still be
   recorded, including negative values; this is not a recommendation.
3. **Pass:** the validated method does not find positive value at the available
   price after justified uncertainty and costs, or exposure limits reject it.
4. **Qualified candidate:** every evidence, price, uncertainty and exposure
   requirement passes. This means eligible under a tested policy, not guaranteed
   profit or a high chance of winning this particular wager.

Keep “most likely winner” separate from “qualified betting candidate.” Allow
zero qualified picks on a day. Rank qualified offers by conservative estimated
return under the declared risk policy, not raw probability difference. Show
book/line/price, quote time, model probability, any adjusted probability,
break-even probability, estimated EV, uncertainty method, loss probability,
minimum acceptable price and the reason for the decision.

All following numbers are hypothetical arithmetic examples, not model results
or estimated confidence bounds. Returns are net dollars per $100 staked.

| Offer | Assumed probabilities | Raw EV | Illustrative stress | Decision implication |
| --- | --- | --- | --- | --- |
| Moneyline +900 | Win 20%, lose 80% | +$100.00 | If win probability is 8%, EV is −$20.00 | A large disagreement needs evidence; the 8% assumption is not a fitted bound |
| Moneyline −110, both sides −110 | Win 51%; normalized market 50% | −$2.64 | Offered break-even is 52.38% | Beating the no-vig benchmark does not beat the offered price |
| Moneyline −150 | Win 64% | +$6.67 | At 61%, EV is +$1.67 | Would still require all validation and exposure gates |
| Over 8 at −110 | Win 50%, push 8%, lose 42% | +$3.45 | At 47%/8%/45%, EV is −$2.27 | Pushes and uncertainty can change the conclusion |

## Evidence required before recommendations

1. **Audit price provenance.** Historical scores alone cannot establish betting
   returns. Require timestamped offers and contemporaneous inputs for the exact
   decisions tested. The Odds API's historical price snapshots require a paid
   plan; its free coverage discovery is not historical price access. No complete
   free, book-specific dataset was audited in this work. Public academic data
   may help after checking its timestamps, coverage and permitted use.
   [Provider's historical-data policy](https://the-odds-api.com/historical-odds-data/).
2. **Begin a prospective paper record within existing free limits.** Save all
   eligible opportunities, selections, passes, missing observations and original
   prices before games. Record later changes separately. An observed quote is
   not proof a wager could have been accepted; distinguish quoted-price paper
   results from realized execution. Use virtual flat units and at most one
   position per game initially. Real-money stake remains zero.
3. **Separate fitting, calibration, policy selection and evaluation in time.**
   Use successive past-to-future development windows. Fit any blend or filters
   only inside development, then freeze the entire policy for fresh outcomes.
   Repeatedly inspected 2025 results cannot become an untouched test. Keep the
   existing 2027 forecast experiment intact and version the betting study
   separately. Searching many rules creates selection bias even when each rule
   looks simple. [Bailey et al., backtest overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).
4. **Compare meaningful baselines.** Evaluate market-only probabilities, the raw
   model and each proposed adjustment on identical eligible games. Report proper
   scores across all forecasts and calibration in predeclared odds ranges and
   selected bets. Compare the raw-positive-EV policy with the new policy without
   silently dropping missing quotes or losing opportunities.
5. **Measure returns and their uncertainty.** Report net profit, total amount
   staked, ROI with an explicit denominator and refund accounting, selections,
   coverage, loss frequency, drawdown and concentration in a few longshot wins.
   Resample dependent observations in appropriate chronological blocks; multiple
   books/markets on one game are not independent evidence. Predeclare reporting
   dates and precision requirements. Do not invent a universal minimum bet count
   or tune thresholds to obtain a positive backtest.
6. **Treat closing-line value as a diagnostic.** Compare like-for-like contracts;
   Over 8 and Over 8.5 cannot be compared as price changes alone. A last daily
   snapshot is not necessarily the closing line. Simon's study of 3,681 MLB
   games at four sportsbooks found mostly reliable market forecasts but no
   universal monotonic improvement toward game time. Beating a closing quote is
   not proof of profitability. [Simon, 2024](https://pubsonline.informs.org/doi/10.1287/mnsc.2022.00456).

Promotion requires fresh evidence of selected-bet calibration and positive
returns that survive execution assumptions, dependence, uncertainty and the
number of policies tried. An inconclusive interval means insufficient evidence,
not permission to declare success. The exact criteria must be written before
the prospective results arrive; this report does not claim they are met.

## Requirements specific to this repository

The [current model contract](model.md) predicts regular-season MLB home wins;
it does not supply a score distribution or include announced pitchers, lineups,
injuries, bullpen availability, weather or park effects. A win probability
cannot identify `P(home runs - away runs > 1.5)` or
`P(home runs + away runs > total line)`. Run-line and totals decisions require
separate validated outcome distributions or direct line-specific probabilities,
including integer-line pushes and the actual settlement contract.

The [evaluation record](evaluation.md) establishes historical forecast scores,
not executable betting returns. Reused 2025 results are development evidence;
the existing 2027 prospective protocol must remain intact. A separate betting
study should freeze its eligibility, prices, costs, calibration, selection and
staking rules before new outcomes. Report flat-stake returns alongside any
bankroll strategy, bet counts, turnover, drawdowns and dependence-aware
uncertainty. Closing-price comparisons are diagnostics, never proof of profit
or information available at the earlier decision time.

The [existing calibration table](uncertainty.md) contains preseason home-win
forecasts only in the 30%–70% bins, including just 51 games in the 30%–40%
bin. It does not validate a 20% home-win forecast, calibration after selecting
bets, or a confidence interval for an individual game's true probability.
The [existing value comparisons](releases.md) already account for payouts,
losses and pushes, and retain failed run-model calibration gates. The research
priority is validating selection and uncertainty, not replacing correct EV
arithmetic or bypassing those gates. Keep the proposed policy in research and
paper evaluation until timestamped prices, rules and fresh outcomes support it.

No live odds dataset, run-line model, totals model, betting return, blend weight,
uncertainty bound or staking policy was validated in this research.

## Prospective diagnostics and sensitivity

The paper report compares first-observed model and bookmaker no-vig probabilities
on the same subsequently completed games, separately for each book. The selected
opportunity sample is reported separately. These game outcomes do not settle bets.
Fixed probability bands and paired 14-calendar-day intervals reuse the existing
diagnostics; intervals are withheld below four occupied calendar blocks. That is a display
minimum, not evidence of adequate power. All later analyses are descriptive.

Paper return requires explicit operator-attested settlement; unresolved stakes
are excluded and counted. Return intervals resample 14-day blocks of selection
dates and do not cover model error, changing markets or verification errors.
Price movement requires a later verified quote for the same selected side,
book and scheduled game. Samples are not asserted to be closing odds. The page's
manual repricing control changes only hypothetical arithmetic; a user-entered
probability adjustment is not a statistical confidence interval.

The public paper report includes a sanitized first-decision/pass ledger and full
JSON download. Private source responses and operator evidence URLs are not
exported. Empty elapsed calendar blocks do not count toward the four-block
minimum for paired, calibration-gap or return intervals.
