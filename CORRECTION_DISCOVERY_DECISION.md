# Bounded older-date correction discovery

Decision date: 2026-11-12, America/New_York. Approved by LLM Council: five
independent role advisors, five anonymous peer reviews of condensed responses,
and chairman synthesis. This approves an operational policy, not an implemented
fix, tested service guarantee, model promotion, or changed review score.

Scope: address [R3 Data F3](AUDIT_R3_DATA.md) in `operate.collection_dates`.
Operations owns implementation; Research owns this decision only. Preserve all
model choices, numerical gates, first-1,000 cohort rules and the fixed evidence
cutoff `2027-10-04T00:00:00Z`. No retraining, new model inputs, dependencies,
services, extra scheduled runs, or increased spending/runtime allowance.

## Deterministic selection

For each attempt, freeze its actual UTC selection time and the durable journal
and witness view. Let the eligible date universe be every date from January 1,
2027 through `min(yesterday UTC, latest verified regular-season end)`, inclusive.
Include explicitly verified zero-game dates and source-backed calendar
extensions. Unknown calendar or source coverage must remain explicit.

Select at most **seven distinct historical `collect-day` source dates**, in order:

1. Yesterday, if it belongs to the universe.
2. One remaining missing/incomplete date, ordered by oldest durable attempt
   time, with never-attempted dates first, then ascending official date.
3. Fill all remaining capacity from **all remaining eligible dates**, using the
   same ordering, whether their previous witness was complete or incomplete.

Deduplicate across these steps. Do not repeatedly privilege the earliest failing
date. Filling from all dates uses spare capacity during a backlog and revisits
older completed dates. Each actual priority or rotation visit updates the same
attempt history. For a legacy successful witness without a separate attempt
record, its genuine recorded observation time may establish that past attempt;
never invent an attempted or observed time.

Record local attempt intent before fetching and the real result afterward.
Fairness advances only when that attempt journal is durably checkpointed.
Failures advance attempt order, not successful-refresh evidence. Preserve the
existing batched private commit/push path: this does not require a remote push
before each fetch. An interrupted, uncommitted attempt may be retried and cannot
be claimed as a durable observation. Seven selected historical dates does not
mean seven total HTTP calls; existing current-forecast capture remains separately
bounded as evaluated.

## Evidence and correction behavior

An unchanged but genuinely fetched, validated complete response can establish a
new successful observation with its actual time and content hash. A failed or
incomplete response cannot refresh an old witness's timestamp. Preserve raw
responses, append-only witnesses/outcomes, attempt results and unavailable
reasons. Existing completeness and eligibility checks remain authoritative.

When an older score or disposition correction is observed, append its new
evidence. Subsequent forecasts may rebuild state using that correction only
after its actual observation/availability. Original issued forecasts, their
selected witness IDs, inputs, probabilities and publication receipts remain
unchanged. Do not regenerate historical issued forecasts or backdate corrections.

## Final reconciliation and bounds

Retain the existing four scheduled attempts daily during March 24–October 3,
the seven-date selection cap, ten-minute job cap and hard $0 operating controls.
October 4 is checkpoint-only; no new baseball collection enters the frozen
snapshot. Manual targeted retrieval must use the same bounded private collection
and durability path, not an unbounded sweep or a paid fallback.

Use the ordinary rotation for final reconciliation during
`[2027-09-20T00:00:00Z, 2027-10-04T00:00:00Z)`. For every date from January 1
through the verified final regular-season official date, including zero-game
dates and extensions, report whether a validated complete observation occurred
in that window and its matching raw evidence and witness became durable before
cutoff. An attempt alone does not satisfy this responsibility. Report each
date's latest successful observation, durability evidence, last durable attempt,
source hash, failures and outstanding status; retain later incomplete or unknown
evidence under the existing mandatory-witness rules.

Capacity arithmetic, not a service guarantee: January 1–September 26 contains
269 dates; through October 3 contains 276. September 20–October 3 has 56
scheduled attempts. With no more than two priority selections, at least five
slots per full attempt remain for rotation: 280 planned fill slots. Starting
only September 27 would provide at most 196 slots even using all seven per run.
Missed runs, source failures, interruptions and late extensions can prevent a
successful full pass. Neither these counts nor the schedule demonstrate coverage.

Explicitly report incomplete reconciliation without inventing another numerical
promotion threshold. Missing mandatory witnesses, unresolved eligibility and
other frozen-policy failures retain their existing insufficient-evidence
consequences. Do not move the cutoff or replace the primary checkpoint.
Corrections after a date's last successful visit can remain undiscovered; this
is bounded polling, not a claim of exhaustive correction discovery. Evidence
first observed after cutoff is audit-only, without another primary significance
test, as required by the existing policy.

## Pre-2027 lock revision

Keep the first original committed lock bytes/event, original public receipt,
actual verification timestamp and integrity-window anchor intact and recoverable.
Append an explicit superseding revision identifying the prior lock hash, this
decision, changed bound runtime/helper hashes, unchanged model/numerical policy,
and full immutable source commit. Preserve the existing protocol decision too.

