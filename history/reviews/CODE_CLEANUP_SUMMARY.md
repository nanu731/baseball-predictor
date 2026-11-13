# Code cleanup acceptance

What this repo does: It trains and evaluates MLB forecasting models, records private
observed evidence, and exports a public static website. This cleanup assumed one
serialized private writer, ordinary static-site readers, and contributors working
locally; it did not redesign the forecasting experiment.

**Code-quality review mean: 99/100.** Three fresh reviewers fixed their own rubrics
before inspecting the baseline, then independently rechecked the repairs under
those unchanged rubrics. Follow-ups reused those three reviewers; they are not
claimed to be another fresh or blinded round. No reviewer authored the repairs,
read another cleanup reviewer's scores, or was asked to increase a score. Initial
assessments and intermediate findings remain preserved.

| Perspective | Initial | Final | Evidence |
| --- | ---: | ---: | --- |
| Structure and discoverability | 84 | 100 | [Initial](CODE_CLEANUP_STRUCTURE_INITIAL.md) · [Final](CODE_CLEANUP_STRUCTURE_FINAL.md) |
| Maintainability and correctness | 85 | 100 | [Initial](CODE_CLEANUP_MAINTAINABILITY_INITIAL.md) · [Final](CODE_CLEANUP_MAINTAINABILITY_FINAL.md) |
| Efficiency and lean implementation | 86 | 97 | [Initial](CODE_CLEANUP_EFFICIENCY_INITIAL.md) · [Final](CODE_CLEANUP_EFFICIENCY_FINAL.md) |
| **Mean** | **85.0** | **99.0** | **297 / 3** |

These are bounded reviewer judgments about this code cleanup, not an objective
quality guarantee or forecast accuracy. The separate model/technical assessment
remains **86.8/100**; its requested gate and final UX gate have not advanced.

## Completed changes

- Added a [task-based codebase map](../../CODEBASE.md) and current setup, test,
  preview and release guidance in [README](../../README.md).
- Moved **47 historical reports** into this directory with a chronological index.
  The user approved 48 proposed moves; one report, `AUDIT_R3_DATA.md`, stays at
  root because a frozen decision links to it. No report or result was discarded.
  [Original/current hashes and link edits](CODE_CLEANUP_MOVES.json) record every move.
- Replaced the outdated local evidence API with a preview of the **actual validated
  static export**. It now includes recorded forecasts, per-date archives and the
  correct evidence summaries. Only a temporary public directory is served on
  loopback, and shutdown/startup failure cleans it up.
- Removed unreachable credential/upload code from the disabled legacy publisher.
  Kept its inspection command and publication refusal. Reused existing date/team
  definitions instead of maintaining duplicate rules.
- Extended the isolated benchmark with refresh volume derived from the configured
  collection cadence. This measures the existing runtime without changing the
  frozen model, evaluation policy or live collector.

Executable cleanup and benchmark candidate: `313276b19226775e04174e9dca40e6a00ec07d57`.
The later `94c2e29` corrects a relocation metadata flag, `2b536bc` records measured
results, and `7d3e5fb` adds the final startup-failure regression. Reviewers checked
those relevant follow-ups; the final documentation/report commit changes no runtime.

## Verification and efficiency

- Original baseline: **149 Python tests and five Node test files passed**.
- Repaired candidate: **152-test Python suite passed in 26.450s**, plus the later
  missing-interpreter cleanup regression passed separately. All five Node test
  files passed. Reviewer-specific independent checks are detailed in their reports.
- The real HTTP preview check compares retained forecast IDs and date archives,
  rejects private Git/source/data paths, and verifies normal shutdown cleanup.
  The later startup-failure test verifies explicit error and no temporary residue.
  Restricted loopback permission failures were rerun with appropriate local
  permission, not hidden or misrepresented as successful first runs.
- All **36 protected source/model/evidence files** retain their recorded SHA-256
  values. Protected paths come from the prospective lock plus preserved-artifact
  identities in `robustness_metrics.json`. All relative Markdown file links and
  all relocation hashes/flags were checked.
- The new synthetic workload contains **2,423 forecasts and 5,521 witnesses**
  (250 original plus 5,271 refreshes from 756 planned attempts). Preparation took
  **30.20s**, separately. Capture, evaluation and **three independent exports**
  passed in **124.46s locally**, including subprocess startup. All 178 export
  files matched across the three builds; every build validated all forecasts.
  Maximum reported stage-process RSS was **468,074,496 bytes**. The synthetic
  pending intent remained intact. [Exact measurement](CODE_CLEANUP_BENCHMARK.json).

Refresh timestamps are compressed synthetic observations after the original
forecast history, not a chronological operator simulation. The added workload
preserves original forecast bytes and witness prefixes. It measures a missing
scale dimension, **not a speedup** and not actual 2027 evidence. No synthetic
fixture was published or inserted into real ledgers.

## Remaining limits and Ponytail debt

The efficiency reviewer retained a three-point deduction because the validator
still reads the witness ledger about 170 times in this season fixture. The larger
local workload passed its 420-second measurement budget; a production timeout
was not demonstrated. Keep the frozen runtime until measurements justify a reviewed
change. The local measurement excludes full hosted reconciliation, network,
Git publication and checkpoint work and does not establish monthly free capacity.

The debt scan found **two `shortcut:` markers, both missing an explicit trigger
in their original frozen comment**. The [codebase map](../../CODEBASE.md) records
specific revisit triggers for conservative date-only historical features and
bounded correction polling without changing the experiment's frozen bytes.

Ponytail usage: full mode guided implementation; audit established repo findings;
review checked connected diffs and callers; debt enumerated the two markers. The
help and gain skills are reference displays rather than cleanup operations:

| Reference | Meaning |
| --- | --- |
| `ponytail` | Smallest complete implementation; full mode remains active. |
| `ponytail-audit` | Read-only whole-repository findings. |
| `ponytail-review` | Read-only connected-change review. |
| `ponytail-debt` | Count deliberate shortcut markers and their triggers. |
| `ponytail-help` | Skill/level reference; lite, full, ultra. |
| `ponytail-gain` | Published plugin benchmark, not savings measured for this repo. |

For completeness, the installed gain skill reports the following external
benchmark (39 tasks × five runs, Opus 5.5). It was **not rerun here** and none of
these percentages describe this project's cleanup:

```text
  no-skill        ████████████████████  100%
  Lines of code   █████████···········   47%   ▼ 53%
  Output tokens   ███████████·········   55%   ▼ 45%
  Cost            ███████████████·····   74%   ▼ 26%
  Time            ████████████········   59%   ▼ 41%
  Hidden checks passed   97%  (no-skill 96%)
  Tests where the logic needs one   98%  (no-skill 68%)
```

Source: installed Ponytail 5.3.3 `ponytail-gain/SKILL.md`, which attributes these
figures to `benchmarks/results/2026-10-07-agentic.md`. No per-repository token,
cost or counterfactual code savings are claimed.

Verdict: the requested code-cleanup review threshold is met; no additional
abstraction, dependencies or source-directory migration is warranted.
Not checked: a new hosted season transaction, fresh dependency installation,
new browser/UX certification or future 2027 outcomes. No live deployment,
operational branch change, model promotion or paid service was performed.
