# Independent release review: data and live inference

Reviewed 2026-11-13 UTC. Immutable release: `d76716fca7a7b529d4f44561808c2213d3090875`. Source inspected at `/private/tmp/mlb-audit-r3-d76716f`; tests ran in detached checkout `/private/tmp/mlb-audit-r3-tests`; exact export inspected at `/private/tmp/mlb-audit-r3-public-final`. Publication receipt was read separately from evidence commit `d99dc023e9d23fc264f0993c4db51a9fb6b0c9fe`.

## Independent verdict

**81/100. Accept as a transparent preseason research release; do not certify the full 2027 operational objective as complete or promote T1.** The frozen historical data and public probabilities are reproducible, historical probability scores beat the constant comparator, and the release carefully distinguishes observations, issuance, publication, and future unknowns. However, there are only five real P0 forecasts, no real T1 forecasts, and no observed 2027 outcomes. A real season of availability and usefulness has not happened. There is also a reproducible historical identifier-validation gap and a documented but material limitation in discovering older source corrections.

This verdict is about useful, reproducible, free individual-game probabilities for 2027, not simply whether the current files conform to their own contracts. Adding pitchers, weather, or another model is not a prerequisite imposed by this review; evidence of useful operation is.

## Rubric fixed before release inspection

The following weights were sent to the coordinating agent before inspecting release files. Earned points are independent judgments, not a target grade.

| Criterion | Earned / weight | Evidence and deductions |
|---|---:|---|
| Data provenance and reproducibility | 17 / 20 | Eleven raw archives rehashed and reparsed; actual CSV digest and all 30 canonical franchises verified. Three points withheld for the demonstrated unknown-franchise acceptance at the historical ingestion/training boundary. |
| Temporal integrity and leakage prevention | 18 / 20 | Prior-date feature freeze, suspended-game exclusions, actual observation times, publication deadlines, and immutable witnesses are strong. Two points withheld because historical date reconstruction cannot establish exact contemporaneous availability or reconstruct later corrections. This is disclosed, not a newly discovered leakage claim. |
| Live game identity, completeness, corrections | 17 / 20 | Strict selected-date totals, unique IDs, TBD handling, resumption exclusions, and appended corrections passed checks. Three points withheld because automatic refresh stops revisiting older complete dates and thus cannot demonstrate discovery of later corrections. |
| Inference/training parity and fail-closed behavior | 14 / 15 | Export/replay contracts and simulated verified-state paths passed. One point withheld because no real nonempty T1 archive exercises the complete production state-to-publication path. |
| Prospective operational evidence and coverage | 8 / 15 | Actual hosted publication, a staged retained-intent recovery, explicit outside-window refusal, and public protocol-lock bytes verified. Seven points withheld for no in-season forecast/outcome lifecycle, no measured season coverage, and no observed sustained operation under the free allowance. |
| Practical 2027 usefulness and honest limitations | 7 / 10 | Historical replay scores substantiate a modest baseline and the live site clearly labels stale inputs and unrecorded previews. Three points withheld because deployed estimates remain fixed 2026-summary priors and daily 2027 usefulness has no observed evidence. |
| **Total** | **81 / 100** | **19 points withheld.** |

## Prioritized findings and observable acceptance checks

### F1 — P1 objective-completion blocker: prospective performance and reliable coverage remain unobserved

Evidence: `prospective_evaluation.json:3-43` records one observed future date, zero complete-result dates, unknown full-season coverage, five P0 records, zero T1 records, and zero outcomes. `capture_shadow.py:184-186` correctly rejects future-date issuance. The live page independently showed eight upcoming games, five recorded preseason estimates, three explicitly unrecorded previews, and daily forecasts unavailable.

This is an evidence gap, not a request to fabricate results or weaken the protocol. Passing synthetic lifecycle tests and a successful November publication does not establish April–September coverage or useful adaptive probabilities.

Owner: Operations plus Modeling, with independent final review.

Acceptance: retain genuine pregame issuance and public-verification timestamps, actual complete-day witnesses, subsequent observed outcomes, and missing-game denominators as 2027 progresses. Demonstrate the real production path with nonempty T1 and paired P0 archives; report late/missing forecasts and coverage by team/month. Apply the already frozen cutoff/cohort and independent review criteria when observable. Until then keep the research/insufficient-evidence labels. No new outcome-dependent model selection is authorized by this finding.

### F2 — P2 reproducible bug: an unknown historical franchise passes collection and training validation

Evidence: `fetch_data.py:123-126` validates only three uppercase letters and nonidentity; `train_model.py:69-87` does not enforce the known franchise set, and `train_model.py:100-102` creates state for any supplied identifier. `DATA_CONTRACT.md:72-74` promises invalid team codes fail collection.

