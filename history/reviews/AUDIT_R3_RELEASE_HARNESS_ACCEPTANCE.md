# Pinned transaction harness review — d946475

Same retained R3 release reviewer. **No regrade.** This reviews exact candidate `d946475d8f9bcaba5f8a812d12558ba87f3c0dcb`, not moving HEAD or a final published release. Original reports and scores remain unchanged. No other reviewer grades were read. Hosted completion and final lock/publication evidence remain pending at this report's initial write.

## Disposition

- **Accepted in code scope:** actual `operate.main` orchestration; real validators, Git/archive/build subprocesses, evaluation/reconciliation, receipt transitions; isolated provider/source substitutions; controlled post-push termination and fresh-clone recovery design; explicit scope separation of constructed historical seed receipts.
- **Deficiency H1 — P2:** the committed seed audit does not verify public-body event hashes or full records against committed forecast evidence. A focused negative probe demonstrates acceptance of an altered body. **This does not establish that the generated hosted fixture is invalid.** It establishes that the claimed audit cannot detect that mutation and misses my stated fixture-audit condition.
- **Deficiency H2 — P3:** `preparation_wall_seconds` excludes earlier fixture generation/setup because its start variable is reset. Whole hosted preparation-step timestamps can supply the actual total; this does not affect the separately timed successful transaction.
- **Pending:** independently observed hosted phase results/time/memory; actual complete fixture content audit or repaired audit evidence; external-time and monthly capacity accounting; final lock publication/receipt/live parity. No claim that a 15-minute benchmark workflow proves the production ten-minute bound.

Owner of targeted harness repair: implementation owner. This reviewer made no implementation edits.

## Checks performed independently

Read exact Git objects for `TRANSACTION_BENCHMARK.md`, `benchmark_transaction.py`, `benchmark_transaction_node.cjs`, `test_benchmark_transaction.py`, `.github/workflows/transaction-benchmark.yml` and `benchmark_season.py`, plus the loader fix diff from published `0a328338…` to this pin.

Extracted the exact source archive to `/private/tmp/mlb-r3-harness-d946-review`. The initial extraction command used the system Python whose tar API did not accept `filter='data'`; it failed before extracting files. Retried with the existing approved project Python and confirmed the directory was empty before extraction. This was a reviewer tooling mismatch, not a candidate test failure.

Executed in that immutable snapshot:

`/Users/narayanlekhi/Documents/GitHub/baseball-predictor/.venv/bin/python -m unittest test_benchmark_transaction -q`

**Six tests passed in 0.202 seconds.** They cover credential replacement/fixture marker, subprocess clock propagation, registered clone identity, publisher isolation, real-Git seed binding, and real Node byte/header checks with corruption rejection and denial of other URLs. These are meaningful focused checks, not a full transaction measurement. The coordinator's reported 161 Python/full JavaScript results are attributed, not my execution.

