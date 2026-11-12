# Historical MLB data contract

Schema version 1. Verified 2026-11-12. Owner: Data & Live Feeds.

## Source and reproduction

Training data comes from [Retrosheet regular-season game logs](https://www.retrosheet.org/gamelogs/index.html),
whose index currently publishes seasons through 2025. Field definitions are in
the [161-field guide](https://www.retrosheet.org/gamelogs/glfields.txt).
[Reuse terms](https://www.retrosheet.org/notice.txt) permit bulk reuse with the
following statement prominently displayed in products and redistributed data:

> The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".

MLB Stats API was inspected for coverage only. It is not the training source:
its [copyright notice](https://gdx.mlb.com/components/copyright.txt) restricts bulk
use without written authorization. Its availability does not grant reuse rights.

`python3 fetch_data.py` collects 2015–2025 with Python's standard library; no
new dependency or API key is required. `python3 -m unittest test_fetch_data -v`
runs collector checks. Both commands have been run successfully.

- Raw ZIPs and URL/retrieval-time/SHA-256 metadata: ignored `cache/retrosheet/`.
- Normalized rows: ignored `data/games.csv`.
- Coverage, exclusions, archive hashes, CSV hash and attribution: ignored `data/manifest.json`.
- `--refresh` explicitly downloads source archives again; cached checksums are
  verified on normal reruns. A source revision produces a new dataset hash.
- Consumers must verify the CSV SHA-256 against the manifest before training.
  Each output is replaced atomically after all seasons parse successfully;
  the hash detects an interrupted update between the two output replacements.
- Do not overwrite the frozen experiment snapshot during a training run.

## CSV fields

One row is one completed, non-tied, regular-season game. CSV has a header, UTF-8
encoding and no index column. Empty strings mean unavailable, never zero.

| Field | Meaning |
| --- | --- |
| `game_id` | Unique source home code + `YYYYMMDD` + source game-number indicator. Preserve as text. |
| `season` | Four-digit integer year. |
| `game_type` | Always `R`; excludes postseason, exhibitions and All-Star games. |
| `official_date` | Source game date in `YYYY-MM-DD`, without a timezone or time of day. |
| `game_datetime` | Always empty: no first-pitch timestamp is invented. |
| `home_team_id`, `away_team_id` | Three-letter Retrosheet franchise keys; strings, not MLB numeric IDs. |
| `home_score`, `away_score` | Final nonnegative integer runs; outcomes, never current-game inputs. |
| `home_win` | Target: integer 1 when home score exceeds away score, otherwise 0. |
| `status` | `Final`: a normalized retained-game label, not an MLB status code. |
| `game_number` | Source indicator: `0` single game, `1`/`2`/`3` multi-game day, or `A`/`B`. |
| `double_header` | `N` for source indicator `0`, otherwise `Y`. |
| `venue_id` | Retrosheet park code; not an MLB numeric venue ID. |
| `day_night` | Source day/night indicator; informational, not a start time. |
| `source` | Always `retrosheet`. |
| `source_fetched_at` | Actual archive retrieval timestamp in UTC ISO 8601; not historical feature availability. |

Oakland's `OAK` code (through 2024) is normalized to `ATH` (2025 onward) **only
in team keys**, so the same Athletics franchise keeps its history. Original
game IDs and raw archives remain unchanged. These dates/codes are verified
against [Retrosheet's team reference](https://www.retrosheet.org/teams.zip).
No other aliases are needed in this period. Live integration must explicitly
map its own identifiers to these keys. Nominal home designations include
neutral-site/international games; they do not establish true park advantage.

## Availability rules and exclusions

1. Generate every prediction for a date using only games with **strictly earlier
   `official_date`**. Freeze state for all games on that date, then update together.
   Doubleheader game one cannot affect game two in this version.
2. Retrosheet field 14 describes games completed on a later date. Exclude the
   entire game from this version, rather than assigning its final score to the
   original start date. This creates small gaps in team histories.
3. Exclude ties, forfeits and upheld protests. Deduplicate identical source IDs;
   conflicting duplicates, malformed field counts, impossible dates, invalid
   team codes or missing/negative scores fail collection instead of guessing.
4. Retrospective actual starters/lineups, winning/losing pitchers, current-game
   box scores, weather and attendance are not pregame inputs. They are not
   exported. Historical probable starters have no verified announcement times.
5. These are date-granular reconstructed histories, not timestamped pregame
   snapshots. Later source corrections and precise overnight completion times
   are not reconstructed. A live or intraday system needs recorded snapshots.

## Verified snapshot

Downloaded 2026-11-12. Raw archives total 25,193 rows; retained 25,157 games
across 30 franchises. Excluded 35 games completed later and one tie; no duplicate
or forfeit/upheld-protest rows were encountered. The manifest records exact
URLs, download times and hashes. The normalized CSV SHA-256 is:

`09fe76e3b2b5112e521e67e80c9b6198bef97dad9262c49f9441796b957e10e2`

| Season | Raw | Retained | Completed later | Ties |
| --- | ---: | ---: | ---: | ---: |
| 2015 | 2,429 | 2,425 | 4 | 0 |
| 2016 | 2,428 | 2,426 | 1 | 1 |
| 2017 | 2,430 | 2,430 | 0 | 0 |
| 2018 | 2,431 | 2,429 | 2 | 0 |
| 2019 | 2,429 | 2,425 | 4 | 0 |
| 2020 | 898 | 896 | 2 | 0 |
| 2021 | 2,429 | 2,421 | 8 | 0 |
| 2022 | 2,430 | 2,429 | 1 | 0 |
| 2023 | 2,430 | 2,424 | 6 | 0 |
| 2024 | 2,429 | 2,426 | 3 | 0 |
| 2025 | 2,430 | 2,426 | 4 | 0 |

Every raw season contains 30 teams. 2020 was shortened; scheduled totals need
not equal 2,430 because of cancellations and regular-season tiebreakers.
Latest source dates: 2024-09-30 and 2025-09-28. The 2025 archive is the latest
published season, making it eligible for the frozen holdout; that designation
does not mean every originally scheduled game was played or retained.

## 2027 freshness limit

This is a historical training foundation through 2025, **not a current 2027
feed**. No 2026 results, 2027 roster changes, starter announcements or future
game schedules are included. A deployed page must show this cutoff and label
any matchups hypothetical/stale until lawful current data and snapshots are
integrated. Never silently turn an absent value into a fabricated prediction.

## Separate preseason summary foundation

Prepared 2026-11-12 for a separately evaluated previous-season-summary model;
this does not change the frozen game-level experiment or grant model promotion.

`python3 fetch_data.py --preseason-totals` writes the distinct ignored files
`data/preseason_team_totals.csv` and `data/preseason_manifest.json`. It reads
existing Retrosheet archives and the single locally recorded 2026 snapshot;
it does not fetch or schedule additional MLB API requests. The original
`data/games.csv` and `data/manifest.json` remain byte-for-byte unchanged.

The summary CSV contains 360 rows: 30 canonical franchises in each season
2015–2026. Its columns are `season`, `team_id`, `wins`, `losses`, `ties`,
`games_played`, `runs_scored`, `runs_allowed`, `source`, `source_fetched_at`.
`source` is `retrosheet` for 2015–2025 or `mlb_statsapi_single_snapshot` for 2026.
Team keys use the same canonical `OAK` → `ATH` mapping as the game dataset.

- Historical summaries include **all 25,193 games**, including 35 games completed
  later and the 2016 tie. These are valid inputs for the **following season**,
  once the source season is complete; they are not valid same-season inputs.
  Ties contribute one game and their full runs to each team, but neither a win
  nor a loss. The model may explicitly award half a win for a tie.
- Every team satisfies `games_played = wins + losses + ties`; league wins equal
  league losses, and total runs scored equal total runs allowed. Summed team
  games equal twice the source game count. Each season has exactly 30 known
  franchises. Observed team counts are 58–60 games in 2020, and 161–163 otherwise.
  Missing teams, implausible counts or inconsistent inputs stop the export
  rather than being imputed.
- The 2026 source is **one** first-party [regular-season standings request](https://statsapi.mlb.com/api/v1/standings?leagueId=103,104&season=2026&standingsTypes=regularSeason).
  Its raw response and retrieval metadata are local in ignored
  `cache/mlb/standings_2026.json` and `cache/mlb/standings_2026.metadata.json`.
  Explicit source ties are used; missing games are not inferred to be ties.
- That snapshot contains 30 teams, 2,429 games, 2,429 wins, 2,429 losses, zero ties
  and 21,769 runs scored/allowed. The Yankees and Orioles have 161 games each;
  the other 28 teams have 162. The raw snapshot SHA-256 is
  `0c1d146f0e6e081f32a6a9a93e50687380d3ef4aab67d7bdeeaf83d8a7d2db6f`.
  Retrieval occurred at `2026-11-12T17:09:56.395985+00:00`; team `lastUpdated`
  values range from `2026-09-27T21:21:55Z` to `2026-11-12T01:39:41Z`.
- The manifest preserves every source digest, retrieval timestamp, observed
  coverage and aggregate balance checks. The summary CSV SHA-256 is
  `382d874f5eea1af584832ffc3c71bd2ecffab35edbe20f3b63c9225147e19f43`.

The 2026 snapshot is for the requested **individual noncommercial research**.
Public access and this one retrieval do not establish redistribution, automated
bulk use or public deployment permission. The manifest explicitly records that
permission is not established. Keep the raw response and normalized data local;
resolve the intended publication use independently before releasing them.
Retrosheet attribution remains required for its portion.

These aggregates support only their separately tested previous-season feature
definition. They cannot reconstruct chronological 2026 Elo, recent form,
pitcher workloads or a 2026 game-level backtest, and they do not capture 2027
offseason roster changes. The original game-level model's freshness limitation
therefore remains in force.

## Round-one completion check correction

The audit reproduced a real validation gap: balanced 160-game team summaries
passed arithmetic checks without proving that the season had ended. The
collector now accepts only the exact reviewed 2026 snapshot SHA-256 above and
requires each team's observed game count to match the completion attestation
in `fetch_data.py`. A self-consistent replacement hash is insufficient.

The review on 2026-11-12 used two primary sources:

- [MLB's season calendar](https://www.mlb.com/press-release/press-release-mlb-announces-2026-regular-season-schedule):
  the regular season ended September 27, 2026.
- [The Yankees' cancellation notice](https://www.mlb.com/yankees/press-release/today-s-yankees-orioles-game-sunday-september-27-will-not-be-played):
  the September 27 Orioles–Yankees game was cancelled without rescheduling.

The existing local MLB schedule response identifies that cancellation as game
823490. It accounts for precisely one unplayed team-game each for `BAL` and
`NYA`: their accepted totals are 161; the other 28 teams must each have 162.
The missing game is not a tie or an invented result. Together with the exact
reviewed snapshot digest, these are explicit completion evidence rather than
an assumption based on balanced arithmetic or a late retrieval timestamp.

Tests reject a balanced unfinished 160-game league, unexplained all-162-game
replacements and unreviewed snapshot bytes with valid self-generated hashes.
The original verified snapshot still passes. A source correction or new season
requires fresh evidence and a deliberate attestation change; this is a
one-off guard, not automatic season-completion detection.

No frozen source bytes, data files, manifests, coefficients or evaluation
results were changed for this correction. The default historical-game parser
and the existing preseason-summary rows remain unchanged.
