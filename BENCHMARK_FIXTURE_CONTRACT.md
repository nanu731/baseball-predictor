# Isolated season benchmark

Interface for the optional manual hosted check:

```
python benchmark_season.py prepare "$RUNNER_TEMP/mlb-season-fixture" --days 160
python benchmark_season.py measure "$RUNNER_TEMP/mlb-season-fixture" --seconds 420
```

Preparation creates a new local Git fixture, 2,400 synthetic games plus eight start-time revisions, both real frozen models' forecasts, the complete January-to-September prior-date witness prefix, outcomes and simulated record-membership receipts. It never publishes, pushes, fits, contacts MLB, or writes production records. Only clocks and cached HTTP input are substituted; archive, evaluator, exporter and JavaScript contract validation run unchanged. Receipts simulate membership and do not prove a real deployment or immutable source rebuild.

Measurement saves `benchmark_report.json` and `benchmark_STAGE.log` inside the fixture. It records preparation time, per-stage wall time and peak process RSS, ledger bytes and exported bytes. Stage failures/timeouts retain a pending publication intent, save the partial report, print the failing log and exit nonzero. Run once per newly prepared fixture: capture appends a real additional synthetic day of 15 games.

The transaction projection adds capture, evaluator and export time; standalone validation is a diagnostic duplicate. The configured-attempt projection excludes installation, checkout/push, network fetch, actual publication and checkpoint bootstrap. Local timings are not hosted-runner timings or a guarantee of free-tier usage. Root owns hosted execution and protocol-lock revision; this fixture excludes the production lock and does not test a final checkpoint.

Initial checks: five isolated empty-export tests pass. A corrected one-date smoke passed real capture/evaluation/validation/export and the Node public contract. Full-season measurement is running at `/private/tmp/mlb-r3-season-2400`: preparation30.83s, capture0.94s, evaluator2.35s, full validation still pending. Do not infer full-season acceptance from the smoke result.

The evaluator stage calls `evaluate_root`, not `operate.evaluate_current`: the operator's extra reconciliation Git snapshot/archive work is excluded. Simulated receipts use the actual `/api/t1-forecasts.json` path and explicit synthetic markers in the private fixture.
