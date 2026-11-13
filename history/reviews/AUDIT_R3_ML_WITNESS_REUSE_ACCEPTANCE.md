# R3 ML — targeted witness-reuse acceptance

**Accepted locally on the immutable candidate: the per-invocation witness reuse preserves the inspected validation semantics, passes independent focused/adversarial checks and has relevant measured local benefit. The combined lock content is valid but unpublished. Final publication, operational release acceptance and any regrade remain pending.**

This is the same retained ML reviewer, not a fresh/blinded review. Original scores and earlier reports remain intact. No score is assigned or changed here. No other reviewers' reports or scores were read.

## Exact source and scope

- Optimization source: `2147956e5ddc8ae825ebbe73ef1e9622f10141d2`.
- Prior runtime used for differential comparison: `a4bd6ed75dc323362933106d01b0523e348cf17e`.
- Earlier accepted loader source: `71a3762e85714443b5b78876a203f797ebf31f96`.
- Combined lock commit: `f75df5309fd762c011f9d7276479ea0349872a39`.
- Combined lock SHA-256: `ff633439db6872f6032008114fcac7ffd56ef8cd20397bea5112f8cf919c7404`.
- Combined lock records `2026-11-13T04:53:44.807448+00:00` and binds source `2147956...`.
- Testing used the isolated detached checkout `/private/tmp/ml-r3-loader-acceptance`, first at the optimization commit and then at the lock commit. Approved existing Python environment; no dependency installation.

This is targeted source/semantic/lock acceptance. It is not a new full-model review, full-transaction benchmark or inspection of current live publication. The user's repository was read-only; test fixtures remained local and synthetic.

## Diff and semantic inspection

The optimization commit changes `capture_shadow.py` by 18 lines, adds focused tests in `test_capture_shadow.py`, and makes the immutable-export regression copy the candidate shadow runtime as well as the corrected P0 loader.

`verified_state` retains its public signature and always performs a fresh `read_ledger`. Its prior body is moved into private `_state_from_validated_witnesses`; the helper iterates supplied rows. The archive validator alone supplies its own already parsed/identity-validated rows within that invocation. There is no global, persistent or cross-call cache.

I independently compared Python syntax trees: after removing the helper docstring and normalizing the single loop-input change, the reconstruction body is identical to the prior pinned implementation. This supports the source inspection: raw payload hash/source checks, batch reconstruction, time eligibility, complete-day coverage, initial-state copying and state advancement remain unchanged. The existing state key retains official date, issuance time and ordered witness IDs. Per-row saved state, prefix membership, probabilities and paired P0 identities remain checked outside state reuse.

The candidate reads raw witness bytes before parsing and compares raw bytes before successful return. It parses/identity-validates the ledger once but performs three raw reads, including the two consistency guards. This detects persistent mid-call ledger changes without imposing a new canonical on-disk serialization requirement. It is not an atomic defense against an adversarial writer that changes and restores bytes between reads. Immutable publication extraction and existing single-writer assumptions remain the relevant scope; the patch does not claim a broader concurrency redesign.

## Independently executed regression evidence

Executed on the optimization commit:

`python -m unittest test_capture_shadow test_shadow_export test_capture_forecasts -v`

**31 tests passed in 6.060 seconds.** This is my independently executed count, separate from the owner's reported 38 focused checks and the root's broader suite. I did not claim the latter as locally executed.

Observed passing coverage includes:

- One archive invocation parses witness rows once across distinct state keys; public `verified_state` reads again independently.
- A subsequent archive/public call rejects changed ledger contents; a later call also rejects selected raw-source tampering.
- Persistent append or same-length witness tampering during reconstruction is detected before success.
- Unknown prefix or a prefix missing a selected witness is rejected.
- Shared-state rows retain state/coverage/probability validation; missing dates, future observations, unsettled results, deadline failures and suspended-game treatment remain guarded.
- Existing immutable P0 lineage regression still proves source-pinned history after repository HEAD advances and rejects invalid context/tampered artifact bytes.
- Real Git extraction without `.git` successfully exports 16 valid synthetic T1 records with correct paired P0 artifact lineage. The test runs actual archive/build validation with synthetic clocks and cached inputs; it does not mock the loader or reconstructing validator.
- Empty-archive/system-Python behavior and rejection of a nonempty archive attempting the empty shortcut remain covered.

Expected negative-case Git errors and tar-extraction deprecation warnings appeared; the suite completed successfully. The warning is from fixture setup, not evidence of a changed probability path.

### Additional independent differential/adversarial probe

I loaded the old `a4bd6ed...` shadow module in memory and compared it with the candidate on a small local fixture containing a nonzero prior-game state, an issued forecast, a later source-backed correction and a rescheduled second issuance. Model/artifact loading used explicit fixture identities; state reconstruction and archive checks ran normally.

Results:

- Exact old/new state and used-witness equality at both issuance cutoffs; the later corrected state differed from the earlier one as intended.
- Identical old/new successful archive validation result; input files unchanged by either validation.
- Noncanonical JSON whitespace serialization remained accepted by both versions, with matching result.
- Removing the trailing ledger newline was rejected by both.
- Tampering a selected raw-source file after a successful call was rejected by both on the next call.

