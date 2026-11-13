# Primary endpoint: decisions required before the operational lock

**Historical gap record — resolved by `PROSPECTIVE_COUNCIL_DECISION.md` on
November 12, 2026.** The approved executable policy is now
`prospective_endpoint_policy.json`. The following original questions are
preserved as decision history, not current blockers. The public-lock deadline
is now before January 1, 2027, replacing the first-pitch proof discussed below.

The numerical thresholds in MODEL_RESET_PLAN.md remain frozen. No new model,
threshold or research sample is proposed here. The read-only endpoint must
refuse primary inference until Council records these missing operational choices
in a committed decision and they are included in the pre-opening lock.

1. **Cohort ordering and the 1,000th-game boundary.** “First 1,000 completed
   eligible games” does not specify actual completion order, official-date/start
   order, or a tie-break for games on the boundary date. The current ledger has
   result observation time, not verified actual completion time. Observation
   order depends on manual collection and cannot silently substitute for actual
   completion order. Council must choose the ordering; no forecast availability
   or probability may enter it.
2. **One checkpoint and corrected results.** Specify the deterministic trigger,
   complete-date horizon, and as-of cutoff that freezes both eligibility and
   corrected labels. Decide how later corrections are audited without a fresh
   significance test. “One primary analysis” forbids choosing a favorable later
   snapshot but does not itself provide these settlement rules. An immutable
   checkpoint must bind one as-of input snapshot; exact reproduction is distinct
   from a new checkpoint.
3. **Coverage and integrity populations.** Specify whether the frozen >=99%
   timely coverage threshold applies to T1 forecasts or jointly timely P0/T1
   pairs. The pair count is always reported independently. Also specify whether
   the zero-known-future-input/after-start gate covers every issued record in the
   collection window, or only the primary cohort. The current diagnostic rejects
   bad records, but excluding one from scoring must not erase an integrity
   failure from the promotion assessment.

The verified calendar endpoint is September 26, 2027, and opening-night March
24 must be included. Calendar extensions require their own source evidence,
independent of scores. The Jan 1 start of complete-date state coverage already
exists in the frozen plan; it is not a new threshold.

An operational lock must bind immutable P0/T1 artifacts, runtime, collector,
evaluator, interval routine, protocol, Council decision and calendar evidence
by hashes and a full Git source commit. It must be demonstrably published
before opening night, with a receipt binding the exact lock bytes. A local
timestamp alone is not evidence of public availability. No real lock is created
while runtime fixes are still in progress.

Until these decisions and evidence exist, synthetic tests may exercise generic
cohort/coverage/threshold machinery, but their explicit test-only ordering and
checkpoint are not adopted policy. Actual output remains insufficient evidence
and unpromoted. Neither model fitting nor retrospective result inspection can
resolve these policy choices.
