# Private forecast operation

Status: **bounded 2027 scheduling enabled after hosted checks**. See
`operations-evidence.md` for actual dry-run, publication, recovery and public
protocol-lock evidence. No actual 2027 run or continuous service is yet observed.
T1 remains experimental and unpromoted, with no actual issued records.

## Ownership and retained state

The release source is identified by its immutable commit. The single operational writer uses
`codex/operations` in the existing private repository. Bootstrap that branch
from the reviewed source without removing or rewriting `main` or its history.
The branch additionally retains the required private inputs:

- `data/preseason_team_totals.csv` and `data/preseason_manifest.json`;
- the already observed 2026 standings snapshot and its metadata;
- actual forecast source snapshots in `cache/forecasts`;
- actual T1 date witnesses, source snapshots and states in `cache/t1`;
- timestamped calendar witnesses and their source snapshots in
  `cache/season_calendar`, plus the single private primary checkpoint;
- the calendar-evidence snapshot, append-only forecast/outcome/operation ledgers,
  real receipts, and derived evaluation/status reports.

Do not copy credentials, environment files, browser profiles, lock files or
unrelated downloaded datasets. The operator stages only a fixed list of state
files and content-addressed witness/snapshot filenames. Private raw inputs never
enter the static export. Do not make this repository or its state branch public.

Pause the scheduled writer and wait for its in-progress run before a manual
release/state edit. Reconcile conflicts explicitly; never reset, force-push or
replace an existing ledger. The operator checks the private repository identity,
its branch, clean state and remote head before doing work. A conflicting push
stops the transaction before the next external action.

## Workflow controls

