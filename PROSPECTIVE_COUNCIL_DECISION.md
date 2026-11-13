# Prospective endpoint operational decision

Approved by the requested LLM Council on November 12, 2026: five independent
advisors, five anonymous peer reviews, and a chairman. This resolves the
operational ambiguities in `PROSPECTIVE_ENDPOINT_POLICY_GAPS.md`; it changes no
model choice or numerical promotion gate in `MODEL_RESET_PLAN.md`.

## Public lock

Require `recorded_at <= verified_at < 2027-01-01T00:00:00Z`. A real public receipt
must bind the exact committed lock bytes, route, hash and deployment identity.
This conservative deadline replaces dependency on an unavailable opening-night
first-pitch timestamp. The lock binds both models, runtime, collectors/state
builder, evaluator, interval routine, protocol, this decision, calendar evidence
and full source commit. A revision needs a new complete lock and public receipt
before the same deadline. Preserve earlier evidence. Missing the deadline leaves
the primary assessment unavailable.

## One checkpoint and cohort

The fixed evidence cutoff is **2027-10-04T00:00:00Z**. Use evidence durably
observed by that instant, including the latest corrections received by then.
Computation may occur later with its actual generation timestamp. Never move
the checkpoint because of scores.

Require complete witnesses from January 1 through the final verified
regular-season official date, including independently source-backed extensions
known by cutoff. The initial calendar endpoint is September 26, 2027, as
recorded in `SEASON_CALENDAR_EVIDENCE.md`. An unfinished extension, unresolved
eligibility, missing evidence or fewer than 1,000 eligible completed games means
insufficient evidence.

After applying the existing exclusions, sort eligible completed games by
resolved official date and then ascending numeric game ID. Select exactly
1,000. Every earlier date and every game on the boundary date must be resolved.
Forecast presence, probability and collection order cannot affect membership.

## Coverage and integrity

The frozen 99% timely-coverage gate means **jointly timely P0/T1 pairs / 1,000**.
Both original probabilities need verified public availability under the T−60
and resolved-schedule revision rules. Missing forecasts remain in the
denominator; reconstructed probabilities cannot replace missing issued records.
Report P0-only, T1-only and joint coverage separately.

Integrity checks cover every genuinely issued P0/T1 protocol record targeting
2027 regular-season games from lock publication through cutoff, including
rejected, invalid, excluded and noncohort records. Establish scope from trusted
ledger provenance. Rejecting a bad record from scoring does not erase a known
integrity failure. A late-but-prestart record fails timeliness without
automatically counting as an after-start violation.

## Persistent analysis evidence

Create one immutable checkpoint binding raw-source hashes, witnesses, ledger
prefixes, lock/model/code/calendar identities, input-report hash, cutoff,
ordered cohort IDs and selected forecast/outcome IDs. Keep raw evidence private.
Later corrections enter the audit without another primary significance test;
material later integrity discoveries can withdraw review eligibility. Exact
reproduction of the frozen checkpoint is allowed.

Retain all existing log-loss, paired bootstrap, Brier and ECE gates. Passing
enables independent review only: no automatic model replacement, prediction
accuracy promise or 95-point project grade. Create the actual lock only after
runtime integration is frozen. No live lock, primary result or activation is
created by this decision document.
