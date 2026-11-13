# Independent maintainability and correctness review

## Frozen rubric (written before implementation inspection)

- Correctness and trust-boundary validation: 25 points. Trace actual user-facing and automation inputs, failure behavior, prediction/data semantics and security; deduct for demonstrated unsafe or incorrect paths.
- Maintainability and duplication: 25 points. Clear ownership, smallest sufficient functions and modules, no stale alternate implementations, repeated logic with drift risk, readable names and coherent interfaces.
- Tests, fixtures and configuration consistency: 20 points. Meaningful regression coverage for critical branches, accurate fixtures, reproducible checks, and consistency between actual runtime, tests and configuration.
- Contributor navigation and workflow: 15 points. Accurate entry points, discoverable authoritative code/data, explicit commands and environment requirements; assess actual navigability rather than directory aesthetics.
- Error handling, operational clarity and efficiency: 15 points. Explicit failure states, resource boundaries, actionable errors, no avoidable repeated work or unnecessary dependencies.

Total: 100. Score observed evidence under this unchanged rubric; no target score or assumptions of unseen checks. Frozen model/protocol artifacts are preserved evidence, not cleanup candidates merely due to size or age.

## Review record

Implementation inspection has not started.

## Initial review — e36621f1d7529509027935fe2f86ab0d38afc037

What this repo does: It trains frozen historical baseball models, records actual prospective observations, and exports a static probability/evidence website. I assumed one private serialized operations writer, static public visitors, and contributors running local checks. I did not assume a general-purpose application server or arbitrary untrusted repository commits.

### Must fix

1. **The documented local research app silently loses retained forecast evidence** (`dev_app.mjs:7`, `worker.mjs:12`, `app.mjs:77-82,195`, `STATIC_DEPLOYMENT.md:23`).
   - What this is: The local app constructs its own evidence response containing only the old six artifact/replay inputs.
   - Problem: The current UI expects archive summaries, date-specific archives, publication membership, operations status and experimental evidence. A direct handler reproduction against actual retained files returned `retainedForecastRows:5`, `localArchiveSummary:null`, `localForecastArchive:null`, and HTTP 404 for `/api/forecast-days/2027-04-01.json`. The UI therefore says zero recorded coverage and renders retained forecasts as unrecorded previews in this documented development path.
   - Fix: Make the supported local preview serve an isolated current static export using the platform's existing static server. Keep the historical dynamic handler explicitly historical if preserving it. Add a focused preview parity regression and update the docs/export comment that promise the old local path is current. Avoid maintaining a second dynamic evidence serializer.
   - If we skip it: Contributors validate different evidence behavior locally from the public application and can mistake a preview limitation for missing data.

### Should fix

2. **Unreachable credential and dynamic publication code remains below a permanent refusal** (`deploy_app.py:31-59`, `test_build_static.py:186-190`).
   - What this is: The legacy publisher is intentionally disabled but still contains credential reading and the old publication implementation after an unconditional exception.
   - Problem: No runtime path reaches that implementation; `main()` has no callers except its CLI and the explicit blocking test. The existing safety test even patches a module imported only for this unreachable block.
   - Fix: Preserve the explicitly supported `--check` behavior and refusal, remove the unreachable block and its unused imports/constants, and adjust the blocking test to protect refusal before any publication. Keep historical files/commits and frozen evidence intact.
   - If we skip it: Readers must audit dead publication machinery and account configuration to understand a disabled command. This is maintenance debt, not an observed active security exploit.

3. **The old local handler duplicates an unused team map and shared calendar validator** (`worker.mjs:2-6`, `static_schedule.mjs:1-5`).
   - What this is: Schedule normalization already imports the static helper, but `worker.mjs` separately exports the same team map and date implementation.
   - Problem: Whole-tree caller search finds `TEAM_IDS` consumers importing `static_schedule.mjs`; the worker's copy is never read. The worker uses its duplicate `validDate` and `test_app.mjs` imports that copy. A future validator correction needs two edits and can leave local and static requests disagreeing.
   - Fix: Import and re-export the existing static `validDate` for compatibility; remove the unused duplicate map or re-export it if external compatibility is intentionally retained. Keep existing date tests.
   - If we skip it: Two definitions of the same rule remain despite one authoritative implementation already existing.