Reproduction, using the existing synthetic fixture in the detached checkout:

```python
rows, coverage = parse_season(archive([record(home="ZZZ")]), 2025,
                              "2026-11-12T00:00:00+00:00")
frame, state = build_features(pd.DataFrame(rows))
assert "ZZZ" in state
```

Observed: `UNRECOGNIZED_TEAM_ACCEPTED ZZZ training_rows 1 source_team_count 2`. A source typo could become a separate team with default history instead of failing. This is not evidence that the frozen dataset is contaminated: I independently confirmed its 25,157 rows hash correctly and its team set is exactly the 30 accepted franchises.

Owner: Data & Live Feeds, with Modeling checking the shared training boundary.

Acceptance: reject unknown identifiers after the explicit historical alias normalization; preserve the approved OAK→ATH mapping and raw game IDs. One targeted negative test must reject `ZZZ`, while existing archive hashes, retained counts, and current evaluation artifacts remain unchanged. Avoid silently rebuilding frozen results.

### F3 — P2 operational limitation: later corrections to older completed dates are not discovered automatically

Evidence: `operate.py:129-146` selects missing/incomplete dates, then yesterday if there is room. Previously complete older dates never re-enter the automatic selection. `OPERATIONS_RUNBOOK.md:75-79` acknowledges manual older-date collection and the absence of a correction-discovery guarantee.

An independent assertion with complete witnesses through April 4 and an April 5 clock returned exactly `['2027-04-04']`, backlog zero. Thus a change to April 1 will not be seen by routine collection. The append-only correction machinery works when given a new snapshot, but discovery is a separate requirement. The material risk is stale run-difference state or labels when a relevant source correction occurs; I did not observe such a correction in the actual release.

Owner: Operations and Data & Live Feeds.

Acceptance: define and exercise a bounded, $0 correction-discovery/reconciliation responsibility before final evaluation. A synthetic older-date score correction should be discovered through the intended operational route, append a new witness/outcome, affect only subsequent as-observed state, and leave original issued probabilities unchanged. State the remaining discovery window honestly. If changing bound runtime/protocol files, preserve/review the existing lock rather than silently invalidating it. A documented manual process can be proportionate if it has an owner and demonstrable execution.

### F4 — P2 evidence limitation: reconstructed historical availability is weaker than prospective availability

Evidence: `DATA_CONTRACT.md:66-80` explicitly uses prior official dates, excludes completed-later games, and disclaims correction/intraday reconstruction. `train_model.py:94-115` freezes within-date features before updating results. This reduces obvious same-date leakage but does not prove every previous-date outcome was available at every actual next-date first pitch. The raw archive is a later corrected record, not an archived pregame feed.

Owner: Modeling and Data & Live Feeds.

Acceptance: preserve this distinction in performance claims; use the actual prospective timestamps and complete-day witnesses for operational validation. Do not relabel reconstructed backtests as timestamp-perfect historical live trials. This does not justify retroactively altering the frozen evaluation.

## What I independently verified

