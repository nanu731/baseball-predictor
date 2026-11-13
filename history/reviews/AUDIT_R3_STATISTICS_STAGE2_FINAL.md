# Retained R3 statistics — final Stage 2 assessment

**Final Stage 2 score: 87/100. Change from my preceding follow-up: 0 points.** The original R3 score of 85/100 and the intervening 87/100 follow-up remain preserved. This is the same retained reviewer, original rubric and full objective: useful, reproducible, free individual-game probabilities targeting 2027. It is not a fresh or blinded review.

**Recommendation:** the fixed release is suitable for bounded, best-effort 2027 research collection under the existing zero-spend and evidence-preservation controls. I found no concrete statistical-correctness blocker to that bounded collection in the inspected changes. Full-objective acceptance and T1 promotion remain unsupported: the real archive still has five P0 forecasts, zero T1 forecasts and zero outcomes. Stronger reproducibility and runtime evidence do not substitute for predictive outcome evidence.

## Final identity and independently observed publication

- Public source: `e26950ec9aff4059cb439e63a0710c67527ce82e`.
- Final reviewed checkout: `/private/tmp/mlb-audit-r3-stage2-reviewed-final`.
- Exact export: `/private/tmp/mlb-audit-r3-stage2-final-public-source/verified-static-export`.
- Actual receipt: `/private/tmp/mlb-audit-r3-stage2-final-receipt.json`, retained in separate evidence commit `4d73f7560ddfaa7492a34157814077dca9598499`.
- Deployment `ca42ad78-53a9-40d9-a61c-89a099304dd9`; provider version `c20b7136-9454-4673-a980-4c60fe105a52`; verified availability `2026-11-13T05:16:14.007Z`; exact publication time remains null/unknown.

I independently matched all **19 export file hashes** to the final receipt and verified that exact receipt occurs in the separate evidence commit. The numerical/runtime source tested at `7f153f1d99a694fdb1459db28dc2e1079b6c24ce` has no Python/JavaScript/HTML/workflow/requirements changes in this final source, so those checks transfer.

In my own isolated Chrome context, at **2026-11-13T05:20:03.401Z**, `/api/model.json`, `/api/prospective-lock.json`, `/api/prospective-evaluation.json`, `/index.html` and `/app.mjs` all returned HTTP 200 and exact SHA-256 matches to the final receipt. Evidence/replay both defaulted to preseason. The live operation notice distinguished configured collection from unconfirmed activation/service and stated no scheduled capture attempt had been recorded. I closed my isolated page afterward.

The actual public evaluation, as of `05:15:56.676927+00:00`, says `insufficient_evidence`, `awaiting_fixed_cutoff`, and `promotion:false`. The previous first-publication source truthfully predated its own verification receipt and reported `lock_publication_unverified`; that stale bootstrap view is no longer the final public endpoint. No retrospective publication time was invented.

Direct lock loading confirms this lineage:

| Lock SHA-256 | Earliest qualifying publication verification |
|---|---|
| `ff633439db6872f6032008114fcac7ffd56ef8cd20397bea5112f8cf919c7404` | 2026-11-13T05:08:57.624Z |
| `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8` | 2026-11-13T03:06:28.998Z |
| `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a` | 2026-11-13T01:24:39.545Z |

The original `01:24:39.545Z` integrity-window anchor is preserved. I also matched all **26 lock-bound files** to hosted benchmark source `75b7459c5f310d3008071a340af54c90f2b31016`.

## Unchanged rubric, current earned points and all deductions

| Original category | Weight | Prior follow-up | Final Stage 2 | Delta and remaining deduction |
|---|---:|---:|---:|---|
| Chronological validity and leakage prevention | 25 | 23 | **23** | 0. Deduct 2: historical official-date reconstruction still lacks authentic historical pregame publication/completion/correction timing. Exact raw reproduction confirms the reconstruction, not its historical availability. |
| Out-of-sample usefulness against credible baselines | 25 | 18 | **18** | 0. Deduct pooled 5: no fresh challenger/prospective outcome evidence. Deduct 2: limited future/cross-season generalization beyond the original untouched test season. Neither new fits nor new held-out outcomes were supplied. |
| Probability calibration, scoring and uncertainty | 20 | 18 | **18** | 0. Deduct 1: small-block nominal 95% intervals retain adverse conditional coverage evidence. Deduct 1: sparse calibration tails and Wilson-only primary calibration intervals. The prior precision-study credit remains earned; its substantive limits remain. |
| Prospective endpoint integrity and reproducibility | 20 | 18 | **18** | 0. Deduct 2: no actual T1 issuance/outcome season cycle. Optimized validation, successful synthetic recovery and hosted computation improve readiness but do not demonstrate that cycle. |
| Honest 2027 applicability and operational statistical communication | 10 | 10 | **10** | 0. Correct model defaults, explicit limits, preserved lock provenance and the refreshed truthful endpoint retain full credit. |
| **Total** | **100** | **87** | **87** | **0 change; 13 deducted points remain.** |

