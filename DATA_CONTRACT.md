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
