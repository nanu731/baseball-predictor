# MLB Predictor

Experimental probabilities for individual MLB games, targeting the 2027 season.
Python produces portable model artifacts; a static website displays matchups,
historical predictions, data freshness and evaluation evidence.

The dashboard includes team logos, probability and performance charts, a filterable
forecast archive, daily selections, sportsbook comparisons and a plain-language Guide
to the model, inputs and evaluation. DraftKings and FanDuel
use the free odds feed. Each comparison shows the model probability, offered price,
break-even probability and estimated net return per $100, including pushes.
Missing prices remain unavailable. Score-distribution studies currently fail market calibration,
so run-line and total value picks are withheld; winner selections use P0.

**[Live website](https://mlbpredictions.happybuddha1008.workers.dev/)** ·
[Documentation](docs/README.md) · [Codebase map](CODEBASE.md)

## Reproduce the live site

Use a full clone with all remote branches. The evidence checks read historical
commits from the operations branch. Run the following from the repository root
with a new output directory.

```sh
python3 build_public.py --output dist
```

The public build and local preview use the frozen exporter and the published
team aggregates. They check the complete model against the Cloudflare release
hash. Refresh the aggregates and hash together after a verified evidence
release. The private publishing workflow still uses the frozen exporter.

## Local development

Use Python 3.13 and Node.js 24. Python dependencies are pinned in
`requirements.txt`; the JavaScript application has no npm installation step.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
node dev_app.mjs
```

Open `http://127.0.0.1:8787`. Preview builds the validated public export into a
new temporary directory and serves it on loopback. Restart after edits. It does
not collect forecasts, retrain models or publish a release.

Export and reproduction require full Git history and the authorized private
`data/` and `cache/` inputs. A fresh clone does not contain those ignored files.
See [data provenance](docs/data.md) and [operations](docs/operations.md) before
restoring inputs. Missing evidence causes an explicit failure rather than a
substitute download or synthetic result.

## Models and limitations

- **P0 preseason:** previous-season team win rate and run differential, initialized
  for 2027 from verified 2026 aggregate inputs. Probabilities remain fixed for
  each ordered team pairing.
- **Daily historical model:** five lagged team features; its saved state ends in
  2025 and is a historical scenario, not current 2027 information.
- **T1 daily challenger:** the preseason features plus a seasonal-reset team
  adjustment. It remains experimental; development results do not establish
  prospective 2027 performance.

These evaluated models omit announced pitchers, lineups, injuries, bullpen
availability, weather, park effects and offseason roster changes. Historical
replay is reconstructed evidence, not a record of forecasts issued in 2025.
See [model definitions](docs/model.md) and [evaluation](docs/evaluation.md).
Separate [pitcher/workload development results](docs/pitcher-results.md) do not
change these deployed models. [Paper market diagnostics](docs/betting-research.md)
track hypothetical decisions and distinguish game results from bet settlement.

## Historical evaluation

Both original tracks were selected on chronological 2023/2024 validation and
frozen before evaluating the same 2,426 eligible 2025 regular-season games.

| Model | Winner accuracy | Log loss ↓ | Brier score ↓ |
| --- | ---: | ---: | ---: |
| Training home-frequency baseline | 54.25% | 0.689776 | 0.248316 |
| Daily historical logistic | 56.31% | 0.680494 | 0.243844 |
| Preseason logistic | 56.06% | 0.679575 | 0.243334 |

The test did not select between the two tracks. Deployment coefficients were
subsequently refitted through 2025 and must not regenerate the held-out replay.
2025 is now used data for any new experiment. These results establish neither
2027 accuracy nor betting profitability. [Results, uncertainty and caveats](docs/evaluation.md).

## Checks

```sh
.venv/bin/python -m unittest discover -p 'test_*.py' -q
node --test test_app.mjs test_static_schedule.mjs test_audit_schedule.mjs test_public_contract.mjs test_dashboard_contract.mjs test_publication_verification.cjs
```

Some export checks need the private snapshots and full history. Separate browser
checks require an existing browser installation. The preview server does not
emulate production security headers or caching. Publication uses the durable
transaction in the [operations guide](docs/operations.md).

## Data attribution

The information used here was obtained free of charge from and is copyrighted
by Retrosheet. Interested parties may contact Retrosheet at
[www.retrosheet.org](https://www.retrosheet.org/).

Displayed schedules and the 2026 summary snapshot originate from MLB Stats API.
Raw MLB inputs remain private; availability does not establish an unrestricted
reuse license. [Sources and restrictions](docs/data.md). This project is not
affiliated with or endorsed by MLB.