4. **There is no current contributor starting point for setup, complete checks, preview and code ownership** (`README.md`, `.github/workflows/forecast.yml`, `STATIC_DEPLOYMENT.md`).
   - What this is: The README explains scientific results and links historical records, but has no local setup/test/preview steps or executable source map.
   - Problem: A fresh contributor must infer Python 3.13 and five Node test entry points from the workflow; the readily discoverable local server has the concrete parity failure in finding 1. Numerous root historical review documents make the active operational path hard to distinguish from preserved history. This is a navigation defect, not an argument to move frozen records.
   - Fix: Add a short README contributor section with supported runtimes, approved environment installation, the complete Python/Node commands, a working static preview, links to the operations runbook, and a small source-by-purpose map. Label original review history as history; preserve paths and evidence.
   - If we skip it: The correct local development path remains undiscoverable without reading implementation and old release records.

### Debt ledger

- `fetch_data.py:144`: prior dates only because date-only source logs cannot establish intra-day availability. Ceiling is clear; **no-trigger**: marker does not state when/how to upgrade.
- `operate.py:154`: bounded polling can miss corrections after last successful visit. Ceiling is clear; **no-trigger** in marker. `CORRECTION_DISCOVERY_DECISION.md` and the operational report describe the policy; retain the limitation and link a meaningful revisit condition rather than implying it is fixed.

2 markers, 2 without an explicit upgrade trigger. These are documentation improvements, not justification to change frozen protocol or collection policy.

### Score under frozen rubric

| Category | Score | Rationale |
| --- | ---: | --- |
| Correctness and trust-boundary validation | 22/25 | Strong export/hash/input validation; documented local path misrepresents retained evidence. |
| Maintainability and duplication | 21/25 | Broad reuse and bounded scripts, but unreachable publisher and duplicated handler rules remain. |
| Tests, fixtures and configuration consistency | 18/20 | 149 Python tests and five Node entry points pass; no supported-local-preview parity regression. |
| Contributor navigation and workflow | 10/15 | Precise operations/research records but missing current setup/check/preview/source guide. |
| Error handling, operational clarity and efficiency | 14/15 | Durable publication ordering and explicit failure states are well covered; shortcut trigger comments need completion. |
| **Total** | **85/100** | Independent current evidence, not a target score. |

### Validation actually performed

- `.venv/bin/python -m unittest discover -p 'test_*.py' -q`: 149 tests passed in 22.344 seconds. Expected simulated rejected push observed. Tar extraction deprecation warnings observed in historical-rebuild code and its test; trusted committed-source reconstruction is not an independently demonstrated exploit.
- `node --test test_app.mjs test_static_schedule.mjs test_audit_schedule.mjs test_public_contract.mjs test_publication_verification.cjs`: five test entry points passed.
- Direct current handler reproduction documented above used actual retained artifacts and ledger count, without network or writes.
- Read the brief, work instructions, three Ponytail audit/review/debt skills, README, dependency pins, workflow, export/deployment/publication paths, public/browser contracts, relevant tests, operational sequencing and documentation. Searched whole-tree references before calling code unused.
- Project working tree remained clean during this initial review; report is outside the project.

Verdict: fix the documented local-preview discrepancy and current contributor guide first; remove narrowly proven legacy duplication when authorized. No directory reorganization or new dependency is necessary for these findings.
Lean: roughly 30 unreachable/duplicated implementation lines removable, zero new dependencies required.
Not checked: live deployment, browser interaction, installing dependencies on a fresh host, future 2027 operation, every frozen model/training detail, or the separate scientific and UX gates. Scores apply to this code-quality remit, not model accuracy or those gates.
