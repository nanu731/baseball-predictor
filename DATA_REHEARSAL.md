# R2 isolated manual-operation rehearsal

Run on 2026-11-12. **All January 2027 games, clocks, model coefficients and
publication receipts in this rehearsal are explicitly synthetic.** Tests write
only temporary directories. No real source request, live deployment, original
artifact change or insertion into the actual forecast/outcome ledgers occurs.

## Executed operator sequence

`test_capture_shadow.ShadowTests.test_isolated_multi_date_rehearsal_with_retry_correction_and_publication_handoff`
executes the real manual collector functions with injected source bytes and a
clearly simulated clock:

1. Archive an explicitly zero-game January 1 witness, observed January 2.
2. Capture January 2 at 12:00. One known-start game receives paired T1/P0
   records; a second game has a TBD start and remains unissued.
3. Inject a source timeout at 12:01. The guard reports unavailable and leaves
   forecast bytes unchanged. Retry at 12:02 adds no duplicate record.
4. Move the first game's start from 17:00 to 19:00 at 13:00. Append its revised
   forecast while preserving the original record as an unchanged byte prefix.
5. Simulate publication handoff at 13:05, binding each revised event/artifact to
   a fixture public-asset hash through the actual membership helper.
6. Announce the second game's 17:00 start at 16:30, after its T−60 deadline.
   T1 appends nothing. Separately captured P0 previews cannot become timely
   prospective records merely because they precede first pitch.
7. Observe both finals January 3 at 10:00. Append two outcomes without rewriting
   forecasts. Observe a score correction at 10:30: append a third outcome event,
   retaining the original scores and winner in history.
8. Simulate another publication handoff at 11:00 after unrelated ledger changes.
   The first revised forecast retains its original 13:05 verification time;
   newly represented records receive only the later verification time.
9. Run the read-only expected-game builder and prospective evaluator at 12:00.
   Both completed games remain in the independently witnessed denominator, one
   game has a timely verified T1/P0 pair, and the corrected outcome is selected
   by its new event ID. Full-season coverage remains explicitly unknown.
10. Attempt January 4 issuance without a January 3 witness. The command refuses
    issuance and preserves all forecast bytes.

This is a source-to-collector-to-publication-membership-to-evaluator integration
exercise. Publication is **simulated handoff**, not a browser/network deployment
verification. Implementation owns the actual deployment/receipt workflow.
The fixture's one-of-two paired coverage is an assertion about machinery,
not evidence of real model quality or prospective coverage.

## Boundary and recovery evidence

- Positive-count empty, omitted-result, duplicate-count and malformed-day
  responses fail before append; an explicit genuine zero remains usable.
- Starts in an unrelated year and malformed TBD placeholders fail. Valid
  overnight UTC starts and updated official-date reschedules continue to pass.
- Missing/future-observed day evidence and changed raw hashes cannot supply
  state. Suspended/resumed games remain excluded; postponed identities may
  complete once. Deadline and TBD refusals remain explicit.
- A read-only `validate_shadow_archive(root)` now verifies each actual T1 event
  against its committed artifact, raw schedule, saved state, original witness
  IDs/ledger prefix, recomputed probability and simultaneous P0 reference.
  Later witness appends/corrections do not invalidate an earlier legitimate
  record. Validation does not modify files. A rehashed probability mutation
  fails the independent arithmetic/identity check.

## Actual archive remains separate

The real P0 archive still has five forecasts, eight observations and zero
outcomes. The real T1 ledger is empty, with no processed 2027 date. The actual
manifest covers the observed April 1 schedule's eight game IDs, has no complete
2027 result date, and explicitly claims selected dates only. It cannot supply
real-season scores, a measured reliability claim or a complete-season denominator.

The existing scikit-learn import initially delayed model-dependent tests; a
diagnostic import completed and the checks then ran without installing or
changing dependencies. No unattended scheduling, future data, model refit or
new source was added. Real 2027 reliability and performance require future
eligible operation and remain unverified.

Verification: 56 checks passed across `test_capture_forecasts`,
`test_capture_shadow`, `test_expected_schedule`, `test_fetch_data`, `test_reset`
and `test_evaluate_prospective`. The actual archive validator returned zero
validated T1 forecasts; the actual manifest retained eight expected games on
one observed date and no complete result dates. Checksums confirmed all 15
protected original source/data/model/result/P0-archive files were unchanged,
and the real T1 ledger remained empty.
