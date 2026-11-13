# Independent architecture and discoverability review

## Fixed rubric (established before implementation inspection)
- Responsibility boundaries and dependency direction: 25 points. Modules have coherent purposes, shared contracts live in one place, runtime avoids unnecessary coupling.
- Discoverability and onboarding: 25 points. A new contributor can identify active entry points, frozen evidence, commands, and ownership without archaeology; navigation matches actual repository contents.
- Simplicity and maintainability: 20 points. Minimal coherent solutions, limited duplication, explicit invariants, manageable code and configuration.
- Correctness and operational safety: 20 points. Trust boundaries validated, failure paths safe, published model/evaluation integrity and live operation preserved.
- Verification and change confidence: 10 points. Meaningful reproducible checks cover important contracts and failure paths, and test/documentation commands work.

Total: 100. Scores assess the repository as delivered, not effort or a requested target. Deductions require concrete evidence. This rubric remains fixed for the repaired candidate.

Initial implementation inspection pending.

## Initial review — 2026-11-12

What this repo does: It collects baseball evidence, trains historical research models, and exports a public static prediction site. A separate private branch runs one serialized collector/publisher; I assumed modest public static traffic and one scheduled writer, not a general multi-user backend.

Initial score: **84/100**.

| Fixed category | Score | Evidence for deduction |
| --- | ---: | --- |
| Responsibility boundaries and dependency direction | 23/25 | The active static publisher and the older local dynamic app are not clearly distinguished at the contributor entry point; the latter lacks archive functionality exposed by its shared page. Shared collectors, model routines and validation are otherwise reused without new framework layers. |
| Discoverability and onboarding | 17/25 | 175 of 181 tracked files are at root, including 81 Markdown documents. README supplies neither setup/run/test commands nor a runtime/file map, and it does not directly link the operations runbook. The deployment document leads with a lower-level manual publisher rather than the durable operational transaction. |
| Simplicity and maintainability | 17/20 | A whole unreachable credential/network publisher remains below an unconditional exception; worker.mjs duplicates date validation and an unused team-map export already provided by static_schedule.mjs. |
| Correctness and operational safety | 18/20 | The supported local research page offers a forecast-download link that returns 404. Leading deployment guidance can send a new operator down a path that omits the current durable intent/receipt sequence. Strong immutable-source, private-writer, allowlist and failure safeguards substantially mitigate other risks. |
| Verification and change confidence | 9/10 | Actual targeted Python and Node checks pass, including artifact/contract/privacy tests. There is no documented safe contributor test/preview route, and the local-link gap is not covered. |

### Must fix

No production correctness/security blocker was established within this architecture-focused review. Do not mistake this statement for renewed model acceptance or full production verification.

### Should fix

1. **New contributors have no safe starting path** (`README.md:56–71`).
   - **What this is:** README is the project entry point and lists historical project records.
   - **Problem:** A fresh contributor cannot find the current app entry point, current operator, safe checks, local runtime requirements, or distinction between frozen evidence and mutable runtime without searching across 175 root files. Running a training script as a setup step can overwrite experiment outputs.
   - **Fix:** Add a compact linked file map and safe setup/check/static-preview instructions to README, link OPERATIONS_RUNBOOK.md, and explicitly mark training/evaluation outputs and source-lock paths as preserved evidence. Name Python 3.13, Node and the existing pinned environment; distinguish pure checks from state-changing collector/training commands and state-dependent checks.
   - **If we skip it:** Each maintenance task repeats repository archaeology and makes avoidable workflow mistakes.

2. **The deployment guide starts with the bypass path** (`STATIC_DEPLOYMENT.md:3–5`, `deploy_static.py:39–44`, `operate.py:425–447`).
   - **What this is:** deploy_static.py is a valid low-level asset publisher; operate.py supplies the current durable transaction around it.
   - **Problem:** The document calls the lower-level script the supported publisher without immediately explaining that live operational publication must retain intents and verified receipts through operate.py. A reader can publish directly without the durable transaction expected by the current runbook.
   - **Fix:** Prepend a short current-operations note linking the runbook and describing the existing document as a historical publication record plus low-level implementation reference. Preserve its dated verification claims unchanged.
   - **If we skip it:** Publication can bypass recovery and receipt recording despite passing an asset build.

