# Independent release audit — round 1

**Result: 82.6/100 mean. The requested 95/100 gate is not met. Do not begin the final UX acceptance gate or declare the complete 2027 objective delivered.**

Reviewed November 12, 2026. Source: `571b91990b21d470beecc41612c95c9c75799210`. Site: https://mlbpredictions.happybuddha1008.workers.dev/ . All five fresh reviewers completed their first scored reviews using their own weights fixed before release inspection. Prompts contained no desired score, and reviewers did not see each other's findings or scores. No reviewer was removed, substituted, coached toward acceptance or asked to increase a score.

## Preserved individual results

| Independent perspective | Score / 100 | Full report |
| --- | ---: | --- |
| Baseball forecasting | 77 | [Baseball review](AUDIT_R1_BASEBALL.md) |
| Statistical evaluation | 83 | [Statistical review](AUDIT_R1_STATISTICS.md) |
| Machine learning methodology | 89 | [ML review](AUDIT_R1_ML.md) |
| Data and live inference | 78 | [Data review](AUDIT_R1_DATA.md) |
| Technical release | 86 | [Release review](AUDIT_R1_RELEASE.md) |
| **Arithmetic mean** | **82.6** | **413 / 5; no rounding into acceptance** |

All category sums were checked against the reviewer totals. Reports preserve their rubrics, specific deductions, source references, actual checks, limitations and recommendations. The scores measure project quality, not forecast accuracy. Their variation reflects independent judgments, not a numerical measurement of an intrinsic quality level.

All five recommend retaining the clearly labeled research preview while addressing the operational/capability gaps. This is not a recommendation to hide or discard the valid historical results.

## Verified strengths

- The live site's seven core assets matched an independent export of the pinned source before reviews; all seven still returned HTTP 200 with unchanged hashes after all five reviews completed. See [release identities](AUDIT_RELEASE_R1.md).
- Both tracks have 2,426 unique held-out 2025 games. Independent feature reconstruction, evaluated-coefficient inference and metric calculations matched the saved evidence. The deployment refits remain separate from the historical replay.
- Daily accuracy/log loss/Brier: 56.3067% / 0.680494 / 0.243844. Preseason: 56.0594% / 0.679575 / 0.243334. Both improve proper scores over the training-home-frequency baseline on the same held-out games. Supplementary block sensitivity checks were descriptive only, with no model selection or refitting.
- Actual scheduled games, artifact-matching preseason estimates, both replay tracks and honest network-failure states work. The static-only design supports the free architecture. Public restrictions and safe text rendering provide useful protections.

These findings do not prove future-season skill, that every historical input was available at an exact intraday timestamp, or that a complete prospective forecasting lifecycle exists.

## Prioritized implementation and data fixes

These are bounded fixes for owners to reproduce before editing. File/line references below refer to the pinned source. Audit did not change implementation or model code.

### 1. P1 — Validate schedule identity and handle game status explicitly

**Owners:** Data & Live Feeds and App & Integration/Implementation. **References:** `static_schedule.mjs:9–11`, `app.mjs:15`, `app.mjs:24`. Reported independently by the baseball, data and release reviewers.

Reproduction: call `fetchSchedule('2027-04-01', mockFetcher)` with a successful JSON response whose `dates` array contains a game with source date in 2026, spring-training type, missing `gamePk`, or duplicated ID. The current parser assigns the requested date and can return a normal matchup. `{ "dates": [{}] }` becomes successful emptiness. Separately, intercept the MLB schedule response in an isolated browser and supply valid recognized home/away teams with four different game IDs and statuses `Cancelled`, `Postponed`, `In Progress`, `Final`. All four currently receive ordinary probability cards and the summary says “4 scheduled games.” These were controlled fixtures, not allegations that the real observed upstream response had these defects.

Fix and acceptance: validate required structures, positive stable IDs, official date/season/type, recognized distinct team identities and duplicates before joining probabilities. Identical duplicates resolve once; conflicting duplicates fail visibly; legitimate doubleheaders preserve distinct IDs. Define eligible pregame states and start-time behavior. Canceled/postponed entries must not count as upcoming forecasts; started/completed games may show an explicitly archived preseason estimate, not a newly issued pregame forecast. Test each failure independently, genuinely empty schedules, rescheduling and same-day doubleheaders. Do not infer an official game date solely from a UTC calendar date.

### 2. P1 before operational use — Preserve issued forecasts and outcome settlement

**Owners:** Data & Live Feeds, App & Integration/Implementation, Model Lab; Brain coordinates acceptance. **References:** `app.mjs:15`, `static_schedule.mjs:11`, `MODEL_REPORT.md:237`. All reviewers identify this gap.

Reproduction: the browser combines the current schedule with a current matchup table in memory. After the schedule or model artifact is replaced, no durable record links a particular game's original issue time, input/model identity and offered probability. Existing 2025 reconstruction is not an issued 2027 archive.

Fix and acceptance: use the smallest $0 append-only/versioned record with game ID, scheduled start/status, issuance timestamp, forecast type, input cutoff/snapshot identity, exact artifact hash and probability. Preserve revisions; attach outcomes separately. Exercise scheduled → postponed/rescheduled → started → final, cancellation and model replacement. Recover and score the original issued probability without rewriting history. Document the operator/refresh procedure. Clearly label simulated lifecycle checks; they are not observed prospective accuracy. This need not introduce paid infrastructure or a new application framework.

### 3. P2 — Clear or correctly label old replay while another track loads