Independently queried [run 43365351195](https://github.com/nanu731/baseball-predictor/actions/runs/43365351195), job `131688344452`. At inspection it was **in progress**: checkout/setup/dependencies/pinned private inputs/harness checks succeeded, fixture preparation was running, measured transaction remained pending. No hosted pass/failure/duration is claimed here.

## What executes and what is substituted

`install_hooks` replaces Python wall-clock values and `urllib.request.urlopen` at known GitHub/MLB/provider boundaries. Unknown requests fail. The Node preload substitutes clock/public HTTP/provider metadata, reads actual isolated asset bytes and headers, and calls the original immutable rebuild function while recording time. Elapsed timing remains real.

`git_transport` verifies the configured origin is the disposable local bare repository. Only the remote URL identity response is simulated; fetch, push, archive and other commands execute real Git. Archive byte counts are traced. The publisher executable validates the static-only configuration and copies actual built assets into a versioned support directory; it never invokes real Wrangler upload. These substitutions are explicitly declared and do not establish actual provider behavior, private-account verification or network latency.

For measured `worker(..., 'run')`, observational wrappers call the original `operate` functions and preserve their return/error behavior; actual `operate.main()` runs. The report asserts ordinary counts of three immutable rebuilds, two full evaluator/reconciliation calls and one publisher invocation; recovery counts of three rebuilds, one full evaluator/reconciliation call and one republisher invocation. That is the planned **six builds / three evaluations / three reconciliations**, not yet an observed hosted result in this review.

The real verifier is expected to fail on `/index.html` corruption after rebuilding, then recover by republishing the original intent through isolated transport. Final assertions require exactly one failed verification, two newly added receipts, completion of the original intent, preserved ledger prefixes, no duplicate forecast IDs, current evaluation inputs, durable reconciliation acknowledgment, increased membership, clean checkout and equal local/remote heads. The ordinary duration is explicitly an estimate obtained by subtracting the recovery `finish_publication` span from full invocation time; it includes remaining entry/exit overhead and is not a separately measured standalone production job.

## Controlled termination and isolation

Preparation deliberately observes a real first build and copies it into the isolated provider state, then wraps `commit_state`. The wrapper calls the original first and pauses only after `Record immutable export intent before static deployment` has returned and HEAD equals the remote-tracking operations head. It records original intent, receipt count and preserved prefixes. The supervisor sends SIGTERM to the process group, waits, and checks that the group is gone. This is controlled boundary interruption, not a naturally occurring ten-minute timeout.

Measurement clones the bare remote afresh, registers that clone, and checks retained pending intent and receipt count against the initial record before executing recovery. The initial `receipt_not_appended: true` report field is declarative at preparation time; the fresh-clone receipt-count comparison supplies the meaningful later assertion. It must be observed passing in the hosted result before treating the probe as accepted execution evidence.

The workflow has `contents: read`, `persist-credentials: false`, a private-repository/zero-spend-attestation guard, and no deployment secrets or real publisher installation. Input files come from fixed evidence commit `dbaf083…`. Measured subprocess environments remove inherited `GITHUB_`, `CLOUDFLARE_` and `MLB_` values and supply synthetic placeholders. Marker/registered-root checks constrain fixture actions. This supports no-production-deployment scope; it is not an operating-system network sandbox or proof of safety for arbitrary hostile harness modifications.

The workflow's **15-minute** timeout covers test setup/preparation and the **420-second** measurement limit. Production remains a separately assessed **600-second** job. Full setup, network/provider assumptions and monthly usage still need to be added honestly. The fixed checkpoint/bootstrap remains excluded and separately pending as already specified.

## H1 — incomplete seed body identity audit

Location: `benchmark_transaction.py:196–226`, especially `:215–220`; supporting test `test_benchmark_transaction.py:test_seeded_historical_receipts_bind_real_fixture_commit_bodies`.

Positive checks already present: Git archives the actual seed commit's synthetic public bodies and three ledgers; each body digest matches its cache filename/receipt; membership tuples cover event ID, type, artifact hash, issuance, route and public hash; duplicate membership tuples are rejected; each claimed ledger hash matches an immutable retained line prefix. The receipt source is rebound to that actual commit. Documentation honestly calls the prior history constructed rather than historical full-site verifier proof. These are useful checks.

Missing check: the body record's `event_id` is never recomputed from its content, and full body records are not compared with committed P0/T1/paired-P0 evidence. The tuple comparison excludes probability and other forecast fields. The seed test uses an empty forecast body, so it does not cover this gap.

My isolated real-Git negative probe retained a ledger event with probability **0.6**, changed its public-body probability to **0.9** without changing `event_id`, recomputed the body/receipt asset hash and kept matching membership identity tuples. The committed audit returned:

```json
{"altered_body_event_hash_invalid":true,"body_probability":0.9,"retained_ledger_probability":0.6,"audit_returned_success":{"source_commit":"073999fe61d7a42767fe8c5a5d705b9fe82f45b3","receipts":1,"body_hashes_checked":true,"membership_and_ledger_prefix_hashes_checked":true,"scope":"constructed historical transport bodies retained in Git; historical full-site builds not executed"}}
```

This was a minimal audit-function probe, not a complete valid production-forecast fixture. It tests the missing event-content assertion directly. Temporary probe files were isolated and removed by Python's temporary-directory cleanup; the exact command is retained below. No production code/ledger was mutated.

Minimal repair/acceptance: recompute each represented forecast's canonical event identity; compare full represented P0/T1/paired-P0 records with the corresponding committed forecast evidence; retain existing hash, tuple, duplicate, time and ledger-prefix checks. Add a negative test for changed probability with unchanged event ID, and preferably coherent rehashed-but-not-in-retained-evidence substitution. An independent complete audit of the **actual measured fixture** can establish that its rows were valid despite this missing detector; do not discard genuine measured runtime solely because the mutation detector is incomplete. Record the exact seed commit/manifest and audit result. If fixing only premeasurement audit code, verify that timed runtime/fixture work is unchanged before transferring measurements. No extra historical full builds are demanded.

### Exact negative probe

Executed with the existing project Python in `/private/tmp/mlb-r3-harness-d946-review`:

```python
import tempfile, pathlib, subprocess, json, hashlib
import benchmark_transaction as b
from capture_forecasts import encoded, event
with tempfile.TemporaryDirectory(prefix='r3-seed-audit-') as directory:
    p = pathlib.Path(directory)
    cache = p/'cache/synthetic_public'
    cache.mkdir(parents=True)
    valid = event('forecast', {'forecast_type':'preseason_prior',
        'artifact_sha256':'a'*64, 'issued_at':'2027-04-01T16:00:00Z',
        'home_win_probability':0.6})
    altered = {**valid, 'home_win_probability':0.9}
    body = encoded({'synthetic_only':True, 'forecasts':[altered]})
    h = hashlib.sha256(body).hexdigest()
    (cache/(h+'.json')).write_bytes(body)
    names = ('forecast_ledger.jsonl','game_observations.jsonl','outcome_ledger.jsonl')
    for name in names:
        (p/name).write_bytes(encoded(valid)+b'\n' if name=='forecast_ledger.jsonl' else b'')
    receipt = {'public_assets_sha256':{'/api/t1-forecasts.json':h},
        'source_commit':'b'*40, 'verified_at':'2027-04-01T16:05:00Z',
        'forecast_membership':[{'forecast_event_id':valid['event_id'],
            'forecast_type':valid['forecast_type'], 'artifact_sha256':valid['artifact_sha256'],
            'issued_at':valid['issued_at'], 'public_path':'/api/t1-forecasts.json',
            'public_sha256':h}],
        'ledger_sha256':{n:hashlib.sha256((p/n).read_bytes()).hexdigest() for n in names}}
    (p/'publication_receipts.jsonl').write_bytes(encoded(receipt)+b'\n')
    def git(*args):
        return subprocess.check_output(['git','-c','user.name=Test',
            '-c','user.email=test@example.invalid','-c','commit.gpgsign=false',
            '-c','core.hooksPath=/dev/null',*args],cwd=p,text=True).strip()
    git('init','-q'); git('add','--all'); git('commit','-qm','Synthetic audit negative probe')
    source = git('rev-parse','HEAD')
    result = b.rebind_seed_receipts(p,source)
    print(json.dumps({'altered_body_event_hash_invalid':altered['event_id'] !=
        hashlib.sha256(encoded({k:v for k,v in altered.items() if k!='event_id'})).hexdigest(),
        'body_probability':altered['home_win_probability'],
        'retained_ledger_probability':valid['home_win_probability'],
        'audit_returned_success':result}))
```

## H2 — preparation timer label

Location: `benchmark_transaction.py:324`, `:377`, `:390`. `started` is first set before `benchmark_season.prepare`, then reset just before waiting for the seed worker's interruption boundary. The reported `preparation_wall_seconds` therefore excludes base fixture creation, support setup and initial Git commits/push. It is the worker-to-interruption span, not total preparation. Preserve/rename that span or use a separate start for the total; alternatively retain the full hosted preparation step's start/end as the authoritative total. Do not add both overlapping numbers to projected cost. The successful invocation's `run` timer is separate and is not invalidated by this label error.

## Limits and next evidence

The loader code diff now uses paired immutable history/source context, rejects malformed/mutable source inputs, compares local bytes with the pinned source and scopes artifact-history identity to that source. I inspected that diff; the separately assigned loader tests/publication review are not represented as my execution here.

I did not repeat the expensive full benchmark, publish synthetic evidence, access deployment credentials, change billing/activation, or grade the unpublished lock. A completed hosted log must still establish actual six-build/three-evaluation execution, interruption/fresh-clone assertions, correct real nonempty validation, whole invocation duration and resource scope. Billing coordinator evidence and the monthly table will be assessed separately. Final published candidate/receipt parity remains required before regrade.

## Hosted status update — cancelled, not a measured runtime failure

At `2026-11-13 04:28:46 UTC` I independently retrieved the completed job summary and then decoded job logs for run `43365351195`, job `131688344452`. The job conclusion is **cancelled**. Six hosted harness tests passed in **0.388 seconds**. Preparation completed successfully and printed `synthetic_interruption_prepared` at `04:27:31.474Z`; measurement began at `04:27:31.495Z`, then the log reports “The operation was canceled” at `04:28:20.740Z`. No complete transaction report or accepted whole-runtime result follows from this interrupted measurement.

The coordinator separately states that they cancelled the run to avoid wasting resources while the narrow seed-audit fix is prepared. This is consistent with the observed cancellation, but the intent is attributed to the coordinator. It is **not** evidence of seed corruption, a 420-second benchmark timeout, or a production failure. A replacement immutable harness pin and bounded focused check will precede the next hosted attempt. I did not rerun the full benchmark.
