# Targeted harness fix acceptance — ef95ba6

Same retained R3 release reviewer; one bounded targeted check. **No regrade or publication acceptance.** Original reports and historical scores remain unchanged. I did not read other reviewers' grades or rerun the full benchmark.

Exact candidate: `ef95ba6cf761b3dddd84c36de0d4d8bf2f3f028a`. Independent source snapshot: `/private/tmp/mlb-r3-harness-ef95-review`, extracted from that immutable Git object using the existing project Python.

## Decision

**H1 accepted for this candidate.** The event-content audit gap I demonstrated on `d946475…` is repaired, with meaningful positive and negative real-Git tests.

**H2 reporting alternative accepted, subject to explicit application in the measured report.** The timer code is unchanged and its raw `preparation_wall_seconds` field still describes only the seed-worker-to-interruption span. Use whole hosted preparation-step start/end as authoritative total preparation and explicitly correct the raw field's meaning. My earlier acceptance allowed this alternative; a further code edit is not required merely to launch the next hosted run.

The replacement harness is suitable for the next isolated hosted measurement on these narrow findings. This does not pre-accept its measured result, complete F2, certify monthly capacity, or approve the unpublished lock/live release.

## Exact independent checks

1. Read the complete diff from `d946475d8f9bcaba5f8a812d12558ba87f3c0dcb` to this pin for `benchmark_transaction.py`, `test_benchmark_transaction.py` and `TRANSACTION_BENCHMARK.md`. The changed-file summary also contains my previously issued report; I did not treat its committed copy as new implementation evidence. No production runtime, lock, Node transport or workflow change appears in this diff.
2. Executed in the independent snapshot:

   `/Users/narayanlekhi/Documents/GitHub/baseball-predictor/.venv/bin/python -m unittest test_benchmark_transaction -q`

   **Seven tests passed in 0.468 seconds.** These are my executed focused results, not the coordinator's reported full-suite result.
3. Repeated the exact prior negative probe recorded in `/private/tmp/AUDIT_R3_RELEASE_HARNESS_ACCEPTANCE.md`, adding only the now-required empty committed `t1_forecast_ledger.jsonl`. The body still changed probability from 0.6 to 0.9 while retaining the original event ID and recomputing outer body/member hashes. The repaired audit rejected it with:

   `{"prior_probe_rejected": true, "error": "Invalid event identity"}`

4. Inspected current timer assignments and the owner-produced season-seed audit JSON described below. No expensive transaction or season benchmark was run.

## H1 repair and test substance

`rebind_seed_receipts` now archives the committed T1 ledger along with the synthetic bodies and existing ledgers. It validates canonical event identities for each committed P0/T1 record and nested paired-P0 record, rejects conflicting committed event identities, and builds its lookup from the actual committed evidence. Every represented public record is independently event-validated and must equal the complete committed record, before the existing membership/asset/prefix checks are applied.

The new test begins with a passing canonical paired fixture and then uses real commits for three rejected mutations:

- Probability 0.6→0.9 with unchanged event ID, but recomputed outer body/member hashes.
- A coherently rehashed changed forecast event absent from the committed record set.
- An altered nested paired-P0 probability with a rehashed outer T1 event.

These address the distinction my original finding required: digest correctness alone is insufficient if an entirely new but unretained record is substituted. Both canonical event validation and full retained-record equality now run. Historical seed chronology remains explicitly constructed; no claim of prior actual full-site verifier execution has been introduced.

## Actual season-seed artifact inspected, execution attributed

Read `/private/tmp/mlb-transaction-season-002-transaction-support/seed-record-audit-ef95ba6.json`. It records:

- Seed source commit `5e9fc5bacc48985d67c50ba1fd92062c61e46ba7`.
- **168** constructed historical receipts.
- Body hashes, membership/ledger-prefix hashes, and canonical-event/full-private-record checks all true.
- Wall time **0.6498030829825439 seconds**.
- Explicit scope: constructed historical transport bodies retained in Git; historical full-site builds not executed.

This is an inspected **owner-produced audit artifact**, not an audit run executed by me. My independently executed tests establish the repair's rejection behavior. The positive artifact supports the owner's statement that the generated season fixture was consistent; the earlier negative probe did not prove those actual rows were corrupt. Neither the 0.65-second seed audit nor the cancelled earlier hosted measurement is a full transaction runtime.

## H2 exact treatment

At this pin, `benchmark_transaction.py:339` starts an overall preparation clock, `:392` resets `started` before waiting for the seed worker, and `:405` writes `preparation_wall_seconds` using the reset value. It excludes the earlier base-fixture generation, support setup and initial Git work.

For the next report, retain the raw field as observed but label it **seed-worker/interruption span, not total preparation**. Record total preparation from the hosted step timestamps, and record checkout/setup/dependencies separately. Do not sum overlapping preparation spans, and do not use this partial raw field in place of the whole hosted cost. The successful transaction invocation's timer is separate. This is a sufficient reporting correction under my original H2 acceptance; there is no need to change source merely to rename the field before the run.

This field is also distinct from `benchmark_season`'s marker `prepare_seconds`, which covers base fixture preparation/population. Neither partial field is the complete transaction-harness preparation step. Fixture construction is extra benchmark work and does not belong in an ordinary production 600-second transaction comparison; matched production setup/check overhead and external work do. The benchmark run's full setup/preparation still belongs in accounting for the one-off benchmark's actual runner usage.

The coordinator reports retaining old hosted preparation/setup timestamps. Those are not a new successful runtime result, and they are not silently relabeled as this candidate's measured times. The next exact-pin hosted log remains the required evidence.

## Remaining scope

Await the replacement hosted run's actual complete recovery-plus-ordinary result, six-rebuild/three-evaluator/reconciliation assertions, durable interruption/fresh-clone checks, resource measurements, external-time inventory and whole-job accounting. Retain the original failed/cancelled runs. Final runtime/lock publication and actual receipt/assets remain separate acceptance gates before any regrade.

No runtime edit, dependency installation, activation, billing change, external publication or full benchmark was performed by this reviewer. Only isolated focused test/probe temporary files and this report were written.