An initial version of this supplemental fixture accidentally reused the same game ID for the prior completed game and future scheduled game. The existing seen-game guard prevented issuance and the setup assertion failed. I corrected only the temporary fixture to use distinct game IDs, then completed the comparison above. This was a fixture error, not a candidate defect; no production source was modified.

This small probe is not a full exported-byte differential benchmark. Exact reconstruction-body comparison, fixture state/result parity, protected numerical byte identity and the actual nonempty immutable build provide the targeted semantic evidence here.

## Protected numerical evidence

Compared all 26 previously published lock-bound paths against scored source `0a328338f565166ab34c21e3aab5183605750002`. Exactly three differ:

1. `capture_forecasts.py` — previously accepted immutable history loader repair.
2. `capture_shadow.py` — this local witness-row reuse and consistency guard.
3. `CORRECTION_DISCOVERY_DECISION.md` — appended bounded repair/reuse decisions.

The other 23 bound paths are byte-identical, including all training/scoring code, both deployed model artifacts, primary endpoint/policy, evaluator, robustness, eligibility, publication membership, operator/workflow and publication verifier. The loader itself is identical to the previously accepted `71a376...` implementation.

Fifteen additional protected evidence files are byte-identical to the scored release: original model/preseason plans and selections; original model artifact and metrics; original held-out CSV/JSON/preseason replay; and precision plan, report, JSON, script and test. No retraining, changed input feature, preprocessing, clipping, coefficient, numerical endpoint, cohort, cutoff or repeated primary test is introduced. Full refits and a repeated precision study were therefore unnecessary.

## Profile evidence and its limits

I independently read the owner-generated before/after artifacts:

- `/private/tmp/mlb-shadow-single-profile.json`
- `/private/tmp/mlb-shadow-single-profile-after.json`

They report the same 2,438-forecast validation result. Total local validation time falls from **41.0703 to 22.2902 seconds**, a reduction of **18.7801 seconds**. Canonical ledger reads fall from 171 / 17.8963 seconds to 1 / 0.1328 seconds. Both record 170 state reconstructions, 28,901 selected-source batch checks and 94,021 digest calls. The after artifact includes the raw consistency guard, reports unchanged input hashes and lists five input SHA-256 values.

I verified that the after-profile's candidate code hash matches `capture_shadow.py` at the exact optimization commit, and that its result and preserved-work counts match the before artifact. I did not execute these profiles, inspect their timing wrappers or independently rehash the scale fixture. The baseline artifact provides an unchanged-input assertion rather than the five per-file hashes, so the exact same-fixture claim remains owner execution evidence. Overlapping timing categories must not be summed.

This is relevant evidence that the intended duplicated work was reduced without dropping the reported source-validation workload. It supports local optimization acceptance alongside independent semantic tests. It does not establish a hosted full-transaction speedup, real-network headroom, available free allowance or season-long reliability. No duplicate scale profile or benchmark was run here.

## Combined lock: independently valid content, publication pending

At `2026-11-13T04:55:42.609595+00:00`, I recomputed the combined lock hash, verified all 26 bound hashes against committed source `2147956...` and local bound bytes, then invoked the real chain/content/publication validators.

`validate_lock_content` passed. `_lock_chain` returned exactly:

| Lock | Qualifying receipt in inspected evidence |
|---|---|
| New `ff633439...` | None — unpublished |
| Published `713d260e...` | `2026-11-13T03:06:28.998Z` |
| Original `59fadc23...` | `2026-11-13T01:24:39.545Z` |

`load_lock` raised the expected `LockNotPublished`. The immediate parent is the actual published `713d...` from `0a328...`; the original `59f...` receipt remains the integrity anchor. Unpublished `095d...` is retained historical draft evidence, not a published ancestor. The exact bound decision at source `2147956...` includes the profile rationale, private per-invocation boundary and explicit preservation of the unpublished draft; I did not follow its links to other reports.

Thus content/lineage acceptance is independently established. Public availability of these new bytes is not established by this check.

## Disposition

- **Accepted locally:** exact reuse implementation; public-wrapper freshness; targeted temporal/provenance/state checks; nonempty immutable export; protected model/primary identity; combined lock content and preserved lineage.
- **Pending final release acceptance:** a genuine receipt for the combined lock/final release before the fixed deadline; independent final source/export/live hash matching and real `load_lock` success with the original anchor unchanged. No record rewriting, backdating or synthetic publication is permissible.
- **Broader operation evidence remains separate:** root's full-suite/Node results and the owner's transaction checks must be reported with actual pin and scope. The local speedup is not substituted for hosted or real-network measurements.
- **No regrade or activation:** final published candidate is still required for the requested regrade. Actual 2027 effectiveness, coverage, uncertainty and free operation remain future-evidence limits under the original rubric.

I found no concrete new correctness blocker in the inspected reuse candidate. Existing $0/no-paid-fallback controls and honest insufficient/unavailable reporting remain required. No new source/library API claim, outside research, other chat contact or additional agent was used.
