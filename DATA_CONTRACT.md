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

## Manual prospective forecast archive

Data & Live Feeds owns `capture_forecasts.py`, its tests and three versioned
JSONL ledgers. Implementation owns the static public export, display and
verified publication receipt. There is no unattended runner or paid service.
The project maintainer runs a selected-date capture, commits its appended
records, builds/publishes the static export, then verifies the public receipt.
Capture and publication are separate actions with separate evidence.

`python3 capture_forecasts.py 2027-04-01` makes one selected-date request. The
command has no clock/backdating option. It verifies the preseason artifact
against its committed Git bytes before using it. Raw schedule bytes stay in
ignored `cache/forecasts/{sha256}.json`; no raw standings or team totals are
copied into the public ledger. Each event has a SHA-256 `event_id` of its
canonical JSON excluding that ID. The event digest detects accidental edits;
Git history supplies version evidence, not a tamper-proof external timestamp.

| File | Event kind | Contents |
| --- | --- | --- |
| `game_observations.jsonl` | `schedule_observation` | Actual game identity, observed schedule/start/status and source digest. |
| `forecast_ledger.jsonl` | `forecast` | Fixed preseason probability, issuance/record time, model and input identity, linked observation. |
| `outcome_ledger.jsonl` | `outcome` | Observed completed scores/target linked to the game and observation; initially empty. |

All records contain `schema_version`, `kind`, `event_id`, `recorded_at`,
`game_id`, `season`, `official_date`, `scheduled_start`, `status`, `status_code`,
`coded_game_state`, `abstract_game_state`, `state`, `home_team_id`,
`away_team_id`, `start_time_tbd`, `schedule_sha256` and `source_url`.
The normalized `state` is upcoming, cancelled, postponed, suspended, started,
completed or unknown. Null start time means unavailable/TBD. `official_date`
is the source date; a night game's UTC start may be on the following date.

Forecasts additionally contain `issued_at`, `observation_id`,
`home_win_probability`, `forecast_type` (`preseason_prior`), `model_version`,
`artifact_sha256`, `artifact_git_commit`, `artifact_git_path`, `input_season`,
`target_season`, `source_fetched_at`, `input_snapshot_sha256` and
`input_cutoff_at`. The last field is explicitly **null** because an exact
historical input-availability instant is unavailable; `source_fetched_at` is
the actual 2026 input snapshot retrieval, not a fabricated cutoff.
Outcomes add `observed_at`, `observation_id`, `home_score`, `away_score` and
`home_win`; a tied score has null `home_win` rather than a fabricated winner.

