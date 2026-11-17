"""Export only public model evidence and static assets; never deploy server code."""
import argparse
import csv
import io
import json
from pathlib import Path
import shutil
import subprocess
import hashlib
import re
from datetime import datetime, timezone
from validate_public_inputs import validate_inputs, number

ROOT = Path(__file__).resolve().parent
ATTRIBUTION = ('The information used here was obtained free of charge from and is copyrighted by Retrosheet. '
               'Interested parties may contact Retrosheet at "www.retrosheet.org".')


def pick(data, keys):
    return {key: data[key] for key in keys if key in data}


def public_model(data):
    return pick(data, ('type', 'feature_names', 'probability_clip', 'coefficients', 'intercept'))


def public_team_context(artifact):
    path=ROOT/'data/preseason_team_totals.csv'
    if not path.is_file():return None  # Source-only previews have no private inputs to explain.
    body=path.read_bytes()
    if hashlib.sha256(body).hexdigest()!=artifact['totals_sha256']:
        raise ValueError('Matchup explanation inputs differ from the frozen model')
    teams={}
    for row in csv.DictReader(io.StringIO(body.decode())):
        if int(row['season'])!=artifact['input_season']:
            continue
        games=int(row['games_played']);runs=int(row['runs_scored']);allowed=int(row['runs_allowed'])
        if games<=0 or row['team_id'] in teams:
            raise ValueError('Invalid matchup context team totals')
        teams[row['team_id']]=dict(games=games,
            adjusted_win_rate=(int(row['wins'])+.5*int(row['ties'])+15)/(games+30),
            adjusted_run_difference=(runs-allowed)/(games+30),
            runs_scored_per_game=runs/games,runs_allowed_per_game=allowed/games)
    if set(teams)!={pair['home_team_id'] for pair in artifact['preseason_matchups']}:
        raise ValueError('Incomplete matchup context')
    return dict(input_season=artifact['input_season'],source_sha256=artifact['totals_sha256'],teams=teams)


def public_pitcher_research():
    data=json.loads((ROOT/'pitcher_research.json').read_bytes())
    if data['version']!='pitcher-workload-v1' or data['promotion']!='none' or data['scope']!='retrospective_conditional_starters_reused_development':
        raise ValueError('Unexpected pitcher research scope')
    result=pick(data,('version','scope','promotion'))
    result['seasons']={year:{**pick(row,('training_games','evaluated_games','prior_only_starters','possible_starters')),
        'models':{name:{'scores':pick(model['scores'],('n','accuracy','log_loss','brier')),
                        **pick(model,('paired_daily_log_loss_95','log_loss_difference'))}
                  for name,model in row['models'].items() if name in ('daily_baseline','starter','bullpen','starter_and_bullpen')}}
        for year,row in data['seasons'].items() if year in ('2023','2024','2025')}
    return result


def public_artifact(data):
    result = pick(data, ('schema_version', 'model_version', 'feature_names', 'data_through_date',
                         'trained_seasons', 'target_season', 'input_season', 'projection_status',
                         'source_fetched_at', 'source_sha256', 'totals_sha256', 'limitations', 'publication_status', 'source_usage'))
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
                     'api/replay-daily.json', 'api/replay-preseason.json', 'api/publications.json', 'api/reset-research.json',
                     'evidence_identity.mjs', 'api/t1-forecasts.json', 'api/publication-membership.json', 'api/prospective-evaluation.json',
                     'api/prospective-lock.json')}
    result = []
    for line in path.read_text().splitlines():
        row = json.loads(line)
        if row.get('kind') != 'verified_publication' or row.get('public_url') != 'https://mlbpredictions.happybuddha1008.workers.dev':
            raise ValueError('Unexpected publication receipt')
        public = pick(row, ('schema_version', 'kind', 'public_url', 'source_commit', 'deployment_id', 'publisher',
                           'publisher_version', 'verified_at', 'published_at', 'publication_time_basis', 'artifact_sha256',
                           'version_id', 'deployment_created_at', 'source_export_verified', 'deployment_metadata_verified',
                           'required_headers_verified'))
        public['ledger_sha256'] = pick(row['ledger_sha256'], ('forecast_ledger.jsonl', 'game_observations.jsonl', 'outcome_ledger.jsonl'))
        public['public_assets_sha256'] = {key: value for key, value in row['public_assets_sha256'].items() if key in allowed_paths}
        # Record-level membership is exported once, rather than repeated in every receipt.
        if row.get('shadow_identity'):
            public['shadow_identity'] = pick(row['shadow_identity'], ('artifact_sha256', 'ledger_sha256'))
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


