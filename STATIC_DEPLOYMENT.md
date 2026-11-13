# Static publication record

**Current contributor entry point:** [README](README.md) and [CODEBASE](CODEBASE.md).
For actual releases, follow [OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md):
`operate.py` owns durable intent, immutable-source verification and receipts.
The low-level upload mechanism and historical release observations below do not
replace that transaction. Preview locally with `node dev_app.mjs`, which serves
the current validated static export; `worker.mjs` is legacy regression tooling.

## Supported publisher

`deploy_static.py` exports the reviewed public files with `build_static.py`, then uses an existing Wrangler installation to publish a **Cloudflare Workers Static Assets project without a Worker script**. No dependencies are installed. No existing NBA application is edited.

The configuration contains only the project name, compatibility date, public URL settings and an assets directory with `404-page` handling. It has **no `main`, bindings, Functions, or `run_worker_first`**. Wrangler's assets-only upload branch sends asset metadata without any JavaScript modules. A dry-run may generate an internal no-op bundle locally; that bundle is not part of the assets-only network upload.

Cloudflare documents [static asset requests as free and unlimited, with no asset storage charge](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/). This describes current pricing, not a guarantee that pricing never changes. No paid service, custom domain, storage binding or subscription is added.

`deploy_app.py` is the preserved **inactive legacy dynamic publisher**. Its publication entry point stops with an error, and its unreachable credential/upload code has been removed. `--check` remains available for inspecting the old bundle. Do not use it for publication.

## Public content

The upload allowlist is `index.html`, `styles.css`, `app.mjs`, `static_schedule.mjs`, `404.html`, `_headers`, and these JSON files:

- `/api/model.json`: public model parameters, source/cutoff metadata, derived matchup probabilities and held-out evaluation summaries for both model tracks.
- `/api/replay-daily.json`: the daily model's retrospective 2025 held-out predictions.
- `/api/replay-preseason.json`: the preseason model's retrospective 2025 held-out predictions.

Internal artifact/provenance fields are filtered, including nested evaluation fields. Raw MLB snapshots, team-total input tables, repository files, local paths, account details and credentials are not exported. Retrosheet attribution is preserved on the page and in the public metrics.

The exporter requires an empty output directory so old server files cannot accidentally be included. It adapts the page's API calls and download links to static JSON paths, and fails explicitly if the source integration changes unexpectedly. `dev_app.mjs` builds that same export and serves it locally; it is not deployed.

Schedules are fetched **directly by the visitor's browser from MLB**, with date validation, timeouts and visible failure states. The content security policy permits only the site and MLB schedule host for data requests. No proxy is deployed. An MLB outage or future CORS change will show schedule unavailable rather than invented games.

## Prediction scope

2027 game cards show the separate preseason model's probabilities derived from 2026 team totals. They exclude roster changes, starting pitchers, lineups and 2027 results. The daily model's older hypothetical scenarios are labeled historical and never presented as current daily predictions. Both 2025 held-out result/replay tracks remain separate; each contains 2,426 evaluated games.

## Verification before publication

- Export/privacy checks, including nested unknown provenance, public matchup fields, actual replay counts, no server entry/bindings, rejection of nonempty output directories and the inactive legacy publisher.
- Existing local app checks and new browser-schedule checks covering invalid dates, team IDs, missing pitchers, unannounced start times, empty schedules, invalid responses and network failures.
- Isolated Chromium browser QA using an existing installation: direct MLB CORS request returned eight real games for April 1, 2027; both result and replay views loaded; displayed preseason probabilities matched the exported artifact.
- Browser QA also checked team filtering, January 1 navigation boundary, empty/error states, a controlled America/New_York time conversion, rapid replay switching, evidence failures clearing probabilities, and a 390-pixel viewport without page overflow. No uncaught page errors occurred.
- Static-only publishing dry-run passed with no bindings. Local account/login details remain outside this record.

Browser checks are recorded in `test_static_browser.cjs`; they use an existing Playwright/browser installation via `MLB_PLAYWRIGHT_MODULE` and optional `MLB_BROWSER_EXECUTABLE`. Unit checks are in `test_build_static.py`, `test_static_schedule.mjs` and `test_app.mjs`.

## Production verification — November 12, 2026

Published at **https://mlbpredictions.happybuddha1008.workers.dev** with the supported static-assets-only publisher. Cloudflare confirmed deployment after retrying several asset uploads; the final publication succeeded. The deployment did not use the legacy dynamic publisher.

