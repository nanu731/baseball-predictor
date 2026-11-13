# Isolated season benchmark

## Current fixture coverage

New preparations include repeated date refreshes, because the configured writer
can revisit seven dates per attempt. The benchmark walks the existing schedule
(daily before March 24, then four times daily), calls the actual
`operate.collection_dates` selector with simulated successful visit history,
and appends valid witnesses for the selected dates using their archived sources.
It records attempt count, base/additional/total witnesses and ledger bytes.

This is **cadence-derived witness-volume stress with compressed synthetic refresh
timestamps**, not a chronological operator simulation. Refresh timestamps follow
the latest original witness/forecast and precede the measured capture. Existing
forecast bytes and witness-ledger prefixes remain unchanged. The real validators,
next capture, evaluator and three export processes run without relaxed checks.
Preparation is reported separately; no synthetic file is published or mixed with
real observations. Old benchmark results below retain their original 250-witness
scope and are not retroactively relabeled as repeated-refresh tests.

The motivating read-only diagnostic passed 2,423 forecasts in 21.43 seconds with
250 witnesses versus 59.25 seconds with 6,000 valid witnesses, on the same local
machine. Both runs read the witness ledger 170 times. This identifies repeated
work and a missing benchmark dimension; it does not establish a hosted timeout.
The source runtime stays frozen unless an adequately scoped measurement shows
it misses the budget and a reviewed protocol revision is warranted.

## Commands and historical measurements

The cleanup candidate `313276b19226775e04174e9dca40e6a00ec07d57` passed the new
local 160-game-date rehearsal: **2,423 forecasts, 5,521 witnesses, 756 planned
attempts**, with 5,271 appended refresh witnesses and an 11,056,060-byte witness
ledger. Preparation took **30.20s**, separately. Capture/evaluation/three export
processes took **124.46s total**, including subprocess startup; the exports took
39.89s, 39.81s and 39.04s. Each validated all 2,423 forecasts. Peak reported stage
process RSS was 468,074,496 bytes, and the synthetic pending intent was retained.
Exact results: [CODE_CLEANUP_BENCHMARK.json](../history/reviews/CODE_CLEANUP_BENCHMARK.json).

This passed the local 420-second measurement budget. It does not prove hosted
runtime, total monthly free capacity, full operator reconciliation, network
publication or checkpoint performance. The existing frozen runtime and historical
timings remain unchanged. No speedup is claimed from this larger-fixture result;
it closes a missing workload dimension and retains the repeated-read limitation.

Interface for the optional manual hosted check:

```
python benchmark_season.py prepare "$RUNNER_TEMP/mlb-season-fixture" --days 160
python benchmark_season.py measure "$RUNNER_TEMP/mlb-season-fixture" --seconds 420
```

Preparation creates a new local Git fixture, 2,400 synthetic games plus eight start-time revisions, both real frozen models' forecasts, the complete January-to-September prior-date witness prefix, outcomes and simulated record-membership receipts. It never publishes, pushes, fits, contacts MLB, or writes production records. Only clocks and cached HTTP input are substituted; archive, evaluator, exporter and JavaScript contract validation run unchanged. Receipts simulate membership and do not prove a real deployment or immutable source rebuild.

Measurement saves `benchmark_report.json` and `benchmark_STAGE.log` inside the fixture. It records preparation time, per-stage wall time and peak process RSS, ledger bytes and exported bytes. Stage failures/timeouts retain a pending publication intent, save the partial report, print the failing log and exit nonzero. Run once per newly prepared fixture: capture appends a real additional synthetic day of 15 games.

The transaction measures capture, evaluator and THREE export builds in separate processes and distinct output directories, including subprocess startup. Actual publication builds at intent, finish and immutable verification; this benchmark preserves that multiplicity using the same isolated fixture. Each build runs the real archive validator and reports its nonempty validated count. It does not imitate Git source extraction or a real deployment. Standalone `worker --stage validate` is diagnostic only. The configured-attempt projection excludes installation, checkout/push, network fetch, actual publication and checkpoint bootstrap. Local timings are not hosted-runner timings or a guarantee of free-tier usage. Operations owns hosted execution and protocol-lock revision; this fixture excludes the production lock and does not test a final checkpoint.

Initial checks: 18 collector/isolated empty-export tests pass, and all 12 frozen file fingerprints were unchanged. A corrected one-date smoke passed real capture/evaluation/export and the Node public contract. Real validation also rejected a forecast whose probability was altered and event hash recomputed.

