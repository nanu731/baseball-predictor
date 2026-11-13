# Prospective checkpoint integration contract

The approved [machine-readable policy](../prospective_endpoint_policy.json)
implements the [prospective evaluation contract](evaluation.md#prospective-2027-endpoint).
The original real protocol lock was publicly
verified at `2026-11-13T01:24:39.545Z`, with SHA-256
`59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`.
Its retained receipt binds release `8fd6e22ee511ccc098391390c739c24acbf6c6ab`;
see [recorded operations evidence](operations-evidence.md). No actual primary checkpoint exists yet.
Later runtime changes require a new complete lock and timely receipt; the
original publication does not attest changed working-tree bytes.

## Operator

Call `prospective_endpoint.finalize_checkpoint(root)` on or after
`2027-10-04T00:00:00Z`. No timestamp argument or selectable evidence commit is
accepted. Before cutoff it returns insufficient evidence without creating files.
An existing checkpoint is returned unchanged; the bootstrap is not rerun.

Persist **`cache/prospective/primary_checkpoint.json`** in the private operational
Git repository before publishing a report. This is the only additional durable
checkpoint path. `cache/prospective/checkpoint.lock` is a local serialization
mutex, not evidence. No raw checkpoint is copied into the public export.

The input snapshot is the latest retained first-parent Git commit whose
committer timestamp is at or before the fixed cutoff. This binds what was
durably retained by cutoff, rather than uncommitted local observations or a
later corrected working tree. The writer's trusted clock and append-only private
Git history remain operational assumptions. The commit time is a local retained
commit timestamp, not independent evidence of when GitHub accepted a push;
no external durability timestamp is invented. No caller may select a more
favorable earlier commit.

All inputs must already be retained in that commit: source/runtime/lock files,
forecast/outcome/observation/publication ledgers, complete-date witnesses and raw
schedule/state caches. Retain `season_calendar_witnesses.jsonl` and
`cache/season_calendar/<sha256>.json` in the private state snapshot.
The checkpoint records the evidence commit and every archived file hash;
the raw evidence is reconstructable with `git archive <evidence_commit>`.
Retain that commit's history. No separate tarball needs to be persisted.

After finalization, run the normal evaluation/report step. It reads the archived
assessment, reports later outcome/schedule/calendar corrections as audit differences, and can withdraw
review eligibility on later integrity discoveries. It never reruns primary
statistics. A changed/corrupt checkpoint fails identity validation. If input
integrity fails before a checkpoint can be built, the operation fails closed;
retrying must still use the identical cutoff-selected historical commit.

## Public lock and release verifier

`validate_lock_content(root, content, as_of)` validates a proposed lock without
requiring a receipt. It returns the raw lock dictionary. Bytes must equal
`capture_forecasts.encoded(lock) + b"\n"`. The lock is a hash-identified event
with kind `prospective_lock`, schema 1, `recorded_at`, full `source_commit`,
`files_sha256`, exact approved `policy` object, and
`regular_season_end: "2027-09-26"`. Documentation-layout 2 locks bind the current
runtime and guides through `prospective_endpoint.REQUIRED_LOCK_FILES_V2` and
retain original protocol identities in `frozen_protocol_documents_sha256`.
Legacy locks are checked against their own committed sources. Required committed
and current bytes must match. Git lookups support `MLB_HISTORY_REPOSITORY` for extracted release trees.
Initial-state data are embedded in the bound reset artifact.

Serve the **exact committed bytes** of root `prospective_lock.json` at
`/api/prospective-lock.json`. A real publication receipt must bind route/hash,
immutable release commit containing those bytes, and deployment identity, with
`recorded_at <= verified_at < 2027-01-01T00:00:00Z`.
`load_lock(root, as_of)` returns `{lock, receipt, integrity_anchor, lineage}`,
separating the current receipt from the original integrity-window anchor.
Missing or changed proof fails closed. Subsequent releases may keep
serving identical already-verified lock bytes after the deadline; they do not
reset the original lock time. A new/revised lock needs new proof before the
same deadline. Preserve earlier commits and receipts.

Create and publish the actual lock only after runtime integration is frozen.
Lock validation is not model promotion or permission to manufacture a receipt.
