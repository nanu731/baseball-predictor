# R3 data/live-inference scored follow-up

Reviewed 2026-11-13 UTC. **Current score: 87/100 under the original unchanged rubric.** This is a retained-context follow-up, not a fresh or blinded review. Preserve the original 81/100 report and both acceptance addenda as historical assessments.

**Recommendation:** bounded, best-effort 2027 **research collection may resume with the reviewed code/model/protocol bytes fixed and the existing safeguards retained**. This is a recommendation only; I did not activate anything. It is not certification that the complete 2027 forecasting objective has been achieved, a service guarantee, or model promotion.

## Reviewed release identity

- Final source: `0a328338f565166ab34c21e3aab5183605750002`, detached checkout `/private/tmp/mlb-audit-r3-followup`.
- Exact export: `/private/tmp/mlb-audit-r3-followup-public`.
- Separate publication evidence: `dbaf08397d59c8045a158ca4d2e1c7a4054ad720`; supplied receipt `/private/tmp/mlb-audit-r3-followup-receipt.json` independently matched an actual receipt in that commit.
- Live URL: [MLB Match Predictor](https://mlbpredictions.happybuddha1008.workers.dev).
- Receipt deployment: `970184f4-f503-4ad4-b108-1e4a09df8e4f`; version `238db27e-df4f-4056-84d1-570112050f02`; verified public availability **2026-11-13T03:06:47.727Z**. Exact publication time remains unknown (`published_at: null`).

## Original rubric and current earned points

The weights below are exactly those fixed before the original R3 inspection. The full objective remains useful, reproducible, free individual-game probabilities for the 2027 season; this follow-up does not substitute successful publishing or test conformance for that objective.

| Criterion | Original | Current / unchanged weight | Evidence-based explanation |
|---|---:|---:|---|
| Data provenance and reproducibility | 17 | **20 / 20** | Recover the three points withheld for unknown-franchise acceptance. Collector and model boundaries now reject it; the accepted candidate reparsed all eleven retained archives into the byte-identical 25,157-row frozen CSV. Final code identity preserves that evidence. |
| Temporal integrity and leakage prevention | 18 | **18 / 20** | Prior-date freezes, real prospective observation times, and cutoff enforcement remain strong. The two-point historical contemporaneous-availability/correction-reconstruction limitation is unchanged. |
| Live game identity, completeness, corrections | 17 | **20 / 20** | Recover the three points withheld for never revisiting older completed dates. The accepted bounded rotation and actual reconciliation logic now revisit them, preserve prior forecasts, distinguish attempts from successful durable observations, and explicitly report remaining gaps. The revised protocol has its own public receipt. Full credit here is for the implemented, tested identity/completeness/correction contract; observed season coverage is scored separately below. |
| Inference/training parity and fail-closed behavior | 14 | **14 / 15** | Per-call state reuse retains raw-source, timing, ordered-witness, saved-state, and probability checks. The actual production T1 ledger is still empty; the one-point real nonempty production-path deduction remains. |
| Prospective operational evidence and coverage | 8 | **8 / 15** | Actual publication recovery and a successful three-export hosted rehearsal strengthen operational evidence. They do not resolve the seven-point absence of in-season lifecycle, measured season coverage, or sustained operation within free allowances. |
| Practical 2027 usefulness and honest limitations | 7 | **7 / 10** | Frozen historical scores support a modest baseline, and the public labels remain candid. Three points remain withheld because deployed estimates are still 2026-summary priors and actual daily 2027 usefulness is unobserved. |
| **Total** | **81** | **87 / 100** | **+6, entirely from the two independently verified remedies. Thirteen points remain withheld.** |

No points are awarded for merely reaching publication, passing a desired grade, or relabeling synthetic evidence. No new numerical threshold or model-selection rule has been introduced.

## Findings and acceptance status

**Original F2, unknown franchise — accepted and present in the published source.** The canonical registry check in `fetch_data.py:55-59` and shared training validation in `train_model.py:71-78` retain the OAK→ATH source normalization and reject unsupported franchise state. The negative fixture, nonmutation assertions, and byte-identical real-data reparse from my acceptance addendum remain applicable by final-source identity. No frozen artifact, metric, holdout-prediction, P0/T1 forecast-ledger, or outcome-ledger change appeared in the direct original-to-final scoped Git comparison.

**Original F3, old-date corrections — accepted; its prior publication condition is now satisfied.** The seven-date rotation, attempt journaling, late/unacknowledged evidence refusal, and fixed-window reconciliation in `operate.py:132-157` and `operate.py:229-334` are unchanged from the accepted code. The two actual `test_reconciliation` tests exercised retained temporary Git histories, including a later unacknowledged incomplete capture; they were not mocked copies of the report logic. The state-reuse optimization remains accepted only within a stable archived-input validation call, with no cross-call reuse.

I ran `load_lock` on the final source. It accepted current lock hash **`713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`**, using its first own verification at **03:06:28.998Z**, and preserved the original integrity anchor **`59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`**, verified at **01:24:39.545Z**. Lineage contains two locks. The old receipt was not reused as proof of the new bytes.

**Original F1, full objective — still pending.** The actual served prospective evaluation still says `insufficient_evidence`: five P0 records, zero T1 records, zero outcomes, eight observed games on one future date, and no complete-result dates. It is awaiting the fixed cutoff and does not promote a model. The private reconciliation report correctly remains incomplete, with no successful-push acknowledgment, no final calendar attestation, and 269 outstanding dates. This is expected before the target season and cannot be repaired with fixtures.

Owner/acceptance: Operations and Modeling must retain genuine pregame/publication evidence, actual completed-day witnesses and outcomes, and missing-coverage denominators as the season occurs. Independent review must apply the frozen protocol; no post-outcome retuning or fabricated dates.

**Original F4, historical timing reconstruction — unchanged.** Later corrected game logs and official dates cannot establish exact historical pregame availability. The freeze/exclusion rules and candid disclosure remain appropriate. Owner: Modeling and Data & Live Feeds; preserve the distinction between reconstructed backtests and actually observed forecasts.

**No new actionable data-correctness defect was found in this follow-up.** This is not a claim of exhaustive correctness across every release component.

## Publication failure, recovery, and runtime evidence

I inspected job summaries and actual operator-step logs, separately from the safeguard unit-test output:

- [Failed publication run 43356113726](https://github.com/nanu731/baseball-predictor/actions/runs/43356113726): the operator stopped because `/api/model.json` differed from its expected public bytes. It did not produce a successful receipt for that attempt. I did not establish the underlying mismatch cause; I do not label it a harmless cache issue without evidence.
- [Recovery/publication run 43356579265](https://github.com/nanu731/baseball-predictor/actions/runs/43356579265): actual receipt verification occurred at **03:06:28.998Z**, followed by the normal publication and another successful verification at **03:06:47.727Z**, then durable completion for final source `0a328338...`. This is stronger recovery evidence than merely printing a simulated unit-test error. It proves this recovery occurred, not future reliability.
- [Optimized hosted check 43355381293](https://github.com/nanu731/baseball-predictor/actions/runs/43355381293): the reported fixture had 2,423 shadow records, real validators, and injected clocks/cached HTTP responses. Capture, evaluation, and three independent exports passed in **190.304 seconds** measured wall time; exports took approximately **60.52, 60.46, and 60.92 seconds**. Preparation was approximately **59.19 seconds** separately. This is synthetic computational evidence, not real September 2027 activity.

The hosted benchmark expressly excludes **Git extraction and operator reconciliation**. Its simulated responses also do not measure real data-source/provider network delay, pushes, or deployment propagation at season scale. The actual small-archive production publication/recovery and the separately documented local reconciliation measurement do not close that full season-scale transaction gap. The successful result is useful evidence of improvement, but it does not guarantee every future attempt fits the ten-minute job cap or a monthly free allowance.

## Recommendation on resuming research collection

**Yes, from this data/live-inference review, on a bounded best-effort research basis.** No outstanding concrete data-integrity or publication-proof defect identified here requires keeping collection paused. The original F2/F3 blockers are remedied, the revised lock is public with valid lineage, integrity checks fail closed, and an actual failed-publication recovery has been observed.

Keep the reviewed code, model parameters, source-validation rules, protocol and lock fixed; operational evidence may append through the authorized private single-writer path. Retain the private repository, scoped credentials, actual $0 blocking budget, seven-historical-date cap, existing schedule/window, ten-minute timeout, durable prepublication intent, exact-byte verification, and fixed checkpoint. Stop or report missing coverage on failures/quota exhaustion; do not add a paid fallback, relax validation, backfill past forecasts, or change the cutoff to improve results. Monitor actual run duration and coverage as genuine operation becomes possible.

The owner reports that the Actions account showed **$0 spent / $0 blocking cap**, rechecked in the UI at approximately **03:10 UTC**. I did not independently inspect billing UI, and the recommendation relies on that reported control continuing to hold; a repository flag alone is not independent billing proof.

The runtime-scope gap is a reliability/coverage uncertainty, not evidence that the accepted validator can safely be bypassed or that money may be spent. A bounded timeout can leave a pending intent and missed forecasts; those must remain visible. Resuming this experiment is therefore compatible with an **87/100 incomplete full-objective grade**. It does not certify current T1 usefulness or authorize promotion. In November 2026, enabling the existing future schedule would not authorize collecting invented 2027 results outside its operating window.

## Exact follow-up checks and evidence reuse

1. Verified final detached HEAD. Compared nineteen relevant code/test/policy/workflow/benchmark files byte-for-byte with the accepted optimized candidate: `fetch_data.py`, `train_model.py`, `capture_forecasts.py`, `capture_shadow.py`, `expected_schedule.py`, `season_calendar.py`, `evaluate_prospective.py`, `operate.py`, their selected focused tests, `prospective_endpoint.py`, numerical policy, correction decision, workflow, and benchmark script. This is the basis for carrying forward the earlier 44 focused tests, seven lock-supersession tests, nine shadow tests, additional forged-record checks, and retained-data reparse; I do not describe those as rerun now.
2. Compared original-to-final model artifacts, metric files, both holdout prediction arrays, and the P0/T1/outcome ledgers: no differences for those queried files.
3. Hashed the exact export and matched **all nineteen files** to `export_files_sha256` in the receipt. Matched the receipt object to the separate evidence commit. Eighteen are public assets; `_headers` is export configuration.
4. Ran final `load_lock` lineage validation and read the actual prospective/reconciliation summaries. Ran `node public_contract.mjs /private/tmp/mlb-audit-r3-followup-public/api`: passed. Working tree remained clean.
5. Used isolated Chrome context `audit-r3-data-followup`. Four independently fetched live assets were HTTP 200 and matched the exact receipt/export: model `2a8afeb2818b779cc2e9e8a7b6c3e7897699bc52b4f2b504a5498af69d19e73d`; prospective evaluation `48501d6fe3ecb9c8ceaf37900e12bcbbe29873485e5a762f74bf7fc7c54d5ff7`; lock `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`; April 1 archive `f6e8318442f1e93544dfe2e6c8dbe7487432ca133dac0c4f8b609ee104ec0242`.
6. Read the live page's actual labels: five recorded preseason estimates, three unrecorded previews, daily forecasts unavailable, configured scheduling distinguished from unconfirmed activation/service, and no scheduled capture attempt recorded. Read hosted logs showing 149 Python tests and the JavaScript release checks passing; the temporary bare-Git rejection inside safeguard tests is distinct from the real public-byte failure identified above.

The original primary-source research remains applicable: [Retrosheet game logs](https://www.retrosheet.org/gamelogs/index.html), [reuse/correction notice](https://www.retrosheet.org/notice.txt), [MLB machine statuses](https://statsapi.mlb.com/api/v1/gameStatus), and [GitHub scheduling documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule). No new API syntax/configuration claim required another library-documentation query. The original operational guarantee caveats are retained, not inferred away from a successful trial.

## Independence and limitations

This is explicitly retained-context review. I know my own original findings and prior acceptance results; I did not read other reviewers' reports or updated scores. During this follow-up's technical-document inspection, `OPERATIONS_HOSTED_CHECKS.md:70` incidentally exposed the earlier aggregate phrase “mean 84/100”; `OPERATIONS_RUNBOOK.md:135` exposed a “95-point review gate” reference. I reported that exposure to the coordinator immediately. Neither number informed my weights, point changes, or recommendation. The original report's earlier incidental-exposure disclosure remains preserved.

No new models, dependency installation, training, publication, activation, paid action, or future baseball evidence was performed. I did not independently inspect the current billing UI or authenticated hosting-provider metadata. No expensive benchmark was rerun, and a complete season-scale network/publication transaction remains unmeasured here.

Skipped duplicate full-suite/benchmark runs and billing UI verification. Remaining risks are actual 2027 coverage/usefulness, incomplete end-to-end season-scale runtime evidence, and corrections after a date's last successful poll; all original reports/addenda remain unchanged.
