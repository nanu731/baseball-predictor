# Pitcher data and the next modeling experiment

This is a dated research record. Current implemented models and measured results
are documented in [models](model.md) and [evaluation](evaluation.md); source
observations below are not new performance claims or a revalidation of current feeds.

Verified 2026-11-12. Follow-up to `data-research.md`, after reading
`model-results.md` and `data-contract.md`. Research only; no new model was fitted.
**2025 has already been evaluated. It is development data for any new experiment,
not an untouched holdout.** Preserve the original experiment and its artifacts.

## Smallest feasible experiment

Compare the existing daily logistic model against the same model with one added
feature: home minus away starting-pitcher strikeout-minus-walk rate, computed
from earlier appearances and shrunk toward a training-derived prior. Freeze the
lookback, shrinkage, missing-input behavior, evaluation folds and selection rule
before evaluating a new season. Reuse existing dependencies and identical game
eligibility rules. This is a proposed experiment, not evidence of improvement.

Historical starter identity makes this a **retrospective forecast conditional
on the named pitchers actually starting**. It does not reproduce historical
morning announcements or establish performance of issued live forecasts.

## Verified historical sources

| Source | Observation |
| --- | --- |
| [Retrosheet pitching.zip](https://retrosheet.org/downloads/pitching.zip) | HEAD returned 200 and 21,277,214 bytes. The index describes this as the historical player-by-game pitching download. Full archive integrity was not checked. |
| [2024 annual CSV bundle](https://www.retrosheet.org/downloads/2024/2024csvs.zip) | Downloaded successfully: 9,879,666 bytes. Includes `2024pitching.csv` (2,610,202 uncompressed bytes), `2024gameinfo.csv`, `2024teamstats.csv`, and other files. |
| [2025 annual CSV bundle](https://www.retrosheet.org/downloads/2025/2025csvs.zip) | Linked from the current [download index](https://www.retrosheet.org/downloads/csvdownloads.html), which ends at 2025. |
| [Chadwick identity register](https://github.com/chadwickbureau/register/blob/master/README.md) | Documents `key_retro` and `key_mlbam` in `data/people-0.csv` through `data/people-f.csv`, under the Open Data Commons Attribution License. Pin a revision and preserve attribution; do not join live players by name alone. |

The single pitching archive is a practical first retrieval path when only
pitcher appearances are needed; annual bundles also supply cross-checks but
include large play-by-play tables that this experiment does not need.

### Actual schema and joins

The downloaded 2024 pitching header includes:

`gid,id,team,p_seq,stattype,p_ipouts,p_bfp,p_hr,p_r,p_er,p_w,p_iw,p_k,p_hbp,p_gs,p_gf,p_cg,date,number,site,vishome,opp,win,loss,tie,gametype`

Additional columns exist. **The actual CSV uses `p_gs`, `p_gf`, `p_cg`; the
documentation labels these `gs`, `gf`, `cg`.** Validate the downloaded header.

- `gid` is the game join key; `id` identifies the pitcher across team changes.
- `p_seq == 1` identifies the actual starter; check consistency with `p_gs == 1`.
- `p_ipouts` counts outs, avoiding decimal-innings ambiguity; `p_bfp` counts
  batters faced, `p_k` strikeouts, and `p_w` walks.
- Filter `stattype == "value"` and `gametype == "regular"`. Statistical
  variants must not be summed as separate appearances.
- Join to the existing retained game IDs so the current suspended-game and
  other eligibility exclusions also apply to pitcher state updates.
- The annual `gameinfo.csv` contains `suspend`; `teamstats.csv` contains
  `start_f1` for a starter cross-check. Existing game logs already have visiting
  and home starter IDs in fields 102 and 104.

Sources: [CSV field definitions](https://www.retrosheet.org/downloads/csvcontents.html),
[statistical variants](https://www.retrosheet.org/downloads/csvoverview.html),
[game-log fields](https://www.retrosheet.org/gamelogs/glfields.txt), and the directly
inspected [2024 archive](https://www.retrosheet.org/downloads/2024/2024csvs.zip).

## Timing and evaluation contract

1. Compute pitcher statistics using strictly earlier dates, freezing state for
   every game on a date as the existing team model does. Current-game pitching
   totals are never current-game predictors.
2. Use player identity across trades. Missing or zero-history pitchers receive
   the predeclared prior/fallback, with coverage reported.
3. Actual starters are retrospective facts, not timestamped probable-starter
   announcements. Late scratches, openers and bullpen games limit the live
   interpretation; do not remove poor short starts using their eventual workload.
4. Use earlier chronological folds for development and label any further 2025
   comparison as development. Do not revise the original frozen-test claims.
5. Freeze the new method before scoring 2026 or collecting prospective 2027
   outcomes. A new 2026 model-performance test must disclose prior inspection of
   aggregate standings, source structure and a few example records; the data are
   not completely unseen, although no 2026 model performance was evaluated here.
6. Live forecasts must save observed starter IDs, source timestamp, issuance
   time and model version. MLB's `probablePitcher` field alone does not establish
   confirmation. A scratch requires an explicit newly issued prediction.

## 2026 availability and rights are separate questions

The following Retrosheet URLs returned **404** on the research date:

- `https://www.retrosheet.org/downloads/2026/2026csvs.zip`
- `https://www.retrosheet.org/gamelogs/gl2026.zip`

The published index ends at 2025. Its [Summer 2026 release](https://retrosheet.org/summer2026release.html)
is a publication date, not a claim that 2026-season records are included.

MLB's [2026 schedule response](https://statsapi.mlb.com/api/v1/schedule?sportId=1&season=2026&gameTypes=R&hydrate=probablePitcher)
was verified in the earlier research. This
[individual pitcher game-log request](https://statsapi.mlb.com/api/v1/people/657277/stats?stats=gameLog&group=pitching&season=2026&gameType=R)
also succeeded, returning **27 appearance records** with `game`, `date`, `team`,
`opponent` and statistics including `gamesStarted`, `outs`, `battersFaced`,
`strikeOuts`, `baseOnBalls`, `homeRuns`, `earnedRuns`, and `numberOfPitches`.

An attempted all-player shortcut,
`/api/v1/stats?stats=gameLog&group=pitching&season=2026&sportIds=1&gameType=R&limit=1`,
returned no statistics groups. Do not build a collector assuming it works.
Player-level logs provide a technically feasible alternative to thousands of
boxscore requests, but complete 2026 coverage, player enumeration, starter/result
joins, source reconciliation and collection behavior remain unverified.

Retrosheet explicitly permits reuse with its required attribution. MLB's notice
says: “Only individual, non-commercial, non-bulk use of the Materials is
permitted” and requires prior written authorization for other use. These are
attributed source conditions, not a legal conclusion that baseball facts cannot
be used or a determination of this project's rights. Keep the intended
collection/publication decision separate from whether the data exist.
[Retrosheet notice](https://www.retrosheet.org/notice.txt),
[MLB notice](https://gdx.mlb.com/components/copyright.txt).

No paid service, new dependency, event parser, lineup model, weather model,
injury model or training run was added. Historical announcement timestamps,
full pitcher-archive integrity, 2026 completeness and live forecasting performance
remain unverified.
