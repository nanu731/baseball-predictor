# Release notes

These entries describe recorded changes and evidence. Deployment timestamps are
UTC. A source commit, its export intent and the later receipt commit can differ;
use the exact source named in a receipt when reproducing a published release.

## Team logo restoration

Restored the 30 bundled MLB team logos at the owner’s request, with abbreviation
fallbacks for failed images. Exports require every team logo, and browser checks
require loaded images rather than passing on empty image lists. The revised runtime
lock retains the existing model, evaluation policy and prior publication lineage.

## Schedule privacy and team identification review

The candidate uses team abbreviations and names. The public export omits the
30 team logo files while their source copies remain available for rights review.
A regression check supplies IPv4 and IPv6 examples to the schedule handler and
compares the complete header list it passes to its upstream request.

## 2026-12-05 UTC · Schedule request privacy

The browser requests the schedule from the predictor. Its Worker retrieves the
game list from MLB and validates it. The release binds the revised publisher
and schedule handler to the existing prospective evaluation protocol.

## 2026-11-13 — Sportsbook value comparisons

Compare each sportsbook's paired moneyline, run line and total independently.
DraftKings and FanDuel use the existing free regional request without increasing
its credit reservation. Missing quotes remain unavailable for the affected book.
Expected net return uses win probability times net payout minus loss probability;
pushes return the stake. Positive model value is an estimate, not demonstrated
profitability. Failed run-model checks still withhold spread and total value picks.
Book identity, quote time and opposite selections are validated together.

## 2026-11-13 — Dashboard and daily market collection

Added local team logos, probability bars, calibration and monthly performance charts,
and a searchable archive separating recorded forecasts from retrospective replay.
Daily selections retain schedule and quote evidence, lock before the first game,
and distinguish saved issuance from verified public availability. Four scheduled
attempts use a bounded free odds subscription; missing or stale prices stay unavailable.

Two separate score-distribution studies retained their failed market-calibration
checks. Their comparisons remain research estimates and do not enable run-line or
total value picks. The original win models and prospective numerical criteria are unchanged.

## 2026-11-13 — Documentation navigation

Consolidated model, evaluation, data and operational documentation under `docs/`.
Added a concise setup guide and task-oriented codebase map. Superseded internal
planning records were removed from the working tree; Git history
retains previous versions. Numerical artifacts and observed ledgers are preserved.

## 2026-11-13 — Immutable export and publication repair

The shared artifact loader now honors the validated external-history/source
context used by extracted immutable builds. Nonempty T1 archives no longer
require a `.git` directory inside the extracted source. Exact committed-byte,
source, state and probability checks remain enforced.

Witness validation reuses checked rows within one invocation while preserving
fresh validation on subsequent calls and detecting persistent mid-call changes.
The hosted synthetic recovery-plus-publication rehearsal recorded 369.267 seconds
before external services. This is not a measured season-sized network transaction
or a guarantee of fitting every future ten-minute job.

Recorded publication at `2026-11-13T05:08:57.624Z` served source
`7f153f1d99a694fdb1459db28dc2e1079b6c24ce`. A subsequent status publication at
`2026-11-13T05:16:14.007Z` served
`e26950ec9aff4059cb439e63a0710c67527ce82e`, incorporating the preceding receipt.
The published lock lineage retained the original integrity anchor. Neither
publication changed fitted models or created 2027 outcomes.
[Repair and receipt evidence](immutable-exports.md) ·
[Hosted measurements](transaction-results.md) · [Capacity scenarios](capacity.md).

## 2026-11-13 — Bounded forecast operation

A private writer preserves actual observations, forecasts, corrections and public
verification receipts. Publication uses a committed export intent and exact-byte
verification, with recovery of unfinished intents. Historical-date collection
rotates within a seven-date cap; actual source/durability times are retained.
The fixed October 4, 2027 checkpoint cannot admit later observations or become
another performance-selected test.

[Operations](operations.md) and [recorded hosted checks](operations-evidence.md)
distinguish actual small-archive publications from synthetic failures/recovery,
configuration settings and unobserved future season coverage.

## 2026-11 — Historical model evidence

The original daily and preseason tracks retained separate plans, chronological
selection and 2025 evaluations. The later T1 comparison remains development work;
its reused 2025 interval against P0 crosses zero. No prospective model superiority
or betting profitability is established. [Evaluation](evaluation.md).

## 2026-11-16 — Forecast navigation, context and prospective diagnostics

Preserved selected dates and filters, corrected archive refresh and counts,
added readable matchup inputs, responsive charts, source context, filtered CSV
exports, revision history and matched team summaries. Market comparisons now
separate hypothetical value, first-observed paper decisions, game probability
scores and explicit operator-attested settlement. Unknown outcomes and missing
coverage remain unknown. Later observed quotes are not claimed as closing odds.

A new runtime lock binds these exporter and paper-collection changes while
retaining the prior public lock lineage, original model hashes and numerical
endpoint policy. This release does not promote a model or change the fixed
October 4, 2027 evaluation. Separate pitcher/workload development experiments
retain their protocol, source hashes and measured inconclusive uncertainty;
lineup additions and run/total recommendations remain unsupported.