I have not allocated new subweights within the pooled five-point usefulness deduction, added a mandatory pitcher requirement, or awarded separate points for each passing test. The prior reservations were specifically about evidence availability and inference, so additional proof of otherwise sound implementation does not automatically recover them.

## Statistical findings and required acceptance evidence

### P1 — Useful 2027 T1 probabilities are not yet demonstrated

Evidence: final public `api/prospective-evaluation.json` retains five P0 forecasts, zero T1 records, zero outcomes, eight expected games and insufficient evidence. Original 2025 P0 results remain valid within their stated historical scope; original T1 exploratory results remain reused development evidence with uncertainty versus P0. No original statistical artifact changed.

Owner: Model/Evaluation with Data and Operations.

Acceptance: genuine timely public pairs, independent expected-game/outcome coverage, retained late/missing/fallback records and the single frozen first-1,000 analysis at its fixed cutoff. No synthetic future games, unrecorded previews or backfills count. Numeric gate passage enables independent review, not automatic promotion. A separate genuinely reserved historical study could add evidence, but cannot certify actual 2027 operation or waive this primary protocol.

### P2 — Small-block precision remains a substantive limitation

Evidence: unchanged `PRECISION_STUDY_REPORT.md:50–60` reports conditional coverage around 85–86% for independent Gaussian block means and roughly 61% for assumed rho .5, rather than nominal 95%. These are conditional sensitivity findings, not measured baseball error rates. The underlying primary interval procedure is unchanged.

Owner: Model/Evaluation and independent decision review.

Acceptance: preserve the frozen primary result and report actual block count, coverage, sparse bins, dependence assumptions and adverse sensitivity results at the checkpoint. Any alternative inference must be separately declared and cannot become a second favorable primary test. A statistically defensible uncertainty argument requires more than an upper interval endpoint below zero. Runtime optimization and raw reproduction do not repair the interval's operating characteristics.

### P2 — Historical timing, calibration and generalization remain qualified

Evidence: unchanged DATA_CONTRACT.md:66–80 describes reconstructed dates rather than timestamped historical snapshots; the preserved calibration reports contain sparse probability bands. Only one original untouched final season supports the deployed P0 historical result. Current model inputs exclude game-day pitcher/roster changes, honestly disclosed.

Owner: Data, Model/Evaluation and App.

Acceptance: genuine historical as-of evidence where available, independently reserved temporal evaluations with honest exposure classification, and calibration uncertainty appropriate to the observed sample/dependence. Do not relabel opened 2025 outcomes or merge/calibrate bins after seeing that holdout. Actual future bin occupancy and target-season usefulness require future outcomes. More features alone do not satisfy this finding.

### P2 operational limit — capacity supports best-effort collection, not guaranteed coverage

The supplied optimized hosted record reports **369.267 seconds** recovery-plus-ordinary non-network work, with all validators and synthetic integrity checks retained. The accepted conditional envelope is **529.767 seconds** after assumed setup/network overhead; raising mean full-body public-response latency to .25 seconds gives **610.017 seconds**, exceeding the 600-second production boundary. Fixed-checkpoint computation remains unmeasured; future shared included usage is unknown. These are supplied technical observations and scenarios, not my own hosted benchmark execution.

Owner: Operations; Data/Evaluation for coverage reporting.

Acceptance: preserve timeouts, retained-intent recovery, zero paid fallback and truthful missing coverage; monitor actual attempts rather than promising uptime. Record overruns/quota blocks and final reconciliation failures. A planning allocation for October checkpoint jobs is not proof the fixed computation will finish. These limits reinforce the existing prospective-evidence deduction; I am not inventing an additional numerical penalty.

## What this release improves and what I verified

`capture_shadow.py:97–137` now separates validated witness loading from state reconstruction; archive validation reads validated witness rows once per call, still rechecks raw hashes, witness selection, issuance cutoffs, complete prior-date coverage, saved state, original ledger prefix and probabilities. `capture_shadow.py:254–310` compares witness bytes again after validation and rejects mid-call mutation. State reuse remains keyed by official date, issuance time and witness IDs. Tests cover append/tampering rejection and revalidation on subsequent public calls.

`capture_forecasts.py:120–143` accepts extracted-source validation only with both external history and a full immutable source commit, verifies that commit, retains original artifact provenance, and checks committed artifact bytes. Tests reject partial/moving/invalid context and later artifact substitutions. The nonempty extracted-export test exercises the path with synthetic forecasts; it does not merely test today's empty real T1 archive.

Executed in the tested immutable checkout:

`python -m unittest test_model test_preseason test_reset test_robustness test_evaluate_prospective test_prospective_endpoint test_assess_precision test_capture_forecasts test_capture_shadow test_expected_schedule test_publication_membership test_reconciliation test_shadow_export`

