# Round-one implementation remediation

The original five reviews and their 82.6/100 mean remain unchanged. These fixes do not change model coefficients, selections, frozen plans or the historical prediction/result files. They do not establish future predictive performance or satisfy a review gate by themselves.

## Reproduced failures

Before editing, `test_audit_schedule.mjs` failed on wrong dates, missing IDs, wrong game type, malformed days, unknown/same teams, conflicting duplicates and identical-duplicate handling. `test_audit_browser.cjs` reproduced old preseason cards under a delayed daily selection, date interaction replacing the loading message, no announced replay failure, incorrect selected-model methodology/download, and probabilities/counts for cancelled, postponed, started and final games. The earlier QA checked final request ordering but missed the intermediate stale display.

## Completed changes

- Clear replay cards immediately when switching or refreshing, mark the replay busy, disable its date input, and announce loading, success and failure. Request identity still prevents late responses replacing the selected track. Changing views reports the relevant section's status.
- Validate upstream source day, official date, season, regular-season type, positive game ID, distinct recognized teams, scheduled timestamp and status before attaching any model value. Identical normalized duplicates collapse once; conflicting duplicates fail; distinct doubleheader IDs remain separate. Both the static browser adapter and local research server use the same normalization.
- Use MLB's [first-party status metadata](https://statsapi.mlb.com/api/v1/gameStatus). Cancelled, postponed and suspended games receive no current probability or preview. Started/final games can display only an earlier recorded estimate, labeled archived. Resume markers also suppress new pregame estimates. Only future pregame events can receive a new-looking estimate.
- Make methodology, replay explanations and downloads follow the selected track. The preseason view describes its three logistic regularization settings and previous-full-season inputs; the separate daily experiment retains its broader comparison.
- Validate both model dimensions and complete matchup tables. The same public contract runs during export and in the browser; replay rows must match the selected evaluated coefficients, feature vector, unique identity, 2025 date, score and label. Invalid data becomes unavailable rather than convincing output.
- Export Model Lab's actual post-evaluation diagnostics with replay-hash checks. Both tracks expose calibration counts, sparse bins, Wilson observed-rate intervals, 14-day calibration-gap intervals/valid-draw fractions, original proper-score intervals, 7/14-day paired sensitivity intervals and months where the baseline performed better. This is descriptive uncertainty, not recalibration or model selection.

## Recorded forecasts versus previews

Data's manual capture at **2026-11-12T18:42:58.921836+00:00** retained eight April 1, 2027 game observations and five known-start forecasts; three TBD starts generated no issued record. A later real refresh added no duplicate record. Source responses stay private; public exports use an allowlist. Status observations, forecasts and outcomes remain separate append-only ledgers. Data's simulated lifecycle checks cover reschedules, date changes, model changes, cancellations, settlement/corrections and preserving the original record.

The UI joins a recorded estimate only when game identity, teams, current scheduled start/date and artifact agree. A changed start/model loses recorded status until recaptured. Other eligible future games retain **Unrecorded model preview — excluded from prospective scoring**. Those previews never create ledger entries or count as issued forecasts. The page explicitly states the five-game/one-date recorded coverage and that capture is manual, with no automated daily forecasting service.

Recording time is not public publication time. `verify_publication.cjs` compares every publicly served static asset with the expected export and checks deployed security headers before appending `publication_receipts.jsonl`. A receipt records the real verification time, source commit, actual deployment ID, publisher version, model/ledger hashes and public asset hashes. Exact provider publication time remains null; verification is an upper bound on observed public availability. The UI distinguishes a matching verified receipt from pending public verification. Receipts are included on the next static publication; the matching unchanged archive remains attributable to its earlier verified publication.

## Checks performed before redeployment

- The new adversarial schedule and browser suites pass on the final candidate, including the original delayed/failed replay trigger, date interaction, model-specific download, actual recorded estimate, reschedule/model mismatch, status suppression, archived final estimate and malformed schedule.
- Real MLB CORS, both historical tracks, team filters, mobile width, time zones/TBD, empty/error states and failed evidence clearing pass in the full isolated browser suite, with no uncaught page errors.
- Existing app/schedule checks, public-contract mutation checks and 15 export/ledger Python checks pass. The ten original plan/selection/model/metrics/replay files match artifact commit `76963ace805921c2b7c4064237fde165ac5a0489` exactly.
- No claim of a higher independent review score is made here.

## Executed publication and recovery

The candidate was rebuilt from committed source `46584c3106be0fdd44232abd68119922a89a71c4` in an isolated checkout; all 12 static files matched the browser-tested export byte for byte. This exercised source restoration without retraining or changing the live site.

The static-only deployment `8d9de8a0-1726-45f9-8ad1-589707cf403a` succeeded. At **2026-11-12T18:54:53.229Z**, `verify_publication.cjs` matched all 11 publicly served asset hashes and verified deployed security headers before appending the first real receipt. The exact audit-trigger browser suite also passed against the public URL. That verification time is an observed-public-availability upper bound; provider publication time remains unknown/null. The append-only `publication_receipts.jsonl` ties the deployment to its unchanged model, three ledgers and public asset hashes.

The next static publication includes this receipt so the page can display the same archive's verified public availability. The earlier source/receipt remains sufficient to recover the five originally recorded estimates independently of later model or schedule changes.

That receipt-bearing publication also succeeded and was verified at `2026-11-12T18:57:14.641Z` against all 11 public assets. Its separate receipt is preserved; neither the five forecasts nor their recorded times changed.

The method section additionally exposes a small sanitized T1 research summary at `/api/reset-research.json`. It contains actual model parameters and reused-development results, not raw team priors or initialization matchups. It explicitly states no promotion, no new untouched test, zero observed 2027 games and no T1 game predictions. The exploratory fortnightly comparison includes zero; the primary preseason model and archive remain unchanged. Both browser suites passed with this section present.

The final source checkpoint `829e7be8c9bf7ddedfccae2c61250ada7e22fc7b` was independently rebuilt with **13-file byte parity**, then published as static-only deployment `4e4e52e3-8799-435f-8439-77d9d82303a9`. At **2026-11-12T19:01:25.323Z**, all **12 public assets** matched and the third actual receipt was appended. Both browser suites passed against this final public release, including eight real MLB schedule games, five recorded forecasts versus three unrecorded TBD previews, both historical tracks and all audit-trigger/lifecycle checks. Independent App QA also confirmed the selected-track numeric displays, downloads, replay loading/failure handling, receipt/model/ledger agreement and keyboard access at 375 pixels; the minor partially clipped last navigation tab remains reachable and is documented in `APP_QA_R2.md`.

The live receipt history proves earlier public availability of the unchanged five-game archive; the newest full-release receipt is also preserved in the project record for the next publication. Exact provider publication time is still not invented. Guarded T1 collection/runtime integration remains separate work; this release exposes research evidence only. No R2 score or final UX gate completion is claimed.
