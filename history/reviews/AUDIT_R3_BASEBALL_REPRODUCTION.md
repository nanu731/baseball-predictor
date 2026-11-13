# Independent frozen P0 raw-data reproduction — retained baseball reviewer

**Result: PASS.** The original preseason model was independently reconstructed from archived raw inputs and refitted in isolation. The regenerated 2025 held-out predictions and metrics are **byte-for-byte identical** to the published reference. Every numeric value in the deployment artifact also matches exactly; three publication-metadata fields differ as expected between the original evaluated source and its later publication revision.

This is reproduction evidence, not a new experiment, new holdout result, candidate promotion or regrade. My last graded assessment remains **79/100** until the final immutable candidate is reassessed.

## Exact scope and source

- Original evaluated implementation: `5e32102bd01caf3adce001ab01d87cdbeef226b2`, exported from local Git into `/private/tmp/mlb-baseball-p0-reproduction/original_source`.
- Published reference outputs: `76963ace805921c2b7c4064237fde165ac5a0489`, separately extracted into the `reference` directory.
- Private archived inputs: copied read-only from the workspace into `supplied_inputs`; no fresh network data used.
- Approved existing interpreter: `/Users/narayanlekhi/Documents/GitHub/baseball-predictor/.venv/bin/python`.
- Only the original frozen `evaluate` path ran. The frozen selection record was verified against the publication reference and retained. **No candidate selection, hyperparameter search, calibration fitting, new historical study or pitcher experiment ran.** The original function fits its evaluated 2016–2024 coefficients and subsequently its separate deployment refit through 2025, as designed; the deployment refit was not presented as held-out evaluation.

Before fitting, I independently verified that the original implementation matched the hashes recorded in the published metrics:

| File | SHA-256 |
|---|---|
| `train_preseason.py` | `9cd204d96905462de83467e8172948dfd405524f9ed77461ddeee49a7f44fb08` |
| `train_model.py` | `83bfb3bfa0fba40efc02f31fd9a38c5a4afedac5e9d16936e188ca9d1a302fa6` |
| `requirements.txt` | `a2b6d7180ba78e1ab150275baa78128b328cd2283a6be0156b2d0ca29649cb16` |
| `MODEL_PRESEASON_PLAN.md` | `8bb50816d2a1c0ac3fc82b3c7e30ba70b04f2daa60cc38bde0933cf6f29a4cb5` |

The original collector hash is `e4eccde348752bb0741ae3d196fc61a09d51123a33a601b7c55440859ce7b5dd`. Later source was not substituted for the original evaluated model code.

## Independent input-integrity and reconstruction checks

Created my own [input manifest](/private/tmp/mlb-baseball-p0-reproduction/input_manifest.json), hashing **all 28 supplied files**: eleven Retrosheet ZIPs, their eleven retrieval metadata files, the 2026 standings snapshot and metadata, and both normalized CSVs and their manifests. Coordinator claims were not treated as input certification.

For each 2015–2025 ZIP, checked the actual SHA-256, byte count, source URL and retrieval timestamp against its retrieval metadata and both applicable collector manifests. All matched. Every ZIP passed CRC verification. For the 2026 snapshot, checked actual bytes/hash and retrieval metadata against the preseason manifest. Its hash is `0c1d146f0e6e081f32a6a9a93e50687380d3ef4aab67d7bdeeaf83d8a7d2db6f`. The supplied preseason manifest exactly matched the provenance embedded in the original published metrics.

**Eligible game inputs:** ran the original collector against the copied cached archives, with a process audit hook rejecting any socket connection. It reconstructed **25,157 retained games** from **25,193 raw games**. The normalized `games.csv` was byte-identical to the supplied original:

`09fe76e3b2b5112e521e67e80c9b6198bef97dad9262c49f9441796b957e10e2`

The regenerated game manifest differed only in `generated_at`, correctly reflecting this reproduction rather than backdating it. All other manifest content matched.

**Preseason totals:** the original evaluated-source collector predates the later preseason-totals collection helper, so I independently aggregated the raw ZIP records with a small standard-library routine. It included later-completed games and ties, retained the original franchise alias, rejected duplicate IDs or unsupported forfeit/protest cases, and checked 30 teams and balanced league totals. The 2026 rows were reconstructed from the archived standings snapshot using the explicit MLB-to-franchise mapping; all 30 teams were unique, W/L/T reconciled with games, and Baltimore/New York AL had 161 games while the others had 162. The resulting **360 team-season rows** matched the original CSV byte for byte:

`382d874f5eea1af584832ffc3c71bd2ecffab35edbe20f3b63c9225147e19f43`

I retained the original preseason provenance manifest after checking all source identities and reproducing the exact CSV. I did not claim to rediscover its historical retrieval times or independently regenerate every narrative manifest field. Both numerical input CSVs were rebuilt from raw archives/snapshot; this is not merely normalized-input inference replay.

## Fit and output comparison

