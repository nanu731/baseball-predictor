# Retained release review — immutable P0 loader defect

Reviewed **2026-11-13 04:09:15 UTC**. Same retained R3 release reviewer; own findings only. No score is assigned or revised here. Original 86, subsequent 91 and all earlier reports remain historical records. The new defect changes the operational recommendation below; retaining an old score is not a claim that this defect was already included in it.

## Confirmed finding — P1 functional blocker for nonempty T1 publication

The supplied preparation log, `/private/tmp/mlb-transaction-smoke-002-transaction-support/preparation.log`, shows actual `operate.build_source` calling `publication_verification.cjs.rebuildExport`, extracting source and running `build_static.py`. The export reaches `public_shadow` → `validate_shadow_archive` → `capture_forecasts.load_artifact`, then fails with:

`fatal: not a git repository (or any of the parent directories): .git`

The failed Git command is `git log -1 --format=%H -- preseason_artifact.json`, with the extracted snapshot as its working directory. This is not an observed timeout, provider outage or validator performance problem.

I independently inspected the log and the assessed immutable source `0a328338f565166ab34c21e3aab5183605750002` at `/private/tmp/mlb-audit-r3-followup`. I also compared files with the failing `seed-build` snapshot: **`capture_forecasts.py`, `capture_shadow.py`, `build_static.py` and `publication_verification.cjs` are byte-identical**. The seed snapshot has **16 T1 rows and no `.git`**. Thus this is a defect in the released production path, not merely different harness code. I did not rerun or mutate the fixture.

Exact causal locations in the assessed source:

- `capture_forecasts.py:120–128`: `load_artifact` reads local artifact bytes, then runs both history commands with `cwd=root`; it ignores the immutable build's history repository and source commit.
- `capture_shadow.py:240–246`: an empty T1 ledger returns after validating the shadow artifact; nonempty T1 calls the broken P0 loader. This explains why real zero-T1 exports passed.
- `publication_verification.cjs:16–27`: the intended immutable export runs from a Git archive and explicitly supplies `MLB_HISTORY_REPOSITORY` and `MLB_SOURCE_COMMIT`. The extracted source should not require its own Git directory.
- `capture_shadow.py:138–164`: the shadow artifact's existing loader already supports the separate immutable-history context and preserves the artifact's historical commit identity.

The previous three-export benchmark used an existing fixture checkout. It demonstrated real validation speed there, but did not exercise this extraction context. The new full-transaction smoke exposed exactly why that omitted wrapper mattered. Earlier successful empty-T1 exports and complete test suites remain genuine observations, but do not establish correctness of this nonempty branch.

**Operational implication:** the current published zero-T1 research display is not shown to be corrupt, and the export fails closed rather than minting a successful receipt. However, once genuine T1 records exist, this path cannot finish its immutable build. Repeated retries cannot repair the deterministic loader error. This is now a concrete correctness blocker to resuming the affected collection/publication path, beyond the previous missing runtime evidence. My earlier qualified “may resume” advice is therefore superseded for this defect: keep the affected automation paused until the targeted fix and real nonempty immutable regression are accepted. This is advice only; I changed no activation setting.

Owner: data owner for the minimal shared loader change and regression; technical/operations owner for lock/publication governance and full-transaction validation.

## Acceptable minimal loader repair

Fix the shared P0 loader at the history boundary, preserving its existing artifact-byte and identity guarantees. No model adjustment, retraining, probability change, ledger rewriting or validator bypass is justified.

The implementation should satisfy these observable contracts:

1. In normal repository operation with no immutable overrides, preserve the existing behavior: the local preseason artifact must match committed bytes, and returned provenance remains the artifact's historical commit/path/hash.
2. In immutable export, require a coherent history-repository/source pair, reject partial or malformed configuration, resolve an actual full immutable commit, and read history from that repository. Never silently fall back to moving HEAD after an explicitly supplied source fails.
3. Compare the extracted local artifact to **the requested source commit's artifact bytes**, not merely some matching blob found elsewhere in history. Missing objects, wrong source, invalid source types or changed local bytes must fail visibly.
4. Return the artifact's last relevant committed identity **as of that pinned source**, consistent with existing issued P0/paired-P0 records. Do not replace `artifact_git_commit` with the overall export/source commit merely because its artifact bytes match; that would change provenance and invalidate earlier paired records. Scope the history lookup to the pin, so later repository HEAD changes do not affect reproduction.
5. Keep model status/season/probability validation and all downstream T1/P0 identity, witness, state, schedule and cutoff checks intact. No process-global “already validated” flag, synthetic empty-ledger workaround, copied `.git` directory or weakened immutable rebuild is an acceptable substitute.

Mirroring the established shadow-loader context contract is a reasonable small approach. A larger history abstraction is not required to repair this specific defect. Exact implementation and changed-file count must be reviewed rather than assumed from the proposal.

## Required regression and fixed-candidate evidence

The central regression must use **real Git and a real nonempty valid T1 archive**, export the candidate through the actual `rebuildExport`/`build_source` path into a directory without `.git`, and run the real Python export/validator subprocess. It must not mock `load_artifact`, Git lookup, archive validation or the build. A small valid archive is enough for this correctness test; the separately required season-scale harness addresses performance.

Minimum assertions:

- With the original loader bytes, the nonempty immutable case demonstrates the reported failure; with the repaired candidate it succeeds and retains the expected nonzero validated T1 count and paired-P0 identities. A prior captured red log may establish the first condition without repeatedly running an expensive fixture.
- Artifact digest, historical artifact commit, model outputs and forecast membership are unchanged between direct checked-out validation and the pinned extracted-source build; expected export hashes agree for equivalent source/state.
- Advance the history repository beyond the selected source, including a later artifact change. Rebuilding the earlier pin remains tied to that pin and its original artifact identity. Do not test only HEAD equal to the export source.
- Changed extracted P0 bytes, a wrong source whose artifact differs, nonexistent/non-commit source, partial overrides and malformed mutable source input fail. A source commit that legitimately contains identical artifact bytes is not inherently “wrong”; its full export identity is separately checked against the intended source.
- The ordinary no-override loader path still works and rejects uncommitted artifact changes. Empty-T1 behavior remains covered but cannot substitute for the nonempty test.
- The candidate's full applicable Python/JavaScript release checks pass, and the complete normal/recovery harness actually executes immutable reconstruction with nonempty data. Verify that the failure was fixed at its source rather than swallowed by the harness.

Retain exact source pin, fixture/test identity, command/runtime, logs and results. A local smoke establishes correctness in that environment, not hosted transaction time. Hosted full-transaction/recovery and monthly-envelope acceptance remain as specified in my Stage 1 report; this repair does not close them automatically.

## Lock governance: code-only supersession is acceptable in principle

`capture_forecasts.py` is a required lock-bound runtime file (`prospective_endpoint.py:18–26`). Changing it under the current lock must fail current-source validation (`:75–109`). Updating runtime while retaining the old current lock hash would be invalid even if the fix is small.

The existing mechanism supports a further code-only revision without discarding historical evidence:

- Each lock binds canonical content, an immutable source and current/historical file bytes.
- `_lock_chain` (`:131–174`) checks every prior published lock, its retained receipt, and the child's declared parent hash/source. It prevents omission of earlier public locks.
- Its unchanged set protects the model artifacts, original model plan, numerical policy/Council decision and robustness implementation. `load_lock` (`:183–197`) separates the current revision's actual receipt from the **oldest integrity anchor**.

For this revision, require the following:

1. Commit the exact minimal loader fix and its tests, and bind a truthful revision decision describing this nonempty immutable-export failure. The existing mechanism requires `CORRECTION_DISCOVERY_DECISION.md`; append the new rationale without erasing earlier rationale, or otherwise comply with the established mechanism. If its content changes, its bound hash also changes. Describe this honestly as one changed runtime file plus relevant test/decision/lock/evidence files, not literally one changed bound file if the decision bytes also changed.
2. Seal a new canonical lock against the committed fixed source, at the actual recording time. Its direct predecessor must be the **currently published** lock `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`, with a full committed source containing those exact old lock bytes (the reviewed published source `0a328338…` is such a source). Do not skip this intermediate lock and point directly to the original.
3. Retain all current and original lock/receipt objects in immutable history and the active receipt ledger. The current lock's actual first receipt remains `2026-11-13T03:06:28.998Z`; the original `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a` remains anchored at **`2026-11-13T01:24:39.545Z`**. No time is reset or backdated because this repair was discovered later.
4. Verify unchanged model artifacts, coefficients, preprocessing/training code as applicable, historical evaluated predictions, numerical policy, primary cohort/order/thresholds, cutoff and fixed-checkpoint semantics. Review the complete diff; “code-only” is a claim to verify, not an exception to protocol checks. The old lock mechanism must continue rejecting a hidden model/policy change or a missing earlier receipt.
5. Before actual publication, an otherwise valid new lock must remain explicitly **unpublished**; the previous lock's receipt cannot certify the new hash. The existing first-publication validation path may permit export without pretending the new lock is already public.
6. Publish only actual retained project evidence through the approved production process after candidate correctness checks; **never publish the synthetic regression/benchmark fixture**. Retain the actual new lock receipt and provider identity with its real verification time, append/persist it, and refresh derived state as the existing transaction requires.
7. Independently verify the final published source/export/asset/header chain, new lock hash, actual receipt and expected **three-lock lineage**. `load_lock` must choose the new revision's genuine receipt while preserving the original `59f…` integrity anchor. If further intermediate legitimate revisions occur, all of them must remain in the chain rather than forcing a three-item count.

Existing code can support this governance path without a statistical reset. It is not permission to change model selection, promotion criteria, evidence cutoff, or the historical integrity window. Actual publication and final regrade remain later steps; this note authorizes neither deployment nor a score increase.

## Checks performed, limitations and handoff

Performed read-only: inspected the supplied traceback, confirmed 16 archived T1 rows and absent `.git`, compared four failing runtime files byte-for-byte with the assessed release, traced P0/T1 loaders and immutable reconstruction, inspected lock source/receipt/supersession validation and existing test coverage. The immutable checkout remained clean. No dependency, fixture, source, Git state or deployment was modified; only this report was written.

I have not reviewed a completed fix, run its tests, accepted its new lock, timed its hosted transaction or seen a new publication receipt. Billing remains unverified by me because the authorized IAB was unavailable, as recorded separately. Earlier numeric exposures and retained-context limits remain unchanged; no other reviewer reports or scores were read.

Disposition: **defect confirmed; targeted loader repair and preserving lock supersession are appropriate; affected resumption is blocked pending their evidence; no regrade yet.**