def public_shadow():
    from capture_shadow import validate_shadow_archive
    from capture_forecasts import read_ledger
    proof = validate_shadow_archive(ROOT)
    rows = read_ledger(ROOT / 't1_forecast_ledger.jsonl', 'forecast')
    status = json.loads((ROOT / 't1_capture_status.json').read_text())
    if (proof['validated_forecasts'] != len(rows) or status['recorded_shadow_forecasts'] != len(rows)
            or status['artifact_sha256'] != proof['artifact_sha256']):
        raise ValueError('Shadow capture status does not match its validated archive')
    common = ('schema_version', 'kind', 'event_id', 'recorded_at', 'game_id', 'season', 'official_date', 'scheduled_start',
              'status', 'status_code', 'coded_game_state', 'abstract_game_state', 'state', 'home_team_id', 'away_team_id',
              'start_time_tbd', 'schedule_sha256', 'source_url', 'issued_at', 'forecast_type', 'home_win_probability',
              'artifact_sha256', 'artifact_git_commit', 'artifact_git_path', 'model_version', 'input_season', 'target_season',
              'input_cutoff_at', 'source_fetched_at')
    extra = ('intended_cutoff_at', 'early_lead_minutes', 'processed_through_date', 'state_sha256',
             'witness_ledger_sha256', 'publication_verified')
    public = []
    for row in rows:
        record = pick(row, common + extra)
        record['witness_count'] = len(row['witness_ids'])
        record['paired_p0'] = pick(row['paired_p0'], common + ('input_snapshot_sha256',))
        public.append(record)
    return {'schema_version': 1, 'forecast_type': 'experimental_shadow_t1', 'promotion': 'none',
            'artifact_sha256': proof['artifact_sha256'],
            'ledger_sha256': hashlib.sha256((ROOT / 't1_forecast_ledger.jsonl').read_bytes()).hexdigest(),
            'capture_status': pick(status, ('schema_version', 'status', 'reason', 'checked_at', 'attempted_date',
                                           'capture_mode', 'model_version', 'artifact_sha256', 'processed_through_date',
                                           'recorded_shadow_forecasts', 'publication_verified')),
            'forecasts': public}


def public_evaluation():
    report = json.loads((ROOT / 'prospective_evaluation.json').read_text())
    for name in ('forecast_ledger.jsonl', 't1_forecast_ledger.jsonl', 'game_observations.jsonl', 'outcome_ledger.jsonl',
                 'publication_receipts.jsonl', 'preseason_artifact.json', 'reset_artifact.json'):
        if report['input_sha256'][name] != hashlib.sha256((ROOT / name).read_bytes()).hexdigest():
            raise ValueError('Prospective evaluation is stale; rerun read-only evaluation before export')
    return pick(report, ('schema_version', 'evaluated_as_of', 'status', 'coverage_scope', 'covered_dates',
                         'complete_result_dates', 'full_season_coverage', 'unobserved_dates', 'primary_endpoint',
                         'archive', 'unknown_eligibility_game_ids', 'observed_cohort', 'known_eligible_cohort',
                         'cutoff_passed_coverage', 'completed_eligible_coverage', 'coverage_by', 'excluded_games',
                         'p0_available_completed_scores', 'matched_game_ids', 'paired_scores', 'rejected_forecasts',
                         'games', 'input_sha256', 'model_identities'))


