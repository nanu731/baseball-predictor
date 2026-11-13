# Independent audit observation — GitHub billing controls

**Observed directly by the Audit coordinator**, November 12, 2026, approximately
11:15–11:16 p.m. America/New_York (`2026-11-13T04:15:24.034Z` budget observation;
overview read completed before `2026-11-13T04:16:11Z`). This is separate from the
operator's earlier observations and from the retained release reviewer's failed
in-app-browser attempt. No grade changes are assigned here.

## Read-only observed account state

I created a dedicated hidden in-app browser tab at
[GitHub budgets](https://github.com/settings/billing/budgets). The authenticated
page identified personal account **nanu731**. After the budget table loaded, the
account-wide **Actions** row showed **$0.00 spent / $0.00 budget**, 100% budget
utilization, and **Usage blocked**. No budget action menu was opened and no
setting changed. This is direct UI evidence of the current account-level Actions
spending control, not a repository attestation variable.

I then opened the page's
[billing overview](https://github.com/settings/billing), selected **Actions** and
waited for its displayed data to load. The page identified **GitHub Free, $0.00
per month**, with the current timeframe **November 1–30, 2026**. The completed
Actions panel showed:

| Displayed item | Observed value |
|---|---|
| Billable Actions usage after discounts | **$0** |
| Consumed usage | **$0.65** |
| Discounts | **$0.65** |
| Included compute | **$0.59 used / $12.00 included** |
| Actions storage | **0 GB used / 0.5 GB included** |
| Included-usage reset | **18 days** |

The overview also showed the repository name `baseball-predictor` in its usage
listing. I did not open unrelated repositories, tabs, payment details, account
credentials or budget-edit controls. The browser session was completed after
these facts were visible. No authentication, permission, payment or billing
setting was modified.

## Interpretation and limits

The arithmetic difference between displayed included compute and used compute
is **$11.41**, not $11.35. The $0.65 gross/discounted amount is not a substitute
for the separately displayed $0.59 compute usage. This is the displayed account
balance at observation, not a reservation for MLB Predictor; other shared usage,
reporting lag, later jobs and future provider changes can reduce it.

This directly verifies the UI's current Actions zero-spend block and allowance
display. It does not test enforcement by exhausting capacity, independently
verify current per-runner rates, prove full-job runtime, establish a completed
monthly capacity envelope or guarantee 2027 service. Current repository privacy,
automation activation, Cloudflare controls and paid-fallback code paths were not
rechecked in this narrow browser task.

The retained release reviewer did **not** personally observe this UI; their
earlier browser-unavailable report remains valid history. A later review may
assess this separately attributed Audit observation as evidence, but must not
claim it as that reviewer's own browser execution. No score has been awarded
and the fixed candidate still needs its own source/lock/publication review.

Skipped payment information and unrelated account surfaces. Remaining risks are
shared-capacity uncertainty, reporting lag, and the pending full-transaction and
future-season evidence; no paid fallback is authorized.