Sportsbook collection uses the encrypted `ODDS_API_KEY` and
`MLB_ODDS_FREE_PLAN_VERIFIED=true`. One US-region request covers three full-game
markets, reserving three credits per attempt, at most four attempts per UTC day
and 372 per month. DraftKings and FanDuel are supported on the free plan;
[Fanatics requires a paid plan](https://the-odds-api.com/sports-odds-data/bookmaker-apis.html).
No paid fallback is configured. Missing, stale or ambiguous book quotes remain
unavailable independently, without discarding another book's valid prices.
Private raw quote snapshots and capture ledgers support replay verification.
Manual Fanatics calculations are never collected, stored or selected as daily picks.

The workflow is registered on the default branch, checks out the operations
branch with full Git history, and uses ordinary Ubuntu hosted runners. It has
only repository-content write permission; it does not run on pull requests.
Approved numerical dependencies are pinned in `requirements.txt`; Wrangler is
fixed at `4.158.0`. Publication verification uses built-in Node HTTP facilities.
No cache or expiring workflow artifact is the authoritative data store.

Required repository variables:

- `MLB_ZERO_SPEND_VERIFIED=true` only after inspecting the actual blocking $0
  Actions budget. This is an operator attestation, not a billing API response.
- `MLB_AUTOMATION_ENABLED=true` only after successful hosted checks and recovery
  evidence. An absent/false value keeps scheduled jobs disabled.

Required encrypted repository secrets for publication:

- `MLB_CLOUDFLARE_ACCOUNT_ID`;
- `MLB_CLOUDFLARE_API_TOKEN`, using the smallest available access to the existing
  `mlbpredictions` Worker. No broader existing personal token should be copied.

Manual dispatch offers `check` (validate/dry-run only), `publish` (publish the
actual retained archive), and `operate` (collect within the target window).
The check does not require hosting credentials. A manual publish is useful for
the real pre-season trial without creating synthetic future forecasts.

Scheduled execution is bounded to January 2–October 4, 2027. The daily
12:17 UTC baseline collects earlier-date witnesses, including zero-game dates.
From March 24, additional 00:17/06:17/18:17 attempts can update eligible records.
The window check happens before tool installation; delayed daily runs retain
their baseline identity rather than being discarded for arriving after 12 UTC.
The Python operator independently refuses automatic collection/publication
outside the window. Collection ends before the fixed October 4, 00:00 UTC
evidence cutoff. October 4 attempts only finalize and publish the immutable
checkpoint; they do not fetch new baseball evidence. Each collection attempt
records the small official season-metadata response. Forecast issuance uses its
verified regular-season end, including source-backed extensions known before
cutoff. Scores never change the cutoff or the selected cohort.

Each attempt selects at most seven historical source dates: yesterday if eligible,
one missing/incomplete date, then the least recently attempted remaining dates.
Never-attempted dates come first; ties use official date. This revisits completed
dates as well as gaps and prevents a failing date from monopolizing collection.
Every fetch has a local journal intent and result; only a committed/pushed attempt
advances durable restart history. Genuine observations retain their actual times.
The [evaluation contract](evaluation.md#prospective-2027-endpoint) fixes the
cutoff and evidence rules; bounded polling cannot guarantee discovering
corrections after a date's final visit. [Release notes](releases.md) record
operational changes without changing the frozen numerical policy.

The private `correction_reconciliation.json` reports each date's successful
refresh, source/witness identity, failures and outstanding status for September
20 through the fixed cutoff. It compares retained capture evidence with the
snapshot whose push was actually acknowledged before cutoff. Later unacknowledged
evidence cannot be hidden by an older successful snapshot. Missing/late acknowledgments
cannot certify reconciliation; final status also requires post-end calendar
attestation. This operational report creates no new numerical promotion gate.

## Market-data configuration

The recorded account uses The Odds API Starter FREE plan, with 500 credits per
month and no paid fallback. Store authentication only in the encrypted
`ODDS_API_KEY` repository secret. Set `MLB_ODDS_FREE_PLAN_VERIFIED=true` only
after checking the actual free-plan account; the variable is an attestation,
not a provider billing response. No secret value belongs in documentation,
source, public assets or logs.

Four daily refresh opportunities are best effort. Retain actual source timestamps
and availability before the first games; a missing, inactive or exhausted feed
remains unavailable rather than a fabricated current line. Configuration and
successful authentication do not establish release or forecasting quality.
The current R0/R1 score-model calibration checks failed, so comparisons remain
research-only and value picks are suppressed. The frozen primary win model and
its evaluation policy remain unchanged.

## Durable publication sequence

1. Recover any unfinished publication intent before collecting more evidence.
2. Collect and durably commit/push actual observations/forecasts before running
   the read-only evaluator. A scoring error cannot discard observed evidence.
   Record the real successful-push acknowledgment, then commit/push that evidence.
3. Commit and push the derived evaluation. Let this source be A.
4. Rebuild A, hash every export file, then commit/push its publication intent.
5. Publish that exact static export, with no Worker script or bindings.
6. Verify the active provider version, exact public bytes and required headers.
7. Append and durably commit/push the real receipt and completion before
   reevaluating coverage. Then commit/push the derived report. A scoring error
   remains visible but cannot erase the actual verification timestamp.

The latest state commit contains receipts for an earlier published source.
**The live source is the completed intent's source A, not automatically the
latest branch commit.** This avoids self-containing receipt/hash circularity.

A restart reconstructs the original pending source/export. It can verify the
already serving release or retry that exact export. Later verification records
the later time; it never backdates availability. A failed final push means the
next fresh runner must reconcile the durable pending intent again. Private
history is auditable, not deletion-proof against an account administrator.

## Verification and limits

Sixteen local checks cover date bounds, catch-up gaps, journal tampering, private
file staging, missing cost gates, failed durable commits, real two-writer Git
conflicts, restart recovery, retained late verification time, and evaluator
failure after capture or publication, checkpoint persistence, and the prohibition
on new collection after cutoff, including a request crossing midnight. An
in-flight response retains its real observation time and cannot enter the
pre-cutoff evidence snapshot. Capture and receipt persistence precede derived evaluation, so an evaluation
failure cannot discard newly observed evidence.
These checks are
synthetic and do not add production forecasts. The workflow YAML parses.

Activation prerequisites are recorded in `operations-evidence.md`: private
state, scoped credentials, verified public protocol lock, fresh-runner trials,
retained-intent recovery, and rechecked blocking $0 cap. Actual future coverage
and independent release acceptance remain unproven. Scheduled runs can be
delayed, dropped or quota-blocked.
Those failures must appear as missing coverage, without paid fallback. This
workflow does not guarantee uptime or predictive accuracy.