- Ran `/Users/narayanlekhi/Documents/GitHub/baseball-predictor/.venv/bin/python -m unittest test_fetch_data test_capture_forecasts test_capture_shadow test_expected_schedule test_season_calendar test_evaluate_prospective test_publication_membership test_operate -q` in the detached checkout: **73 tests passed**. Local bare-repository push rejection output was an expected safeguard test, not a production failure.
- Ran `node public_contract.mjs /private/tmp/mlb-audit-r3-public-final/api`: passed against the exact export. Ran `node --test test_static_schedule.mjs test_public_contract.mjs`: both test scripts passed. These include complete matchup/replay parity, date/identity validation, TBD/absent pitcher handling, empty schedules, invalid responses, and network errors.
- Rehashed all 11 retained Retrosheet ZIPs against the historical manifest and reparsed them with the pinned release collector: **25,193 raw games, 25,157 retained**. Checked actual CSV SHA-256 `09fe76e3b2b5112e521e67e80c9b6198bef97dad9262c49f9441796b957e10e2` and exact canonical team-set membership. Raw inputs were read locally and not published.
- Independently recomputed log loss from both 2,426-row frozen replay arrays: daily **0.6804941204530838**, preseason **0.679575426435615**, constant baseline **0.6897760481355258**. This verifies archived arithmetic, not a new untouched test, a 2027 result, or T1 promotion.
- Inspected collector, complete-day/state replay, expected-schedule reconstruction, calendar witness validation, evaluation matching, public contracts, historical feature construction, operator transaction code, workflow, frozen policy, and technical data/operations documents. I did not inspect other reviewers' reports.
- Used a separate Chrome context `audit-r3-data` to read the live page and hash four actual served assets. All four were HTTP 200 and exactly matched the supplied export: model `92352db7176e7d493a149fe4f0e2b05d5923ae5b4c802466450ba87a7fa21700`; prospective evaluation `3b90a15ad3323b315d3a66822b4d895c41a52a3113b531525cf4fc854bce7729`; lock `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`; April 1 forecast asset `f6e8318442f1e93544dfe2e6c8dbe7487432ca133dac0c4f8b609ee104ec0242`.
- Read GitHub job summaries and actual operator-step logs for [final publication run 43345153775](https://github.com/nanu731/baseball-predictor/actions/runs/43345153775), [recovery run 43344286510](https://github.com/nanu731/baseball-predictor/actions/runs/43344286510), and [outside-window run 43345309794](https://github.com/nanu731/baseball-predictor/actions/runs/43345309794). The final operator step reports 18 public assets verified at **2026-11-13T01:29:09.458Z**, followed by durable receipt/evaluation commits. The actual outside-window operator step, after the unit-test step, reports no durable state change. The recovery operator step reports verification at **01:22:05.079Z**, then another ordinary publication at **01:22:23.458Z**. This supports a staged pending-intent recovery; it does not establish a genuine outage or continuous season operation.
- Read the final receipt from the separate evidence commit. It binds source `d76716f...`, deployment `2c9afca1-592c-4363-a37a-ec0e1409d12b`, version `99ee3ab8-bb7a-4f46-84f7-9e93ca46a4cb`, and the same verification time. `published_at` is null. Verification is an upper bound on public availability, not the exact publication instant. I did not access hosting credentials or independently call the authenticated deployment API.

## Primary-source research and interpretation

Research questions were: which source facts establish historical field/coverage provenance; how do source status/resumption semantics affect eligibility; what distinguishes observation from availability; and what operational guarantees can the free scheduler support?

- Retrosheet's [game-log index](https://www.retrosheet.org/gamelogs/index.html) describes 161-field logs and lists 2025 as its latest included season. Its [reuse notice](https://www.retrosheet.org/notice.txt) permits use with attribution and warns that data can be corrected. The live site displays the required Retrosheet attribution. The field-guide text endpoint failed in the web tool, so I did not claim a fresh direct read of that guide.
- Retrosheet's [suspended-games record](https://www.retrosheet.org/suspend.htm) documents later completions and incomplete suspension annotations in some underlying records. This supports preserving the historical-availability caveat; it is not proof that the audited 2015–2025 retained rows contain an undiscovered suspended game.
- Independently fetched MLB's [machine game-status definitions](https://statsapi.mlb.com/api/v1/gameStatus) in the isolated browser. Warmup uses `codedGameState=P` but `abstractGameState=Live`; the collector correctly checks both. The source distinguishes C/D cancellation/postponement, T/U suspension, and Q/R forfeits, consistent with the audited handling. Public previews are not counted as recorded forecasts.
- GitHub's [official scheduled-workflow documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule), fetched through Context7 after resolving `/websites/github_en_actions`, states that scheduled jobs can be delayed or dropped and run from the default branch. Therefore configured cron entries alone cannot earn sustained-service credit. The observed hosted runs are stronger evidence, but remain short preseason trials.

Applied the delegated primary-source research workflow and the ECC deep-research approach proportionately. Exa and Firecrawl were unavailable, so used the available web tool, first-party browser fetch, GitHub connector, and Context7. No nested agents were created. Confidence is high in the reproduced parser defect, test results, served-byte matches, and observed evidence counts; moderate in future operational adequacy because the relevant season has not occurred.

## Independence and limits

The rubric was fixed before release inspection. I did not read `PROJECT_BRIEF.md`, earlier `AUDIT_*` reports, `R2_IMPLEMENTATION_CHECKS`, or other reviewers' findings. Technical `DATA_CONTRACT.md` incidentally included a section titled “Round-one completion check correction”; `OPERATIONS_HOSTED_CHECKS.md` mentioned that prior review scores remain unchanged and acceptance is outstanding. Neither exposed a numerical prior grade or requested numerical threshold to me. Those statements were not used as evidence of current quality or to set this score.

I did not retrain models, reopen model selection, purchase/install dependencies, publish, modify implementation, contact other project chats, or manufacture future timestamps. I did not run a real in-season operation, exhaust free quotas, trigger a real production outage, or verify legal permission for MLB reuse. The current historical dataset passed the checks actually performed; no claim of a complete source-by-source factual audit of every game is made.

Skipped full model refitting and future-season operation; neither is evidence obtainable from this review alone. Main risks are unproven 2027 coverage/usefulness, older correction discovery, and future ingestion of an unrecognized historical franchise.
