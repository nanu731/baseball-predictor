"""Export only public model evidence and static assets; never deploy server code."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import hashlib
from validate_public_inputs import validate_inputs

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


def public_diagnostics(data):
    if data['analysis_type'] != 'post_evaluation_descriptive' or data['evaluated_season'] != 2025:
        raise ValueError('Expected descriptive 2025 diagnostics, not a revised model')
    for name in ('holdout_predictions.json', 'preseason_holdout_predictions.json'):
        if data['source_hashes'][name] != hashlib.sha256((ROOT / name).read_bytes()).hexdigest():
            raise ValueError('Diagnostics do not match the preserved replay')
    result = pick(data, ('analysis_type', 'evaluated_season'))
    result['settings'] = pick(data['settings'], ('draws', 'seed', 'calendar_block_days', 'anchoring', 'interval',
                                                'wilson_assumption', 'calibration_gap', 'sparse_bin_threshold'))
    result['tracks'] = {}
    for track in ('daily', 'preseason'):
        source = data['tracks'][track]
        result['tracks'][track] = {
            'n': source['n'],
            'blocks': {days: {'n_blocks': source['blocks'][days]['n_blocks'],
                             'intervals_95': pick(source['blocks'][days]['intervals_95'],
                                                  ('log_loss_difference_vs_baseline', 'brier_difference_vs_baseline'))}
                       for days in ('7', '14')},
            'calibration': [pick(row, ('lower', 'upper', 'n', 'mean_probability', 'observed_home_win_rate',
                                      'wilson_95', 'block_gap_95', 'valid_bootstrap_fraction', 'sparse'))
                            for row in source['calibration']],
            'monthly': [pick(row, ('month', 'n', 'log_loss_difference_vs_baseline', 'brier_difference_vs_baseline'))
                        for row in source['monthly']],
        }
    return result


def public_forecasts():
    from capture_forecasts import read_ledger
    common = ('schema_version', 'kind', 'event_id', 'recorded_at', 'game_id', 'season', 'official_date',
              'scheduled_start', 'status', 'status_code', 'coded_game_state', 'abstract_game_state',
              'state', 'home_team_id', 'away_team_id', 'start_time_tbd', 'schedule_sha256', 'source_url')
    result = {'schema_version': 1, 'capture_mode': 'manual_selected_date', 'ledger_sha256': {}}
    for key, name, kind, extra in [
        ('forecasts', 'forecast_ledger.jsonl', 'forecast', ('observation_id', 'issued_at', 'home_win_probability',
          'forecast_type', 'artifact_sha256', 'artifact_git_commit', 'artifact_git_path', 'model_version',
          'input_season', 'target_season', 'input_cutoff_at', 'source_fetched_at', 'input_snapshot_sha256')),
        ('observations', 'game_observations.jsonl', 'schedule_observation', ()),
        ('outcomes', 'outcome_ledger.jsonl', 'outcome', ('observation_id', 'observed_at', 'home_score', 'away_score', 'home_win')),
    ]:
        path = ROOT / name
        if not path.is_file():
            raise ValueError(f'Missing forecast archive: {name}')
        result[key] = [pick(row, common + extra) for row in read_ledger(path, kind)]
        result['ledger_sha256'][name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def public_receipts():
    path = ROOT / 'publication_receipts.jsonl'
    if not path.exists():
        return []
    allowed_paths = {'/' + name for name in ('index.html', 'styles.css', '404.html', 'app.mjs',
                     'static_schedule.mjs', 'public_contract.mjs', 'api/model.json', 'api/forecasts.json',
                     'api/replay-daily.json', 'api/replay-preseason.json', 'api/publications.json', 'api/reset-research.json')}
    result = []
    for line in path.read_text().splitlines():
        row = json.loads(line)
        if row.get('kind') != 'verified_publication' or row.get('public_url') != 'https://mlbpredictions.happybuddha1008.workers.dev':
            raise ValueError('Unexpected publication receipt')
        public = pick(row, ('schema_version', 'kind', 'public_url', 'source_commit', 'deployment_id', 'publisher',
                           'publisher_version', 'verified_at', 'published_at', 'publication_time_basis', 'artifact_sha256'))
        public['ledger_sha256'] = pick(row['ledger_sha256'], ('forecast_ledger.jsonl', 'game_observations.jsonl', 'outcome_ledger.jsonl'))
        public['public_assets_sha256'] = {key: value for key, value in row['public_assets_sha256'].items() if key in allowed_paths}
        result.append(public)
    return result


def public_research():
    artifact = json.loads((ROOT / 'reset_artifact.json').read_text())
    report = json.loads((ROOT / 'reset_exploratory_2025.json').read_text())
    state = artifact['initial_state']
    if (artifact['status'] != 'experimental_shadow_initialization_only' or artifact['promotion'] != 'none'
            or state['processed_through_date'] is not None or any(team['games'] for team in state['teams'].values())
            or report['status'] != 'already_used_2025_development_not_untouched_test'):
        raise ValueError('Experimental research changed scope; review before publication')
    year = report['years']['2025']
    comparison = year['comparisons']['vs_preseason']['blocks']['14']
    return {
        'status': artifact['status'], 'promotion': artifact['promotion'],
        'evaluation_scope': 'reused_development_data_not_untouched_test', 'development_seasons': [2023, 2024, 2025],
        'model_version': artifact['model_version'], 'model': public_model(artifact['model']),
        'initialization': {'processed_through_date': None, 'observed_games': 0, 'live_state_verified': False},
        'exploratory_2025': {'model': score(year['metrics']['reset']), 'preseason_comparator': score(year['metrics']['preseason']),
                             'paired_14day_log_loss_difference_95': comparison['intervals_95']['log_loss_difference_vs_baseline'],
                             'n_blocks': comparison['n_blocks']},
        'source_sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                          for name in ('reset_artifact.json', 'reset_exploratory_2025.json')},
    }


def build(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    # Only a fresh directory is accepted so a forgotten Function cannot become billable.
    if any(output.iterdir()):
        raise ValueError('Static export requires an empty output directory.')
    validate_inputs(ROOT)
    for name in ('index.html', 'styles.css', 'app.mjs', 'static_schedule.mjs', 'public_contract.mjs', 'evidence_identity.mjs'):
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
    html = html.replace('href="/api/forecasts"', 'href="/api/forecasts.json"')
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
        'diagnostics': public_diagnostics(read('robustness_metrics.json')),
        'preseason_artifact_sha256': hashlib.sha256((ROOT / 'preseason_artifact.json').read_bytes()).hexdigest(),
        'forecast_archive': public_forecasts(),
        'publication_receipts': public_receipts(),
        'experimental_research': public_research(),
    }
    assert evidence['preseason_artifact']['input_season'] == 2026
    assert evidence['preseason_artifact']['target_season'] == 2027
    assert evidence['preseason_artifact']['projection_status'] == 'preseason_prior'
    def write(name, data):
        (api / name).write_text(json.dumps(data, separators=(',', ':'), allow_nan=False))
    write('model.json', evidence)
    evidence_hash = hashlib.sha256((api / 'model.json').read_bytes()).hexdigest()
    (output / 'evidence_identity.mjs').write_text(f"export const evidenceSha256='{evidence_hash}';\n")
    write('forecasts.json', evidence['forecast_archive'])
    write('publications.json', evidence['publication_receipts'])
    write('reset-research.json', evidence['experimental_research'])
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