Eligibility uses [MLB machine status definitions](https://statsapi.mlb.com/api/v1/gameStatus),
not exact English reason strings. Codes C/D mean cancelled/postponed; T/U are
suspended; Final with F/O/Q/R is completed. Live states, including Warmup
(P/PW), cannot receive a new forecast. Only Preview with S/P and a known UTC
start strictly after capture can issue one. Resume markers, any earlier
started/completed/suspended observation, missing identity, wrong date/type,
unknown teams or conflicting duplicates prevent fresh issuance. Identical
duplicates collapse; distinct doubleheader IDs remain separate.

Observations append when schedule/status fields change. Eligible games get a
new forecast when the linked observation or artifact changes. Earlier events
are never rewritten, including after postponement, rescheduling, cancellation
or a new model. Final capture never backfills a forecast. Outcome corrections
append separately. Unchanged refreshes append nothing. A process lock prevents
two local collectors interleaving; interrupted partial ledger lines cause an
explicit stop for manual recovery rather than deleting or replacing records.

The initial **real** capture occurred at `2026-11-12T18:42:58.921836+00:00` for
April 1, 2027: eight observations, five issued local estimates, zero outcomes.
Games 854204, 853879 and 854049 had TBD start times and received no estimate.
A second real request at `2026-11-12T18:43:49.370670+00:00` appended nothing.

- Forecast ledger SHA-256: `a9a72cbddffc1b53a049a917224af8cf6ea3514a46e6425d04a133e62d326590`.
- Observation ledger SHA-256: `ff75a6e4b5c77b81fbbdc1a066300e359058fd32d419021e3ae97f123b599608`.
- Empty outcome ledger SHA-256: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- Exact artifact SHA-256: `e0d3f6c9222d48318d709ac2be1e9bdeba53b261ad8a6f46ab76f06ad2372ca4`.
- Artifact Git revision: `76963ace805921c2b7c4064237fde165ac5a0489`.

For example, actual game 854284 (TOR at BAL) was recorded with home probability
`0.5410249810282919`, linked to observation
`822993bd178ee4cc25c7c90e26394a5fc629193dd85d972a88c7d754576d6544`.
Its original probability and model remain recoverable after later revisions.
These records do not assert that a visitor saw them at their local issue time.

The public receipt must identify the deployed release, verified public URL,
verification time, all three source ledger hashes, model artifact hash and
the served forecast asset hash. Verification is an upper bound on publication,
not proof the release was public at an earlier local capture time. The UI may
display only matching recorded game/model estimates; unrecorded games remain
unavailable. Display last successful capture/publication separately, and show
missing data rather than implying manual capture is a running daily service.

Lifecycle tests use temporary synthetic games/clocks; they are not inserted
into the real ledgers. They exercise schedule changes, postponement, start,
completion, cancellation, model revision, correction, unchanged refresh and
interrupted-write detection. No real 2027 results exist yet. A future daily
model must use actual observed availability for resumed/corrected results;
the original game date alone cannot release a later outcome into earlier state.

## Guarded manual T1 shadow path

`capture_shadow.py` is the runnable manual integration for the separate frozen
T1 model. It adds no model, scheduling service, dependency or data source.
Use the existing training environment: `.venv/bin/python capture_shadow.py
collect-day YYYY-MM-DD` collects one strictly past 2027 calendar date;
`.venv/bin/python capture_shadow.py issue YYYY-MM-DD` attempts actual issuance.
Neither command accepts a caller-supplied timestamp or imported fixture file.

Complete-day capture uses the same MLB selected-date schedule endpoint. Source
`totalGames` must be present and exactly reconcile with unique returned IDs.
An explicitly zero-count source verifies an empty date; absent rows/counts do
not. Each game needs the existing strict identity/type/team/status validation.
Scheduled, live or unknown results make the batch incomplete. Cancelled,
postponed, suspended, forfeited and tied games are explicit exclusions. Resume
markers preserve the suspended exclusion even when the source later says Final;
earlier official dates never release those later scores into earlier state.
Unclassified unsupported source states remain unavailable, not ordinary results.

Raw responses and append-only day witnesses stay in ignored `cache/t1/`.
Each witness contains its actual observation time, source URL, raw SHA-256,
explicit count/IDs, completed results, exclusions and completeness. Issuance
rechecks the raw bytes and rebuilds each witness before using it. A sequence
from January 1 through the preceding official date is mandatory, including
empty dates. `initialize_state`, `advance_verified_date` and `score_state` are
the operational model interfaces; the historical `apply_date` shortcut is not
called. Missing days/results, future observations, changed source bytes or
unknown statuses stop scoring. Source witnesses are local capture evidence,
not cryptographically authenticated third-party attestations.

The locked T1 artifact and runtime hashes are verified, and initialization is
recomputed from the frozen summaries and compared exactly with the artifact.
No current counters are invented. A target official date beyond the actual UTC
date cannot issue. A game must be verified pregame with a known start; actual
issue must be no later than start minus 60 minutes. Early lead minutes are
recorded rather than pretending calculation happened exactly at T−60. US night
games retain their source official date when the UTC start is the following day.
Previously completed or permanently excluded identities cannot issue again.

Actual eligible output appends only to `t1_forecast_ledger.jsonl`, tagged
`forecast_type:experimental_shadow_t1`. It preserves the common game/status,
schedule digest, actual time and committed artifact identity fields. Additional
fields are `intended_cutoff_at`, `early_lead_minutes`, `processed_through_date`,
`state_sha256`, `witness_ledger_sha256`, `witness_ids`, and `paired_p0`.
The latter is an immutable embedded P0 reference forecast calculated and
recorded at the same actual issue time, with its own probability, model/Git/hash
identity and event ID. It does not replace or backfill the original P0 archive.
State snapshots and all referenced raw sources stay local for recovery.

Result collection calls the shared archive with `results_only=True`: new
observations and final outcomes can append, while it cannot create fresh P0
forecasts. Resumed final outcomes can be recorded for settlement under their
original game identity, while remaining excluded from T1 counter updates.
Existing forecast bytes are retained. A postponed ID can later complete once;
repeated permanent-exclusion observations cannot count that game into state.

`t1_capture_status.json` records the last actual attempt, reason, time, model
hash, processed date and real shadow record count. It is a latest-status file,
not an issued forecast. Public verification remains a separate receipt;
publication after a deadline is late even if local calculation was timely.
There is no unattended capture/publication claim.

On 2026-11-12 the real `issue 2027-04-01` command exits with status 2 and
`status:not_ready`: the target is beyond the actual issuance horizon and there
is no verified 2027 prior-day prefix. The real T1 ledger is **empty (0 records)**.
No 2027 result request was made, and no future outcome or historical timestamp
was fabricated. The original P0 records, frozen data and model results remain
unchanged. Tests use explicitly synthetic January 2027 sources/clocks only in
temporary directories and cover issuance → rescheduling → final settlement,
paired recording, missing dates/results, future observations, source tampering,
resumed exclusions, TBD starts and missed deadlines. These checks establish a
guarded executable path, not measured 2027 performance or live coverage.

## Round-two schedule boundary correction

The shared Python parser now requires explicit nonnegative integer `totalGames`
equal to the number of unique returned game IDs. Optional date-level counts
must also reconcile. Positive-count empty responses, omitted games, missing
counts and duplicate-count discrepancies fail before any ledger append.
`totalGames:0` with `dates:[]` is a valid empty response. Identical duplicates
collapse only when the declared unique count agrees; distinct doubleheader IDs
remain separate. Both fixed-preseason and T1 collectors use this shared check.

Supplied starts, including placeholders marked TBD, must be timezone-aware
timestamps with `T` and must fall within 36 hours of the original official
date at noon UTC, matching the browser boundary. Unrelated start years fail.
Overnight UTC starts remain valid, and ordinary rescheduling uses the updated
official date. Results-only resumed games retain the original official date
for this start check and their separately requested response date for provenance.
TBD placeholders still produce null usable start times and no new forecast.

The regression checks preserve existing ledger bytes after each invalid input
and exercise explicit zero, valid duplicate collapse, overnight starts and
changed-date rescheduling. No original dataset, artifact, forecast or outcome
was revised to make these boundary checks pass.

## Expected-game manifest for prospective evaluation

`expected_schedule.expected_schedule_manifest(root, as_of)` is read-only and
uses only the Python standard library. It verifies the raw hashes and explicit
counts behind observation, outcome, T1 forecast and complete-day source links.
The result has `coverage_scope:selected_observed_dates`, `covered_dates`,
`complete_result_dates`, `source_snapshots` and `expected_games`. Each snapshot
preserves requested date, actual observation time, SHA-256, explicit count and
expected string game IDs. Each game retains the normalized game/status fields,
source hashes and timestamps, plus `resumed` and `missing_from_latest_snapshot`.

The expected population is independent of forecast availability. Known IDs
are unioned across snapshots; the latest observed revision supplies current
date/start/team/status. A disappeared ID remains present with an explicit
unknown-presence flag. A resumption marker remains permanent after later source
revisions omit it. Verified zero-game day witnesses add calendar coverage
without inventing games. No missing date is inferred to be empty, and this
selected-date manifest never claims full-season coverage.

The Model Lab evaluator owns forecast/deadline/publication selection, eligible
denominators and scores. It selects the latest outcome correction available
at its evaluation cutoff, preserving every original outcome event ID. Public
availability uses Implementation's per-record membership evidence; unrelated
ledger appends cannot erase a forecast's earlier verification. A late or absent
forecast remains a coverage miss against independently witnessed eligible games.

## Read-only T1 verification and isolated rehearsal

`capture_shadow.validate_shadow_archive(root)` independently checks current
T1 records against committed artifact identity, archived schedule bytes, exact
saved/rebuilt state, original witness IDs and a verifiable historical ledger
prefix. It recomputes T1 and embedded P0 probabilities and checks actual issue,
target-date horizon and T−60 deadline relationships. It writes nothing.
Historical verification uses only the record's original witnesses; later day
captures/corrections cannot erase earlier provenance or enter its past inputs.

The executed multi-date simulation and its precise limits are recorded in
[DATA_REHEARSAL.md](DATA_REHEARSAL.md). Its sources, clocks and publication
handoffs are synthetic temporary fixtures. They do not enter actual ledgers,
serve as public receipts or establish 2027 performance. The real T1 archive
remains empty; publication and operational claims require separate real evidence.

Empty T1 export validation now uses only the standard library: it requires an
existing genuinely empty ledger, checks exact committed artifact bytes and
the runtime hash at the same commit, and does not import training code or read
private CSVs. Immutable snapshot builds must supply both
`MLB_HISTORY_REPOSITORY` and the full `MLB_SOURCE_COMMIT`; mismatched history,
mutable references and altered artifact/runtime bytes fail. Ordinary workspace
checks retain the current committed-artifact boundary. Numerical dependencies
and private state/witness checks load only for nonempty archives or actual
capture; all existing nonempty parity/provenance checks remain required.

## Season-calendar metadata witnesses

`season_calendar.py` uses only the standard library and the single endpoint
`https://statsapi.mlb.com/api/v1/seasons/2027?sportId=1`. It reads no scores,
probabilities or model results. `capture_calendar(root)` makes exactly one
small request, preserves the raw bytes at
`cache/season_calendar/{sha256}.json`, and appends a canonical event to
`season_calendar_witnesses.jsonl`. Both paths are relative to the supplied
evidence root; operational jobs must preserve them in their private Git history.
The app repository keeps raw caches ignored. The collector adds no scheduling.

Events contain the exact source URL/hash, season, regular-season end date,
actual UTC `observed_at` and `recorded_at`, previous event/date and an explicit
initial/unchanged/extension/revision label. There is no CLI timestamp override.
Wrong-season, missing, duplicate or malformed metadata cannot create a witness.
The original `cache/season2027.json` and its earlier documented observation
remain unchanged.

The canonical Model Lab interface is
`season_calendar.verified_calendar(root, as_of)`. It is read-only and returns:

`{"regular_season_end": "YYYY-MM-DD", "witness_event_ids": ["..."], "source_sha256": "..."}`

Unavailable or ambiguous evidence raises `ValueError`. Both observation and
recording time must be no later than the as-of cutoff; raw hashes, metadata,
event identities and revision links are rechecked. A final date also requires
an observation after that official end date. Thus a preseason snapshot cannot
attest a completed season, a still-future extension remains unavailable, and
evidence recorded after `2027-10-04T00:00:00Z` cannot enter that fixed checkpoint.
The caller must preserve this cutoff rather than moving it because of scores.
The helper does not certify game-result coverage or change the cohort rule.

For initial calendar evidence, `calendar_as_of(root, as_of)` returns a verified
metadata witness with `final_date_attested:false` until the final-date condition
is met. It reports explicit unavailable reasons for missing/invalid evidence
and future, unobservable cutoffs. `--require-final` applies the same final guard
to the CLI verifier. The metadata's start-date field is deliberately unused:
the earlier documented opening-night mismatch must not exclude eligible games.

One real request was observed at `2026-11-13T00:48:02.145884+00:00` and recorded
at `2026-11-13T00:48:02.146663+00:00` (November 12 in New York). It reports
`regular_season_end:2027-09-26`, raw SHA-256
`a50a4d83610de9092dc6fb56efbd9ed907ae00d254d05cb3803041d366071c27`, event ID
`6e61c256e0145036239a4a567132390d87b565e7d2aebb4cf1c94e3c3f76b4bd`.
This is a real 2026 observation of the published 2027 calendar, not a fabricated
2027 observation or final-season attestation. Seven isolated synthetic checks
cover revisions/extensions, cutoff durability, malformed/ambiguous metadata,
raw tampering, future cutoffs and read-only verification. Original game/model
data and all forecast/outcome records are unchanged.

## Canonical team registry

`fetch_data.KNOWN_TEAM_IDS` is the shared immutable set of the 30 canonical
franchise keys derived from `MLB_TEAM_IDS`. `canonical_team_id(value)` applies
only the approved `OAK` → `ATH` alias and raises `ValueError` for every unknown
code, including three-letter placeholders such as `ZZZ`. The collector checks
both canonical membership and distinct franchises before accepting a game;
source game IDs stay unchanged. Training may require direct membership in the
same set without mutating frozen frames or silently fitting a new model.
