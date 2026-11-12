# First-round release evidence

Audit date: November 12, 2026. This records the release under review, not reviewer scores or acceptance.

- Source: `571b91990b21d470beecc41612c95c9c75799210`.
- Live URL: https://mlbpredictions.happybuddha1008.workers.dev/ .
- Isolated source snapshot: `/tmp/mlb-audit-r1-571b919`, exported with `git archive`.
- Independently rebuilt public files: `/tmp/mlb-audit-r1-public-571b919`, generated with that snapshot's `build_static.py`.
- Reviewer rubrics: `AUDIT_REVIEWER_PREPARATION_R1.md`, committed before release inspection.
- Reviewers: `/root/review_baseball_r1`, `/root/review_statistics_r1`, `/root/review_ml_r1`, `/root/review_data_r1`, `/root/review_release_r1`. Three reviews run first, followed by the remaining two, without sharing findings/scores.

## Observed live identity

An isolated browser loaded the public site and displayed eight actual scheduled games for April 1, 2027. The page labeled its probabilities as preseason estimates based on 2026 team totals, explicitly excluded roster/pitcher/lineup/2027-result adjustments, and stated daily forecasts were unavailable.

All seven following HTTP responses returned 200. Their SHA-256 values exactly matched files independently rebuilt from the pinned source:

| Public path | SHA-256 |
| --- | --- |
| /index.html | da00de5bc9e851973e1eb0ccdccc878973f63176941d55bf6bb4836a900f3216 |
| /styles.css | f0f67b30fc10975eb13085874d0bf5b45044bd61e8ef75833cd5007df83b7889 |
| /app.mjs | 76e27ba81c30a136c4f9b9248f0b14d331be0fe2dfc8a7ac9daf8eb80d62f7a6 |
| /static_schedule.mjs | 7c5af69c1437287959fc781fa7801e8a88be5a33e751878a9638a8a640754b85 |
| /api/model.json | 6eeac43883f900839a9efe8865aabd8ccddaddd42ce5ec909613d822821a080f |
| /api/replay-daily.json | 201440e23552bd6cc862c4bb0a5ad0c861aa47f0383f0f51bb59b9256ba2c00e |
| /api/replay-preseason.json | 4d268a3af7d2f39eeed7215bd989f0173a6920a6cc2f611ab115260107a69c3a |

The web text-retrieval tool could not open the URL; actual browser access and same-origin asset requests succeeded. This is a tool limitation, not evidence of a website outage.

## Audit-executed checks

In the isolated source snapshot, the existing approved Python environment ran `python -m unittest test_model test_preseason test_fetch_data test_build_static -v`: **25 tests passed**. `node --test test_app.mjs test_static_schedule.mjs`: **both test scripts passed**. These are implementation checks independently executed by audit, not substitutes for reviewers' adversarial inspection.

Prior audit arithmetic checks reproduced both 2,426-game held-out result sets and every saved test-time probability from preserved evaluated coefficients; see `AUDIT_READINESS.md` for that earlier evidence and its limitations. No model selection, retraining, deployment or implementation edits were performed by audit.

Audit also rebuilt both historical feature tables from the retained source data using the pinned feature builders, without fitting models or overwriting artifacts. Daily CSV integrity was checked by `load_data`; the preseason totals CSV matched its manifest checksum. All 2,426 held-out game identities, outcomes and feature vectors in each track matched their archived replay rows (absolute feature tolerance 1e-12). This verifies reproducibility of the existing builders, not an independent proof that every feature definition is appropriate or perfectly timestamped.

## Limits

This verification establishes source/public-asset agreement and observed initial operation. It does not establish uptime history, future schedule-service availability, meaningful 2027 predictive superiority, complete missing-data handling, or completion of the user's review gates. The provider's deployment identifier and account state were not independently queried by audit. Reviewer reports and scores will be retained separately.