def public_operations():
    from capture_forecasts import timestamp
    from operate import pending_intent
    workflow = ROOT / '.github/workflows/forecast.yml'
    configured = workflow.is_file() and '\n  schedule:\n' in workflow.read_text()
    result = {'schema_version': 1, 'schedule_configured': configured, 'activation': 'unverified',
              'capture_status': 'unavailable', 'last_attempt': None, 'continuous_service_guaranteed': False}
    journal = ROOT / 'operation_journal.jsonl'
    status_path = ROOT / 'operation_status.json'
    if not journal.is_file():
        return result
    try:
        pending_intent(ROOT)  # Reuse the writer's journal identity and publication-order checks.
        rows = [json.loads(line) for line in journal.read_text().splitlines()]
        attempts = [row for row in rows if row['kind'] == 'capture_attempt']
        if not attempts and not status_path.exists():
            result['capture_status'] = 'no_attempt_recorded'
            return result
        status = json.loads(status_path.read_bytes())
        moment = timestamp(status['attempted_at'])
        if (not attempts or attempts[-1]['summary'] != status or status['schema_version'] != 1
                or status['mode'] != 'scheduled_attempt' or moment > datetime.now(timezone.utc)
                or not timestamp('2027-01-02T00:00:00Z') <= moment < timestamp('2027-10-05T00:00:00Z')
                or timestamp(attempts[-1]['recorded_at']) < moment
                or timestamp(attempts[-1]['recorded_at']) > datetime.now(timezone.utc)
                or status['operating_window'] != ['2027-01-02', '2027-10-04']
                or status['status'] not in ('observed', 'partial', 'checkpoint_only')
                or status['continuous_service_guaranteed'] is not False):
            raise ValueError('Operation evidence does not agree')
        result.update(capture_status='attempt_recorded', last_attempt={
            'attempted_at': status['attempted_at'], 'status': status['status']})
    except (ValueError, KeyError, TypeError, AttributeError, OSError):
        pass
    return result


def forecast_days(archive, memberships, receipts):
    rows = archive['forecasts'] + archive['observations'] + archive['outcomes']
    result = {}
    for day in sorted({row['official_date'] for row in rows}):
        games = {row['game_id'] for row in rows if row['official_date'] == day}
        subset = {key: [row for row in archive[key] if row['game_id'] in games]
                  for key in ('forecasts', 'observations', 'outcomes')}
        subset.update(pick(archive, ('schema_version', 'capture_mode', 'ledger_sha256')))
        ids = {row['event_id'] for row in subset['forecasts']}
        members = [row for row in memberships if row['forecast_event_id'] in ids]
        versions = {(row['source_commit'], row['deployment_id']) for row in members}
        result[day] = {'forecast_archive': subset, 'publication_membership': members,
                       'publication_receipts': [row for row in receipts if (row['source_commit'], row['deployment_id']) in versions]}
    return result


def recorded_archive(report, archive, shadow, memberships):
    """Expose the evaluator's eligible selection; never grade a replacement preview."""
    forecasts = {row['event_id']: row for row in archive['forecasts'] +
                 [row['paired_p0'] for row in shadow['forecasts']]}
    outcomes = {row['event_id']: row for row in archive['outcomes']}
    published = {row['forecast_event_id']: row for row in memberships if row['forecast_type'] == 'preseason_prior'}
    games = []
    for game in report['games']:
        selected = game['selected'].get('preseason_prior')
        forecast = forecasts.get(selected['event_id']) if selected else None
        outcome = outcomes.get(game['outcome_event_id'])
        if selected and forecast is None:
            raise ValueError('Archive selection is missing its original forecast')
        if selected:
            member = published.get(forecast['event_id'])
            if (selected['home_win_probability'] != forecast['home_win_probability'] or not member
                    or member['verified_at'] != selected['verified_at']
                    or member['artifact_sha256'] != forecast['artifact_sha256']
                    or str(forecast['game_id']) != str(game['game_id'])
                    or any(forecast[key] != game[key] for key in
                           ('official_date', 'scheduled_start', 'home_team_id', 'away_team_id'))):
                raise ValueError('Archive selection differs from its published forecast')
        if outcome and (str(outcome['game_id']) != str(game['game_id']) or any(outcome[key] != game[key] for key in
                       ('official_date', 'scheduled_start', 'home_team_id', 'away_team_id'))):
            raise ValueError('Archive outcome differs from the selected game')
        reason = game['exclusion_reason']
        status = 'excluded' if reason else 'unavailable' if not selected else 'pending'
        if selected and not reason and outcome is not None:
            probability = forecast['home_win_probability']
            if probability == .5:
                status, reason = 'excluded', 'no_favored_team'
            else:
                status = 'correct' if (probability > .5) == bool(outcome['home_win']) else 'incorrect'
        row = pick(game, ('official_date', 'scheduled_start', 'home_team_id', 'away_team_id', 'state', 'outcome_event_id'))
        row.update(game_id=int(game['game_id']), forecast_type='preseason_prior',
                   home_win_probability=forecast['home_win_probability'] if forecast else None,
                   forecast_event_id=selected['event_id'] if selected else None,
                   verified_at=selected['verified_at'] if selected else None,
                   issued_at=forecast['issued_at'] if forecast else None,
                   model_version=forecast['model_version'] if forecast else None,
                   home_score=outcome['home_score'] if outcome else None,
                   away_score=outcome['away_score'] if outcome else None,
                   score_status=status, reason=reason)
        games.append(row)
    return {'schema_version': 1, 'coverage_scope': report['coverage_scope'],
            'updated_at': report['evaluated_as_of'], 'games': games}