Publish the exact revised lock bytes and obtain their own genuine verification
receipt satisfying the existing deadline:
`recorded_at <= verified_at < 2027-01-01T00:00:00Z`.
Do not reuse the original receipt's timestamp for the new bytes, reset integrity
history, erase old issued records, or silently overwrite the prior authorization.
Publication/source identity and all other existing receipt checks still apply.
The old receipt proves availability of the old lock only. Missing the new
deadline cannot be repaired by backdating.

## Acceptance checks for the implementation owner

- Deterministic ordering, never-attempted ties, priority overlap, zero-game dates,
  no duplicates and at most seven historical selections.
- A permanently failing missing date cannot monopolize the missing slot or
  prevent rotation; an all-missing backlog still uses available slots.
- Durable restart preserves fairness; uncommitted interrupted attempts may retry.
  A failed refresh cannot acquire a fresh success timestamp.
- A synthetic older-date score correction is discovered by this selection path,
  appends evidence, changes only subsequent as-observed state, and leaves prior
  forecasts/probabilities/witness references byte-for-byte unchanged.
- Unchanged valid payloads can be genuinely reobserved; incomplete payloads,
  late responses and late durability cannot masquerade as reconciliation success.
- A deterministic evolving-season simulation covers January 1 through the
  verified end, extensions, failed/missed attempts, final-window progress and
  fixed-cutoff refusal, reporting actual successes rather than assumed capacity.
- Lock supersession preserves the original receipt and integrity anchor; only a
  new actual pre-deadline receipt authorizes the revised bytes.

Research checked the date/slot arithmetic with a standard-library assertion.
The implementation and these acceptance checks have not been executed by this
decision. Review gates and the unobserved 2027 performance remain unchanged.

## 2026-11-12 (America/New_York): immutable-export history repair

The transaction benchmark reported that a nonempty T1 immutable export reaches
`capture_forecasts.load_artifact`, which runs Git in an extracted source tree
without `.git` instead of honoring the validated external-history/source-commit
context already used elsewhere. Record the minimal shared-loader correctness
repair and focused regressions under this existing code-only revision policy;
Data owns the implementation. Do not weaken committed-byte/source validation.
Detailed repair evidence is forthcoming in
[IMMUTABLE_HISTORY_FIX.md](history/reviews/IMMUTABLE_HISTORY_FIX.md); this entry
does not claim that the fix, benchmark, or publication has passed.

The next lock must supersede the immediate published lock
`713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`, retaining
its complete lineage to the original integrity anchor
`59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`.
Keep every original lock, event, receipt and verification time intact. Bind this
appended decision and all changed bound runtime/helper files to the new immutable
source commit. Preserve the frozen model artifacts, primary policy, cohort,
cutoff, numerical gates, issued forecasts and integrity-window anchor.

Retain `revision_decision_path: CORRECTION_DISCOVERY_DECISION.md`. The existing
chain validator traverses successive revisions without a one-revision limit;
each child source commit must already retain its parent's actual publication
receipt, and all ancestral receipts must remain in the current ledger. The new
lock requires its own exact-byte public verification receipt satisfying
`recorded_at <= verified_at < 2027-01-01T00:00:00Z`. Prior receipts authorize only
their original bytes and cannot authorize this repair or acquire new timestamps.
Appending this bound document does not make the old lock validate changed files;
the repaired export needs the completed superseding lock/publication sequence.

## 2026-11-13 UTC: reuse one validated witness snapshot per archive check

The corrected hosted full-transaction rehearsal passed in 475.598 seconds before
external services, leaving tight headroom inside the unchanged 600-second
production job. A bounded local profile of one 2,438-forecast archive validation
measured 41.070 seconds total: rereading and canonically validating the same
witness ledger 171 times consumed 17.896 seconds. See
[the retained hosted evidence](history/reviews/TRANSACTION_HOSTED_RESULTS.md).

Authorize the smallest measured optimization: the archive validator may reuse
its already validated witness rows within that single invocation when rebuilding
its distinct historical states. The public state reconstruction entry point must
still read and validate the ledger afresh. Use no process-wide or cross-call
cache; retain every selected source-byte/hash, timing, complete-day coverage,
state, probability and paired-model identity check. A later invocation must
reject changed ledger or source bytes. This changes computation only, never
model coefficients, historical predictions, eligibility or statistical rules.

The earlier proposed `095d2ae696a932c248b93131b1aa151ef3bb817f8da93befcc20682b10d6a107`
lock was never publicly verified. Preserve that candidate in Git history; do not
invent a receipt or make it an authorized ancestor. The revised candidate must
still supersede the actual published `713d260e13952ded34f7cc07a23f18dd3abf76bb76090f7a5731c07d455ce8e8`
lock, with the original integrity anchor and all actual receipts preserved.
Bind the repaired runtime and this decision to a new immutable source, then
obtain its own actual public receipt before treating it as published. The new
benchmark and independent review must retain the earlier result and demonstrate
the optimization's behavior and runtime; this decision itself claims neither.
