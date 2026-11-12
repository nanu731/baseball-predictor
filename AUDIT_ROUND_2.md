# Independent release audit — round 2

**Result: 82.8/100. The requested 95/100 gate is not met. Do not start the final UX acceptance gate or declare the full 2027 forecasting objective complete.**

Reviewed November 12, 2026. Exact source: `6b3634d20bf3323414bbeb09cbb90322ef88c709`. Live site: https://mlbpredictions.happybuddha1008.workers.dev/ . Deployment evidence identifies `503f619a-66a1-4daf-ab13-f63687f845cf`, verified at `2026-11-12T20:27:52.763Z`; exact publication time remains unknown. Later manifest/receipt commits are separate verification evidence, not a replacement source pin.

Five new agents defined their own weighted rubrics before inspecting the release. None received prior grades, the requested passing threshold, or another reviewer's findings. They assessed the full original user objective, with no instruction to score only repaired bugs or award completion for disclosure. All five completed reports before remediation was requested. Scores are project-quality judgments, not forecast accuracy.

## Preserved independent scores

| Perspective | Score / 100 | Full findings and checks |
| --- | ---: | --- |
| Baseball forecasting | 79 | [Baseball](AUDIT_R2_BASEBALL.md) |
| Statistical evaluation | 83 | [Statistics](AUDIT_R2_STATISTICS.md) |
| Machine learning methodology | 86 | [ML](AUDIT_R2_ML.md) |
| Data and live inference | 85 | [Data](AUDIT_R2_DATA.md) |
| Technical release | 81 | [Release](AUDIT_R2_RELEASE.md) |
| **Arithmetic mean** | **82.8** | **414 / 5** |

Category sums were independently checked. All original round-one reports remain byte-identical to their completed-round commit; their mean stays 82.6. Fresh reviewers used different independently chosen weights, so the numerical difference between rounds is not a calibrated measurement of improvement. No low grade was removed, no score was negotiated and no threshold was rounded into acceptance.

## What is now demonstrated

- The earlier metadata/source mismatch was resolved before scoring. Audit rebuilt the exact source and matched all twelve live public assets and declared security headers. After all five reports completed, all twelve still returned HTTP 200 with unchanged matching hashes. [Pinned evidence](AUDIT_RELEASE_R2.md).
- All 56 Python checks and four JavaScript test scripts passed when independently executed by the coordinating auditor in the isolated snapshot. Two reviewers separately encountered dependency-import stalls and accurately limited their own claims; their reports were not rewritten to imply they ran the full suite.
- Original daily and P0 feature/probability/metric evidence reproduced. Original 2025 P0/daily log losses remain 0.679575/0.680494 versus training-home-frequency 0.689776, with honest probability uncertainty and modest discrimination.
- There are five actual manual P0 forecast records, eight schedule observations, three historical public verification receipts and no actual settled outcomes. The UI distinguishes records from three unrecorded previews. Verification timestamps do not invent exact publication times.
- T1 is explicitly unpromoted, with reused 2023–2025 development evidence. Its actual capture status is not_ready, state has no processed 2027 date and actual T1 ledger is empty. Rejection of premature future issuance is correct, not a performance failure. Its exploratory fortnightly advantage over P0 includes zero.
- Validation, stale replay clearing, model-specific methodology/downloads, probability diagnostics, publication evidence and guarded capture provide substantive progress. They do not by themselves establish recurring operational coverage or superior 2027 predictions.

## Concrete remaining defects and missing runtime functions

References below use the pinned source. The reported adversarial fixtures were isolated tests; reviewers did not modify production responses or claim the actual source contained those defects. Owners should reproduce these triggers before the smallest corrective edits.

### 1. P1 — Add read-only prospective evaluation and coverage accounting

**Owners:** Model Lab with Data and Implementation. **Evidence:** `capture_shadow.py:182`, `capture_forecasts.py:199`, `build_static.py:83`; release review. Forecast/outcome capture exists, but no inspected runtime consumer selects eligible revisions, joins corrected results, applies publication/timing eligibility and computes prospective scores/missed-game denominators.

