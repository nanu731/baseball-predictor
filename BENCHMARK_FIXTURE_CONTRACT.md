# Isolated season benchmark

Interface for the optional manual hosted check:

```
python benchmark_season.py prepare "$RUNNER_TEMP/mlb-season-fixture" --days 160
python benchmark_season.py measure "$RUNNER_TEMP/mlb-season-fixture" --seconds 420
```

Preparation creates a new local Git fixture, 2,400 synthetic games plus eight start-time revisions, both real frozen models' forecasts, the complete January-to-September prior-date witness prefix, outcomes and simulated record-membership receipts. It never publishes, pushes, fits, contacts MLB, or writes production records. Only clocks and cached HTTP input are substituted; archive, evaluator, exporter and JavaScript contract validation run unchanged. Receipts simulate membership and do not prove a real deployment or immutable source rebuild.

Measurement saves `benchmark_report.json` and `benchmark_STAGE.log` inside the fixture. It records preparation time, per-stage wall time and peak process RSS, ledger bytes and exported bytes. Stage failures/timeouts retain a pending publication intent, save the partial report, print the failing log and exit nonzero. Run once per newly prepared fixture: capture appends a real additional synthetic day of 15 games.

The transaction measures capture, evaluator and THREE export builds in separate processes and distinct output directories, including subprocess startup. Actual publication builds at intent, finish and immutable verification; this benchmark preserves that multiplicity using the same isolated fixture. Each build runs the real archive validator and reports its nonempty validated count. It does not imitate Git source extraction or a real deployment. Standalone `worker --stage validate` is diagnostic only. The configured-attempt projection excludes installation, checkout/push, network fetch, actual publication and checkpoint bootstrap. Local timings are not hosted-runner timings or a guarantee of free-tier usage. Root owns hosted execution and protocol-lock revision; this fixture excludes the production lock and does not test a final checkpoint.

Initial checks: 18 collector/isolated empty-export tests pass, and all 12 frozen file fingerprints were unchanged. A corrected one-date smoke passed real capture/evaluation/export and the Node public contract. Real validation also rejected a forecast whose probability was altered and event hash recomputed.

The first full-season diagnostic at `/private/tmp/mlb-r3-season-2400` prepared 2,400 games plus eight revisions, then captured another 15 games: preparation 30.83s, capture 0.94s, evaluator 2.35s, **real validation passed all 2,423 forecasts in 322.41s at 302,776,320 bytes peak RSS**. These initial worker timings exclude subprocess startup; current measurement separately reports worker compute and parent wall time.

The evaluator stage calls `evaluate_root`, not `operate.evaluate_current`: the operator's extra reconciliation Git snapshot/archive work is excluded. Simulated receipts use the actual `/api/t1-forecasts.json` path and explicit synthetic markers in the private fixture.

The initial diagnostic run is bounded at 420 seconds and predates removal of standalone diagnostic validation; its total duration must not be described as actual transaction duration. Code inspection shows `validate_shadow_archive` reconstructs the complete prior-date state separately for each forecast and repeatedly hashes growing witness prefixes. These baseline measurements precede optimization.

The initial diagnostic exited nonzero at 420.01s, retaining its pending intent. Validation passed; the duplicate export had only 91.26s remaining and timed out. This is not evidence of a 420s export failure. Actual reports, including that unsuccessful run and the corrected three-stage smoke, are preserved in `benchmark_r3_local.json`.

The export-only run in the copied, marked `/private/tmp/mlb-r3-export-2423` fixture **passed in 305.05s including subprocess startup** (303.65s worker compute), at 369,967,104 bytes peak RSS. It ran the real archive validator for 2,423 records and passed the real Node contract. Total exported bytes: 30,610,703; this is a sum across assets, not one homepage response. Original diagnostic evidence is unchanged. These are separate local stage samples, not a complete single-transaction hosted timing. Three builds at the measured worker cost would exceed 910s before other work, above the ten-minute job cap; this is an inference from the single-build measurement, not a measured complete transaction. Root authorized the smallest validation optimization while preserving independent builds and source checks. Root owns the hosted ten-minute job check and lock revision.

At final data verification, all 11 CSV/manifest, model and replay fingerprints still matched the pre-task snapshot. Root separately superseded the protocol lock; Data did not edit that file.

## Optimization and runtime freeze

The prefix-only candidate (`809b543`) passed all 2,423 records in 285.60s, peak RSS 325,320,704 bytes. This small first step was insufficient for three exports within the job budget. The next candidate (`f07bb9a`) also reuses state within one validation call, keyed by `(official_date, exact issued_at, ordered tuple(witness_ids))`. Every row still checks source schedule, saved state/hash, witness prefix, coverage, probability and paired identity. Callers provide one immutable export snapshot; no cache survives the validation call, so each independent export reconstructs and verifies its own state proof.

Runtime is frozen at `f07bb9a` pending a new failure. The full three-export measurement **passed in 80.17s** at `/private/tmp/mlb-r3-three-export-optimized`, log `/private/tmp/mlb-r3-optimized-measure.log`; no duplicate local run is needed. Source commit `f07bb9a64c9e03f6aaad05d11bda94e0ce1cb5a1`, 2,408 initial shadow records, 250 witnesses, preparation 29.21s. Capture added 15 records before the three separate export processes. Parent stage wall times: capture1.74s, evaluator2.70s, exports26.44s/26.83s/22.43s. Each export validated all2,423 records and produced byte-identical content across178 files. Maximum process RSS across stages:402,292,736 bytes. Raw actual results are archived in `benchmark_r3_local.json`; the earlier diagnostic failure and prefix-only result remain preserved.

Twenty-seven collector/shadow/export tests pass, including unknown/too-short prefixes, altered saved state, different witness selection, distinct issuance cutoff groups and changed raw source detected on a subsequent validation call. The current production protocol lock predates the runtime optimization and requires Root's superseding lock before release; Data does not revise it.

Root separately measured two Git snapshots and correction reconciliation at 1.53s, peak279,216,128 bytes, retained2,423 records/250 witnesses and269 date rows. That synthetic report was correctly incomplete; it does not prove a remote acknowledgment. Its actual result is archived separately within `benchmark_r3_local.json`. Neither measurement covers network, real deployment/push or checkpoint bootstrap. Root's hosted baseline already timed out; the optimized hosted rerun remains required before release or activation.
