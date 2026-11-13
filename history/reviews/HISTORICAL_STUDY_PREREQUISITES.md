# Historical study prerequisites and frozen P0/T1 protocol

Model Lab; November 12, 2026, America/New_York. Availability audit at source
`a0deaf8d2d66fe3a8c4795142562108f55c34dae`. No retrieval, training, scoring,
production changes, model promotion, or regrade is authorized by this note.
Following Brain's Council handoff, this freezes the next offline P0/T1 protocol
and its entry criteria. Execution is deferred; S1 remains a conditional proposal.
The retained review mean is 86.8/100; no points are promised by this protocol.

## Decision in brief

- **P0/T1:** a separately frozen older-era chronological replay is technically
  plausible, but no genuinely unused reserve is established yet. There are no
  retained pre-2015 game archives in the audited locations. Recorded project
  experiments start in 2015, but a separate Moneyball portfolio export has
  2010–2014 filenames with unresolved exposure. Clear that question before
  calling the proposed 2012–2014 evaluations an independent reserve.
- **S1:** existing local data do **not** support the proposed 365-day starter
  skill feature. Game logs retain actual starter identities, but no required
  appearance table was located. The documented 2024 schema inspection is useful
  source evidence, not a complete training dataset or fresh evaluation season.
- Next step: complete the concrete entry checklist below, then execute this
  single frozen retrospective protocol when separately authorized. An unknown
  exposure history limits the independence claim, not the legitimacy of a
  transparently labeled replay. Do not fit anything merely to discover whether
  results are attractive. Failed data gates do not permit swapping test years.

## Evidence inspected and its limits

Read `history/reviews/AUDIT_R3_NEXT_STEPS.md`, `PITCHER_RESEARCH.md`,
`DATA_RESEARCH.md`, `DATA_CONTRACT.md`, all four MODEL_*PLAN documents, recorded
selection identities, collector/feature code, and the block-analysis routine.
Inspected local file inventories, manifest season lists and checksums, and Git
path/message history. No new performance calculation was made.

| Material | Observed coverage / exposure | Consequence |
|---|---|---|
| `data/games.csv` and `data/manifest.json` | 2015–2025; 2015 history, 2016–2022 fitting, 2023/24 selection/development, original 2025 evaluation and later exploratory reuse | None is a fresh final season for a new experiment |
| `data/preseason_team_totals.csv` | 2015–2026; 2026 summaries already inspected and used for 2027 initialization | Cannot reconstruct game chronology or pitcher appearances |
| `cache/retrosheet/gl2015.zip` through `gl2025.zip` | Retained original logs; actual starters in fields 102/104, absent from normalized model columns | Identity alone does not supply SO, BB and BF histories |
| Proposed 2005–2014 logs | No local archives/normalized game table found; no model-use reference found in project plans/code/history | Retrospective study feasible conditionally; unused-reserve claim unestablished |
| 2024 annual pitching bundle | Prior report says a 9,879,666-byte download, with a 2,610,202-byte pitching CSV and inspected schema | Known source/schema exposure; no retained copy located; 2024 labels already development |
| Historical `pitching.zip` | Prior report records HEAD success, not full download/integrity/coverage verification | No claim that a locally usable multi-year source exists |
| 2026 pitcher data | Prior research inspected one player's 27 appearances and aggregate standings/schedule structure | Neither complete local coverage nor a pristine reserve |
| 2027 | Published schedule/input evidence; no completed independent season | Prospective primary remains future and unchanged |

Audited main project, `/private/tmp`, and accessible
`/private/var/folders/q5/1r8kn71n4m71__wrmmd7pmlw0000gn/T` paths; protected
locations were not searched successfully. Data independently reported the same
absence findings. Research reports no personal 2005–2014 outcome/performance
inspection, and says the 2024 download finding came from Brain's earlier research
agent; the report records no retained path. Neither statement attests for every
agent, the user, every other project, or all machines.