def public_run_distribution():
    data = json.loads((ROOT / 'run_distribution_artifact.json').read_bytes())
    from capture_forecasts import MLB_TEAM_IDS
    from daily_picks import settlement
    teams = set(MLB_TEAM_IDS.values())
    pairs = set()
    if data['schema_version'] != 1 or data['input_season'] != 2026 or data['target_season'] != 2027:
        raise ValueError('Unexpected run model scope')
    if (data['model_type'] not in ('unequal_score_poisson','unequal_score_negative_binomial')
            or not re.fullmatch(r'r[01]-(?:poisson|nb)-[a-f0-9]{12}-[a-f0-9]{12}', data['model_version'])
            or data['trained_seasons'] != list(range(2016,2026))):
        raise ValueError('Unexpected run model identity')
    for row in data['matchups']:
        pair = row['home_team_id'], row['away_team_id']
        if pair in pairs or pair[0] == pair[1] or any(team not in teams for team in pair):
            raise ValueError('Invalid run model matchup')
        pairs.add(pair)
        for name in ('margin', 'total'):
            settlement(row[name], 0)
        if not 0 <= row['tail_mass_bound'] <= 1e-12:
            raise ValueError('Unbounded score tail')
        if (any(not number(row[key]) or row[key] < 0 for key in ('expected_home_runs','expected_away_runs'))
                or not number(row['home_win_probability']) or not 0 <= row['home_win_probability'] <= 1):
            raise ValueError('Invalid score expectation')
    if len(pairs) != 870:
        raise ValueError('Incomplete run model')
    validation = data['validation']
    allowed_checks = {'joint_log_score_improvement','margin_rps_noninferiority','total_rps_noninferiority','market_calibration'} | {
        f'{year}_{market}_{check}' for year in (2023,2024) for market in ('margin','total') for check in ('dispersion','interval_coverage')}
    if (type(validation['offline_validation_passed']) is not bool or validation['value_picks_eligible'] is not False
            or validation['status'] != ('offline_checks_passed' if validation['offline_validation_passed'] else 'offline_validation_failed')
            or set(validation['checks']) != allowed_checks or any(type(value) is not bool for value in validation['checks'].values())
            or validation['offline_validation_passed'] != all(validation['checks'].values())
            or validation['failed_checks'] != [key for key,value in validation['checks'].items() if not value]
            or not number(validation['maximum_populated_bin_gap']) or not 0 <= validation['maximum_populated_bin_gap'] <= 1):
        raise ValueError('Invalid run model validation status')
    result = pick(data, ('schema_version', 'model_version', 'model_type', 'input_season', 'target_season', 'trained_seasons'))
    result['validation'] = pick(data['validation'], ('status', 'offline_validation_passed', 'value_picks_eligible',
                                                    'failed_checks', 'maximum_populated_bin_gap'))
    result['matchups'] = []
    for row in data['matchups']:
        public = pick(row, ('home_team_id', 'away_team_id', 'expected_home_runs', 'expected_away_runs',
                           'home_win_probability', 'tail_mass_bound'))
        public.update({key: pick(row[key], ('min', 'probabilities')) for key in ('margin', 'total')})
        result['matchups'].append(public)
    return result