The first full-season diagnostic at `/private/tmp/mlb-r3-season-2400` prepared 2,400 games plus eight revisions, then captured another 15 games: preparation 30.83s, capture 0.94s, evaluator 2.35s, **real validation passed all 2,423 forecasts in 322.41s at 302,776,320 bytes peak RSS**. These initial worker timings exclude subprocess startup; current measurement separately reports worker compute and parent wall time.

The evaluator stage calls `evaluate_root`, not `operate.evaluate_current`: the operator's extra reconciliation Git snapshot/archive work is excluded. Simulated receipts use the actual `/api/t1-forecasts.json` path and explicit synthetic markers in the private fixture.

The initial diagnostic run is bounded at 420 seconds and predates removal of standalone diagnostic validation; its total duration must not be described as actual transaction duration. Code inspection shows `validate_shadow_archive` reconstructs the complete prior-date state separately for each forecast and repeatedly hashes growing witness prefixes. These baseline measurements precede optimization.

The initial diagnostic exited nonzero at 420.01s, retaining its pending intent. Validation passed; the duplicate export had only 91.26s remaining and timed out. This is not evidence of a 420s export failure. Actual reports, including that unsuccessful run and the corrected three-stage smoke, are preserved in `benchmark_r3_local.json`.

The export-only run in the copied, marked `/private/tmp/mlb-r3-export-2423` fixture **passed in 305.05s including subprocess startup** (303.65s worker compute), at 369,967,104 bytes peak RSS. It ran the real archive validator for 2,423 records and passed the real Node contract. Total exported bytes: 30,610,703; this is a sum across assets, not one homepage response. Original diagnostic evidence is unchanged. These are separate local stage samples, not a complete single-transaction hosted timing. Three builds at the measured worker cost would exceed 910s before other work, above the ten-minute job cap; this is an inference from the single-build measurement, not a measured complete transaction. The subsequent validation optimization retained independent builds and source checks. Operations owns the hosted ten-minute job check and lock revision.

At final data verification, all 11 CSV/manifest, model and replay fingerprints still matched the pre-task snapshot. The protocol lock was superseded separately from this data rehearsal.

## Optimization and runtime freeze

The prefix-only candidate (`809b543`) passed all 2,423 records in 285.60s, peak RSS 325,320,704 bytes. This small first step was insufficient for three exports within the job budget. The next candidate (`f07bb9a`) also reuses state within one validation call, keyed by `(official_date, exact issued_at, ordered tuple(witness_ids))`. Every row still checks source schedule, saved state/hash, witness prefix, coverage, probability and paired identity. Callers provide one immutable export snapshot; no cache survives the validation call, so each independent export reconstructs and verifies its own state proof.

Runtime is frozen at `f07bb9a` pending a new failure. The full three-export measurement **passed in 80.17s** at `/private/tmp/mlb-r3-three-export-optimized`, log `/private/tmp/mlb-r3-optimized-measure.log`; no duplicate local run is needed. Source commit `f07bb9a64c9e03f6aaad05d11bda94e0ce1cb5a1`, 2,408 initial shadow records, 250 witnesses, preparation 29.21s. Capture added 15 records before the three separate export processes. Parent stage wall times: capture 1.74s, evaluator 2.70s, exports 26.44s/26.83s/22.43s. Each export validated all 2,423 records and produced byte-identical content across 178 files. Maximum process RSS across stages: 402,292,736 bytes. Raw actual results are archived in `benchmark_r3_local.json`; the earlier diagnostic failure and prefix-only result remain preserved.

Twenty-seven collector/shadow/export tests pass, including unknown/too-short prefixes, altered saved state, different witness selection, distinct issuance cutoff groups and changed raw source detected on a subsequent validation call. The runtime optimization required a superseding protocol lock; Operations owns that revision and release checks. Data did not edit the lock.

A separate measurement recorded two Git snapshots and correction reconciliation at 1.53s, peak 279,216,128 bytes, retained 2,423 records/250 witnesses and 269 date rows. That synthetic report was correctly incomplete; it does not prove a remote acknowledgment. Its actual result is archived separately within `benchmark_r3_local.json`. Neither measurement covers network, real deployment/push or checkpoint bootstrap. The recorded hosted baseline already timed out; that stage alone did not establish release readiness. Subsequent completed runs are in [hosted transaction results](transaction-results.md).