Comparison tolerance was set to **absolute 1e-12, relative 0** before checking outputs. Observed differences were stronger than that tolerance: **zero** for all compared numeric leaves.

| Output against publication reference | Numeric leaves compared | Maximum absolute difference | Byte identity |
|---|---:|---:|---|
| `preseason_metrics.json` | 783 | 0 | Exact |
| `preseason_holdout_predictions.json` | 19,408 | 0 | Exact |
| `preseason_artifact.json` | 2,628 | 0 | Numerical identity; publication metadata differs |

The regenerated held-out file contains **2,426 games**. Independently summing probability losses from those regenerated rows produced:

- Log loss: **0.679575426435615**.
- Binary Brier score: **0.24333369000259158**.
- Accuracy at 0.5: **0.560593569661995**.

These independently calculated sums agree with the saved metrics within 1e-12; tiny summation-order differences are distinct from the exact equality of the generated metric JSON. All evaluated coefficients, calibration values, confidence intervals, monthly metrics, deployment coefficients and 870 deployment pairings were covered by the recursive output comparison. The original code's inference parity assertion also ran.

### Metadata-only differences, not numerical failures

The original evaluated source produces the pre-publication artifact. Relative to the later published reference, exactly these three nonnumeric paths differ:

1. `/publication_status`: original `source_permission_review_required`, reference `derived_probabilities_only`.
2. `/limitations/2`: the original source says public use requires a documented decision; the reference says only derived probabilities are published and raw standings are not redistributed.
3. `/source_usage`: absent from the original artifact; present in the publication reference with the personal noncommercial/derived-publication statement.

No permission decision was made or altered by the reproduction. The reference artifact hash is `e0d3f6c9222d48318d709ac2be1e9bdeba53b261ad8a6f46ab76f06ad2372ca4`; the reproduced pre-publication artifact hash is `0caea77d20eb339ea34d04febd560d078c5a030aa9f8db3df6c8d15206a644aa`.

## Runtime and executed checks

Python **3.13.9**, macOS arm64. All ten installed requirement versions exactly matched the original pinned requirements: cloudpickle 3.1.2, joblib 1.6.0, narwhals 2.28.0, numpy 2.5.4, pandas 3.1.1, python-dateutil 4.0.0, scikit-learn 1.9.1, scipy 1.18.1, threadpoolctl 3.8.0 and tzdata 2026.6. `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS` and `MKL_NUM_THREADS` were each 1. No dependency installation occurred.

- Independent raw-input, schema, source-manifest, reconstruction, frozen-selection and numeric-comparison assertions: passed.
- Original collector plus independent total reconstruction: approximately **3.739 seconds** within this run.
- Original frozen evaluation/refit path: approximately **1.679 seconds**. These local times are reproduction observations, not production capacity evidence.
- Original-source `python -m unittest test_model test_preseason -q`: **10 tests passed in 0.241 seconds**.
- All 28 supplied workspace files were rehashed at the end and unchanged. Workspace `preseason_metrics.json`, `preseason_holdout_predictions.json`, `preseason_artifact.json` and `preseason_selection.json` still exactly matched their immutable publication references.

No network call, credential access, repository edit, artifact overwrite, publication, activation or new experiment occurred. All generated outputs are private temporary files.

## Evidence files and interpretation

Private evidence directory: `/private/tmp/mlb-baseball-p0-reproduction`.

- [Input manifest](/private/tmp/mlb-baseball-p0-reproduction/input_manifest.json): independently computed hashes and raw-source checks.
- [Reconstruction results](/private/tmp/mlb-baseball-p0-reproduction/reconstruction.json): input byte equality and raw counts.
- [Comparison results](/private/tmp/mlb-baseball-p0-reproduction/results.json): complete numeric/metadata differences and independent scores.
- [Runtime identity](/private/tmp/mlb-baseball-p0-reproduction/runtime.json): exact interpreter, dependencies and settings.
- [Final integrity](/private/tmp/mlb-baseball-p0-reproduction/final_integrity.json): workspace preservation and driver/collector hashes.
- [Execution log](/private/tmp/mlb-baseball-p0-reproduction/execution.log): actual collector/evaluation output.
- [Reproduction driver](/private/tmp/mlb-baseball-p0-reproduction/reproduce.py): preserved review procedure, including assertions and network rejection.

The directory contains copied private source data and must not become a public website asset. Preserve the report and appropriately scoped verification evidence separately from raw inputs.

This closes the **specific evidentiary gap that I had not independently reproduced P0 training/evaluation from raw archived data**. It does not alone close my combined reproduction/$0 operating reservation, establish T1 usefulness, or supply future 2027 outcomes. I remain the same retained reviewer with the previously disclosed exposure limitations; this is not a blinded review. A final candidate regrade is still pending and no points are awarded here.

Skipped/not checked: fresh upstream source retrieval, legal permission determination, other model training and full production operating cost. Risk: exact historical reproduction confirms reproducibility, not current-game adaptation or future predictive usefulness.
