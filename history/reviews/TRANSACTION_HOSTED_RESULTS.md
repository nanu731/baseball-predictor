# Full transaction hosted evidence

This record preserves complete-run results and unsuccessful attempts separately. Synthetic fixture receipts and dates never count as real 2027 forecasts or public availability. Runtime and the unchanged primary model/evaluation require their own evidence.

## Superseded fixture-audit run

[Run 43365351195](https://github.com/nanu731/baseball-predictor/actions/runs/43365351195), job `131688344452`, executed source `d946475d8f9bcaba5f8a812d12558ba87f3c0dcb` on `ubuntu-24.04`, Python 3.13, with existing pinned dependencies. The repository was independently confirmed private. This separate benchmark workflow has read-only repository permissions, does not receive deployment secrets and cannot publish fixture data.

Setup, six harness tests, and preparation all succeeded. The reviewer then demonstrated that the seed-history audit could accept a modified probability if surrounding body hashes were updated while the event identity stayed unchanged. The Brain deliberately cancelled the run during measurement so it could be repeated with the strengthened audit. This is **not** a measured runtime timeout, a completed transaction result, or proof that the original generated fixture values were wrong.

The provider log records:

- Job start: `2026-11-13T04:24:49.6845538Z`.
- Full preparation step start: `04:25:06.2301584Z`.
- Measurement step start: `04:27:31.4956393Z`.
- Cancellation: `04:28:20.7407148Z`.

Thus observed setup/check work before preparation was 16.546 seconds; full preparation took 145.265 seconds. This includes the real interrupted operator prefix, rather than only the earlier population helper's timer. The roughly 214-second cancelled job consumes four rounded Linux minutes in the accounting scenario, despite supplying no completed transaction timing.

Decoded log retained at `/private/tmp/mlb-hosted-43365351195.log`, SHA-256 `0317c91d09560c9d8aeec7288030f85be957dfb4c572ace990f2dd67c9ed03e1`. The original provider run is retained too.

Commit `ef95ba6cf761b3dddd84c36de0d4d8bf2f3f028a` adds canonical event validation and complete record comparison against immutable private ledgers, including nested paired P0 records. Seven focused test methods pass, including changed probabilities, recomputed event IDs and altered nested pairs. The original reviewer is checking this repair before a new hosted run. No production runtime or protocol change resulted from this fixture-only correction.

## Completed full-season result

Pending the corrected exact-pin hosted run. No season-sized hosted duration or acceptance is claimed at this stage.
