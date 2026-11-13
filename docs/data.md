# Data sources and provenance

## Historical inputs

Retrosheet regular-season game logs supply 2015–2025 outcomes and identifiers.
The retained snapshot has 25,157 eligible games from 25,193 raw rows, excluding
35 later-completed games and one tie. The source includes 30 canonical franchises;
Oakland's `OAK` code is normalized to `ATH` while original game IDs remain intact.
Unknown franchises fail validation.

The historical CSV SHA-256 is
`09fe76e3b2b5112e521e67e80c9b6198bef97dad9262c49f9441796b957e10e2`.
Per-season counts, archive URLs, retrieval times, hashes and exclusions are in the
[data contract](data-contract.md) and private manifests. A corrected download may
legitimately differ; it must not silently replace a frozen experiment snapshot.

## 2026 summaries and future schedules

The recorded MLB Stats API summary snapshot provides all 30 teams' final 2026
wins, losses and run totals for the preseason model. It represents 2,429 games:
28 teams at 162 and the Yankees/Orioles at 161, with completion/cancellation
evidence retained. Season totals cannot reconstruct chronological Elo, recent
form, pitcher workload or a game-level 2026 evaluation.

Schedules, statuses and observed outcomes are archived as real timestamped source
snapshots. A schedule is not evidence that probable pitchers or lineups are known.
Validate source counts, dates, game types, IDs, duplicates, teams and status before
joining a forecast. Postponed, cancelled, suspended, started and final games have
distinct eligibility and presentation rules.

## Availability and private storage

Historical training uses only earlier official dates; all games on a date share
frozen state. Current-game scores and retrospective standings cannot predict the
same game. Actual historical starters and lineups lack verified announcement
provenance in these inputs. [Pitcher-data limitations](pitcher-data.md).

`data/` and `cache/` hold authorized private inputs and are ignored on the development
branch. Operational snapshots, complete-day witnesses and append-only ledgers are
retained on the private operations branch. They are not public website assets.
A fresh clone alone cannot reproduce exports that require those inputs.
Full Git history is needed to validate immutable source/artifact identities.

Operational corrections are appended at their actual observation times and can
affect subsequent state. Original issued probabilities and witness references
remain immutable. Older-date polling and the September 20–October 4 reconciliation
window are bounded discovery mechanisms, not guarantees of finding every correction.
Missing mandatory dates, unknown eligibility and incomplete source responses
remain explicit. [Operations](operations.md).

## Attribution and source restrictions

The information used here was obtained free of charge from and is copyrighted
by Retrosheet. Interested parties may contact Retrosheet at
[www.retrosheet.org](https://www.retrosheet.org/).

Retrosheet permits reuse with its required attribution and notes that records
can be corrected. MLB's linked notice limits use to individual, noncommercial,
nonbulk use absent further authorization. Technical access does not establish
unrestricted bulk collection or public redistribution rights. Raw MLB summary
responses remain private; derived probabilities do not imply MLB endorsement.
[Retrosheet notice](https://www.retrosheet.org/notice.txt) ·
[MLB notice](https://gdx.mlb.com/components/copyright.txt).

[Detailed source observations](data-research.md) · [Data contract](data-contract.md)
· [Synthetic data rehearsal](data-rehearsal.md).
