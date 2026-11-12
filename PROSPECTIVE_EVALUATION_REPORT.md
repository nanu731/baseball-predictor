# Prospective evaluator — R2 remediation

Status: **insufficient evidence; T1 remains unpromoted**. The read-only evaluator
implements the selected-date forecast/outcome lifecycle. It does not establish
2027 predictive performance or complete the frozen first-1,000-game primary
analysis. Original frozen models, retrospective predictions and review scores
are unchanged.

## Actual archive, November 12, 2026

The machine-readable `prospective_evaluation.json` records the exact evaluation
time, input hashes, model identities, source snapshots and selected event IDs.
This is actual archive evidence, separate from the synthetic test fixtures.

| Quantity | Actual value |
| --- | ---: |
| Observed dates | April 1, 2027 only |
| Source-count-verified expected games | 8 |
| P0 forecast records | 5 |
| Publicly verified P0 records meeting the T−60 cutoff | 5 |
| T1 forecast records | 0 |
| Outcome records / resolved game outcomes | 0 / 0 |
| Games with unknown start times and unresolved cutoff eligibility | 3 |
| Completed eligible games | 0 |
| Completed-game coverage, proper scores and calibration | Unavailable (`null`) |
| Full-season coverage / unobserved dates | Unknown |

The five forecasts cover five of eight observed games. Five of five currently
known-start games have timely public records, but that is **not completed-game
coverage or a season-wide coverage claim**. The remaining three games have no
recorded forecast and unknown start times; no deadline has been missed as of
this report. No date has a completed-results witness. The JSON keeps observed
cohort, known eligibility, passed cutoffs and completed eligible coverage
separate so these denominators cannot be mistaken for each other.

## Rules implemented

- Expected games come from `expected_schedule_manifest`, independently of
  forecast presence. It rechecks archived raw source hashes and explicit game
  counts. Missing IDs remain visible; absence from a later snapshot is unknown
  eligibility, not an inferred cancellation. Unobserved dates remain unknown.
- Hash-validated append-only ledgers supply forecast, schedule and outcome
  histories. Corrections use the latest outcome observed and recorded by the
  evaluation time, retaining its event ID. Earlier as-of views retain the
  earlier outcome. Contradictory scores and outcome labels fail closed.
- Select the last valid forecast for the resolved date, start and teams.
  Require the frozen artifact/version identity, upcoming status, known start,
  actual issuance and local recording by scheduled start minus 60 minutes,
  and no input fetched after issuance or issue after an observed start.
  T1 additionally requires the previous calendar date as processed-through
  date, the correct intended cutoff and the actual target-date horizon.
- Public credit requires exact event/type/artifact membership from
  `verified_membership`, with verification between actual issuance and the
  T−60 cutoff. Verification is a conservative availability upper bound, not
  an invented exact publication time. Later ledger appends do not erase an
  earlier release's membership. Unverified and late records remain rejected
  evidence, never backfilled predictions.
- Cancelled, currently postponed, suspended/resumed, tied and forfeited or
  protested games are explicitly excluded. A later valid reschedule of a
  postponed ID may become eligible; suspension is not cleared by a reschedule.
  Unknown status/start, disappeared IDs and mismatched outcome schedules are
  separately exposed as unknown eligibility.
- Missing forecasts stay in the **completed eligible-game denominator**.
  P0 scores use its available timely forecasts on that denominator; paired
  scores use only the selected T1 record and its actually published embedded
  P0, on identical games. No separately calculated replacement P0 is used.
- Fixed decile calibration, ECE, log loss, binary Brier and accuracy are
  calculated only for nonempty resolved samples. Empty bins retain explicit
  zero counts and null means. Scores are descriptive diagnostics, without
  significance, superiority or promotion claims. Coverage is also grouped by
  month, both participating teams and current status.

## Execution and validation

`python3 evaluate_prospective.py` writes only the evaluation JSON; it reads
existing archives and performs no collection, training, prediction issuance,
publication or ledger rewrite. It checks that ledger, receipt and artifact
bytes did not change during evaluation. Source snapshot and publication helper
integrity failures stop the run rather than produce an empty success report.
Standard-library scoring keeps this path independent of numerical training
imports; it uses the same fixed-decile and binary scoring definitions.

Thirty-one integrated checks passed together: eleven evaluator lifecycle checks,
four expected-schedule checks, three publication-membership checks and thirteen
collector checks. All eleven original frozen artifacts matched their original
publication commit `76963ac` byte for byte. The
evaluator fixtures are explicitly synthetic and exist only in tests; they
exercise revisions, postponement/rescheduling, cancellation, suspension, ties,
late issuance/publication, corrections/as-of views, missing forecasts,
doubleheaders, missing-source identities, invalid events/labels, future input,
observed-start rejection and paired public membership. Their scores are not
included in the actual report.

## Remaining limits

The primary endpoint remains **not assessed**. The regular-season calendar
endpoint is now verified as **September 26, 2027** in
[SEASON_CALENDAR_EVIDENCE.md](SEASON_CALENDAR_EVIDENCE.md), including the archived
metadata hash. MLB's announced March 24 opening night precedes the metadata's
March 25 start field; that field must not exclude a legitimate opening-night
regular-season game. This calendar evidence is not an operational lock or a
full-season game denominator. A pre-opening model/runtime and schedule lock,
full date coverage, sufficient actual eligible outcomes, and the frozen
one-time paired block-bootstrap analysis are still required. Calendar revisions
must be recorded independently of performance; the first-1,000-game rule and
promotion criteria remain unchanged. This evaluator deliberately does not turn repeated descriptive
updates into repeated promotion tests. T1's earlier chronological state and
inference are enforced by the collector/runtime; this consumer checks recorded
identities and timing, not a second complete replay of every state witness.
Manual capture and publication can still miss games. Future operational data,
production publication and model retraining were not performed for this change.
