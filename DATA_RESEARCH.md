# Historical and live MLB data research

Checked 2026-11-12. This note separates direct observations from recommendations; it reports no fitted-model performance.

## Recommendation

Use Retrosheet season game logs for bulk historical training, and limited MLB Stats API reads for the upcoming schedule and pregame snapshots. Start with team-level features computed from earlier completed games. Add starter/lineup features only after their historical availability and the live missing-data fallback are defined. Freeze 2025 as the final untouched model-selection holdout if using the currently published Retrosheet coverage; choose all features and settings using earlier years.

Retrosheet explicitly permits reuse with its required attribution. MLB's linked copyright notice says: “Only individual, non-commercial, non-bulk use of the Materials is permitted” and requires prior written authorization for other use. This is an attributed source restriction, not a legal determination of whether a particular application is licensed. Public accessibility does not establish an unrestricted bulk-data or redistribution license. [Retrosheet notice](https://www.retrosheet.org/notice.txt); [MLB notice](https://gdx.mlb.com/components/copyright.txt).

## Verified sources and retrieval

### Retrosheet

The current game-log listing covers 1871–2025 and links individual season ZIP files. Its schema supplies date, home/away teams, scores, game number, completion information, team totals, actual starting pitchers, and starting batting orders. Daily CSV downloads separately provide game, team, batting, pitching, fielding, and parsed play data through 2025. [Game logs](https://www.retrosheet.org/gamelogs/index.html); [161-field schema](https://www.retrosheet.org/gamelogs/glfields.txt); [daily CSV files](https://www.retrosheet.org/downloads/csvdownloads.html).

A direct download and assert-based format check of [gl2024.zip](https://www.retrosheet.org/gamelogs/gl2024.zip) found:

- 465,881 compressed bytes and archive member `gl2024.txt` (lowercase).
- 2,429 rows, each containing exactly 161 CSV fields.
- Dates from 2024-03-20 through 2024-09-30.
- Three rows with completion information and zero missing starting-pitcher IDs.

The ZIP URL pattern is `https://www.retrosheet.org/gamelogs/gl{year}.zip`; confirm each requested season exists before relying on it. The archive inspection should identify the filename case-insensitively. CSV parsing must respect quoting; simple comma splitting is wrong. Download once per season and preserve the source bytes, retrieval timestamp, and checksum.

For suspended games, column 14 gives the later completion date; other statistics describe the entire game. A simple safe first implementation excludes these games from both fitting and state updates and reports the exclusion count. A fuller implementation can release the final outcome into team state only after completion. [Completion-field definition](https://www.retrosheet.org/gamelogs/glfields.txt).

### MLB Stats API

Direct unauthenticated JSON requests succeeded for these first-party endpoints:

| Purpose | Verified endpoint |
| --- | --- |
| Season schedule, scores, optional pitchers | [`/api/v1/schedule?sportId=1&season=2027&gameTypes=R&hydrate=probablePitcher`](https://statsapi.mlb.com/api/v1/schedule?sportId=1&season=2027&gameTypes=R&hydrate=probablePitcher) |
| Historical boxscore | [`/api/v1/game/413661/boxscore`](https://statsapi.mlb.com/api/v1/game/413661/boxscore) |
| Historical detailed game feed | [`/api/v1.1/game/413661/feed/live`](https://statsapi.mlb.com/api/v1.1/game/413661/feed/live) |
| Future game feed | [`/api/v1.1/game/852989/feed/live`](https://statsapi.mlb.com/api/v1.1/game/852989/feed/live) |

The schedule nests games under `dates[].games[]`. Observed fields include `gamePk`, UTC `gameDate`, `officialDate`, `gameType`, `status`, `teams.home/away.team`, optional `score`, optional `probablePitcher`, venue, and doubleheader metadata. The 2027 request returned **2,430 unique scheduled games, no scores, and no probable pitchers for either side of any game**. The future game feed had empty probable pitchers and batting orders. This is valid missing pregame information, not a reason to invent a starter or lineup. MLB has announced the 2027 schedule; treat dates as subject to refresh. [MLB announcement](https://www.mlb.com/news/mlb-2027-schedule-released?partnerId=it-20261011-19067276-mlb-1-A).

Diagnostic historical schedule requests returned the following counts. These are API-shape checks, not model-evaluation results:

| Season | Schedule rows | Unique game IDs | Detailed status counts |
| --- | ---: | ---: | --- |
| 2015 | 2,471 | 2,430 | Final 2,429; Postponed 37; Completed Early 4; Cancelled 1 |
| 2025 | 2,464 | 2,430 | Final 2,429; Postponed 30; Completed Early 5 |
| 2026 | 2,459 | 2,430 | Final 2,428; Postponed 28; Completed Early 2; Cancelled 1 |

Sources: direct [2015](https://statsapi.mlb.com/api/v1/schedule?sportId=1&season=2015&gameTypes=R&hydrate=probablePitcher), [2025](https://statsapi.mlb.com/api/v1/schedule?sportId=1&season=2025&gameTypes=R&hydrate=probablePitcher), and [2026](https://statsapi.mlb.com/api/v1/schedule?sportId=1&season=2026&gameTypes=R&hydrate=probablePitcher) responses.

**Do not filter using `abstractGameState == "Final"` alone:** postponed and cancelled rows also carried that value. Reschedules create multiple rows for the same `gamePk`; even scored rows can duplicate it. Require an accepted completed detailed status, valid scores, and a unique canonical game ID. Resolve resumption/completion timing before chronological state updates. Probe coverage rather than assuming every historical field exists.

Historical boxscores and detailed feeds were available for game 413661 (2015) and game 778563 (2025). They contain team totals, player game statistics, pitcher lists and batting orders. This verifies examples, not universal completeness. [2015 boxscore](https://statsapi.mlb.com/api/v1/game/413661/boxscore); [2025 boxscore](https://statsapi.mlb.com/api/v1/game/778563/boxscore).

### Limited 2026 team summaries for a 2027 baseline

A single direct request to [`/api/v1/standings?leagueId=103,104&season=2026&standingsTypes=regularSeason`](https://statsapi.mlb.com/api/v1/standings?leagueId=103,104&season=2026&standingsTypes=regularSeason) returned **30 team summaries**, all containing `gamesPlayed`, `wins`, `losses`, `runsScored`, and `runsAllowed`. Records also include numeric team IDs and `lastUpdated`. This supplies 2026 aggregate inputs without scraping individual game histories. It was accessible without a paid account or API key; the MLB notice above still applies, and this research does not establish authorization for automated/public/commercial deployment.

Recommendation: a separately evaluated model based on prior-season team records/run totals can take these 2026 summaries as its 2027 inputs. Train and backtest that exact prior-season-summary feature definition using Retrosheet years, then substitute the verified 2026 aggregate values for 2027 inference. Shrink small-sample quantities using training-only choices and make the season of each input visible. Do not fill unrelated rolling features with these totals: season totals cannot reconstruct last-30 form, chronological Elo, pitcher workload, or an honest 2026 game-level backtest. A static prior-season baseline also does not account for offseason roster changes and must be labeled accordingly. A scheduled summary refresh is an operational choice, not evidence of licensing permission.

## Point-in-time rules for an honest model

These are modeling recommendations arising from the observed feeds and documented field meanings:

1. **Compute team records yourself.** The 2015 opening-game response already reports the winner at 1–0 and loser at 0–1. Raw historical `leagueRecord` is therefore not a pregame predictor. Scores, winning pitchers, same-game totals, and result flags belong only in labels or subsequent state updates.
2. **Use one explicit prediction cutoff.** A simple daily model uses only games completed before that calendar day; it avoids assuming a same-day doubleheader result was already available. Do not silently mix morning forecasts with near-first-pitch forecasts.
3. **Actual starters are not archived probable starters.** Retrosheet gives who actually started. Historical MLB `probablePitcher` fetched today does not prove who was announced at the chosen historical cutoff. Using actual starters produces an optimistic information assumption unless clearly labeled; omit those features from the first strictly reproducible baseline.
4. **Historical lineups have the same problem.** Retrosheet starting lineups describe what happened, not when the announcement became public. The historical MLB boxscore `battingOrder` can contain substitutes; the 2015 sample includes relief pitchers in the ninth batting slot. It is not an original pregame lineup archive.
5. **Revisions remain a limitation.** Retrosheet says data may be corrected. A reconstruction from today's corrected historical records is not an exact archive of past public knowledge. Preserve snapshots and describe this limit rather than claiming perfect point-in-time fidelity. [Correction notice](https://www.retrosheet.org/notice.txt).
6. **Keep the final holdout sealed during selection.** Fit transformations, shrinkage constants, hyperparameters, calibration, and feature choices on training/validation years only. Run the final season once after choosing the method. Earlier held-out outcomes may update rolling team state for later held-out games if this online-update policy was frozen in advance; they must not refit or select the model.
7. **Record exclusions and mappings.** Retrosheet team/player codes differ from MLB numeric IDs. Map explicitly, including franchise naming changes; never join on display names alone. Exclude ties or unsupported game types explicitly rather than silently recoding them as home losses.

## Live operation and remaining limits

- Request the selected date/range from MLB, cache it, and save `retrieved_at`, game identity, status, source fields and prediction cutoff with every forecast. Use bounded retries and retain a visibly timestamped last successful response when unavailable.
- Refresh future schedules and pitcher announcements. Refuse to present an already-started game as a fresh pregame prediction. Handle postponements and start-time changes by status and ID rather than a fixed schedule screenshot.
- Use the same feature computation for training and inference. Missing probable pitchers, lineups or current team state must trigger the trained missing-input path or an explicit unavailable result.
- **2027 readiness is not verified by fetching a schedule.** Current Retrosheet downloads end in 2025. The verified 2026 standings summaries can initialize the matching prior-season-summary baseline described above; they cannot initialize all rolling-history features. Carrying 2025 team state directly into 2027 must be disclosed as stale. Resolve the update source and feature contract before advertising live readiness.
- No documented service-level guarantee or public request quota was established. The official documentation URL redirected to [docs.statsapi.mlb.com](https://docs.statsapi.mlb.com/) with no readable documentation. Context7 was consulted for endpoint discovery, but its OpenAPI entry is community-maintained; operational claims above rely on first-party responses.
- No odds feed, sportsbook integration, weather forecast archive, injury history, paid service, or new dependency was investigated. No automated historical pregame snapshot archive was established. Historical probability accuracy, profitability, production reliability, and future 2027 pitcher/lineup coverage remain untested.
