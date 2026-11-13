# Nonempty daily-forecast rebuild failure

Discovered 2026-11-13 UTC during the requested full-transaction rehearsal. The earlier partial benchmarks exported inside a Git checkout; they did not exercise this failure in an immutable extracted source tree.

This record describes the dated repair and publications below. See
[release notes](releases.md) for subsequent changes.

## Reproduced failure

The one-day synthetic fixture `/private/tmp/mlb-transaction-smoke-002` was prepared from source `dbb41e9f6c064fa01c902ddff5f9497c5e7cfa4e`, with 15 base games, actual frozen model scoring and 910 internally validated prior-date witnesses. Fixture construction reached the real `operate.build_source` → Node `rebuildExport` → extracted Python `build_static` path.

With nonempty T1 records, `build_static.public_shadow` calls `capture_shadow.validate_shadow_archive`, which calls `capture_forecasts.load_artifact(root)`. That loader executes `git log` and `git show` in the extracted source directory. It ignores the externally supplied immutable history/source context; extraction deliberately contains no `.git` directory. The actual result was:

```text
fatal: not a git repository (or any of the parent directories): .git
capture_shadow.py:246: p0, p0_identity = load_artifact(root)
capture_forecasts.py:123: git log ... cwd=root
subprocess.CalledProcessError ... exit status 128
```

The complete failed preparation log remains at `/private/tmp/mlb-transaction-smoke-002-transaction-support/preparation.log`. This is a genuine correctness defect in the prospective nonempty publication path, not an observed production outage: the actual public archive still has zero T1 forecasts. No synthetic row or receipt was published.

## Implemented validation

The shared artifact loader uses the immutable source/history context, verifies a
full immutable commit and exact artifact bytes, and preserves normal capture
behavior. Incomplete or invalid context, missing history and altered bytes are
rejected. Extracted source trees do not need a fabricated `.git` directory or a
validation bypass.

A nonempty archived-source regression exercises the loader; the full-transaction
harness exercises extraction, publication and recovery with the real validators.
The repaired runtime was bound into a pre-2027 superseding lock with its own
public verification receipt and preserved lineage. Model artifacts, numerical
policy, cohort, cutoff and original integrity anchor were unchanged. Current
[publication and recovery rules](operations.md#durable-publication-sequence) and
[evaluation policy](evaluation.md#prospective-2027-endpoint) describe the contract.

Status at this initial record: repair and full-transaction rerun pending. This initial entry did not establish deployment; subsequent publication evidence is recorded below.

## Completed repair and actual publication

The shared-loader repair was committed as `71a3762e85714443b5b78876a203f797ebf31f96`. It honors the paired external-history/source context, verifies a full immutable commit and exact artifact bytes, and retains the artifact's original commit identity. Focused regressions cover incomplete context, altered bytes, a newer repository HEAD and a real nonempty immutable export without `.git`. The witness-validation optimization at `2147956` additionally removes repeated ledger parsing while retaining source/timing/state/probability checks and rejecting persistent mid-call ledger changes.

The final candidate passed 164 Python tests and all five Node test files. The [complete hosted rehearsal](transaction-results.md#optimized-candidate--completed-hosted-repeat) passed recovery plus ordinary publication in 369.267 seconds before external services, with all six immutable builds and real validators. Its synthetic records were never published. The [capacity report](capacity.md) retains explicit slower-network shortfalls and future-coverage limits.

Actual [publish run 43369982458](https://github.com/nanu731/baseball-predictor/actions/runs/43369982458), job `131703237004`, succeeded on operations candidate `3857013` using `mode=publish`, with benchmark and collection disabled. The live immutable source is **`7f153f1d99a694fdb1459db28dc2e1079b6c24ce`**; intent commit `c8b0d02` records that source rather than being the exported source itself. The actual receipt was committed in `0d663b8`; postreceipt state is `3e9952821b64c0545bf2c8b45b9117eef17fcb82`.

- Receipt verified at `2026-11-13T05:08:57.624Z`, SHA-256 `b3ba53a440cf6115b2f4e6a97e6cd644c4e624b1fd14bb5a0d10f092e1ca4829`.
- Deployment `67170cea-aefb-4177-9e08-f0028af640d3`; version `cdb07814-fbca-4863-b3e8-a5d0d7d09fba`.
- Actual public lock SHA-256 `ff633439db6872f6032008114fcac7ffd56ef8cd20397bea5112f8cf919c7404`, binding runtime source `2147956e5ddc8ae825ebbe73ef1e9622f10141d2`.
- Twelve actual receipts remain, with the original eleven preserved byte-for-byte. The unpublished draft `095d...` remains only in Git history; the actual lineage is `ff6334 → 713d26 → 59fadc`.

At `05:11:38.457Z`, the project operator independently fetched the root page and all 18 public assets and verified their exact receipt hashes and required security/cache headers. Local `load_lock` passes with the new receipt and original integrity anchor `59fadc23...` / `2026-11-13T01:24:39.545Z`. All 26 bound files match the operational source. Only the actual journal, receipt and derived reconciliation/evaluation records were synchronized back to the review branch; no forecast, outcome or source ledger changed. The live archive still has five P0 records, zero T1 records and zero outcomes, so successful publication does not establish an actual 2027 T1 lifecycle or new predictive performance.

## Final public status synchronization

Audit identified that the first `ff6334` publication necessarily predated its own receipt: its public evaluation still reported `lock_publication_unverified`. One follow-up normal publication included the now-recorded first receipt, with no runtime/model/lock change or collection. [Run 43370774829](https://github.com/nanu731/baseball-predictor/actions/runs/43370774829), job `131705752272`, succeeded.

**Final live source: `e26950ec9aff4059cb439e63a0710c67527ce82e`.** Receipt `68a442e9abb6d493a35295144095e7899bff483264edadcf622774031c22fafe` was verified at `2026-11-13T05:16:14.007Z`, with deployment `ca42ad78-53a9-40d9-a61c-89a099304dd9` and version `c20b7136-9454-4673-a980-4c60fe105a52`. Final operations HEAD is `4d73f7560ddfaa7492a34157814077dca9598499`; its thirteenth receipt preserves the preceding twelve byte-for-byte. Both genuine `ff6334` receipts and the original integrity anchor remain intact.

At `05:17:57.503Z`, the project operator independently verified all 18 public assets plus the root page against that final receipt and checked the public evaluation: `insufficient_evidence`, `awaiting_fixed_cutoff`, `promotion: false`, no unresolved policy decisions. Synchronization commit `5e20099` contains only the four actual operational-record updates. The first publication above remains valid history; this follow-up records the publicly displayed status for that source.