**99 tests passed in 30.482 seconds.** Expected negative Git-context diagnostics and existing tar-extraction deprecation warnings appeared without test failure. The test-created nonempty archive is explicitly synthetic. Tests were not repeated after the final record-only publication because the relevant runtime bytes did not change.

I directly verified **21 statistical/model/precision/protocol files** unchanged against the previously graded `0a328338f565166ab34c21e3aab5183605750002`, including all three artifacts, original metrics/replays, T1 development/exploratory evidence, original plans, robustness and precision scripts/results, and endpoint numerical policy. Original metric/parity checks and the exact-reproducing precision study carry forward; no fresh predictive claim follows from their preservation.

## Additional supplied evidence, explicitly attributed

Read the specifically authorized no-new-grade technical P0 reproduction report at `563f82c`. It documents independently checked raw ZIP/snapshot provenance, exact reconstructed games/totals CSVs, unchanged training selection, exact original 2,426 P0 predictions/metrics and numerical deployment parity, with metadata-only publication differences explained. This is strong reproduction evidence from the baseball reviewer. I did not independently repeat that raw-data fit here and do not claim its execution as mine. It confirms reproducibility, not new observations.

Read the specifically authorized optimized release envelope at `1b6cd8b`, transaction record at `f975621` and monthly capacity at `5a6a896`. Their reported favorable and unfavorable scenarios, cancellation history, synthetic scope and unmeasured checkpoint are retained. I did not execute their hosted runs or independently validate their full billing arithmetic in this statistical review.

Read the coordinator's direct billing observation at `de4600d`: it reports account-level Actions $0 spent/$0 budget with Usage blocked, and separate November included-compute/storage displays at 04:15–04:16 UTC. This is the coordinator's account observation, not mine. It is dated evidence, not reserved 2027 capacity or a guarantee of unchanged provider terms. I make no independent current pricing/billing claim and inspected no credentials or billing settings. The coordinator also reports complete final live header/security/cache checks; my own live verification covered the five routes above, their bytes, defaults and status text.

## Historical-study prerequisites remain useful, not accomplished outcomes

My retained Stage 2 preparation read the requested historical prerequisites and judged the proposed earlier-training/later-evaluation folds, fixed specifications, exposure classification, source gates and separate adapter coherent. There is still no established pristine older reserve and no executed study. Unknown prior use permits a clearly qualified older-era robustness study; it does not permit an untouched-test claim. A conditional actual-starter feature can inform whether collecting real starter data is worth pursuing, but cannot demonstrate historical announcement timing, scratches or 2027 live benefit. Freeze any S1 inclusion before opening the shared reserve; adding it afterward consumes that reserve as development. No blanket impossibility claim or promised grade is warranted.

## Bounded collection versus full-objective acceptance

**Bounded best-effort research collection may resume on this exact final pin from the statistical perspective**, conditional on authorized operating controls remaining enforced: hard $0 stop, no paid fallback, bounded jobs/polling, immutable records, preserved original integrity anchor, actual observed timestamps and explicit missed/unavailable states. There is no newly found statistical correctness defect requiring a pause in that bounded activity. This reviewer did not activate automation or alter any setting.

This is not unconditional season-service acceptance. Network/provider latency can exceed the tested envelope; shared allowance may be exhausted; checkpoint cost is unmeasured; bounded polling is not exhaustive correction discovery. Preserve failures rather than masking them. Full useful-2027-performance acceptance and T1 promotion await their actual evidence, with the unchanged precision reservations.

## Continuity, primary research and limits

I retain the original context and the disclosed incidental exposure to project target 95 and old aggregate 82.6 in methodology prose, aggregate 84 in operational prose, and aggregate 86.8 in the specifically requested prerequisite document. A coordinator clarification explicitly disclosed the baseball reviewer's prior 79 while correcting the description of the raw-reproduction report as 'no grade'; I disregarded that number. The raw report was read through truncated combined output, but the later clarification itself constitutes exposure. No other final reviewer grades or current aggregate were read. This assessment is not blinded, and unrelated cleanup scores are not model evidence.

Original primary-source research remains applicable: [proper scoring rules](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf), [complementary calibration/discrimination evaluation](https://arxiv.org/html/2301.10803v1), and [selection-induced evaluation bias](https://www.jmlr.org/papers/volume11/cawley10a/cawley10a.pdf). Current review concerns project semantics and observed evidence, not new library/API behavior. Earlier Context7 preprocessing checks and primary research are reused; no new broad research or experimental fit was conducted.

Confidence is high in my executed tests, identity checks and live observed bytes; qualified in future operational/generalization claims. Original reports remain unchanged. Only this final temporary review report is written; no implementation, deployment, activation or dependencies were changed.

Skipped independent full hosted/billing audit, raw training rerun and actual future-outcome evaluation. Principal risk: correctly reproduced models and a faster verified publisher can still deliver uncertain or insufficient prospective evidence; final **87/100** reflects those unresolved limits.