**Unresolved exposure:** Data observed a separate portfolio export with
`moneyball/v1/views/2010`–`2014` filenames. Neither Data nor Model Lab opened those
contents for this audit. Provenance, granularity, who used them and whether they
influenced model choices remain unknown. Obtain prior-use/history attestations
without opening reserve performance. If relevant outcomes/model results were
used, label that reserve reused/exploratory; do not certify it untouched. This
note itself inspects no candidate 2005–2014 game outcomes.

Data supplied these exact existing directories as filename-only evidence:

- `/private/tmp/portfolio-contact-combined/dist/data/moneyball/v1/views/`
- `/private/tmp/portfolio-pr1-review/dist/data/moneyball/v1/views/`
- `/private/tmp/portfolio-publish-reading/public/data/moneyball/v1/views/`

Each contains `2010-1.json`, `2011-1.json`, `2012-1.json`, `2013-1.json`,
`2014-1.json`, and `2014-5.json`; the first and third also contain
`2012-3.json`, `2013-3.json`, and `2014-3.json`. These are exposure leads,
not a verified game-level dataset or evidence that anyone saw model scores.

Recorded local identities:

- Games CSV: `09fe76e3b2b5112e521e67e80c9b6198bef97dad9262c49f9441796b957e10e2`.
- Games manifest: `31a5736cdbdd11975a64a1fb1e133b12ad94332b4957ef69631c29c7e34a7a70`.
- Team totals: `382d874f5eea1af584832ffc3c71bd2ecffab35edbe20f3b63c9225147e19f43`.
- Totals manifest: `00fa65a8ab5af839b621ce014e8953b5fc3bb26ab41c245e7ed4c1ae42892098`.

## Entry checklist, with a finite next action

1. **Exposure classification (Model Lab/Brain):** record the scoped project audit
   above, the original research-agent/user attestations available, and metadata
   or prior-use history for the named portfolio exports. Do not require proof
   of universal human non-exposure. Record unresolved facts as unknown. Known
   or unknown exposure means the mandatory label is **qualified retrospective
   robustness evidence**, not an untouched reserve. Ordinary historical
   familiarity alone does not invalidate chronological fitting. No open-ended
   search is needed before accepting that qualified interpretation.
2. **Source gate (Data):** on separate acquisition authorization, retain the ten
   2005–2014 raw season ZIPs, source URL/time/hash/attribution, validated normalized
   eligible games and full team totals, a reviewed identity map and per-season
   completeness/exclusion report. No model scores during this gate. If source
   integrity or required coverage fails, stop with a concrete unavailable reason;
   do not select substitute seasons from observed performance.
3. **Isolation/leakage gate (Model Lab):** implement only separate study outputs
   and a study adapter. Check exact train/test date boundaries and disjoint IDs,
   training-only transforms/home-frequency estimates, season reset, strict
   earlier-date updates, doubleheader invariance, and prior-summary season joins.
   Perturb target/future outcomes and verify earlier features/predictions and
   fitted parameters are invariant; current-game labels never enter predictors.
   Reject missing/duplicate/unknown identities, verify independent coefficient
   inference parity, and hash-compare existing frozen artifacts before/after.
4. **Execution record (Brain):** record that these gates passed and the exposure
   label before a single all-fold run. Freeze adapter/code/data hashes against
   this committed protocol; retain failed gates and any subsequent amendment.
   No new dependency, paid source or deployment change is part of this scope.

These are preparation steps for the next study, not claims they have passed.
This turn creates only this protocol; operational remediation/regrades proceed
separately. There is no need to wait for 2027 to conduct a qualified historical
study once these concrete source and implementation prerequisites are met.

## A. Frozen P0/T1 protocol

**Question:** do the already fixed P0 and T1 specifications exhibit incremental
probability usefulness across three older seasons not evaluated in this project's
recorded model experiments, with other exposure explicitly classified above?
This tests transported specifications, not the current deployment coefficients.

| Fold | Prior/history source starts | Fitted label seasons | Evaluate once |
|---|---|---|---|
| 1 | 2005 | 2006–2011 | Entire eligible 2012 season |
| 2 | 2005 | 2006–2012 | Entire eligible 2013 season |
| 3 | 2005 | 2006–2013 | Entire eligible 2014 season |

