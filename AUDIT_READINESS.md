# Audit readiness observation — 2026-11-12

Preliminary verification only, not a scored review or release acceptance. Files were inspected in the shared working tree after commit `b7c9980`; the generated model artifacts were not yet committed and application integration was still changing. The final five independent reviewers must use a later pinned, hosted release.

## Checks performed by audit

Read both frozen experiment plans, research notes, data contract, selection/evaluation implementation and model tests. Did not run selection, retrain models, or invoke final evaluation. Independently recalculated the following from each saved held-out prediction JSON using Python's standard library:

| Track | Unique 2025 games | Accuracy | Log loss | Brier |
| --- | ---: | ---: | ---: | ---: |
| Rolling team model | 2,426 | 0.5630667765869745 | 0.6804941204530826 | 0.24384425980248306 |
| Prior-season model | 2,426 | 0.5605935696619950 | 0.6795754264356122 | 0.24333369000259170 |

Verified all dates were in 2025, game IDs were unique within each artifact, and each reported metric matched within 1e-12. Recomputed every probability from the saved feature columns and preserved **evaluated** logistic coefficients; maximum absolute differences were 1.67e-16 and 1.12e-16 respectively. This verifies arithmetic and artifact consistency; it is not independent proof of the entire feature history or deployed inference path.

Executed `.venv/bin/python -m unittest test_model test_fetch_data -v`: all 18 tests passed. Executed `.venv/bin/python -m unittest test_preseason -v`: all three tests passed. Executed `node --test test_app.mjs`: the app check script passed. These checks exercised the files then present; subsequent app edits need release-level verification.

## Evidence identities at inspection

| File | SHA-256 |
| --- | --- |
| MODEL_PLAN.md | aaf24ed659d89e4d98b4665d76af5d024aa9e0065e32c3eeb1de932fba4f8839 |
| MODEL_PRESEASON_PLAN.md | 8bb50816d2a1c0ac3fc82b3c7e30ba70b04f2daa60cc38bde0933cf6f29a4cb5 |
| model_artifact.json | e4d3dbf6d4f780c6c4609a6e652161a2338528a0c2b41f976da5fdf140d673f9 |
| model_metrics.json | 5625bb1a47a77a7e6f345c20d3abbee9a002d7a8eb23b80856abe1d368952076 |
| holdout_predictions.json | be1f2764f7ffae88a8557dfb464719eb86f7556501e63bb6d7959979934c13c4 |
| preseason_artifact.json | 0caea77d20eb339ea34d04febd560d078c5a030aa9f8db3df6c8d15206a644aa |
| preseason_metrics.json | 97a9085cb13ff37419395470f68bf1d70a6aecef766d02b6c7c1c80f7717b894 |
| preseason_holdout_predictions.json | b04093e85a44f36aef9c549c030b36d1134dba9027d6f1d42af4429441cb1a9d |

## Outstanding release evidence

- Pinned committed artifacts, completed model reports, and the hosted URL/deployment identity are pending verification.
- Verify real serving-path parity and replay identity, schedule behavior, missing inputs, freshness labels, errors, and free deployment operation.
- The rolling model's input history ends in 2025 and cannot provide current 2027 forecasts. The separate prior-season artifact uses 2026 summaries but stays fixed for each home/away pairing and excludes pitchers, lineups, roster changes and 2027 form. Score the whole requested objective without treating disclosure as a substitute for missing capability.
- At this inspection the preseason artifact has `publication_status: source_permission_review_required`. The release owner must resolve and record the publication decision described in its plan; audit has made no legal determination.
- Holdout-access history and source citations still require final-review inspection. This arithmetic check must not be interpreted as certification that every methodological or operational claim is correct.

No reviewer scores have been assigned. No application, collector or model code was changed by audit.

## Follow-up at model commit 76963ac

Model artifacts and `MODEL_REPORT.md` are now committed. Read the completed report and verified both metric files' plan/dependency hashes against current files; their training-code hashes match the evaluated code in commit `5e32102`, including the preseason track's shared training module. The preseason publication metadata now says `derived_probabilities_only`; the report records the project's decision and does not claim to grant source rights. This supersedes the earlier pending-metadata observation, without altering its historical record.

The app integration still has uncommitted changes and its chat reports waiting on approval. No hosted release URL or deployment identity has yet been verified by this audit. Five-reviewer launch remains pending that release evidence; the model owner's readiness message is not itself hosted-release verification.
