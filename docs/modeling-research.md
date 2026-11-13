# MLB individual-game prediction for 2027

This is a dated research record. Current implemented models and measured results
are documented in [models](model.md) and [evaluation](evaluation.md); source
observations below are not new performance claims or a revalidation of current feeds.

Research date: November 12, 2026. External spending: $0. This is an experimental design, not a trained model or a claim about achievable accuracy.

## Recommendation

Start with a home-win probability baseline, team Elo, and a small logistic regression. Compare a gradient-boosted tree challenger on exactly the same games and pregame information. The final model should be whichever produces the most reliable future-game probabilities under chronological testing; there is no defensible universal “best MLB algorithm” in the sources reviewed. This recommendation combines the simplicity of logistic classification, a public MLB Elo precedent, and evidence for tree methods on tabular data. It is an engineering judgment, not a published comparison for this repository. [1–4]

Treat the timestamp of information as part of the model. A sophisticated model using final-season statistics or the game's actual box score is answering a different question from “who will win before first pitch?” A recent baseball paper makes this distinction unusually visible: its high headline results use realized in-game statistics, while its main pregame results are 43.6%–52.0%. Those results concern CPBL, not MLB, and should not be transplanted as an MLB accuracy estimate. [5]

Confidence is **high** in the evaluation principles and official metric definitions, **medium** in the recommended model order and feature priorities, and **low** in any prediction of which candidate will win in 2027. No backtest has been run here.

## Questions investigated

1. Which algorithm families are sensible candidates for pregame MLB probabilities?
2. Which available baseball factors deserve a controlled experiment?
3. How can historical evaluation reproduce what was knowable before a game?
4. What does published evidence actually establish, and where does it overreach?
5. What is the smallest useful experiment within a $0 external budget?

## Candidate algorithms

The order below is a recommended experiment sequence, not a ranking of proven performance.

| Candidate | What it learns | Why try it | Main limitation and decision |
|---|---|---|---|
| Historical home-win rate | A constant probability estimated from earlier training games | Establishes whether any added complexity helps; also report an always-home winner rule | A winner rule is not a probability of 1. Use the historical rate for probability scoring. |
| Elo | An evolving team strength rating updated after completed games | Compact, transparent, and supported by FiveThirtyEight's public MLB precedent | Plain team Elo misses roster and starter differences. Add pitcher adjustment only as a separately evaluated version. [2] |
| Logistic regression | A linear model of the log-odds of a home win | Direct probabilities, relatively easy to explain; use home-minus-away inputs to keep the first model small | Nonlinear effects and interactions need deliberate modeling. Use a compact unpenalized version first; consider regularization when feature count or collinearity warrants it. [1] |
| Poisson/run model | Expected runs for each side, converted into a win probability | Useful alternative if run totals are also a future objective | Poisson's dispersion and independence assumptions require checking. Baseball counts can be overdispersed. Treat as a later challenger for the current win-only goal. [6] |
| Random forest | An average of many randomized decision trees | A nonlinear comparator that can learn interactions | More trees do not fix information leakage; probability reliability must be measured. It is optional after the first baseline comparison, rather than a prerequisite. [3] |
| Gradient-boosted trees | Trees added sequentially to improve the prediction objective | Strong practical challenger for numeric/tabular predictors | Tune depth, learning rate and training duration inside chronological validation; do not assume that popularity means best MLB performance. [4] |
| Neural network | Nonlinear transformations learned from input features | A later experiment if simpler candidates plateau and data justify it | Ordinary neural networks are not an automatic upgrade on medium-size tables. Newer tabular foundation models show that this is an evolving field, so “trees always beat neural networks” would also be wrong. Neither benchmark establishes an MLB advantage. [8,9] |

An independent Poisson model creates a positive probability of equal runs. For a final-winner forecast, that mass needs an explicit extra-innings treatment rather than silently disappearing. A possible *simplifying modeling assumption* is a separately estimated probability of winning after a regulation tie. It still requires validation. Games can end without a home ninth inning. [7] The automatic-runner rule differs between regular season and postseason. [10] These complications favor direct win classification for a first version.

Do not interpret Pythagorean expected winning percentage as an exact probability for a particular matchup. Its run-based rationale is useful for a team-strength feature, but the derivation concerns aggregate wins and runs under distributional assumptions. [11]

## Pregame factors to test

These are hypotheses about predictive value. Sources establish definitions or precedent, not the incremental improvement each will deliver in this model.

