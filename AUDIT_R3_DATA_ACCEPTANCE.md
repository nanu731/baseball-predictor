# R3 data review — focused acceptance addendum

Reviewed 2026-11-13 UTC. This is a focused acceptance check for original findings F2 and F3, not a new full review or a rescore. The original rubric, **81/100** score, report, and broader verdict remain unchanged.

## Exact reviewed candidates

- MAIN: `8c0629b422073ccd6710d3d8627b8c6bad443b1e`, inspected and tested at `/private/tmp/mlb-audit-r3-fixes-main`.
- OPERATIONS: `a6092fffa5024cd90b7e8d34271036e877b4330e`, inspected at `/private/tmp/mlb-audit-r3-fixes-ops`.
- Original reviewed/live release: `d76716fca7a7b529d4f44561808c2213d3090875`; this addendum does not replace its publication evidence.

Both candidate HEADs were verified against these pins. The focused collector, training validator, operator, reconciliation tests, correction decision, and proposed lock are byte-identical across the two candidate trees. The candidates are unpublished and automation is paused according to the coordinating task context; I did not change deployment or automation state.

## Finding disposition

| Original finding | Disposition | Scope of acceptance |
|---|---|---|
| F2: unknown historical franchise accepted | **Accepted** | Fixed at ingestion and the shared training boundary; controlled negative tests and actual retained-data byte equivalence passed. |
| F3: older completed dates never revisited | **Implementation accepted; release acceptance pending** | Bounded rotation, correction handling, reconciliation, and retained-history safeguards satisfy the original implementation checks. The revised lock still needs its own actual publication receipt before the protocol deadline. No operational or season-performance evidence is inferred from tests. |

F1, the unobserved 2027 objective, and F4, historical timing reconstruction, were outside this focused remediation scope and remain unchanged.

## F2 — acceptance evidence

`fetch_data.py:55-59` now applies only the approved OAK→ATH alias and rejects any result outside the shared immutable 30-franchise set. The parser uses canonical membership and distinctness before accepting a game (`fetch_data.py:128-133`), while its original source game ID remains intact. `train_model.py:71-78` independently rejects noncanonical franchises before feature-state creation. Requiring canonical IDs at that downstream boundary is appropriate because normalization belongs in the collector; it prevents bypassing ingestion with a hand-built malformed frame.

The controlled tests reject `ZZZ` on either side for historical and preseason collection, reject OAK-versus-ATH as one franchise playing itself, and retain the existing positive OAK mapping/raw-game-ID test. Model tests reject unknown IDs, unnormalized OAK, empty and whitespace variants without mutating the supplied frame.

I also reparsed all eleven retained historical archives using the candidate collector, checking each raw archive against its manifest SHA-256. Result: **25,193 raw games, 25,157 retained, exactly 30 canonical franchises**. Serializing the new parser's sorted output with the existing CSV format produced a **byte-for-byte identical** historical CSV:

`09fe76e3b2b5112e521e67e80c9b6198bef97dad9262c49f9441796b957e10e2`

This is stronger than relying only on the new negative fixture. A scoped Git comparison against the original release showed no change to the frozen artifact, prediction, metric, forecast-ledger, outcome-ledger, or numerical-policy files queried. No training or evaluation rerun was needed to fix this boundary.

Owner follow-through: Data & Live Feeds and Modeling. No further F2 implementation work identified by this check; publication remains part of the combined release process.

## F3 — acceptance evidence and remaining publication gate

I read `CORRECTION_DISCOVERY_DECISION.md` in the pinned candidate. It records Council approval of an operational policy with a seven-historical-date cap, existing run/runtime/spending bounds, immutable original forecasts, the existing fixed cutoff, and an explicit pre-2027 lock supersession. I assessed the implementation against that decision. I did not independently rerun or inspect the Council's individual deliberations, and its approval alone is not implementation evidence.

`operate.py:132-157` now selects yesterday when eligible, one oldest-attempted missing/incomplete date, and fills remaining capacity from all eligible dates ordered by genuine witness/attempt time and official date. This includes older already-complete dates. Never-attempted dates are prioritized, selections are distinct and capped at seven, and failures update attempt order without inventing successful observations. The collector journals an intent before fetching and a result afterward; durable restart history uses the retained journal.

The actual executed `test_operate` checks included:

- Deterministic selection, priority overlap, explicit zero-game/missing coverage, no more than seven selected dates, and season-end bounds.
- An evolving synthetic season with missed runs, a permanently failing date, and a season-end extension; failures do not monopolize rotation and future dates are not certified.
- An older January 1 score correction selected through the new rotation, collected through the existing capture path, and applied to subsequent reconstructed state. The previously issued T1 ledger remains byte-for-byte unchanged, including its original issuance time. This is a controlled fixture, not an observed real correction.
- Failed/incomplete refreshes cannot acquire a new success timestamp; a genuine repeated complete zero-game response can. Late observations or absent/late push acknowledgment cannot satisfy reconciliation. Final reconciliation asks for the final calendar attestation.

The final reconciliation implementation (`operate.py:229-334`) rebuilds witnesses from retained raw responses, reports last success separately from attempts/failures, uses the September 20–October 4 window, and checks the fixed-cutoff snapshot against the evidence whose successful push was acknowledged. Its output expressly sets `exhaustive_correction_discovery` to false. Later unacknowledged or incomplete evidence cannot be hidden by selecting an older clean snapshot.

I executed both tests in **`test_reconciliation.py`**, which exercise real temporary Git histories and the actual `write_reconciliation` function:

1. `test_clean_acknowledged_capture_remains_complete`: the report selects the retained acknowledgment commit, identifies its actual source commit, and recognizes complete matching evidence.
2. `test_later_unacknowledged_incomplete_capture_is_not_hidden`: a later retained incomplete capture is selected, the older acknowledgment no longer certifies durability, the report is incomplete/outstanding, and the earlier success time is preserved rather than refreshed.

These tests create synthetic dates and acknowledgments in local temporary repositories, with a mocked calendar. They validate history/selection mechanics; they do not prove that a real remote push or a future season reconciliation has happened.

The runbook now assigns the bounded correction process and explains its remaining discovery limit (`OPERATIONS_RUNBOOK.md:75-90`). It retains the $0/no-extra-scheduled-run design. I did not independently establish full-season runtime or quota sufficiency; the separate technical reviewer owns the benchmark.

### Publication remains pending

The proposed lock content passed `validate_lock_content` against the pinned MAIN tree. It explicitly supersedes original lock hash `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a` from original source `d76716fca7a7b529d4f44561808c2213d3090875`, rather than silently replacing its evidence.

The seven `LockSupersessionTests` passed, covering preserved original integrity anchors, required distinct timely receipt, missing/invalid prior evidence, silent anchor reset, and unauthorized model changes. Calling `load_lock` on the actual candidate correctly failed with:

> No pre-2027 receipt binds these exact committed lock bytes

Therefore F3's code/process remedy is accepted, but its release/protocol acceptance is **pending** an actual verification receipt for the revised bytes satisfying `recorded_at <= verified_at < 2027-01-01T00:00:00Z`. Preserve the original lock, receipt, and integrity-window anchor. The old live receipt cannot certify this candidate. No backdating or automatic model promotion follows from this addendum.

Owner follow-through: Operations/publication owner, with independent release verification. The existing unproven-season limitation remains even after successful publication.

## Exact checks executed

In the pinned MAIN checkout, using the existing approved Python environment:

```text
/Users/narayanlekhi/Documents/GitHub/baseball-predictor/.venv/bin/python -m unittest test_fetch_data test_model test_operate test_reconciliation -q
44 tests passed

/Users/narayanlekhi/Documents/GitHub/baseball-predictor/.venv/bin/python -m unittest test_prospective_endpoint.LockSupersessionTests -q
7 tests passed
```

Also executed the read-only eleven-archive reparse/CSV equality assertion, candidate cross-tree byte comparisons, frozen-file Git comparison, and proposed-lock validation/missing-receipt check described above. `git status --short` in MAIN remained empty. The local bare-Git rejection printed by the operator suite is its expected conflict safeguard test, not a production push failure.

No new API/library behavior was needed for this code-focused acceptance check, so no new library research was claimed. Primary-source research and the source-availability caveats from the original review remain applicable. No additional controlled-data evidence file was supplied or inferred; acceptance uses the actual fixtures and retained raw archives inspected.

## Limits and new defects

No new actionable defect was found within this focused F2/F3 inspection. This is not an assertion that the complete candidate has no other defects. I did not duplicate hosted benchmark run `43353544112`, run expensive full-season benchmarking, retrain, publish, install dependencies, edit runtime files, or create future baseball evidence. The original report and score were not edited.

Skipped full-release and runtime/quota reassessment; those remain separate gates. Residual risks are undiscovered corrections after a date's last poll, an unpublished revised lock, and wholly unobserved 2027 service/performance.
