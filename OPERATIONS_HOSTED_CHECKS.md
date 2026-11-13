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

At this checkpoint, scheduled operation remains disabled. Actual protocol-lock
publication, retained-intent recovery on a fresh runner and independent release
acceptance remain outstanding. There are still five actual P0 forecasts, zero
T1 forecasts and zero 2027 outcomes. Prior review scores remain unchanged.