**Acceptance:** one clearly labeled fixture includes rescheduling, late issuance, corrections, cancellation, missing forecasts and paired P0/T1 comparison. Evaluate the original eligible issued probabilities; never substitute later previews or rewritten records. The real current archive must report five forecasts, zero resolved outcomes and insufficient evidence, not invented scores. Define coverage against the independently eligible schedule universe, not just captured rows. This functionality can be completed without future outcomes, retraining or paid infrastructure.

### 2. P2 — Reconcile schedule counts before accepting empty/partial data

**Owners:** Data and App/Implementation. **References:** `static_schedule.mjs:19`, `capture_forecasts.py:39`; data review.

**Exact trigger:** a successful response `{ "totalGames": 8, "dates": [] }` is accepted as an empty schedule in both browser and Python capture. A fresh retrieval timestamp can accompany “No games on this date.” The real pinned source has eight expected/eight returned games; this is an incomplete-response failure path.

**Acceptance:** validate explicit source counts against returned unique game IDs, including day-level structures where available. Positive-count/empty, omitted-game and inconsistent duplicate-count fixtures fail visibly and append no records. Genuine complete zero-game responses and valid doubleheaders remain supported. Reuse the stricter complete-day reconciliation pattern where appropriate; do not guess missing games.

### 3. P2 — Align Python capture's start-date validity with browser rules

**Owners:** Data and App/Implementation. **References:** `capture_forecasts.py:89`, `static_schedule.mjs:37`; release review.

**Exact trigger:** official date `2027-04-01`, scheduled start in `2028-04-01`, capture timestamp `2027-04-02`. Python capture appended a forecast and observation because the start was merely parsed, allowing a past official-date game to look future-eligible.

**Acceptance:** reject this year mismatch before append. Retain explicitly supported overnight UTC starts, original official-date semantics and legitimate reschedules; test parity between browser and capture validation rather than imposing naive UTC date equality.

### 4. P2 — Expire open-page pregame presentation at the cutoff

**Owner:** App/Implementation. **References:** `app.mjs:12`, `app.mjs:43`; data review.

**Exact trigger:** with the actual April 1 page rendered, advance the isolated browser's `Date.now()` past the five known start times. Existing summary/cards remain five recorded estimates, three previews and eight upcoming games until another action rerenders.

**Acceptance:** schedule reevaluation at the next relevant start and on page activation; remove current-preview eligibility and distinguish archived records without a click. A failed refresh must explicitly retain stale/unavailable status. Do not relabel an old captured forecast as newly issued, or invent start times for TBD games.

### 5. P2 — Preserve forecast-specific publication recognition after later appends

**Owners:** App/Implementation with Data. **References:** `app.mjs:23`, `build_static.py:82`; data review.

**Trigger:** `publicationReceipt()` requires all three current ledger hashes. Append an unrelated observation, forecast or outcome; the former archive hashes no longer match, so an original forecast loses displayed publication recognition even though its earlier receipt remains preserved.

**Acceptance:** verifiable membership links a forecast to the archive version whose publication was observed. Publish one record, append a later outcome/unrelated record, export again; original retains its original verification time while genuinely new records remain pending. Preserve old receipts and never backdate new public availability. This is a recognition defect, not evidence that the current five records were unpublished.

### 6. P2 — Validate semantic consistency of preview probabilities and summaries

**Owners:** App/Implementation with Model Lab. **References:** `public_contract.mjs:18`, `build_static.py:21`; release review.

**Triggers:** independent changes to a preview probability, deployment intercept or holdout log loss passed `validateEvidence`. Isolated browser modification of Boston's unrecorded preview from 61.1% to 99.0% displayed 99.0% normally. Current genuine artifacts reproduced correctly.

