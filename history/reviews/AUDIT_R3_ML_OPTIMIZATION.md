# R3 ML optimization and replacement-lock acceptance

**Focused addendum only. Original rubric, 90/100 score, original report and prior acceptance report remain unchanged.** No full reassessment, numerical rescoring or new model-performance evidence is implied.

## Exact reviewed candidates

- MAIN `fdbae0082ba5befb8760bdc10be79260ce8be7a2`, `/private/tmp/mlb-audit-r3-optimized-main`.
- OPERATIONS `03d603687e02e4c8f88acc9bccc82d5611c33b09`, `/private/tmp/mlb-audit-r3-optimized-ops`.
- Previously inspected candidate: MAIN `8c0629b422073ccd6710d3d8627b8c6bad443b1e`; corresponding OPERATIONS `a6092fffa5024cd90b7e8d34271036e877b4330e`.
- New unpublished lock SHA-256 `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`, source `f7e566af40d5c924870942ffdb6511a0eb519cc6`, recorded `2026-11-13T02:53:38.834120+00:00`; event ID `614d0afef1071c66e2c10eca1ae8ae955f1f3e81678e38fdd80011210ed1a895`.

## Decisions

| Item | Status | Evidence |
|---|---|---|
| State-validation optimization preserves feature/inference semantics | **Accepted locally** | Changed function is limited to the archive validator; old/new differential check agrees, and state construction/issuance code and model artifacts are unchanged. |
| Actual replacement-lock file bindings and lineage | **Accepted locally** | Exact hash and all 26 bindings validate against committed/current source. Original published anchor is preserved. |
| Frozen numerical protocol and precision-study preservation | **Accepted** | Endpoint code, policy, statistical method, model code/artifacts and precision-study files are byte-identical to the previously accepted candidate. |
| Replacement lock's public/operational acceptance | **Pending** | No qualifying publication receipt exists in the inspected candidate. `load_lock` correctly raises `LockNotPublished`. |
| Future effectiveness, T1 promotion, operational reliability or new score | **Not established** | No new actual 2027 observations were supplied or created. Original scientific limitations remain. |

No new blocking defect was reproduced within this focused scope.

## State-cache semantic inspection

The functional diff is confined to `capture_shadow.validate_shadow_archive`, at `capture_shadow.py:249–289`. A syntax-tree comparison of every function in that module confirmed that only this validator function changed. `verified_state`, state initialization, feature construction, issuance and probability calculation functions are unchanged.

The local cache key includes official date, exact issuance timestamp and the ordered witness-ID tuple. Initial state and cache root are fixed for the validation call, and the cache is created inside that call. Thus different cutoffs, witness selections or subsequent calls do not share reconstructed states. The code still checks each row's own saved state hash/bytes, processed date, witness sequence, archived schedule, probability and paired P0 identity after a cache hit. `score_state` remains a read-only calculation.

Prefix hashing now advances one SHA-256 accumulator once across the witness ledger and records each prefix length. The membership test uses each witness's ledger position. This is equivalent to the previous prefix-set containment check for the validated ledger: `capture_forecasts.read_ledger` rejects repeated event IDs, so a witness ID cannot silently move to a later duplicate occurrence. These changes avoid repeated work without changing selected state inputs or numerical calculations.

I independently generated a small temporary synthetic archive with an actual nonzero prior-date run-differential adjustment and two forecasts sharing the same state. Executing the **previous committed validator** and the new validator against those same bytes produced identical successful results. State reconstructions fell from two to one. Each stored forecast probability exactly matched an independent call to the unchanged state reconstruction and `score_state`, and every archive file remained byte-identical before and after validation. This was a synthetic semantic test, not actual 2027 evidence or a performance benchmark.

## Actual lock and numerical-policy verification

Using the pinned OPERATIONS snapshot with the read-only Git history repository, I independently:

1. Recomputed the new lock SHA-256 and verified the exact source commit and all 26 current/committed file bindings through `validate_lock_content`.
2. Validated a two-lock chain directly to the original published lock `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`, with original retained qualifying receipt at `2026-11-13T01:24:39.545Z`.
3. Confirmed that neither the new `713d...` lock nor discarded `90a572acda001ca8f1df8b1d01bf09cddd362e53d6d5f2c924ccc0a8c87ac33a` draft has a publication receipt in the inspected ledger. The discarded draft is still recoverable byte-for-byte from the previously pinned Git commit. It therefore does not replace or reset the original published integrity anchor.
4. Confirmed that `load_lock` refuses the new candidate as unpublished. The old publication cannot authorize the changed validator bytes.
5. Compared the scoped MAIN and OPERATIONS files: lock, validator, endpoint code and precision JSON match.

Relative to the prior accepted candidate, the complete `prospective_endpoint.py`, `prospective_endpoint_policy.json`, `train_reset.py`, `train_model.py`, `train_preseason.py`, `analyze_robustness.py`, `reset_artifact.json` and `preseason_artifact.json` are unchanged. This preserves the already-checked cohort order, numerical gates, cutoff, bootstrap method, integrity handling and model probabilities. The precision script, input plan, saved result JSON and report are also unchanged; rerunning the expensive precision simulation was unnecessary.

## Focused checks executed

- `PYTHONDONTWRITEBYTECODE=1 .../.venv/bin/python -m unittest test_capture_shadow test_reset`: **18 tests passed** on pinned MAIN. The new cases exercise within-call reuse, distinct issuance cutoffs, state/witness mismatch rejection, subsequent-call source rereading and invalid witness-prefix refusal.
- Independent old/new validator differential test with two synthetic forecasts and nonzero state adjustment: **passed**, identical validation results and exact inference, reconstruction count **2 → 1**, no archive mutations.
- Actual new-lock binding, chain, original-anchor and unpublished-refusal checks: **passed** on pinned OPERATIONS.
- Function syntax-tree comparisons and unchanged-file byte comparisons described above: **passed**.
- MAIN commit identity confirmed and working tree remained clean after checks.

I did not duplicate the data reviewer's extended adversarial validation or the coordinator's full suites/season benchmark. I did not inspect hosted run `43355381293`; its result and hosted-runtime acceptance belong to the technical release review. No hosted-performance conclusion is drawn here.

## Pending acceptance and limitations

**Owner: Operations/release.** The new lock still requires its own timely, exact publication receipt and post-publication verification. After authorized publication, verify that it loads successfully while retaining the original `59f...` integrity anchor. This report is local acceptance of the pinned code and lock preparation, not permission to publish or resume automation.

No production files, dependencies, credentials, publications or earlier reports were changed. No additional primary-source/library research was needed because this check concerns local algorithmic equivalence and unchanged numerical policy; the original research basis remains in the original report.

Skipped full refits, repeated precision simulations, large benchmarks and live/hosted verification. Remaining risk: the candidate is unpublished, and local semantic parity does not establish 2027 forecast effectiveness, uninterrupted service or free-capacity availability.
