# Single-call witness validation profile

Local read-only profile, November 12, 2026 (Eastern). This measures one unchanged `validate_shadow_archive` call, not a hosted transaction or a demonstrated optimization. No model, protocol, runtime, harness or production evidence changed.

## Reproduction identity

- Fixture: `/private/tmp/mlb-transaction-season-002-transaction-support/fresh-clone`, 2,438 shadow forecasts and 5,533 witnesses. Committed state: `71e282e9f6250d2d86cd316d31db50414e27a804`; base project source: `d946475d8f9bcaba5f8a812d12558ba87f3c0dcb`.
- [Fixture manifest](/private/tmp/mlb-transaction-season-002-transaction-support/fresh-clone/SYNTHETIC_BENCHMARK.json) SHA-256: `2e8cb434b0fb8d28d152f3ca580717f0c979a29a74d8de3b5f9ac137fe6a798d`.
- Python: `3.13.9`, Anaconda, Clang 20.1.8; interpreter: `/Users/narayanlekhi/Documents/GitHub/baseball-predictor/.venv/bin/python`.
- Profiled code SHA-256: `capture_shadow.py` — `954b30df902948abe250e1ff020e6fae38ddff88feb0b173bf2006b6ddd750d6`; `capture_forecasts.py` — `5e8d44b011b30f2cc471c02c84fafd78dbbef1db7b15d891c21aace6b3e60ee0`; `train_reset.py` — `3115913406391ebae2cfdd699d6c843277862c37efd6680ea6567788e690cc09`.
- [Raw profile JSON](/private/tmp/mlb-shadow-single-profile.json) SHA-256: `44632555db8ee5ef20066abb8ea8fe4ab9a7fb48f92470d4c55d6f75f8d84c81`.

## Method and result

A fresh Python process imported the fixture's unchanged modules using the existing synthetic clock/transport preload. Observational wrappers used `time.perf_counter()` around `capture_shadow.read_ledger`, `verified_state`, `complete_day_batch` and `digest`, forwarding their original arguments and return values. The entire validation call was separately timed, including its normal remaining imports. Only witness-ledger versus other-ledger reads were distinguished. The five forecast, observation, outcome and witness-ledger hashes matched before and after. Output was written outside the fixture.

| Category | Calls | Seconds |
| --- | ---: | ---: |
| Whole validation | 1 | 41.0703 |
| Witness-ledger read, JSON parse and canonical event validation | 171 | 17.8963 |
| State reconstruction, inclusive | 170 | 38.0087 |
| Selected source batch reconstruction | 28,901 | 1.3807 |
| Source/state digests | 94,021 | 0.1406 |
| Other ledger read | 1 | 0.1466 |

Categories overlap and must not be summed. Witness reads account for **43.6%** of the observed call; selected-source batch rebuilding accounts for **3.4%**. Remaining reconstruction time was not partitioned into copying, advancement, timestamps and I/O. There is no measured speedup, hosted extrapolation or concurrent memory result in this profile.

## Smallest supported change

The archive validator already reads and validates witness rows before constructing its prefix map. Reuse those rows only within that invocation through a private reconstruction helper. Keep the public `verified_state` signature and fresh ledger validation for normal issuance/direct callers. Retain every selected-source byte/hash, event, cutoff, coverage, saved-state, prefix and numerical check and the existing state-group key. No global cache or sharing across independent builds is supported by this evidence. Additional source caches are not justified as the first repair.

Targeted checks should establish one checked witness read for multiple archive state groups, a fresh read on the next invocation, rejection of changed/invalid/duplicate/incomplete witness evidence, preserved different-cutoff and selection behavior, later raw-source corruption rejection, unchanged issuance behavior and byte-identical immutable exports for the same source snapshot. Root owns assignment, unpublished lock revision and any subsequent bounded profile or hosted measurement.
