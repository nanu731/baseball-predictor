# Isolated full-transaction rehearsal

`benchmark_transaction.py` measures the unchanged operator sequence with explicitly synthetic external services. It never uses production credentials, a network Git remote, public upload, a real workflow dispatch, or production evidence. Run it only with the already approved Python environment and Node.

```
python benchmark_transaction.py prepare /private/tmp/NEW-FIXTURE --days 160
python benchmark_transaction.py measure /private/tmp/NEW-FIXTURE --seconds 420
```

`all` combines those actions. Paths must be new. Reports and logs are in the sibling `NEW-FIXTURE-transaction-support` directory. Preparation is outside the timed invocation; hosted checkout/setup and external latency need separate accounting.

The base fixture contains the existing cadence-derived witness volume, paired forecasts, raw sources/state snapshots, start revisions and synthetic historical receipts. Additional source responses contain a corrected result, a failed refresh, and new future games. Bulk historical receipts are rebound to the actual fixture commit retaining every public body. Each body's hash, complete membership identities and ledger-prefix hashes are checked against that commit before rebinding. This is constructed transport history, not execution of every historical full-site build or verifier. It remains distinct from the measured new receipt transitions. No historical fixture timestamp is an actual public publication claim.

Preparation seals a synthetic lock using the real canonical validator contract. It then calls actual `operate.main()`, observing its real build to prepare isolated provider assets. Only after `main` has actually committed and pushed its export intent does an observer pause and the external supervisor send SIGTERM. The process group is checked gone. The fault probe is deterministic interruption evidence, not a ten-minute timeout measurement.

Measurement opens a fresh clone of the local bare remote and compares the retained intent. It executes actual `operate.main()` on the next synthetic date. Recovery's first asset response is deliberately corrupt: the real verifier rebuilds and rejects it; recovery republishes the exact intent, verifies it, persists the receipt, reevaluates and reconciles. The new ordinary transaction then collects, persists, evaluates/reconciles, builds and publishes, verifies, persists the receipt, and evaluates/reconciles again. The expected counts are six independent immutable builds and three full evaluator/reconciliation passes. All Git extraction, local push and subprocess startup costs are included in the invocation.

External substitutions are confined to cached MLB HTTP, synthetic GitHub repository metadata/remote identity, local bare Git transport, a publisher executable copying exact static assets, and public HTTP/provider metadata supplied from those assets. The real private-writer decisions, static publisher configuration, source/model/lock/archive validation, public bytes/headers, deployment checks, membership computation and receipt writes execute. Python/Node test clocks propagate into all build subprocesses; elapsed timers remain real. Adapter work is included in local timing.

Reports include whole-invocation and phase times, actual build counts, HTTP inventory and payload bytes, Git/archive/public sizes, process status, pending-intent and prefix checks. Linux additionally samples descendant RSS every 100ms; individual-process high-water marks are separately labeled and are not a concurrent tree total. Rounded minute output is one invocation's estimate, not an account capacity claim. Root owns the hosted hardware run, setup/check overhead, external-time scenarios and monthly account envelope. Bootstrap/checkpoint cost remains separate.

Local development evidence is retained in `/private/tmp/mlb-transaction-smoke-*`. Smoke 002 exposed the real nonempty immutable-export P0 history bug; Data repaired it in `71a3762` without validator stubbing. Smokes 003–005 exposed fixture schema, clone-registration and inherited-calendar mistakes; those logs remain. Smoke 006 passed in 47.19 seconds locally (ordinary subspan estimate 27.79 seconds), with six builds and three evaluation/reconciliation passes. That small fixture is a correctness smoke, not season-scale or hosted performance evidence.
