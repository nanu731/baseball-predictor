# Independent model and release audit

Status: preparation only. No model or hosted application has been assessed or scored.

## Scope and ownership

Audit owns review reports only. Implementation owners make fixes. The objective is a credible, reproducible, free MLB game-probability application for the 2027 season. Review scores measure project quality, not prediction accuracy or a guarantee of future performance.

Assess the whole user objective, not only conformance to the implementation's narrower scope. Honest labels are necessary but do not erase capability gaps. The council-approved rolling-history and prior-season-summary models require separate frozen plans, selection records, test results, and deployment artifacts. Publish both test results without selecting between them using the final holdout. For the preseason track, verify that final 2026 aggregates feed the same two-feature definition evaluated historically; a schedule plus static preseason probabilities does not establish current game-day readiness. Record remaining gaps explicitly in every release recommendation.

## Evidence required before the five scored reviews

- **Pinned release:** source commit, hosted URL, deployment identifier, model/data artifact hashes, and a list of any uncommitted release changes. Reviewers must examine the same release; retain its evidence if implementation continues.
- **Research and scope:** cited research, intended prediction time, supported games and seasons, chosen inputs, evaluated model families, and justified exclusions. Identify limitations of a team-only model if pitching or lineups are unavailable.
- **Data provenance:** sources, retrieval times, actual season coverage, row counts, schema, exclusions, duplicate handling, missing values, and cached input hashes. Separate outcomes from features and retrospective fields from historically available information.
- **Temporal integrity:** auditable feature construction and split boundaries; evidence that only information available at the prediction cutoff contributes to each row. Cover same-day games, doubleheaders, postponed/suspended games, season transitions, and completed-game availability. A scheduled start timestamp alone does not prove an outcome was available.
- **Experiment record:** a plan frozen before opening the final holdout; training/validation/test membership; feature, preprocessing, hyperparameter and calibration fit periods; selection objective; all candidate results and selection rationale. Explain any holdout access or subsequent changes.
- **Evaluation:** held-out probabilities and outcomes, sample sizes, accuracy, log loss, Brier score, calibration counts/plot, and uncertainty with its assumptions. Compare against simple fair baselines on identical rows; include a constant home-win baseline fitted on training data and the project's simple team-strength baseline. Never fit a baseline to held-out prevalence.
- **Reproducibility:** recorded dependencies, seeds, commands, immutable input snapshot or retrieval recipe, model artifact, and executable checks. Distinguish repeatable computation on a snapshot from a source whose historical records can change.
- **Inference parity:** agreement between training inference and the actual deployed inference path using saved feature/probability examples, including edge and missing-data cases. Verify feature order, transforms, units, intercept, probability orientation, and team mapping.
- **Live behavior:** the feed contract, freshness timestamps, prediction cutoff, unknown/changed starters, missing teams, delayed feeds, error/no-game states, and replay/live distinction. Explain how team state will update during 2027 and what happens when refresh fails.
- **Hosted operation and cost:** reachable HTTPS release, successful real schedule/prediction checks, explicit failures instead of fabricated forecasts, safe handling of untrusted feed fields, no exposed secrets, documented free-tier constraints, and a reproducible update/deployment procedure. Record observations rather than claiming an uptime history that does not exist.

Every item must point to an artifact or be explicitly marked missing. A scaffold, synthetic demonstration, or training-only result is not sufficient to start the scored release reviews. Missing detail in an otherwise real release remains a review finding, not a reason to conceal the weakness.

## Five independent reviewer briefs

Use five fresh agents, with no implementation history or other reviewers' scores in their context. Assign research-informed perspectives, not invented professional credentials:

1. Baseball forecasting: baseball relevance, pregame realism, team/pitcher/roster limitations, and 2027 applicability.
2. Statistical evaluation: chronological generalization, baselines, probability quality, calibration, and uncertainty.
3. Machine learning methodology: leakage, preprocessing, model comparison, selection discipline, and reproducibility.
4. Data and live inference: provenance, game identities/timing, missingness, refresh behavior, and offline/deployed parity.
5. Technical release: correctness, failure handling, tests, security, accessibility of core flows, free operation, and deployment reproducibility.

Each reviewer independently states a weighted rubric totaling 100 before evaluating, checks primary sources for unfamiliar or changeable claims, and returns:

- Category weights, earned points, total score /100, and evidence for deductions.
- Specific findings with severity, file/line or artifact/URL references, impact, and an observable acceptance check.
- Concrete improvements ordered by importance, with owner suggestions.
- What was actually inspected or executed; missing evidence and unverified claims.
- A release recommendation independent of the numerical score.

Reviewer prompts must not mention the acceptance threshold or ask for a desired score. Do not supply prior grades, consensus conclusions, or implementation assurances as evidence. Reviewers may read the release's factual methodology and limitations. With three available child-agent slots, run a batch of three and then two new agents; all five review the same pinned release.

## Aggregation, fixes, and independence

Keep every individual report and a round manifest containing reviewer IDs, exact release/evidence references, date, rubrics, scores, findings, and review limits. Calculate the arithmetic mean of all five unrounded totals, with no dropped low score or rounding into acceptance. The user requires a mean of at least 95/100 before the separate final design review. Unresolved critical correctness, leakage, data integrity, or security findings remain release blockers regardless of the mean.

Send findings to the responsible owners, then verify their fixes against the stated checks. If another scored round is needed, retain the previous round and use five genuinely fresh reviewers on the revised pinned release. Do not relax criteria, cherry-pick reviewers, or rerun an unchanged release to obtain a higher grade. Review quality, statistical evidence, and limitations stay visible even if the requested threshold cannot honestly be reached.

The final chronological holdout must not become an optimization set. Record every exposure. If review-driven changes use its performance to select features, model settings, or calibration, label that season as used for development and obtain genuinely new evaluation evidence. A correctness repair can justify recomputation, but both results and the reason must be preserved; the original untouched status cannot simply be reasserted.

After model/release acceptance, hand the pinned release and outstanding limitations to the separate three-fresh-agent design review. No model or design acceptance is implied by this preparation document.
