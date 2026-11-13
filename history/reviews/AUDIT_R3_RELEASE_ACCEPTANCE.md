# Focused R3 technical release acceptance addendum

Date: 2026-11-13 UTC. This is an acceptance check against my original F1–F3 criteria plus the requested P0 evidence default. **The original weighted rubric, 86/100 score, and original report are unchanged. This is not a new full review or rescore.**

## Pins and scope

- MAIN: `8c0629b422073ccd6710d3d8627b8c6bad443b1e`, `/private/tmp/mlb-audit-r3-fixes-main`.
- OPS: `a6092fffa5024cd90b7e8d34271036e877b4330e`, `/private/tmp/mlb-audit-r3-fixes-ops`.
- New candidate lock points at source `24ed905ade55b7cc9cf243620eb11b161b8803fb`. It is unpublished. Lock supersession acceptance belongs to the separate ML review; I did not approve it here.
- Candidate local export: `/private/tmp/r3-release-acceptance-export`, built from the exact OPS pin using `MLB_HISTORY_REPOSITORY` and `MLB_SOURCE_COMMIT`.
- Published release remains the original `d76716fca7a7b529d4f44561808c2213d3090875`, according to the coordinator. I did not republish or claim these fixes are live. Automation is paused according to the coordinator; I did not independently inspect its settings.
- No moving HEAD, other reviewer report, new grade, or runtime edit was used. A diff-stat listed audit filenames but their report contents were not read.

## Acceptance decisions

| Item | Status | Basis |
|---|---|---|
| F1: complete release checks and fixture repairs | **Accepted for these source pins** | Both formerly failing tests now have appropriate fixture/allowlist behavior; my focused tests pass on MAIN and OPS. Hosted full-suite step independently reports success. |
| F2: real nonempty season benchmark | **Not accepted as closure; further revision/measurement pending** | A real validator fixture now exists, but the timed path excludes two of production's three export rebuilds and reconciliation work. Hosted baseline result was still pending at final inspection. |
| F3: observed operation labels | **Accepted for candidate implementation** | Configuration, unverified activation, no recorded attempt, unavailable status, partial capture, and observed capture are separated. Synthetic status rendering and actual candidate no-attempt rendering checked. |
| P0 evidence/replay default | **Accepted for candidate implementation** | Preseason default, matching model/results copy, download link and replay verified in the local browser. |
| Publication, final-pin parity, and live acceptance | **Pending** | The candidate has not been published. Nothing in this addendum grants final live acceptance. |

## F1 evidence

Locations: `test_build_static.py:98–143`, `test_shadow_export.py:73–114`, `.github/workflows/forecast.yml:81–93`.

The export test retains an exact expected public file set, derives forecast-day partitions from actual ledgers, conditionally includes the protocol lock, and requires exported lock bytes to match the source. It compares archive event IDs with source records and preserves the original five real manual forecast identities/earliest publication times. It does not merely remove the original assertions.

The empty-shadow test now deliberately constructs a source-only temporary fixture: no private data/cache is extracted, empty ledgers and explicit synthetic status are created, and the export must run without importing numerical/training modules. Operational seeded private data no longer causes an irrelevant failure.

Manual `check`/`publish` workflow paths run the Python discovery suite and five JavaScript test files; routine collection runs retain the smaller operator suite. This follows the original request to make release validation complete without repeating every expensive check during each collection attempt.

Checks I personally executed:

- MAIN `python -m unittest test_build_static test_shadow_export -q`: **13 tests passed**, 4.740 seconds.
- OPS same command: **13 tests passed**, 4.176 seconds.
- OPS `node --test test_app.mjs test_static_schedule.mjs test_audit_schedule.mjs test_public_contract.mjs test_publication_verification.cjs`: **five files passed**, approximately 0.28 seconds.
- OPS `git status --porcelain`: clean after checks.
- MAIN/OPS `test_build_static.py`, `benchmark_season.py`, workflow and `app.mjs` compared directly: no differences in inspected common fix files.

