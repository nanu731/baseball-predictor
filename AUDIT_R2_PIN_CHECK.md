# Round 2 pre-scoring pin check

Checked November 12, 2026. **Scored review has not started.** The five new reviewers remain prepared with their independently fixed rubrics. No scores or prior grades were supplied to them.

Requested integrated runtime pin: `ee3cadea764c35810976ac37e5437c7b368e7d49`. Subsequent approved documentation-only correction: `6b3634d`, which changes only `RESET_MODEL_REPORT.md`; use that correction in the final review snapshot. It does not affect the export discrepancies below.

## Observed mismatch

An isolated `git archive` of `ee3cade` was rebuilt with its own `build_static.py`, to `/tmp/mlb-audit-r2-public-ee3cade`. The live page was read in an isolated browser context at https://mlbpredictions.happybuddha1008.workers.dev/ . A navigation timeout did not prevent subsequent actual page access and successful same-origin HTTP reads.

Nine of twelve public asset hashes match the fresh pinned export. These three do not:

| Public file | Pinned fresh export SHA-256 | Observed live SHA-256 |
| --- | --- | --- |
| api/model.json | 7bb33e4627e475e691b280bc7210161ce78b9f0a71c5e7727e2f6c81f426e4ed | b12bbc2a0d68c09e8901e965a1937a39bfb3ba6571e2966e8d6e3e2856551241 |
| api/publications.json | e7384c7ab44bef366cb1cdca5983030f60147c69106b36cb9289f2e2a489c03e | 15a183d1d1c3aea17ff24a9522186354b6c076221f5d3d5b16e4cb39af2934af |
| api/reset-research.json | f3ce6e207a2423804c67fb6555c68072089e2c23535f53a542f5762687298c96 | a45faf3dd002553a8e866e7741bb55984917553636358b9872b75a5469e6ed75 |

The current live page correctly reports eight games, five recorded preseason estimates, three unrecorded previews, and unavailable daily forecasts. The discrepancy is not a newly discovered model-performance failure.

## Identified causes

1. The live publication array contains **two** receipts, for source commits `46584c3` and `1ee4107`. The pinned source export contains **three**, adding the verified receipt for `829e7be` recorded in `1b6d16a` after that publication.
2. The live T1 summary's `source_sha256.reset_artifact.json` is `bdbdd91ec1aa167df6b93d0aca8c723ef043289b98467e9558137fa0912c160f`. The pinned source artifact hash is `512c833749c342782c636d98021bd78af0c55af179d50a6ea4f4ba716278d8e4`. The relevant artifact diff since `829e7be` changes only runtime hash/revision metadata for repeated-exclusion handling, not coefficients, features or predictions.
3. `api/model.json` embeds both the receipt array and experimental research object, so these differences propagate into its hash.

## Required owner action before launch

App & Integration/Implementation should publish one explicitly frozen export incorporating the final intended source and metadata, then provide its source commit and independently observed public hashes. Preserve earlier receipts; do not rewrite them or claim an exact publication time from a verification timestamp.

Avoid endlessly changing the target by appending a new receipt to an artifact and then requiring that same just-published artifact to contain its own receipt. The publication record may attest a preceding release with its scope stated honestly. Freeze the contents intended for this review, and record any verification-only follow-up separately from those contents.

Audit will recheck the twelve public hashes against that export, include the corrected runtime documentation in its snapshot, and only then launch all five scored reviews against the same evidence. No audit-requested implementation or publication changes were made here. First-round reports remain preserved; no second-round grade or acceptance is implied.

## Resolution before scoring

Implementation subsequently published exact source `6b3634d20bf3323414bbeb09cbb90322ef88c709`, deployment `503f619a-66a1-4daf-ab13-f63687f845cf`. Audit independently archived that exact source, rebuilt it, and verified all twelve live public hashes matched, including the three formerly mismatched files. HTTP responses were 200; CSP, nosniff and referrer-policy headers were present. Later receipt/manifest documentation is separate evidence, not a replacement review pin. The mismatch is resolved. Scored review began only after this check; see `AUDIT_RELEASE_R2.md`.