| Priority | Candidate information | Proposed representation | Availability and interpretation |
|---|---|---|---|
| First | Team strength and venue | Earlier Elo, prior run differential per game, home/neutral flag | Derive only from games already completed. Regress early-season estimates toward a prior rather than treating tiny samples as established talent. Elo's offseason shrinkage has a published MLB precedent. [2] |
| First | Starting pitchers | Prior strikeout, walk and home-run rates; recent workload; days since last appearance; expected starter identity | FIP summarizes pitcher strikeouts, walks, hit batters and home runs. [12] Actual historical starters are not proof of what was announced at the prediction cutoff. |
| First | Offensive strength | Lagged team on-base/slugging or wOBA-related summary, one long and one short window | Begin with a small nonredundant set. xwOBA summarizes contact quality plus walks and strikeouts; its definition does not establish it as the best future-win predictor. [13] |
| Next | Bullpen quality and availability | Earlier reliever quality and pitches/outs thrown in the preceding 1–3 days | Proposed proxy, not a verified readiness label. Do not use which relievers eventually entered the target game. Incremental benefit remains unmeasured. |
| Next | Expected or confirmed lineup, handedness, roster changes | Aggregate prior batter skill for the announced lineup; matchup platoon summary | Use only announcements available at the forecast timestamp. Season-end team rosters and actual lineups learned later introduce hindsight. Small hitter-versus-pitcher samples should not dominate. |
| Next | Defense | Earlier fielding measures for expected players, or a team summary | Outs Above Average measures fielding range and difficulty. This provides a meaningful candidate beyond errors alone; its marginal forecast value still needs testing. [14] |
| Next | Park | Prior-period park effect, possibly handedness-specific | Savant's factors compare players' performance across parks while accounting for handedness. Today's full-season or rolling multi-year factor must not be retroactively assigned to earlier dates if it includes later games. [15] |
| Later | Rest and travel | Days off, recent schedule, travel direction/time zones | A primary observational MLB study found directional jet-lag associations. That is a reason to test these features, not proof of causality or modern out-of-sample lift. [16] |
| Later | Weather and roof | Forecast temperature, wind and known roof status at cutoff | Temperature has documented links to home-run rates. Historical observed game weather is not equivalent to an archived forecast. Weather may improve run totals without improving winner prediction. [17] |

For a $0 first version, omit historical injury-news parsing, archived weather forecasts and betting prices unless a usable free source with timestamps is actually verified. Missing optional context should be stated plainly rather than filled with guessed values. Comparing model probabilities with bookmaker probabilities could later be informative, but no betting edge or profitability is asserted here.

## A concrete, leakage-resistant experiment

Everything in this section is a proposed protocol for this project. It applies rolling-origin forecasting principles to MLB rather than claiming that a cited paper ran this exact experiment. [18]

### 1. Define the forecast contract

- Unit: one row per game; target is whether the home team ultimately wins.
- Initial scope: MLB regular season. Analyze postseason separately before promising postseason performance.
- Choose and record one publication cutoff before implementation. A practical first version is a fixed morning forecast using only games completed before that day's cutoff. A later lineup-aware model can use a separate fixed pregame window. Do not blend their results into one undocumented evaluation.
- Store game identifier, scheduled start, forecast timestamp, model version, home-win probability, and missing-input indicators.
- For postponed or rescheduled games, version predictions against the actual scheduled event. Never use a later announcement to overwrite what an earlier forecast knew.
- Keep an explicit policy for suspended games, ties/no-results, cancellations and duplicate records. Train only on eligible resolved outcomes; report excluded counts. For suspended games, the original calendar date does not make their eventual result available at that date.

### 2. Build features from a historical replay

- Sort by information availability, not merely by season and team. Shift every cumulative or rolling performance statistic so that the target game cannot contribute to its own features.
- Under the morning contract, exclude all games played later that day, including the first game of a doubleheader. Under a later cutoff, include a prior same-day game only if its completion and data availability precede the cutoff.
- Fit imputation, scaling, feature selection and hyperparameters on the training portion only. Apply the saved transformation to later data.
- Recompute league averages, park estimates and shrinkage priors from permissible history. Do not normalize April using the final season's scoring environment.
- Keep sample-size information. An unknown/new pitcher should receive a documented training-derived fallback and a missingness flag, not a made-up performance number.
- Preserve raw snapshots when practical. A modern historical download can include corrected or retrospectively modeled values that were not available in the original era. Label such a backtest “reconstructed historical” unless point-in-time availability is demonstrated.

These are not hypothetical distinctions in public data: FiveThirtyEight explicitly separates ratings before and after games. Its `*_post` fields and final scores cannot be inputs for predicting the same game. [2]

### 3. Use seasons in order