[Hosted check run 43353544112](https://github.com/nanu731/baseball-predictor/actions/runs/43353544112), job `131650052806`, independently returned “Validate the complete release candidate: success.” At inspection, the season benchmark remained in progress and the final operator check remained pending. Full decoded job logs were not yet available (connector returned BlobNotFound while job was running), so I do not claim a hosted count from that summary. The coordinator's separately reported 147-test runs on both pins are not my own executions and are not needed to describe my focused test result.

## F2: meaningful new evidence, incomplete production envelope

Locations: `benchmark_season.py:98–195`, `:198–234`, `:237–287`; production `operate.py:222–226`, `:376`, `:402`, `:440–447`; `verify_publication.cjs:20`; `publication_verification.cjs:16–27`.

The new fixture represents 2,400 games, eight start-time revisions, complete prior-date witnesses, synthetic outcomes and membership receipts, then captures another 15 games. Its nonempty T1 validator runs unchanged. Only the clock and cached source response are substituted; the validator is not mocked. Synthetic receipts are not real publication evidence, and the production lock/checkpoint is deliberately absent. The receipt simulation limitation is disclosed in `BENCHMARK_FIXTURE_CONTRACT.md`.

I read the actual earlier local files `/private/tmp/mlb-r3-season-2400/benchmark_report.json` and `benchmark_validate.log`. They record 2,423 forecasts validated in **322.405 seconds**, **302,776,320 bytes** peak process RSS, on macOS ARM, source `5db52046859791f5fa0e65f9d9f2744803c08ac6`. The same older diagnostic run timed out during its additional export stage at a total of **420.013 seconds**, retaining the pending fixture intent. That run included a standalone validation followed by an export that validates again; its total is not the current benchmark duration, not the actual operational transaction, and not a hosted measurement. I did not rerun it.

The current benchmark removed that diagnostic duplicate and times `capture`, `evaluate_root(include_primary=False)`, and **one** `build_static.build` call. That is useful partial pipeline evidence. It still does not meet my original full-transaction acceptance criterion:

1. Production's pre-publication intent calls `build_source` at `operate.py:443`.
2. `finish_publication` calls `build_source` again at `operate.py:376`.
3. `verify_publication.cjs:20` independently invokes `rebuildExport` before verification/receipt append.

Each rebuild invokes `build_static.py`, which runs the nonempty shadow archive validator. These are production integrity checks, not accidental duplicated diagnostic stages. They must remain intact or be replaced with equivalently evidenced integrity guarantees. Additionally, production calls `evaluate_current`, which runs `write_reconciliation`; the benchmark's `evaluate_root` omits that Git snapshot/archive work. Post-receipt evaluation and durable operations are also absent.

**Newly confirmed measurement defect:** `transaction_compute_seconds` and the corresponding projected compute/minute fields at `benchmark_season.py:278–283` count only one export and one partial evaluation. Their exclusions list does not explicitly enumerate the omitted extra immutable rebuilds/reconciliation. They must not be reported as the full production compute cost. I notified the coordinator; a new remediation was assigned, but no replacement pin was supplied or reviewed here.

At my final read-only hosted step inspection, the 160-day benchmark was still running. Therefore I report no hosted benchmark duration/pass/failure. Even a subsequent green result from this one-export benchmark would not, by itself, close F2. The local 322-second measurement suggests material runtime risk but multiplying it is an extrapolation, **not** a measured hosted timeout.

Remaining acceptance: on a new exact pin, measure the complete non-network production sequence with the actual number of independent rebuilds and reconciliation/evaluation passes, realistic retained history, real validators, and clearly synthetic isolation. Report elapsed time, peak memory, bytes, and honest scheduled minute projection with all exclusions. Preserve the ten-minute job boundary or demonstrate a justified safe alternative under the zero-spend constraint. A retained synthetic intent on diagnostic timeout is good evidence, but does not independently prove all production crash/recovery paths.

## F3 and P0 candidate browser acceptance

Locations: `build_static.py:200–233`, `app.mjs:132–142`, `:154–162`, `:195`; `index.html:20`, `:23–24`.

The public operation projection verifies journal identity/order through the writer's existing checker, requires status/journal agreement, rejects future/out-of-window evidence, and exports only attempt time/status. It leaves activation `unverified` and continuous-service guarantee false. The focused Python test exercised absent/missing/disagreeing/future/tampered evidence and confirmed private sentinel values do not export.

I built the exact OPS candidate and served that sanitized export locally; no private source directory was served. An initial local-server attempt was denied by the execution environment, then a local-only preview was permitted and succeeded. This was not a candidate application fault.

In isolated browser context `r3-release-acceptance`, the candidate shows:

“Scheduled collection is configured for 2027. Activation and service availability are not confirmed here. No scheduled capture attempt has been recorded.”

The actual export metadata is `schedule_configured: true`, `activation: unverified`, `capture_status: no_attempt_recorded`, `last_attempt: null`, `continuous_service_guaranteed: false`. This truthfully describes source configuration and observed evidence without claiming running automation. The original manually captured archive remains labeled as including manual captures, with operation status separate.

I independently exercised the exact `renderOperations` function with isolated synthetic detached DOM outputs for no-attempt, partial, observed and unavailable states. Partial says “incomplete collection”; observed says “observations recorded”; both include the timestamp and state that this does not confirm publication or continuous service. These synthetic checks create no public records and do not prove an actual future scheduled attempt.

The local results and replay selectors both default to `preseason`. Results show `preseason_logistic_C0.01`, 2,426 evaluated games, 2026 inputs for 2027 estimates, and the saved 2025 preseason metrics. The evidence download/replay link resolves to `/api/replay-preseason.json`. Opening replay yields a retrospective 2025 game with the correct previous-full-season description, not a claimed live forecast. At 390×844 emulation, replay document width and scroll width are both 390 pixels. No live deployment claim follows from these local checks.

## Limits and handoff

Original score and full-objective constraints remain unchanged. This addendum does not independently rerun historical model training, validate the revised statistical checkpoint, certify billing settings, perform a full accessibility audit, or evaluate future 2027 results. No dependency, runtime, workflow, credential, or production ledger was changed by this reviewer. No expensive season benchmark was duplicated.

F1/F3/P0 are accepted for the inspected candidate sources. F2 remains **not accepted**, pending a new exact revision and complete measured envelope. Deployment acceptance remains **pending** until the final published pin, provider receipt and actual live assets are independently reconciled.