def export_markets(api, write, runs, outcomes=()):
    from daily_picks import load_days, public_reason
    from paper_study import report
    from capture_forecasts import timestamp
    days = load_days(ROOT)
    status_path = ROOT / 'markets_status.json'
    status = json.loads(status_path.read_bytes()) if status_path.is_file() else {}
    state = status.get('status', 'not_started')
    if state not in ('not_started','unavailable','no_games','locked','saved'):
        raise ValueError('Invalid public market status')
    result = {'schema_version': 2, 'status': state,
              'reason': public_reason(status.get('reason')), 'checked_at': status.get('checked_at'),
              'bookmakers': ['DraftKings','FanDuel'],
              'run_model_passed': runs['validation']['offline_validation_passed'],
              'run_model_version': runs['model_version'],
              'refresh_schedule': '00:17, 06:17, 12:17 and 18:17 UTC; best effort', 'days': {}}
    study=report(ROOT, outcomes)
    result['paper_study'] = {key:value for key,value in study.items() if key!='decisions'}
    result['paper_study']['decisions']=[]
    for row in study['decisions']:
        public=pick(row,('game_id','official_date','scheduled_start','home_team_id','away_team_id','recorded_at',
                         'snapshot_id','selection_id','reason','settlement_status','net_units','settlement_basis'))
        public['selection']=pick(row['selection'],('bookmaker','side','decimal_price','quote_updated_at',
                                                   'model_win_probability','market_probability','expected_return')) if row['selection'] else None
        result['paper_study']['decisions'].append(public)
    if days:
        (api / 'picks-days').mkdir()
    receipts = [json.loads(line) for line in (ROOT / 'publication_receipts.jsonl').read_bytes().splitlines()]
    for day, snapshot in days.items():
        name = f'picks-days/{day}.json'
        write(name, snapshot)
        result['days'][day] = {'sha256': hashlib.sha256((api / name).read_bytes()).hexdigest(),
                              'issued_at': snapshot['issued_at'], 'first_start': snapshot['first_start']}
        verified = [row['verified_at'] for row in receipts if
                    row.get('public_url') == 'https://mlbpredictions.happybuddha1008.workers.dev' and
                    row.get('public_assets_sha256', {}).get('/api/' + name) == result['days'][day]['sha256'] and
                    timestamp(snapshot['issued_at']) <= timestamp(row['verified_at']) < timestamp(snapshot['first_start'])]
        result['days'][day]['verified_at'] = min(verified, key=timestamp) if verified else None
    write('markets.json', result)
    return hashlib.sha256((api / 'markets.json').read_bytes()).hexdigest()


def export_prospective_lock(api):
    path = ROOT / 'prospective_lock.json'
    if not path.exists():
        return
    from prospective_endpoint import validate_lock_content
    content = path.read_bytes()
    validate_lock_content(ROOT, content, datetime.now(timezone.utc).isoformat())
    # The receipt binds committed bytes, including original whitespace and newline.
    (api / 'prospective-lock.json').write_bytes(content)