The original daily plan was committed as `45a4d69` before fitting; the current
[evaluation guide](evaluation.md#original-2025-test) summarizes its design.
Retrosheet logs for 2015–2025 were available when that experiment was designed.
It reserved **2025 for the original final test**. That test has since been opened,
so later studies must treat 2025 as used data. The original plan bytes and hashes
remain in Git history.

| Stage | Proposed data use |
|---|---|
| Initial history, current experiment | Retrosheet 2015–2025; use 2015 only to warm team history and verify full-season coverage before fitting |
| Development, current experiment | Train 2016–2022 / validate 2023; train 2016–2023 / validate 2024 |
| Final retrospective test, current experiment | Select using development only, refit on 2016–2024, and evaluate once on 2025 |
| Post-test refit, current experiment | Fit the selected frozen configuration on 2016–2025; this does not supply the missing 2026 team state |
| Preferred future evaluation | When lawful, sufficiently complete 2026 data are available, freeze the next protocol before inspecting its outcomes and reserve 2026 as an untouched test |
| 2027 readiness | Refresh through 2026 and verify live inputs before operational use; then save forecasts before each game and score them after results arrive |

Inside development, reserve a trailing chronological slice for any tuning or probability calibration. If calibration is used, it cannot be learned from final-test outcomes. Evaluate training-window choices only inside development; do not change the frozen current experiment after seeing 2025. Once evaluated, 2025 is no longer an untouched test for future experiments.

Without 2026 logs, a model refitted through 2025 has stale state for 2027. Any illustrative future probabilities must be labeled hypothetical; do not invent a 2027 schedule, starters or roster information. Applying offseason shrinkage does not replace the missing season. This readiness gap remains even if the historical experiment passes its checks.

Handle 2020 and rule-era differences explicitly: report sensitivity to excluding the pandemic season, and performance by recent season. Do not promise that more old seasons improve future accuracy. Recheck the rules and available input fields before 2027 launch. [10]

### 4. Score probabilities first

Use mean log loss as the primary selection metric, Brier score and a calibration plot as supporting metrics, and winner accuracy plus ROC AUC as secondary summaries. Proper scoring rules reward truthful probabilities; winner accuracy alone cannot distinguish a cautious correct forecast from an unjustifiably confident one. [19]

For observed home outcome `y` and predicted probability `p`:

- Binary Brier score: mean of `(p - y)^2`, between 0 and 1 under this convention.
- Log loss: mean of `-[y log(p) + (1-y) log(1-p)]`; avoid exact 0/1 probabilities in numerical computation using one documented clipping rule for all models.
- Calibration: within probability bands, compare mean prediction with observed win frequency, showing counts and uncertainty.

Probability calibration is a separate fitting step, not a guarantee provided by a model name. Published neural-network work demonstrates that strong classification and reliable probabilities are different properties. Try an additional calibration step only when validation supports it. [20]

Compare models on identical eligible games, and report missing-input coverage separately. Use paired loss differences with uncertainty, preferably resampling blocks of days or weeks to preserve some schedule dependence. Treat small, inconsistent advantages as inconclusive. This block choice is a proposed robustness check, not a guarantee that dependence has been fully modeled.

### 5. Change one feature group at a time

Compare the basic team model, then add starters, then bullpen availability, then lineup/park context. This reveals whether additional data collection earns its complexity. Repeat the same feature sets across the logistic and tree candidates; otherwise an algorithm comparison is also a data comparison. Feature importance is an explanation of the fitted model, not proof that changing that factor causes a win.

The eventual implementation should include small checks that: appending future games leaves earlier features unchanged; the target game's outcome cannot affect its inputs; home and away probabilities sum to one; each forecast has one unambiguous game ID; unresolved games do not become losses; and a simulated doubleheader obeys the chosen publication cutoff.

## Evidence quality and boundaries

| Evidence | What it supports | What it does not establish |
|---|---|---|
| FiveThirtyEight MLB data documentation | A real public MLB rating framework with explicit pregame, postgame and starter fields | Current availability of a complete live feed, or optimal parameters for 2027 [2] |
| Allen and Savala preprint, posted 2025 | Logistic regression, boosting and neural networks have been compared on an MLB chronological holdout | A trustworthy target accuracy for us: the paper's description of current-season features does not establish all as-of cutoffs; its Brier discussion incorrectly says the score is unbounded, and its certain-home probability baseline is weak. Treat its reported ranking as provisional until reproduced. [21] |
| Chang and Chuang, 2026 | Direct evidence that in-game attribution and pregame forecasting can produce radically different results | A transferable MLB score or proof that simple metrics always win; it uses CPBL [5] |
| Count-model research | Dispersion and score correlation warrant checking in baseball run models | A demonstrated winner-prediction advantage over classifiers in this project [6] |
| General tabular benchmarks, 2022 and 2025 | Good reasons to compare tree and neural approaches rather than assume one family always wins | A guarantee under baseball's temporal changes or our feature set [8,9] |

The 2025 MLB preprint's table reports 62.94% accuracy for logistic regression, but this report deliberately does **not** adopt that figure as a performance target. No source reviewed provides a complete, verified, point-in-time 2027 forecast evaluation. The first evidence that matters for this repository will be its own reproducible historical replay followed by saved prospective forecasts. [21]

## Sources

1. [James, Witten, Hastie and Tibshirani — An Introduction to Statistical Learning](https://www.statlearning.com/) — author-hosted classification and model-selection textbook; the large linked PDF could not be fully fetched here.
2. [FiveThirtyEight — MLB Elo data dictionary](https://github.com/fivethirtyeight/data/blob/master/mlb-elo/README.md) — first-party rating and forecast fields.
3. [Breiman — Random Forests (2001)](https://www.stat.berkeley.edu/~breiman/randomforests-rev.pdf) — original method paper.
4. [Chen and Guestrin — XGBoost (2016)](https://arxiv.org/abs/1603.02754) — original boosting-system paper.
5. [Chang and Chuang — Simple versus complex metrics in single-game baseball prediction (2026)](https://journals.sagepub.com/doi/10.1177/22150218261493344) — primary CPBL study; distinguish Table 5's in-game and pregame panels.
6. [Florez, Guindani and Vannucci — Bayesian Bivariate Conway-Maxwell-Poisson Regression (2024)](https://arxiv.org/html/2409.17129v1) — primary count-model research with MLB analysis.
7. [MLB — Regulation Game](https://www.mlb.com/glossary/rules/regulation-game) — official ending and regulation rules.
8. [Grinsztajn, Oyallon and Varoquaux — Why do tree-based models still outperform deep learning on tabular data? (2022)](https://arxiv.org/abs/2207.08815) — original medium-size tabular benchmark; PDF fetch exceeded tool size limit.
9. [Hollmann et al. — Accurate predictions on small data with a tabular foundation model (2025)](https://www.nature.com/articles/s41586-024-08328-6) — primary evidence that newer neural approaches alter the comparison.
10. [MLB — Designated Runner](https://www.mlb.com/glossary/rules/designated-runner) — official regular-season extra-innings distinction.
11. [Miller — A Derivation of the Pythagorean Won-Loss Formula in Baseball](https://arxiv.org/abs/math/0509698) — run-distribution assumptions behind aggregate winning percentage.
12. [MLB — Fielding Independent Pitching](https://www.mlb.com/glossary/advanced-stats/fielding-independent-pitching) — official metric definition.
13. [Baseball Savant — Expected Statistics](https://baseballsavant.mlb.com/expected_statistics) — official explanation of expected-contact measures.
14. [Baseball Savant — Outs Above Average](https://baseballsavant.mlb.com/leaderboard/outs_above_average) — official fielding measure.
15. [Baseball Savant — Statcast Park Factors](https://baseballsavant.mlb.com/leaderboard/statcast-park-factors) — first-party park adjustment methodology.
16. [Song, Severini and Allada — How jet lag impairs Major League Baseball performance (2017)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5307448/) — primary travel/performance study.
17. [Callahan et al. — Global warming, home runs, and the future of America's pastime (2023)](https://ccallahan45.github.io/pdfs/Callahan-et-al-BAMS-2023.pdf) — author-hosted primary temperature/home-run study.
18. [Hyndman and Athanasopoulos — Time series cross-validation](https://otexts.com/fpp3/toolbox.html#time-series-cross-validation) — author-maintained rolling-origin evaluation explanation.
19. [Gneiting and Raftery — Strictly Proper Scoring Rules, Prediction, and Estimation (2007)](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf) — primary probability-scoring theory.
20. [Guo et al. — On Calibration of Modern Neural Networks (2017)](https://proceedings.mlr.press/v70/guo17a/guo17a.pdf) — primary calibration study.
21. [Allen and Savala — Assessing win strength in MLB win prediction models (2025 preprint)](https://arxiv.org/html/2511.02815v1) — directly relevant comparison with the limitations described above.

## Research method and remaining work

Used the available web search tool because dedicated Firecrawl/Exa tools were not present. Ran 19 keyword searches plus direct source opens and within-page searches. Prioritized original papers, author-hosted material, MLB/Baseball Savant and the original FiveThirtyEight repository. Examined methods/results sections for the MLB comparison, CPBL study and count-model paper, plus official data definitions and forecasting methodology; some sources were available only as abstracts or indexed excerpts. Secondary blogs and community performance claims were not used as evidence.

This research report itself required no package installations, paid data or services, or model training. The current experiment's verified 2015–2025 source availability and frozen splits are documented above; its implementation and measured results belong in the experiment's own outputs. Point-in-time lineups/probables, complete 2026 data and 2027 operational readiness remain unresolved. Feature priorities are hypotheses, not measured findings from this repository's data.