3. **The advertised local research server has a broken archive download** (`index.html:24`, `worker.mjs:12–26`, `dev_app.mjs:7`).
   - **What this is:** dev_app.mjs serves the same page as production through createHandler.
   - **Problem:** Its page advertises `/api/forecasts`, but createHandler handles model/replay/health/schedule only and returns 404 for that download. I reproduced the 404 by invoking createHandler directly. Local evidence also does not carry production forecast/receipt state, so this is not a faithful preview.
   - **Fix:** Make a validated static export the recommended preview and explicitly label the old dynamic app's limitations. If keeping the dynamic app supported as a working page, hide or disable unavailable archive links there or implement them using the existing public-export contract; do not invent a second export layer. Add one test for the chosen supported-preview route.
   - **If we skip it:** A contributor can mistake a broken/incomplete local view for the current site.

4. **Inactive deployment still contains a dead credential and upload implementation** (`deploy_app.py:34–59`).
   - **What this is:** The legacy publication command intentionally raises at line 33.
   - **Problem:** Its entire old credential-reading/network-upload body is unreachable; whole-tree callers only use build_entry, main, and the regression that forbids publication. It adds code to inspect and a misleading apparent alternate deployment path.
   - **Fix:** With authorized deletion, retain --check and the explicit refusal, remove the unreachable body and resulting unused imports/constants, and retain the nonpublication regression. Adjust the test to assert no network access independently of an import removed with dead code.
   - **If we skip it:** Maintainers continue reading and preserving a publisher that can never execute.

### Nice to have

5. **Local server repeats a shared browser contract** (`worker.mjs:1–6`, `static_schedule.mjs:1–5`).
   - **What this is:** Both modules define TEAM_IDS and validDate identically.
   - **Problem:** Whole-tree search found no consumer of worker.mjs's TEAM_IDS export, and its date validator duplicates the schedule module it already imports. A date-validation correction would require two edits.
   - **Fix:** Import validDate from static_schedule.mjs and re-export it for the existing test_app.mjs caller; remove the unused duplicate map, or re-export it if maintaining the public module shape is preferable. No new shared file is needed.
   - **If we skip it:** Two definitions can diverge without any benefit.

## Minimal file-organization plan

**No existing file genuinely needs moving to complete this cleanup.** Moving active scripts changes bare Python imports, path-relative resources, browser imports, deployment allowlists, tests and historic rebuild assumptions. More importantly, prospective_endpoint.py:19–29 and prospective_lock.json freeze explicit source paths and bytes. Frozen documents, artifacts, ledgers, receipts and unsuccessful reviews must stay intact.

Add navigation in README, organized by task:
- Start here: PROJECT_BRIEF.md, safe local commands, current review status and OPERATIONS_RUNBOOK.md.
- Public app: index.html/styles.css/app.mjs; static_schedule.mjs; public_contract.mjs; build_static.py; deploy_static.py as lower-level primitive.
- Private operation: forecast.yml → operate.py → capture_forecasts.py/capture_shadow.py/season_calendar.py → evaluate_prospective.py/prospective_endpoint.py → static export/publication verification.
- Offline research: fetch_data.py, train_model.py, train_preseason.py, train_reset.py, descriptive robustness/precision scripts. State clearly these are not setup commands.
- Preserved evidence: selection/model/metric/replay JSON, append-only JSONL, prospective lock/policy, audit rounds and release manifests.
- Checks: test_*.py, five dependency-free Node scripts in current workflow, optional browser checks with an already installed browser/Playwright.
- Legacy/incomplete local tooling: dev_app.mjs, worker.mjs and inactive deploy_app.py, with explicit limitations.

A later physical folder migration has no demonstrated benefit sufficient to offset frozen-replay/lock risk now. If the user still wants it, seek approval with an exact move manifest and complete import/path/lock migration plan; never silently rewrite archived source identities.

## Inspection and validation

Read AGENTS.md, PROJECT_BRIEF.md, both Ponytail audit/review skills, README, pinned requirements, ignore rules, workflow, runbook, deployment record; traced the browser/export path and operator's durable publication sequence; inspected shared model/collector imports, prospective lock validation, tests and whole-tree callers of proposed cleanup targets. Did not read other reviewers' reports.

Ran `.venv/bin/python -m unittest test_build_static test_validate_public_inputs -q`: **11 tests passed**. Ran the current five-file dependency-free Node test command from forecast.yml: **5 scripts passed**. Direct local handler check confirmed `/api/forecasts` returns 404. Python emitted a tar-extraction deprecation warning for its future 3.14 default; the project workflow currently pins Python 3.13, so this is not a current failure.

Verdict: Fix onboarding/current-operation guidance first, then the small local/dead-code cleanup. Keep the frozen runtime and history in place.
Lean: approximately 30–35 lines removable, 0 dependencies needed. No measured performance claim.
Not checked: Full Python suite, browser rendering, provider/billing state, scheduled production operation, retraining or independent statistical/model acceptance. No project files edited, moved, deleted, or deployed by this reviewer.