The choices preserve a six-season initial fit and three season-level checks,
use no already modeled 2015+ labels, and start after the Montreal/Washington
transition. They are proposed on design/identity grounds, not measured scores.
2012 labels can enter the predeclared 2013 fit; nobody may inspect 2012 results
and change later folds. Run all three in one frozen batch and publish all three.
No held-out coefficient refit within a season; T1 may update its state from
eligible strictly earlier dates under the frozen date-batch rule.

1. Reuse P0's two exact prior-season features and T1's one exact seasonal-reset
   adjustment, with 30-game shrinkage, C=.01, training-only StandardScaler,
   max_iter=2000, seed42, clipping [.01,.99]. No re-selection of C, feature search,
   calibrator, Elo competitor, alternate windows or deployed-model substitution.
2. Refit **both** models separately for each fold using only its fitted labels.
   Include a constant home-win-frequency baseline fitted on the identical
   training cohort. Apply the existing eligibility rules and full prior-year
   aggregate contract, including their distinct treatment of ties/resumptions.
3. Primary descriptive contrast: pooled held-out T1 minus P0 mean log loss;
   mandatory per-season contrasts, Brier, fixed ten-bin calibration/ECE, counts,
   accuracy, AUC, monthly/team coverage and all exclusions. P0/T1 versus constant
   baseline are declared reference contrasts. Report every unfavorable result.
4. Paired 14-calendar-day block percentile intervals, 10,000 replicates; 7-day
   intervals are declared sensitivity. Form blocks separately within each test
   season, anchored at that season's first eligible date. Resample within each
   season and combine draw sums/counts for the game-weighted pooled contrast;
   do not treat offseasons as empty blocks. Freeze per-season RNG seed
   `20261112 + season`, shared across compared models/metrics. Report blocks,
   occupancy, valid-draw fractions and per-season effects. Bin-gap intervals use
   those same paired block draws; empty bins unavailable, n<100 marked sparse.
5. These marginal intervals are conditional descriptive uncertainty, not a joint
   multiple-testing guarantee or proof of season-to-season transfer. Three test
   seasons cannot identify 2027 uncertainty reliably; the precision study's
   adverse dependence findings remain relevant. Do not select an interval
   length, merge bins or tune probabilities after opening results.
6. **Fixed interpretation rule:** carry the earlier development tolerances into
   this retrospective check: pooled T1−P0 log loss <=−.001, no test season's
   difference >.002, pooled Brier difference <=.001, and pooled ECE difference
   <=.01. If all hold, report "descriptive retrospective support under the
   predeclared tolerances"; otherwise report which criteria were not met and all
   effects. These are engineering tolerances, not learned thresholds. Separately
   report whether the paired 14-day interval crosses zero; crossing means the
   directional uncertainty remains unresolved, even if point tolerances pass.
   A noncrossing interval is conditional on its dependence assumptions, not a
   2027 guarantee. Neither outcome promotes T1, changes a model, or awards points.
7. Retain predictions, fitted coefficients, transforms, exclusions, raw-data/code/plan
   hashes and actual failed runs. An independent reproducer verifies the frozen
   runs without making new modeling choices. Neither original 2025 evidence nor
   the 2027 checkpoint is replaced, rescored or reopened.

**Source/implementation gate:** prior research describes season log archives
back through these years, but these exact archives were not fetched or verified
here. Later authorized collection must preserve raw bytes and real retrieval
times, reconcile final season completeness, and validate franchise continuity.
The existing collector and totals loader deliberately reject pre-2015 ranges;
they cannot be run unchanged for this study. A separate offline adapter/output
location is needed, without editing the production lock-bound collector.

One verified identity issue is **FLO**, not FLA: the retained Retrosheet
`/private/tmp/mlb-retrosheet-teams.zip` lists FLO (Florida, 1993–2011) and MIA
(Miami, 2012–2025). The current mapper only aliases OAK→ATH. A study-specific
reviewed FLO→MIA continuity mapping is required while preserving raw game IDs;
unknown codes must still fail. Reference ZIP SHA256:
`8b71744e56df36cf3de00ceeab1808bed8ab0ec0f29a30c0f70b95d0f971b2b8`.
Do not weaken source-completeness guards to force older data through them.

