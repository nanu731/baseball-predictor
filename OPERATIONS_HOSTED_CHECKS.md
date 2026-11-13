# Hosted operation checks — November 13, 2026 UTC

The existing private GitHub repository now retains `main` and the separate
`codex/operations` branch without rewritten history. Email push protection was
restored by the user and independently observed enabled afterward, alongside
private-email protection. Future local commits use GitHub's private address.

## Observed runs

- [Validation-only run](https://github.com/nanu731/baseball-predictor/actions/runs/43341859250):
  passed, 01:02:56–01:03:38 UTC (42 seconds). A fresh Ubuntu runner installed
  pinned dependencies, checked private state, ran the operator safeguards and
  completed a static deployment dry-run. No publication or ledger change.
- [Actual publication](https://github.com/nanu731/baseball-predictor/actions/runs/43343619880):
  passed, 01:16:12–01:17:20 UTC (68 seconds). Durable source and export intent
  preceded publication; the actual verification receipt preceded derived
  scoring. Seventeen public assets and their complete required headers matched.
  The receipt in the private operations history identifies source
  `54301c51cc154d00b829c222c27cc661f3f41850`, deployment
  `1682bff9-33fe-44be-a491-3eb02e379d9f`, version
  `515ca258-faa6-49d1-9cd2-16d8c97efe58`, and verification time
  `2026-11-13T01:17:15.213Z`. Exact publication time remains unknown.

The account's Actions budget was independently rechecked after the trial:
$0 spent / $0 budget, with “Usage blocked” shown for billable usage. No billing
setting changed. These short runs establish measured trial duration, not a
monthly quota guarantee. Exhausted shared free allowances must stop operation.

The deployment credential is an account-owned token restricted to Individual
Workers Editor for `mlbpredictions` only, expiring `2027-10-05T00:00:00Z`. Its
value and the account identifier are encrypted repository secrets, absent from
source files and public assets. No NBA permission, account-wide permission,
paid service, broad personal token or external raw-data publication was added.

Local validation completed 126 Python tests and five JavaScript test scripts.
The hosted runs also exercised all 16 operator safeguard tests. Those simulated
failures and local bare-Git conflicts are explicitly tests, not claims of a
real production interruption or evidence of 2027 service reliability.

## Recovery and protocol lock

[Fresh-runner recovery](https://github.com/nanu731/baseball-predictor/actions/runs/43344286510)
passed at 01:21:22–01:22:28 UTC (66 seconds). A genuine pending intent for the
already-serving source was committed first. The new runner verified that same
source and provider version at `2026-11-13T01:22:05.079Z`, preserved the new
actual receipt, then completed the ordinary next publication. This was a staged
retained-intent rehearsal, not a claimed production outage. Existing five-record
publication times remained unchanged.

[Actual protocol-lock publication](https://github.com/nanu731/baseball-predictor/actions/runs/43344618544)
passed at 01:23:59–01:24:44 UTC (45 seconds). Lock hash
`59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`
was publicly verified at `2026-11-13T01:24:39.545Z`, under release source
`8fd6e22ee511ccc098391390c739c24acbf6c6ab`. It binds 25 files from tested
source `53329a24c704058e79ce3de0e17aaf03399ce9d3`. Eighteen public assets
were verified. The retained report says `awaiting_fixed_cutoff`, not promotion.

After these checks, `MLB_AUTOMATION_ENABLED=true` was set. The workflow and
operator bound collection to January 2–October 3, 2027, with October 4 reserved
for the fixed checkpoint. GitHub scheduling is best effort; no actual 2027 run
or uninterrupted service is claimed. The blocking $0 budget remains unchanged.

Independent release acceptance remains outstanding. There are still five actual
P0 forecasts, zero T1 forecasts and zero 2027 outcomes. Prior review scores
remain unchanged. No quota was deliberately exhausted, and no real production
outage or credential failure was forced during these rehearsals.

## R3 remediation pause

After the third independent review (mean 84/100), the Brain set
`MLB_AUTOMATION_ENABLED=false` while the runtime fixes, full release checks,
season-scale rehearsal and a superseding pre-2027 lock are prepared. This is a
later configuration change; it does not alter the successful historical runs
above. The original live release remains available. No revised release,
re-enabled schedule or higher review score is established by this note.

The [first remediation hosted check](https://github.com/nanu731/baseball-predictor/actions/runs/43353544112)
failed its isolated season benchmark. The full 147-test Python suite passed in
15.059 seconds and all five JavaScript scripts passed. Preparation took 61.36
seconds, capture 2.47 seconds and evaluation 4.57 seconds. One export timed out
after 412.98 seconds within the 420.03-second benchmark budget. Its synthetic
pending intent was retained; the publication step did not run. Exact reported
timings are preserved in `benchmark_r3_hosted_baseline.json`. Normal publication
performs three independent builds, so this single-export test cannot establish
that the full transaction fits the ten-minute job cap.

A separate local synthetic test measured both Git snapshots and the correction
reconciliation helper on 2,423 T1 records and 250 prior-date witnesses: 1.535
seconds, 279,216,128 bytes peak RSS, 269 reported dates, correctly incomplete.
See `benchmark_reconciliation_local.json`. Fixture clock/cache errors were
corrected before this measurement; production evidence was unchanged. The
acknowledgment is synthetic, and network/push timing is excluded. A normal
publication invokes this helper twice. No hosted success is inferred from this
local result.

The [optimized hosted check](https://github.com/nanu731/baseball-predictor/actions/runs/43355381293)
passed all 149 Python tests, all five JavaScript scripts and three independent
season-size exports. Fixture preparation took 59.19 seconds; capture/evaluation
and all three exports took 190.30 seconds. Export times were 60.52, 60.46 and
60.92 seconds, each validating 2,423 records and passing the unchanged public
contract. Peak measured process RSS was 402,735,104 bytes. Exact results are in
`benchmark_r3_hosted_optimized.json`. The fixture was never published.

This measures the repeated export work, not a season-size live transaction:
source retrieval, network publication, Git archive/push, the operator's extra
reconciliation work and primary-checkpoint bootstrap are separately excluded
from that benchmark. Local reconciliation evidence and actual publication
trials are separate measurements; their timings are not combined into a claimed
hosted full-season observation. The original failed baseline remains preserved.

## Actual revised-lock publication and recovery

[Publication run 43356113726](https://github.com/nanu731/baseball-predictor/actions/runs/43356113726)
passed the release suite but stopped at the strict served-byte check after
deployment. At 03:02:22 UTC, `/api/model.json` still matched the earlier R3
release instead of the intended source. Its durable intent and exact source
`ce2ee255c365afd5fda5f49e63b87f16bd32af49` were preserved. No receipt was
invented and no validation check was relaxed.

[Recovery run 43356579265](https://github.com/nanu731/baseball-predictor/actions/runs/43356579265)
passed at 03:05:27–03:06:52 UTC (85 seconds). It first verified the already
deployed pending source against the same version
`44195004-e158-4d26-a6e7-6222e0caf1d3`, without redeploying it, at
`2026-11-13T03:06:28.998Z`. That is the first genuine verification of revised
lock hash `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`.
The earlier unpublished draft `90a572ac...` remains in Git history; it was
replaced before publication to bind the validation optimization.

The same recovery run then published the report incorporating that receipt.
The final live source is `0a328338f565166ab34c21e3aab5183605750002`, provider
version `238db27e-df4f-4056-84d1-570112050f02`, deployment
`970184f4-f503-4ad4-b108-1e4a09df8e4f`, verified at
`2026-11-13T03:06:47.727Z`. The separate final receipt/evidence commit is
`dbaf08397d59c8045a158ca4d2e1c7a4054ad720`. All 18 public assets and required
headers matched their immutable source export; no pending intent remains.
The exact publication instant remains unknown (`published_at: null`).

The new lock binds 26 files from `f7e566af40d5c924870942ffdb6511a0eb519cc6`
and preserves the original integrity anchor `2026-11-13T01:24:39.545Z`.
`R3_REMEDIATION_RELEASE_MANIFEST.json` records the new release separately from
the original R3 manifest. The report correctly remains `awaiting_fixed_cutoff`:
five actual P0 forecasts, no T1 forecasts and no 2027 outcomes. Independent
follow-up acceptance and the requested review-score gate remain separate.

## Research collection restored after retained-reviewer follow-up

The five retained reviewers scored the final published release 79, 87, 90, 87
and 91 under their original rubrics: mean **86.8/100**. The original R3 mean
84.0/100 and reports remain unchanged. This is a retained-context follow-up,
not a new fresh/blinded review round. The requested 95-point full-objective
gate remains unmet, so the final three-agent UX gate has not started.

The data and release reviewers explicitly recommend bounded, best-effort
research collection on the reviewed runtime despite remaining season-scale
runtime and prospective-evidence limitations. At **2026-11-13T03:22:47Z**,
the Brain restored repository variable `MLB_AUTOMATION_ENABLED=true` and
verified the returned value and update timestamp. The repository was freshly
verified private, with default branch `main`; `MLB_ZERO_SPEND_VERIFIED`
remained true. This changes configuration, not evidence of a scheduled run.

The account billing UI was separately rechecked at approximately **03:10 UTC**:
GitHub Actions showed **$0 spent, $0 budget, usage blocked**. No billing setting
changed. This observation is distinct from the repository attestation flag.
The existing 2027 operating window, private single writer, ten-minute timeout,
strict verification and pending-intent recovery remain unchanged. No paid
fallback is authorized; quota exhaustion or failed attempts mean missing
coverage, not fabricated forecasts or guaranteed continuous service.

Restoring the schedule did not publish a new site version, alter the frozen
models/protocol, or promote the daily experimental model. The live source and
separate receipt commit remain those recorded above. Future collection and
2027 performance still require actual observations.
