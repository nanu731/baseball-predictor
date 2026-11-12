# Second-round pinned release evidence

Audit date: November 12, 2026. This records identity and executed checks, not reviewer grades or acceptance.

- **Review source:** `6b3634d20bf3323414bbeb09cbb90322ef88c709`.
- **Live URL:** https://mlbpredictions.happybuddha1008.workers.dev/ .
- **Reported provider deployment:** `503f619a-66a1-4daf-ab13-f63687f845cf`.
- **Implementation's actual verification timestamp:** `2026-11-12T20:27:52.763Z`; publication time remains unknown (`published_at:null`). Verification provides an availability upper bound, not an invented exact publication timestamp.
- **Audit's source snapshot:** `/tmp/mlb-audit-r2-6b3634d`, from immutable `git archive`.
- **Audit's fresh public export:** `/tmp/mlb-audit-r2-public-6b3634d`.
- **Separate release evidence:** `R2_RELEASE_MANIFEST.json` and `R2_PUBLICATION_RECONCILIATION.md`. These later records do not replace the reviewed source or retroactively enter the already-published receipt history.

## Independent live comparison

After the documented metadata reconciliation, audit fetched all twelve public assets in an isolated browser. Every response returned HTTP 200 and matched the independently rebuilt export byte-for-byte. The HTML response supplied the declared CSP, `X-Content-Type-Options: nosniff`, and `Referrer-Policy: strict-origin-when-cross-origin`.

| Public path | SHA-256 |
| --- | --- |
| /404.html | 0dcf1a5fe8a4491bebab1c1d0b126cec536c3669c3330c35ca37fac5b90bd40b |
| /app.mjs | f2016f2b83278886313c1ac0095b11a83cf758cc5592ad2a31944c28f2715569 |
| /index.html | 39793cb2f7a9ffc5d9c876c23bb9cdf4aa16b14d0a62c368e5ac9e596683385f |
| /public_contract.mjs | 27cf72442a830314a9c25c8278b1b9cac9886ee0c87bbec93ef3ca65575c77e7 |
| /static_schedule.mjs | 03b5c93486b2060dcc60bdfc18cc054c60680c57549933988bd86c70044a4bbd |
| /styles.css | f0f67b30fc10975eb13085874d0bf5b45044bd61e8ef75833cd5007df83b7889 |
| /api/forecasts.json | 72cd7958f7c69da5eb60771aed59c974d16640cfb09fe7ddaccddd877085d101 |
| /api/model.json | 7bb33e4627e475e691b280bc7210161ce78b9f0a71c5e7727e2f6c81f426e4ed |
| /api/publications.json | e7384c7ab44bef366cb1cdca5983030f60147c69106b36cb9289f2e2a489c03e |
| /api/replay-daily.json | 201440e23552bd6cc862c4bb0a5ad0c861aa47f0383f0f51bb59b9256ba2c00e |
| /api/replay-preseason.json | 4d268a3af7d2f39eeed7215bd989f0173a6920a6cc2f611ab115260107a69c3a |
| /api/reset-research.json | f3ce6e207a2423804c67fb6555c68072089e2c23535f53a542f5762687298c96 |

## Audit-executed tests and observed record scope

In the isolated pinned snapshot, the approved existing Python environment ran `python -m unittest discover -p 'test_*.py' -v`: **56 tests passed**. All four JavaScript test scripts passed: `test_app.mjs`, `test_static_schedule.mjs`, `test_public_contract.mjs`, and `test_audit_schedule.mjs`. Passing these implementation tests is supporting evidence, not a substitute for the independent reviewers' adversarial checks.

The source contains five actual manual P0 forecast records, eight game observations, no settled real outcomes, and an empty actual T1 forecast ledger. T1's actual status is `not_ready`, `processed_through_date:null`, zero recorded shadow forecasts, and `publication_verified:false`. The attempted 2027 date is beyond the actual issuance horizon. Synthetic tests demonstrate guarded mechanics; they do not become actual 2027 forecasts or outcomes.

## Independence and review limits

Five new reviewers retain their separately defined rubrics in `AUDIT_REVIEWER_PREPARATION_R2.md`. They receive this exact source and live URL, with later release-manifest evidence distinguished. No prior grades, desired score, or other reviewers' findings are supplied. They are instructed to assess the whole requested objective and to keep historical original evidence, reused-year research, actual P0 issuance, and unissued T1 initialization separate.

No code, models, forecasts or production assets were changed by audit. The provider account/deployment metadata is supplied release evidence; audit independently verifies publicly served bytes and headers, not private billing settings. Present checks cannot establish future 2027 performance, actual T1 issuance, future outcome settlement or unattended service reliability.
