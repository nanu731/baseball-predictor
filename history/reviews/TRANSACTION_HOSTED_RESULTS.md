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

[Corrected run 43366371122](https://github.com/nanu731/baseball-predictor/actions/runs/43366371122), job `131691620416`, **passed** at exact source `a4bd6ed75dc323362933106d01b0523e348cf17e`. The harness and its seven passing tests match accepted commit `ef95ba6`; subsequent changes were documentation and the separate benchmark's 540-second measurement watchdog. The production job remains limited to 600 seconds. The separate benchmark allows 15 minutes because fixture construction/interruption are additional test work.

Hardware was Linux x86_64, two reported CPUs, Python 3.13.18. The fixture finished with 2,438 P0 and 2,438 T1 forecasts, 5,533 witnesses, 2,416 outcome revisions and 171 receipts. All 168 constructed seed receipts passed canonical identity, complete immutable private-record comparison, body/member and prefix checks. Their synthetic historical transport bodies are not evidence of 168 executed historical full-site publications.

| Measured scope | Seconds |
| --- | ---: |
| Recovery followed by ordinary transaction, excluding external services | 475.598 |
| Recovery `finish_publication` span | 234.981 |
| Ordinary estimate (combined less recovery span) | 240.617 |
| Fresh local clone setup, outside measured transaction | 0.213 |
| Full preparation step, from provider log | 148.845 |
| Full measurement step including harness checks | 477.794 |

The preparation helper's 98.377-second field is narrower than the complete preparation step and must not replace it in job accounting. Provider log preparation starts `04:34:31.4207050Z`, measurement starts `04:37:00.2656707Z`, and evidence retention starts `04:44:58.0593596Z`. Peak sampled concurrent process-tree RSS during measurement was 1,079,406,592 bytes; sampling may miss a shorter peak.

Six independent immutable rebuilds, three evaluations and three reconciliations ran with real validators. The original pushed intent survived external termination and a fresh clone. The deliberately late failed public verification was followed by republishing, receipt persistence and a new ordinary transaction. Final state was clean and equal to the bare remote, with no pending intent or duplicate forecast IDs, preserved original ledger prefixes, current report inputs and both deliberately failed refresh results retained. Reconciliation still reports `incomplete`, correctly, because synthetic data do not supply the fixed primary endpoint.

There were 12 Git archives totaling 1,407,375,360 uncompressed bytes. The final export had 180 public assets totaling 34,071,215 bytes. Substituted external work comprised 535 public responses / 95,292,797 bytes, 12 source responses / 68,089 bytes, three provider metadata calls and one repository metadata call; actual remote pushes and publisher uploads were substituted too. **This pass establishes hosted computation and transaction correctness for this fixture, not real full-season network completion within 600 seconds.** The 124.402 seconds remaining before that limit must also cover setup, routine safeguards and all external work; scenarios belong in [monthly capacity](MONTHLY_CAPACITY.md).

Decoded provider log: `/private/tmp/mlb-hosted-43366371122.log`, SHA-256 `5d9846699e8376d4e6738cd0065be0fdbfa4570f43c0a3170839a1151572a427`. Extracted complete report: `/private/tmp/mlb-hosted-43366371122-report.json`, SHA-256 `dc2164b54d0b1956da1bf60c89a0707fad994c4cef729d43daaa97493a76e1a0`. The complete report also remains in the private provider log. No synthetic evidence was published and no new grade is awarded by this report.

## Optimized candidate — completed hosted repeat

[Run 43368693077](https://github.com/nanu731/baseball-predictor/actions/runs/43368693077), job `131699107022`, **passed** at exact source `75b7459c5f310d3008071a340af54c90f2b31016`. This includes the loader fix and witness-reuse implementation `2147956`, plus the unpublished `ff633439...` lock candidate. Both harness hashes are unchanged from the preceding completed run. Independent semantic acceptance is recorded in [the retained ML review](AUDIT_R3_ML_WITNESS_REUSE_ACCEPTANCE.md).

| Measured scope | Seconds |
| --- | ---: |
| Recovery followed by ordinary transaction | 369.267 |
| Recovery `finish_publication` span | 171.939 |
| Ordinary estimate (combined less recovery span) | 197.328 |
| Fresh local clone setup, outside transaction | 0.214 |
| Complete preparation step | 131.001 |
| Complete measurement step including harness checks | 371.730 |

The actual hosted computation is 106.331 seconds lower than the preceding 475.598-second sample (22.4%). These are two single runs on the same configured runner class, not identical physical hardware: the earlier kernel identifies Azure and this one AWS. Both report two CPUs and Python 3.13.18. The separate same-fixture [local profile](WITNESS_VALIDATION_PROFILE.md) supplies the more direct evidence about the removed repeated reads; neither comparison is a statistical latency guarantee.

All six rebuilds, three evaluations, three reconciliations, 168 seed audits, 535 substituted public responses / 95,292,797 bytes and 12 source responses ran. Final counts and integrity assertions match the earlier run: 2,438 P0 and T1 rows each, 5,533 witnesses, 2,416 outcomes, 171 receipts, preserved prefixes, no duplicate forecast IDs, no pending intent, current derived inputs and clean matching local/remote heads. No validator was mocked. Final public asset count/bytes remain 180 / 34,071,215. Twelve Git archives totaled 1,408,307,200 uncompressed bytes. Peak sampled process-tree RSS was 1,063,329,792 bytes.

Provider timestamps: preparation `04:56:40.3397705Z`; measurement `04:58:51.3405749Z`; evidence retention `05:05:03.0705259Z`. External services remain substituted. The unchanged 600-second production limit leaves 230.733 seconds before setup, safeguards and external work; passing and failing network scenarios are reported separately in [monthly capacity](MONTHLY_CAPACITY.md). This run neither publishes the candidate nor supplies actual 2027 evidence.

Decoded log `/private/tmp/mlb-hosted-43368693077.log`, SHA-256 `853bd844fd6de851d7d0bf755c863457586f3360112384224a69f41dab93a772`; extracted report `/private/tmp/mlb-hosted-43368693077-report.json`, SHA-256 `5b0e12700ce1fc1ba2aec41a6fd6efd1f1dfd2c4689915b1147dbbf62b83c8a0`. Full evidence remains in the private provider run. Root's final candidate verification separately passed 164 Python tests in 34.706 seconds and all five Node test files; these are regression checks, not additional independent performance samples.
