# Frozen second-round publication

Review source is **`6b3634d20bf3323414bbeb09cbb90322ef88c709`**. The later verification record and manifest are separate from that immutable source pin. Do not replace the pin with the latest documentation/receipt commit when rebuilding the reviewed release.

## Mismatch explained before publication

Independent isolated rebuilds of the previous served source `829e7be` and requested review source `6b3634d` confirmed exactly three changed public files:

- `/api/publications.json`: the reviewed source contains three historical receipts; the earlier site contained two.
- `/api/reset-research.json`: only the source hash of `reset_artifact.json` changes from `bdbdd91ec1aa167df6b93d0aca8c723ef043289b98467e9558137fa0912c160f` to `512c833749c342782c636d98021bd78af0c55af179d50a6ea4f4ba716278d8e4`, reflecting the already committed runtime guards.
- `/api/model.json`: embeds those same receipt-array and research-hash differences.

All other exported files were byte-identical. This was metadata drift, not a model-parameter or prediction difference. No source edits, retraining, new features or forecast issuance were required to reconcile it.

## Executed release and verification

The exact archived review checkout's existing static-only publisher deployed to https://mlbpredictions.happybuddha1008.workers.dev with deployment ID **`503f619a-66a1-4daf-ab13-f63687f845cf`**. It uploaded only those three changed metadata assets. No Worker script, paid function or new dependency was introduced.

At **`2026-11-12T20:27:52.763Z`**, the existing browser-based publication verifier matched **all 12 public asset SHA-256 values** to that exact frozen export and checked the deployed security headers. The formerly mismatched hashes now equal Audit’s expected values:

| Public path | Verified SHA-256 |
| --- | --- |
| `/api/model.json` | `7bb33e4627e475e691b280bc7210161ce78b9f0a71c5e7727e2f6c81f426e4ed` |
| `/api/publications.json` | `e7384c7ab44bef366cb1cdca5983030f60147c69106b36cb9289f2e2a489c03e` |
| `/api/reset-research.json` | `f3ce6e207a2423804c67fb6555c68072089e2c23535f53a542f5762687298c96` |

`R2_RELEASE_MANIFEST.json` contains the full observed public manifest, deployment, source identity, publisher version, model/ledger identities and actual verification timestamp. The new actual receipt was appended locally to `publication_receipts.jsonl` **without another publication**. Exact provider publication time remains null; verification bounds observed public availability. The served source intentionally retains its three earlier receipts, avoiding a circular moving review target.

The primary recorded archive and model previews retain their existing scope. T1 remains experimental, unpromoted and without real forecast records; the guarded manual integration is available in the review source. This establishes a consistent release for independent review, not a passing score or completed review gate.