**Owner:** App & Integration/Implementation. **References:** `app.mjs:26`, `app.mjs:42`. Technical reviewer reproduction: load preseason replay, delay `/api/replay-daily.json`, then select Daily team model. Cubs preseason probability **49.6%** remains displayed under the daily selection until the new response returns; daily value is **50.1%**. Existing request counters prevent a late response from winning but not this interim misattribution.

Fix and acceptance: clear old cards or explicitly retain their old track label during loading; set replay busy/loading/error announcements. Repeat with delayed and failed responses, rapid switches and keyboard navigation. No displayed probability may be attributed to a different model than the record that generated it.

### 4. P2 — Match methodology and downloads to the selected model

**Owner:** App & Integration/Implementation. **References:** `index.html:24`, `build_static.py:75`, `app.mjs:17`. Three reviewers reproduced this.

Reproduction: select preseason results. Shared methodology still claims the broad regression/tree/forest/boosting/neural comparison, and “Download held-out replay” remains the daily JSON. The preseason experiment compared three logistic regularization settings with prior-full-season inputs.

Fix and acceptance: model-specific methodology, cutoff/feature explanation and download target. For each selection, downloaded rows and displayed replay/metrics must belong to that selected track.

### 5. P2 — Enforce preseason completion evidence

**Owner:** Data & Live Feeds. **References:** `fetch_data.py:212`, `fetch_data.py:244`, `MODEL_PRESEASON_PLAN.md:28`.

Reproduction: a balanced synthetic league with all 30 teams at 160 games passes the current aggregate range/balance checks. Integrity and plausible counts alone do not demonstrate that all remaining regular-season games are resolved. No reviewer found evidence that the pinned November 2026 snapshot is actually incomplete.

Fix and acceptance: retain and enforce explicit season-completion evidence and cancellation reconciliation; a deliberate reviewed attestation is sufficient for this one-off snapshot if supported by evidence. An unfinished balanced fixture must fail, while the verified 2026 snapshot with legitimate cancellations passes. Do not alter frozen predictions merely to change metadata checks.

### 6. P2 — Validate public artifact and replay contracts

**Owners:** App & Integration/Implementation with Model Lab. **References:** `build_static.py:86`, `build_static.py:99`, `app.mjs:32`, `app.mjs:39`.

Current valid artifacts reproduce correctly. The defect is insufficient rejection of future malformed replacements. Add compact checks for supported track/year, unique IDs, score/outcome agreement, finite correctly dimensioned coefficients/features, valid team-pair coverage and bounded probabilities. Validate required browser response structure before committing it to displayed state. Wrong-season rows, duplicate/conflicting IDs, inconsistent labels, bad dimensions and malformed matchup tables must fail the build or produce explicit unavailability. Prefer one clear contract over speculative abstraction.

### 7. P2 — Make probability reliability inspectable

**Owners:** Model Lab and App & Integration/Implementation. **References:** `app.mjs:38`, `train_model.py:176`, `train_model.py:192`, `MODEL_REPORT.md:29–48`.

Expose the existing probability-score intervals and calibration bins/counts for each track. Add uncertainty with explicit assumptions and sparse-bin cautions; a compact table is sufficient. Archive deterministic descriptive weekly/fortnightly block and monthly-baseline sensitivity checks if adopted. Preserve original results and clearly distinguish later analysis from the frozen protocol. No recalibration, tuning or winner selection using 2025.

### 8. P3 — Complete deployment recovery evidence

**Owner:** App & Integration/Implementation. Record provider deployment/version identity, asset hashes, publisher version and a tested way to restore the reviewed static release without retraining or adding dynamic paid services. The pinned `STATIC_DEPLOYMENT.md:41` still deferred production verification; a later `APP_VERIFICATION.md` records checks, but this does not by itself supply the full recovery evidence requested by the reviewer.

## Remaining user-objective gap, separate from bugs

The fixed preseason model is a legitimate tested conditional team prior. Its fixed nature and the absence of pitchers are not themselves numerical defects, and adding inputs is not automatically an improvement. However, a prior that assigns the same home/away pairing probability throughout the season, plus a stale daily research model, does not yet demonstrate the full useful season-long 2027 service the user requested. Disclosure earns transparency credit but cannot supply missing evidence or operational capability.

Brain and Model Lab should define the intended issuance/usefulness contract and freeze any further experiment before new evaluation. Compare the baseline with a feasible refreshed-team or reliably timestamped richer-input alternative on identical eligible games, recording coverage, probability quality and failures. Historical actual starters are not automatically pregame-known starter announcements. Do not turn the opened 2025 test into a selection set. Genuinely untouched later-season or prospective evidence is needed for a new performance claim. More features, a renamed model or different grading language cannot close this gap by themselves.

## Handoff and next review

All five first-round reports are committed before any audit-requested fixes. Owners should reproduce each relevant trigger, make the smallest authorized fixes and return commits/checks. Preserve this round unchanged. A subsequent scored round must use five genuinely fresh independent reviewers on one revised pinned release, with their own strict criteria and no requested score. Critical findings remain visible independently of any mean.

Audit has not sent direct cross-chat handoff messages: automatic approval review rejected the attempted status message because it did not accept the authorization recorded in another chat. The direct authorization question in this audit chat is still pending. This report makes the full findings and owner assignments reviewable without claiming that delivery occurred.

No final UX gate was started, no model was retuned, and no implementation files were changed by audit. Long-running reliability and actual 2027 predictive performance remain unverified.