**Acceptance:** at export, recompute all matchups from internal feature vectors and deployment coefficients; reconcile public metric summaries with saved replay rows; validate identities and dimensions. Individual probability/coefficient/metric/identity mutations must fail before publication, while valid content remains unchanged. Public byte hashes prove identity, not mathematical correctness. Keep original model outputs frozen.

### 7. P2 — Bind receipt metadata to the source/export and verify complete headers

**Owner:** App/Implementation/release operator. **References:** `verify_publication.cjs:11,24,39`; release review.

**Gap:** supplied commit/deployment IDs are format-checked but not independently bound to the export. CSP checking accepts a substring rather than the complete intended contract. Operator error could verify bytes under the wrong recovery source; this does not prove the current receipt false.

**Acceptance:** generate or independently compare the expected export from the supplied immutable commit before receipt creation; verify available provider deployment identity and precisely compare required header values. Wrong source/deployment identity and weakened required headers must be rejected. If provider identity cannot be independently obtained, distinguish declared from verified fields rather than presenting a stronger claim. Preserve publication-time uncertainty and avoid self-containing receipt/hash circularity.

### 8. P2 — Separate evaluation fitting dates from deployment refit dates

**Owner:** App/Implementation. **Reference:** `app.mjs:106`; statistical review.

**Trigger:** daily results show held-out season 2025 beside “Training data through 2025-09-28,” read from the deployment artifact. Explanatory copy is accurate, but the summary can imply test contamination.

**Acceptance:** evaluation fit through 2024 and deployment refit through 2025 are distinct labeled fields; both track views agree with their own evaluation metadata. No metrics or training changes are needed.

## Operational capability and research evidence, separate from defects

All reviewers recognize legitimate preseason skill and honest limitations. The fixed P0 estimate gives the same ordered matchup the same probability throughout the season; T1 remains an unpromoted internal shadow path with no public issued T1 forecasts. The complete operator process for repeated capture, publication, receipts, settlement, recovery and missed-run accounting has not been demonstrated across a controlled multi-date rehearsal. Automation is optional if an owned manual procedure reliably satisfies the intended cutoff/coverage contract.

The immediate acceptance evidence should be an explicitly labeled end-to-end rehearsal: scheduled capture → immutable record → static export → public verification → reschedule/retry/failure recovery → corrected settlement → coverage/scoring. Exercise skipped runs and unavailable source data. Distinguish internal shadow collection from publicly issued forecasts and verify whichever path will support the prospective comparison. Never count simulation as actual forecast history.

Further model evidence must remain bounded and honestly labeled. Useful next checks identified by reviewers include prespecified season-phase calibration/counts, measuring the effect of omitted information, and neutral-site interpretation. A designated home team in a Tokyo/neutral-site fixture is not ordinary home advantage. Analyze that slice before any adjustment; do not tune original coefficients on the opened 2025 test or add pitchers simply to improve a review grade.

No future 2027 outcomes are required to implement or demonstrate present machinery. Actual new outcomes will be required for prospective performance/promotion claims. Historical later corrections and overnight completion times cannot be repaired by fabricated timestamps; keep those reconstruction limitations and collect actual witnesses going forward.

## Preservation, ownership and next action

All five reports are committed before requesting these changes. Source and live assets stayed fixed through scoring. Audit changed reports only; it did not fit/promote models, modify runtime, publish releases, rewrite history or launch final UX scoring.

Owners may reproduce and fix the bounded defects, then provide exact commits, controlled acceptance evidence and one reconciled release manifest. Preserve both completed rounds. Do not repeat unchanged reviews or soften criteria merely to reach a target. Any later scored round requires genuinely fresh independent reviewers; their results remain honest even if the gate cannot currently be met.

Direct cross-chat routing from this audit chat remains subject to the earlier automatic approval rejection and pending direct authorization; this document is the reviewable owner handoff and does not claim messages were delivered. Long-term availability, recurring coverage and prospective 2027 usefulness remain unverified.
