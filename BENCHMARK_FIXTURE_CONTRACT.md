# Isolated season benchmark

Interface for the optional manual hosted check:

```
python benchmark_season.py prepare "$RUNNER_TEMP/mlb-season-fixture" --days 160
python benchmark_season.py measure "$RUNNER_TEMP/mlb-season-fixture" --seconds 420
```

Preparation creates a new local Git fixture, 2,400 synthetic games plus eight start-time revisions, both real frozen models' forecasts, the complete January-to-September prior-date witness prefix, outcomes and simulated record-membership receipts. It never publishes, pushes, fits, contacts MLB, or writes production records. Only clocks and cached HTTP input are substituted; archive, evaluator, exporter and JavaScript contract validation run unchanged. Receipts simulate membership and do not prove a real deployment or immutable source rebuild.

Measurement saves `benchmark_report.json` and `benchmark_STAGE.log` inside the fixture. It records preparation time, per-stage wall time and peak process RSS, ledger bytes and exported bytes. Stage failures/timeouts retain a pending publication intent, save the partial report, print the failing log and exit nonzero. Run once per newly prepared fixture: capture appends a real additional synthetic day of 15 games.

The transaction measures capture, evaluator and export, including subprocess startup; export runs the unchanged real archive validator and reports the nonempty validated count. Standalone `worker --stage validate` is available for diagnosis but is excluded from hosted measurement to avoid validating the archive twice. The configured-attempt projection excludes installation, checkout/push, network fetch, actual publication and checkpoint bootstrap. Local timings are not hosted-runner timings or a guarantee of free-tier usage. Root owns hosted execution and protocol-lock revision; this fixture excludes the production lock and does not test a final checkpoint.

Initial checks: 18 collector/isolated empty-export tests pass, and all 12 frozen file fingerprints were unchanged. A corrected one-date smoke passed real capture/evaluation/export and the Node public contract. Real validation also rejected a forecast whose probability was altered and event hash recomputed.

The first full-season diagnostic at `/private/tmp/mlb-r3-season-2400` prepared 2,400 games plus eight revisions, then captured another 15 games: preparation 30.83s, capture 0.94s, evaluator 2.35s, **real validation passed all 2,423 forecasts in 322.41s at 302,776,320 bytes peak RSS**. These initial worker timings exclude subprocess startup; current measurement separately reports worker compute and parent wall time. The initial duplicated export remains subject to its overall diagnostic budget. An export-only measurement is still required before claiming transaction runtime.

The evaluator stage calls `evaluate_root`, not `operate.evaluate_current`: the operator's extra reconciliation Git snapshot/archive work is excluded. Simulated receipts use the actual `/api/t1-forecasts.json` path and explicit synthetic markers in the private fixture.

The initial diagnostic run is bounded at 420 seconds and predates removal of duplicated validation; its total duration must not be described as actual transaction duration. Code inspection shows `validate_shadow_archive` reconstructs the complete prior-date state separately for each forecast; this is a suspected bottleneck, not an optimization result. No runtime optimization has been applied.

The initial diagnostic exited nonzero at 420.01s, retaining its pending intent. Validation passed; the duplicate export had only 91.26s remaining and timed out. This is not evidence of a 420s export failure. Actual reports, including that unsuccessful run and the corrected three-stage smoke, are preserved in `benchmark_r3_local.json`. A copied, marked fixture at `/private/tmp/mlb-r3-export-2423` is now measuring export alone with its own 420s budget; the original diagnostic evidence is unchanged.
