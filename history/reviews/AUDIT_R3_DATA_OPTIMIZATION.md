# R3 data review — focused optimization acceptance

Reviewed 2026-11-13 UTC. **Optimization accepted within the inspected scope.** This continuation does not rescore or replace the original review or the earlier acceptance addendum. The original **81/100**, rubric, report, and outstanding 2027-evidence limitations remain unchanged.

## Exact scope and pins

- MAIN: `fdbae0082ba5befb8760bdc10be79260ce8be7a2`, `/private/tmp/mlb-audit-r3-optimized-main`.
- OPERATIONS: `03d603687e02e4c8f88acc9bccc82d5611c33b09`, `/private/tmp/mlb-audit-r3-optimized-ops`.
- Prior accepted implementation: MAIN `8c0629b422073ccd6710d3d8627b8c6bad443b1e` and OPERATIONS `a6092fffa5024cd90b7e8d34271036e877b4330e`.

I verified both new candidate HEADs and reviewed the focused diff in `capture_shadow.py` and `test_capture_shadow.py` against the prior MAIN pin. Those two files are byte-identical in the new MAIN and OPERATIONS candidates. Candidates remain unpublished and automation paused according to the coordinating task context; this review did not change either state.

| Item | Disposition |
|---|---|
| Incremental witness-prefix hashing | **Accepted** |
| Strict per-call verified-state reuse | **Accepted** |
| Integrity/timing/source checks retained around reuse | **Accepted within tested stable-archive scope** |
| Combined release readiness, benchmark, and revised publication/lock evidence | **Pending separate review and release steps; not certified here** |

## Why the optimization preserves the checks

`capture_shadow.py:247-252` computes each canonical witness-ledger prefix digest once, incrementally, and records each unique witness ID's position. `read_ledger` still verifies witness event hashes and rejects duplicate event IDs before this index is built. For a prefix of length N, requiring every used witness's position to be no greater than N is equivalent to the previous used-ID subset check against that prefix. Unknown prefix hashes still fail. The serialized bytes used for hashing remain `encoded(witness) + b"\n"`.

`capture_shadow.py:253` initializes `states` inside `validate_shadow_archive`, so no state is retained on a module, artifact, process-wide cache, or later invocation. The key at `capture_shadow.py:278` contains the exact official date, exact issuance timestamp string, and **ordered** tuple of witness IDs. A different cutoff, date, witness selection, or witness order cannot borrow a cached entry under this key. A first occurrence still calls the original `verified_state` routine, which rebuilds complete prior-day state from verified raw source bytes and checks observation timing.

The returned state is read by scoring and comparison, not updated by the validator. Per-record checks still execute around any reused state: model/artifact identity; schedule raw bytes and digest; source URL; exact game fields; issuance/deadline and input chronology; saved state bytes and hash; processed-through date and ordered witness list; actual prefix membership; recomputed T1 probability; and paired P0 identity/probability. Reusing the reconstruction does not mean accepting a later record's own state file, probability, or source fields without checking them.

The inspected callers include the static exporter and existing shadow-export checks. A validation call has one root, artifact, initial state, and witness view. This is intentionally a per-call optimization of an archived input set, not permission to reuse state across mutable live collections.

## Executed focused and adversarial checks

Executed in the pinned MAIN tree with the existing approved environment:

```text
/Users/narayanlekhi/Documents/GitHub/baseball-predictor/.venv/bin/python -m unittest test_capture_shadow -q
9 tests passed
```

The new tests verify one reconstruction for two identical state keys, a separate reconstruction for a later issuance time, rejection of a different saved state and missing witnesses, fresh-call detection of changed raw witness bytes, rejection of an unknown prefix hash, and rejection of a real shorter prefix that omits a used witness. The existing tests continue to cover lifecycle changes, source corrections, incomplete-day refusal, future observations, resumption exclusions, and issuance deadlines.

I independently ran an additional assertion script using the existing synthetic fixtures, with all mutations confined to temporary fixture directories. It created two forecast rows sharing two prior-day witnesses, then rehashed forged forecast events so the negative cases reached the substantive validation rather than stopping merely at the event-hash boundary:

| Check | Observed result |
|---|---|
| Two identical state keys in one call | Two records accepted, `verified_state` called once. |
| Immediate second validation call | Two records accepted, reconstruction count increased to two; no cross-call reuse. |
| Second record's witness IDs reversed | Rejected: state or coverage witness mismatch. |
| Second record repeats a witness ID | Rejected: witness identities do not match complete prior-date coverage. |
| Second record changes its source URL | Rejected: schedule identity mismatch. |
| Second record changes its probability to 0.99 | Rejected: probability/identity mismatch after the earlier valid record. |
| Second record moves issuance before witness observation, with matching recorded/input-cutoff/lead-time and paired-event edits | Rejected: witness observed after actual issuance cutoff. It could not inherit the first record's later-cutoff state. |
| Raw witness bytes changed after previous successful validation calls | Next call rejected the archived checksum mismatch. |

The exact MAIN/OPERATIONS validator and test bytes matched, and `git status --short` in MAIN remained empty. No runtime or test source was edited by this reviewer. These are synthetic adversarial checks, not new forecasts, corrections, or 2027 observations.

## Findings, ownership, and limits

No new actionable defect was found in the focused optimization. Its implementation acceptance does not establish that the entire release is correct or that the performance target has been met. The original unknown-franchise and correction-discovery acceptance conclusions remain as documented in `/private/tmp/AUDIT_R3_DATA_ACCEPTANCE.md`; this addendum changes neither their scope nor the original grade.

The coordinating/root review owns both-pin full-suite execution. The model reviewer owns the changed lock lineage, and the release reviewer owns hosted benchmarking. I did not duplicate those checks or use the in-progress hosted run `43355381293` as a performance result. Genuine publication proof for the revised candidate and any required release checks remain outstanding from this review's perspective.

No new library/API claim was needed for this focused code review, so no new documentation-research result is claimed. I did not run a concurrent mid-call filesystem mutation race; the accepted optimization assumes the existing stable archived-input validation context. It does not provide a transactional filesystem snapshot for arbitrary concurrent writers. It also does not guarantee exhaustive correction discovery or future season availability.

Skipped full-suite duplication, expensive benchmarking, publication, and lock-lineage reassessment. Residual risks remain the separate release gates and unobserved 2027 operation; no numerical grade changed.
