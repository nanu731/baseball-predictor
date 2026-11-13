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
