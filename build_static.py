"""Export only public model evidence and static assets; never deploy server code."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
ATTRIBUTION = ('The information used here was obtained free of charge from and is copyrighted by Retrosheet. '
               'Interested parties may contact Retrosheet at "www.retrosheet.org".')


def pick(data, keys):
    return {key: data[key] for key in keys if key in data}


def public_model(data):
    return pick(data, ('type', 'feature_names', 'probability_clip', 'coefficients', 'intercept'))


def public_artifact(data):
    result = pick(data, ('schema_version', 'model_version', 'feature_names', 'data_through_date',
                         'trained_seasons', 'target_season', 'input_season', 'projection_status',
                         'source_fetched_at', 'source_sha256', 'limitations', 'publication_status', 'source_usage'))
    result['model'] = public_model(data['model'])
    result['feature_names'] = data['model']['feature_names']
    result['preseason_matchups'] = [pick(row, ('home_team_id', 'away_team_id', 'home_win_probability'))
                                    for row in data['preseason_matchups']]
    return result


def score(data):
    result = pick(data, ('n', 'accuracy', 'log_loss', 'brier', 'roc_auc', 'confusion_matrix', 'ece'))
    if 'calibration_bins' in data:
        result['calibration_bins'] = [pick(row, ('lower', 'upper', 'n', 'mean_probability', 'observed_home_win_rate'))
                                      for row in data['calibration_bins']]
    return result


def public_metrics(data):
    return {
        'selected': pick(data['selected'], ('name', 'family', 'columns', 'C')),
        'evaluated_model': public_model(data['evaluated_model']),
        'split': pick(data['split'], ('warmup', 'training', 'validation', 'holdout')),
        'sample_sizes': {str(year): n for year, n in data['sample_sizes'].items() if str(year).isdigit()},
        'holdout': score(data['holdout']),
        'baselines': {name: score(value) for name, value in data['baselines'].items() if name in ('home_frequency', 'elo')},
        'confidence_intervals_95': pick(data['confidence_intervals_95'], ('accuracy', 'log_loss', 'brier', 'log_loss_difference_vs_baseline')),
        'attribution': ATTRIBUTION,
        'source': 'https://www.retrosheet.org/gamelogs/index.html',
    }


def build(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    # Only a fresh directory is accepted so a forgotten Function cannot become billable.
    if any(output.iterdir()):
        raise ValueError('Static export requires an empty output directory.')
    for name in ('index.html', 'styles.css', 'app.mjs', 'static_schedule.mjs', 'public_contract.mjs'):
        shutil.copyfile(ROOT / name, output / name)
    # Keep the local research server usable while exporting its browser-only counterpart.
    app = (output / 'app.mjs').read_text()
    replacements = {
        "get('/api/model')": "get('/api/model.json')",
        "get(`/api/replay?model=${$('replay-track').value}`)": "get(`/api/replay-${$('replay-track').value}.json`)",
        "get(`/api/schedule?date=${encodeURIComponent(date)}`)": "fetchSchedule(date)",
        'Schedule responses may be cached for up to 15 minutes.': 'Loaded directly from MLB; schedules can change.',
        "'/api/replay?model=preseason'": "'/api/replay-preseason.json'",
        "'/api/replay?model=daily'": "'/api/replay-daily.json'",
    }
    for old, new in replacements.items():
        if old not in app:
            raise ValueError(f'App integration changed; static replacement missing: {old}')
        app = app.replace(old, new)
    (output / 'app.mjs').write_text("import {fetchSchedule} from './static_schedule.mjs';\n" + app)
    html = (output / 'index.html').read_text().replace('href="/api/model"', 'href="/api/model.json"')
    html = html.replace('href="/api/replay?model=daily"', 'href="/api/replay-daily.json"')
    (output / 'index.html').write_text(html)
    api = output / 'api'
    api.mkdir()
    read = lambda name: json.loads((ROOT / name).read_text())
    evidence = {
        'artifact': public_artifact(read('model_artifact.json')),
        'metrics': public_metrics(read('model_metrics.json')),
        'preseason_artifact': public_artifact(read('preseason_artifact.json')),
        'preseason_metrics': public_metrics(read('preseason_metrics.json')),
    }
    assert evidence['preseason_artifact']['input_season'] == 2026
    assert evidence['preseason_artifact']['target_season'] == 2027
    assert evidence['preseason_artifact']['projection_status'] == 'preseason_prior'
    def write(name, data):
        (api / name).write_text(json.dumps(data, separators=(',', ':'), allow_nan=False))
    write('model.json', evidence)
    replay_keys = ('game_id', 'season', 'official_date', 'home_team_id', 'away_team_id', 'home_score',
                   'away_score', 'home_win', 'home_win_probability', 'baseline_home_probability',
                   'elo_difference', 'season_win_pct_difference', 'season_run_diff_difference',
                   'recent_run_diff_difference', 'rest_days_difference', 'prior_win_pct_difference',
                   'prior_run_diff_difference')
    for track, name in [('daily', 'holdout_predictions.json'), ('preseason', 'preseason_holdout_predictions.json')]:
        rows = read(name)
        assert rows and all(row['season'] == 2025 and 0 <= row['home_win_probability'] <= 1 for row in rows)
        write(f'replay-{track}.json', [pick(row, replay_keys) for row in rows])
    subprocess.run(['node', str(output / 'public_contract.mjs'), str(api)], check=True, capture_output=True, text=True)
    (output / '_headers').write_text("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self' https://statsapi.mlb.com; img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'; form-action 'self'
  Permissions-Policy: camera=(), microphone=(), geolocation=()
/api/*
  Cache-Control: no-cache
""")
    (output / '404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Page not found</title><h1>Page not found</h1><p><a href="/">Return to MLB Match Predictor</a></p></html>')
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, help='New or empty static upload directory')
    args = parser.parse_args()
    print('Static export:', build(args.output))