def build(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    # Only a fresh directory is accepted so a forgotten Function cannot become billable.
    if any(output.iterdir()):
        raise ValueError('Static export requires an empty output directory.')
    validate_inputs(ROOT)
    for name in ('index.html', 'styles.css', 'app.mjs', 'static_schedule.mjs', 'public_contract.mjs', 'evidence_identity.mjs'):
        shutil.copyfile(ROOT / name, output / name)
    from capture_forecasts import MLB_TEAM_IDS
    for team_id in MLB_TEAM_IDS:
        logo = Path('assets/team-logos') / f'{team_id}.svg'
        if (ROOT / logo).is_file():
            (output / logo).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / logo, output / logo)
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
    export_prospective_lock(api)
    read = lambda name: json.loads((ROOT / name).read_text())
    evidence = {
        'artifact': public_artifact(read('model_artifact.json')),
        'metrics': public_metrics(read('model_metrics.json')),
        'preseason_artifact': public_artifact(read('preseason_artifact.json')),
        'preseason_team_context': public_team_context(read('preseason_artifact.json')),
        'preseason_metrics': public_metrics(read('preseason_metrics.json')),
        'diagnostics': public_diagnostics(read('robustness_metrics.json')),
        'preseason_artifact_sha256': hashlib.sha256((ROOT / 'preseason_artifact.json').read_bytes()).hexdigest(),
        'forecast_archive': public_forecasts(),
        'publication_receipts': public_receipts(),
        'experimental_research': public_research(),
        'pitcher_research': public_pitcher_research(),
        't1_forecast_archive': public_shadow(),
        'prospective_evaluation': public_evaluation(),
        'operations': public_operations(),
    }
    from publication_membership import verified_membership
    evidence['publication_membership'] = verified_membership(ROOT)
    assert evidence['preseason_artifact']['input_season'] == 2026
    assert evidence['preseason_artifact']['target_season'] == 2027
    assert evidence['preseason_artifact']['projection_status'] == 'preseason_prior'
    def write(name, data):
        (api / name).write_text(json.dumps(data, separators=(',', ':'), allow_nan=False))
    runs = public_run_distribution()
    write('run-distribution.json', runs)
    evidence['run_distribution_sha256'] = hashlib.sha256((api / 'run-distribution.json').read_bytes()).hexdigest()
    evidence['markets_sha256'] = export_markets(api, write, runs, evidence['forecast_archive']['outcomes'])
    write('recorded-archive.json', recorded_archive(read('prospective_evaluation.json'), evidence['forecast_archive'],
                                                  evidence['t1_forecast_archive'], evidence['publication_membership']))
    evidence['recorded_archive_sha256'] = hashlib.sha256((api / 'recorded-archive.json').read_bytes()).hexdigest()
    write('forecasts.json', evidence['forecast_archive'])
    write('publications.json', evidence['publication_receipts'])
    write('reset-research.json', evidence['experimental_research'])
    write('t1-forecasts.json', evidence['t1_forecast_archive'])
    evidence['shadow_archive_sha256'] = hashlib.sha256((api / 't1-forecasts.json').read_bytes()).hexdigest()
    write('prospective-evaluation.json', evidence['prospective_evaluation'])
    write('publication-membership.json', evidence['publication_membership'])
    days = forecast_days(evidence['forecast_archive'], evidence['publication_membership'], evidence['publication_receipts'])
    if days:
        (api / 'forecast-days').mkdir()
    evidence['archive_files'] = {}
    for day, data in days.items():
        write(f'forecast-days/{day}.json', data)
        evidence['archive_files'][day] = hashlib.sha256((api / f'forecast-days/{day}.json').read_bytes()).hexdigest()
    archive = evidence.pop('forecast_archive')
    published = {row['forecast_event_id'] for row in evidence.pop('publication_membership')}
    evidence['archive_summary'] = {'schema_version': 1, 'capture_mode': archive['capture_mode'], 'ledger_sha256': archive['ledger_sha256'],
        'forecast_records': len(archive['forecasts']), 'recorded_games': len({row['game_id'] for row in archive['forecasts']}),
        'recorded_dates': sorted({row['official_date'] for row in archive['forecasts']}),
        'published_forecast_records': sum(row['event_id'] in published for row in archive['forecasts'])}
    shadow = evidence.pop('t1_forecast_archive')
    evidence['shadow_summary'] = {**pick(shadow, ('schema_version', 'forecast_type', 'promotion', 'artifact_sha256', 'ledger_sha256', 'capture_status')),
                                   'recorded_forecasts': len(shadow['forecasts'])}
    evidence.pop('publication_receipts')
    evidence['prospective_evaluation'] = pick(evidence['prospective_evaluation'],
        ('schema_version', 'evaluated_as_of', 'status', 'coverage_scope', 'covered_dates', 'full_season_coverage',
         'primary_endpoint', 'archive', 'unknown_eligibility_game_ids', 'completed_eligible_coverage', 'paired_scores',
         'observed_cohort', 'cutoff_passed_coverage'))
    write('model.json', evidence)
    if (api / 'model.json').stat().st_size > 512_000:
        raise ValueError('Homepage evidence exceeded its bounded loading budget')
    for file in api.rglob('*.json'):
        if file.stat().st_size > 20_000_000:
            raise ValueError('Static JSON exceeds the safe asset-size budget; preserve history and partition the archive')
    evidence_hash = hashlib.sha256((api / 'model.json').read_bytes()).hexdigest()
    (output / 'evidence_identity.mjs').write_text(f"export const evidenceSha256='{evidence_hash}';\n")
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
