# Nonempty daily-forecast rebuild failure

Discovered 2026-11-13 UTC during the requested full-transaction rehearsal. The earlier partial benchmarks exported inside a Git checkout; they did not exercise this failure in an immutable extracted source tree.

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

## Required repair and acceptance

Use the existing immutable source/history context for the shared artifact loader, with a full immutable commit and exact byte/provenance verification. Preserve normal capture behavior and reject incomplete or invalid context, missing history and altered artifact bytes. Do not insert a fake `.git` directory, bypass validation or make the benchmark return constant success.

Data owns the minimal loader repair and regressions, including a genuinely nonempty archived-source build. Implementation owns the unchanged full-transaction harness. The repair changes a lock-bound runtime file; before production use, create a pre-2027 superseding lock with its own actual public receipt and preserved prior lineage. Keep both models, training artifacts, numerical policy, cohort, cutoff and original integrity anchor unchanged. The appended decision is in [the existing revision decision](../../CORRECTION_DISCOVERY_DECISION.md).

Status at this initial record: repair and full-transaction rerun pending. This document awards no grade and does not claim the live fix is deployed.