The full isolated Chromium check passed against the **public URL**, including eight actual April 1, 2027 schedule games fetched directly by the browser, displayed preseason probabilities matching the public artifact, both 2,426-game result/replay tracks, filtering, mobile layout, time-zone/TBD behavior, schedule failures, replay request ordering and failed-evidence clearing. There were no uncaught page errors.

Additional checks from the browser confirmed HTTP 200 and correct content types for the page, browser module and all three JSON files. The page returns the configured CSP, nosniff, referrer-policy and permissions-policy headers. The public evidence contains 870 derived preseason matchups, no local paths, no raw team state and no internal nested data manifest. `/worker.mjs`, `/deploy_app.py`, `/model_artifact.json`, `/.git/config` and an unknown path all returned HTTP 404.

Verification limitation: a default Python `urllib` request to the public homepage received HTTP 403 in this environment. The isolated browser and its direct public requests succeeded; this result does not establish access for every automated HTTP client or network. Browser checks used an existing Chromium executable rather than downloading a new browser version.

The public URL was handed to Brain and Independent Review & Audit for the five fresh reviews. Independent review gates are separate from these implementation checks and are **not claimed complete** here.

## Round-one remediation and manual archive

The initial verification above describes the first release. The independent reviews subsequently found additional triggers; their preserved findings and remediation are recorded in `history/reviews/AUDIT_FIXES_R1.md`. Do not read initial passing QA as an exhaustive correctness claim.

The supported export now also includes `public_contract.mjs`, `/api/forecasts.json` and `/api/publications.json`. Model evidence includes filtered descriptive diagnostics and the same forecast archive. Raw MLB source responses remain private. The original historical models/results are unchanged.

`capture_forecasts.py` manually records one selected date into append-only game, forecast and outcome ledgers. The first actual batch contains five recorded estimates among eight April 1 games; three TBD starts are unissued. Eligible future unrecorded games are explicitly model previews excluded from prospective scoring. Cancelled/postponed/suspended games have neither current estimates nor previews. A started/completed game can show only a labeled recorded pregame archive entry.

After a successful supported static deployment, `verify_publication.cjs` verifies the public asset hashes and security headers against the exact export and appends a real verification receipt. It requires an existing Playwright/browser installation and the actual source commit, deployment ID and publisher version; it installs nothing. No provider publication timestamp is invented. A receipt's verification time bounds when public availability was observed. Subsequent exports publish sanitized receipts and show a matching archive's verified availability; local recording alone is not claimed public issuance.

Recovery uses the receipt's source commit, not retraining: export that exact commit to an isolated temporary checkout, run its static builder, and compare all public file hashes to the receipt before using its supported static publisher. Keep the earlier ledger and receipt records intact. This was exercised for `46584c3106be0fdd44232abd68119922a89a71c4`: all 12 files matched the tested candidate byte for byte. Account identifiers and authentication details remain outside these records.

The remediated release's first real public-availability receipt was recorded at `2026-11-12T18:54:53.229Z` for deployment `8d9de8a0-1726-45f9-8ad1-589707cf403a`, after all 11 public asset hashes and security headers matched. The exact audit-trigger suite also passed against the live URL. The receipt is append-only and preserves source, publisher version, model/ledger identities and public hashes; `published_at` remains null because exact provider publication time was not observed. Subsequent static exports expose sanitized receipts at `/api/publications.json` and show the latest receipt matching the current archive/model.

The receipt-bearing publication was independently verified at `2026-11-12T18:57:14.641Z`; that real receipt is also preserved. The small `/api/reset-research.json` addition is sanitized experimental evidence only. Its raw initial team state and hypothetical initialization vectors are excluded; it does not supply forecasts or replace the recorded preseason model. The complete current export contains 13 files, including `_headers` and the experimental evidence file.

Final checkpoint: source `829e7be8c9bf7ddedfccae2c61250ada7e22fc7b`, deployment `4e4e52e3-8799-435f-8439-77d9d82303a9`, real verification `2026-11-12T19:01:25.323Z`. All 12 publicly served asset hashes and deployed security headers matched; the complete 13-file export was reproduced from that committed source without retraining. Both live browser suites passed. The latest full-release receipt is retained append-only; the public receipt history already establishes prior verified availability of the same unchanged forecast archive. Further runtime work is not implicitly part of this checked release.