## B. Conditional S1 proposal, not the currently frozen execution scope

Use the **same three folds**, 2005 warm-up and 2006-first-fit year; retrieve no
2025/2026 labels for this study. Freeze S1 together with A before reserve scoring
if Council elects to run both. Adding S1 after seeing A would consume the same
reserve as development for that later decision, not create another fresh test.

Reuse the already proposed `MODEL_FOLLOWUP_PLAN.md` feature unchanged:

`skill = (K - BB + 100 * prior_league_rate) / (BF + 100)`

- Sum all appearances for the actual starter in `[game_date-365 days, game_date)`
  on eligible, strictly earlier official dates. Freeze the whole date, preserve
  player identity across teams, and exclude ambiguous later-completed games from
  the rolling history. Do not exclude short starts by eventual innings pitched.
- `prior_league_rate` is previous full-season regular-season (K−BB)/BF, available
  by the following season; include complete prior-year appearance totals under
  a separately verified full-season aggregate contract. BB includes intentional
  walks already present in the walk total; do not subtract/add them twice.
- S1 is T1 plus home-minus-away skill, same scaler/logistic/C/clip settings.
  Known zero-history pitchers get the prior. Missing identity, missing prior or
  incomplete appearance coverage is not evidence of zero history: use the T1
  fallback and record the reason. No second pitcher feature or tuning grid.
- Primary S1 comparison is with a T1 fit on the **same available training rows**
  as S1, then scored on identical eligible test games with both starters usable.
  This extra matched T1 fit is needed only when missingness changes training
  rows; reuse A's fit when rows coincide. Report training/test selection counts.
  Separately report full-universe S1-plus-T1-fallback predictions against A's
  full-cohort T1. That mixture comparison includes both feature and availability
  effects; it is not the same estimand as the conditional increment.
- Use A's metrics/uncertainty machinery and report usable/missing/zero-history
  counts by season, month and team. The S1 contrast is separately declared and
  secondary; no selection from whichever of A or B has the favorable interval.

Required local inputs are 2005–2014 appearance records plus matching retained
game logs/totals, not just starter identities. Gate the actual schema, filtered
`stattype=value`/`gametype=regular` rows, stable pitcher/game IDs, nonnegative
integer K/BB/BF, duplicates, complete-season coverage, starter-role agreement
(`p_seq=1` and `p_gs=1`), joins and exclusion reconciliation. Preserve source
hashes/attribution and reconcile source totals. No name-only identity joins.
No such complete appearance collection was established in this audit.

## Interpretation and Council boundary

Even if direct prior exposure is cleared, specifications were chosen using
2016–2025 evidence. They were not prospectively designed in 2011. Earlier-only
coefficient fitting prevents direct fit leakage but does not erase this later-era
design information. Call the result a separately frozen older-era transport
study with disclosed exposure, not a recreation of forecasts actually issued
then or universally independent model discovery.

Older rosters, run environments, schedules, league/venue context and rules differ
from 2027; quantifying those shifts is outside this bounded audit. Historical
corrected records and official-date ordering also lack genuine contemporaneous
publication/completion/correction timestamps. S1 additionally assumes the eventual
starter was known, does not test scratches or announcement timing, and is not a
formal performance upper bound. It cannot validate a 2027 live S1 without current
365-day pitcher histories and authentic timed issuance.

The next bounded action is the entry checklist, not fitting this turn. Failure to
establish pristine exposure does not make a retrospective study invalid; use the
qualified label and let reviewers judge its evidentiary weight. A conditional
actual-starter experiment likewise remains legitimate if its source gate passes
and its information assumption is explicit. Neither result can waive the frozen prospective
P0/T1 rule, make the public P0 adaptive, close lineup/neutral-venue omissions,
prove 2027 coverage, or guarantee a 95-point review.

Not performed: network/source revalidation, archive retrieval, fitting/scoring,
other-project outcome inspection, exposure certification or production-code/data
changes. Only the owned protocol report is persisted; no study result exists.
