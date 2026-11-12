# Round 2 — independent data and live-inference review

Reviewer: `/root/review_data_r2`. Source: `6b3634d20bf3323414bbeb09cbb90322ef88c709`. Date: November 12, 2026. Independent score and findings preserved without coordinator adjustment; formatting condensed without changing conclusions.

**85/100.** Keep the release available as a clearly labeled preseason research preview, but do not declare the full 2027 forecasting objective complete. Reviewed pinned source/export/live site; independently matched model, forecast archive and publication-history hashes. The coordinator verified remaining assets/headers.

| Fixed criterion | Earned / possible | Assessment |
| --- | ---: | --- |
| Provenance and identity | 16/16 | Source snapshots, hashes, record/model identities and receipts form a traceable chain. |
| Historical and live availability timing | 18/20 | Sound chronology/conservative exclusions; historical reconstruction is weaker than contemporaneous availability; current operational coverage limited. |
| Training/serving parity | 14/16 | Every P0 matchup and both replays checked; full T1 execution could not be independently completed in this environment. |
| Missing, stale, and failed-data correctness | 12/16 | Strong checks in several paths, but partial schedules can become empty and open pages retain expired pregame presentation. |
| Forecast, publication, and settlement lifecycle | 15/18 | Real immutable P0 records/publication evidence; archive-wide recognition loses earlier verified status as other ledgers change. |
| Meaningful delivered usefulness | 10/14 | Real games/probabilities/replay/research; delivered model remains fixed preseason baseline, five actual records and manual operation. |
| **Total** | **85/100** | Operational completeness remains narrower than the original objective. |

## Positive evidence

Five actual P0 forecasts, eight observations, zero outcomes. All records pass canonical event hashes, link to observations, match committed probabilities and precede scheduled starts. The archived MLB response has eight expected/eight returned games: five known starts and three TBD. The page correctly distinguishes five recorded estimates and three previews. Three receipts match model and all three ledger hashes, precede the games and retain `published_at:null` rather than inventing exact publication times.

All 870 P0 feature vectors were independently derived from actual 2026 totals: zero feature difference and maximum probability difference about 1.1e-16. Both 2,426-game replays' log loss/Brier/accuracy match summaries. P0 log loss approximately 0.67958 versus home-frequency 0.68978 is historical evidence, not a 2027 promise.

T1 is correctly unpromoted: zero-byte real ledger, `not_ready`, zero forecasts, null processed date and false publication verification. Appropriate present-day lack of future outcomes was not counted as failure.

## Actionable findings

1. **P2 — Incomplete public schedules can appear genuinely empty.** References: `static_schedule.mjs:19`, `capture_forecasts.py:39`. Direct `{totalGames:8, dates:[]}` fixtures are accepted by both parsers as no games. The browser assigns fresh retrieval time and can say “No games on this date.” The actual reviewed snapshot is complete; this is a reproduced failure-path defect. **Impact:** missing data masquerades as emptiness or silently reduces capture coverage. **Owners:** Data and App. **Fix:** reconcile explicit source count against returned unique identities in both paths, preserving real zero-game responses. **Acceptance:** positive-count/empty, omitted-game and duplicate-count fixtures fail visibly and append nothing; explicit complete zero remains valid. T1's stricter complete-day pattern can be reused.

2. **P2 — Open pages retain pregame labels after cutoffs expire.** References: `app.mjs:12`, `app.mjs:43`. Advancing `Date.now()` beyond all five known starts in an isolated browser left cards/summary unchanged: five recorded estimates, three previews, eight upcoming games. The clock was immediately restored. Eligibility is evaluated at rendering without scheduled expiry/revalidation. **Impact:** an idle page can retain stale pregame availability until user interaction. **Owner:** App. **Fix:** reevaluate at the next relevant start and on page activation, explicitly mark stale source status. **Acceptance:** controlled first-pitch crossing updates preview eligibility/current-versus-archived labeling without a click; failed refresh remains honestly stale/unavailable.

3. **P2 — Publication recognition is archive-wide instead of forecast-specific.** References: `app.mjs:23`, `build_static.py:82`. `publicationReceipt()` requires all three current ledger hashes to match. Appending an observation/outcome changes identity, so an earlier verified forecast loses displayed recognition until another whole-archive receipt exists. Original receipts remain preserved; the current five were not found unpublished. **Impact:** settlement/unrelated captures obscure established publication history. **Owners:** App and Data. **Fix:** verifiable individual-record membership in the archive version whose availability was observed. **Acceptance:** publish one forecast, append an outcome/unrelated forecast, export again; original retains its original verification time while new records remain pending.

4. **Delivery limitation — Reliable season-wide operation remains undemonstrated.** References: `forecast_ledger.jsonl:1`, `t1_capture_status.json:1`, `capture_shadow.py:200`. Real manual P0 capture and guarded T1 code do not establish dependable daily coverage; public research deliberately contains no T1 predictions. **Owners:** Data and App. **Next acceptance:** full operator workflow with failure/recovery/publication/correction in isolated exercises now, actual coverage on eligible dates later. Do not demand nonexistent outcomes or relabel simulations as actual forecasts.

## Checks and limits

Twenty-three Python collector/P0 lifecycle tests and both JavaScript schedule/public-contract suites passed; both replay tracks passed model/feature validation and checksum/parity checks. The reviewer executed the exact T1 `complete_day_batch` function in isolation: complete fixture reconciled, missing rows/current-day witnesses rejected, unsettled game marked incomplete. Inspection confirmed raw-byte reconstruction, witness hashes, contiguous coverage and deadlines.

The full Python model/T1 suite stalled during existing-dependency import and was interrupted before tests ran. Its assertions are therefore not claimed independently passed. No retraining/source/ledger/production changes occurred.

Principles: [Google Rules of ML](https://developers.google.com/machine-learning/guides/rules-of-ml/), [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), [MLB suspended games](https://www.mlb.com/glossary/rules/suspended-game): verify parity, separate lifecycle events and respect delayed availability.

Skipped full T1/model suite after import stall and future outcomes. Main risk: incomplete/aging schedule information can still mislead presentation despite credible archive evidence.
