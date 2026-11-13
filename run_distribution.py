"""Separate R0 conditional score model; never modifies P0/T1 or their evaluation."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd
import scipy
from scipy.optimize import minimize
from scipy.special import gammaln, i0e, i1e
from scipy.stats import poisson

from fetch_data import KNOWN_TEAM_IDS
from frozen_documents import read_frozen_bytes
from train_model import load_data, validate_data
from train_preseason import load_totals, validate_totals

ROOT = Path(__file__).resolve().parent
PLAN = ROOT / 'RUN_DISTRIBUTION_PLAN.md'
TAIL = 1e-12
DRAWS = 10000
SEED = 20261113
NAMES = ['intercept', 'home', 'log_prior_offense_ratio', 'log_opponent_defense_ratio']
LINES = [('home_runline', float(x)) for x in np.arange(-3.5, 4, .5)] + [
    ('over', float(x)) for x in np.arange(5, 13.5, .5)]
SCORES = ['joint_nll', 'margin_nll', 'total_nll', 'margin_rps', 'total_rps']


def sha(path):
    return hashlib.sha256(read_frozen_bytes(path, root=ROOT)).hexdigest()


def write(name, value):
    path = ROOT / name
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, allow_nan=False, separators=(',', ':')) + '\n')
    temporary.replace(path)


def prior_inputs(totals):
    validate_totals(totals)
    if not totals.team_id.isin(KNOWN_TEAM_IDS).all():
        raise ValueError('Unknown franchise in prior totals')
    result = {}
    for year, group in totals.groupby('season'):
        league = float(group.runs_scored.sum() / group.games_played.sum())
        if not np.isfinite(league) or league <= 0:
            raise ValueError('Prior league run rate must be positive')
        for row in group.itertuples():
            offense = (row.runs_scored + 30 * league) / (row.games_played + 30)
            defense = (row.runs_allowed + 30 * league) / (row.games_played + 30)
            result[(int(year) + 1, row.team_id)] = (np.log(league), np.log(offense / league), np.log(defense / league))
    return result


def pair_design(priors, season, home, away):
    if home == away:
        raise ValueError('Identical opponents')
    try:
        h, a = priors[(season, home)], priors[(season, away)]
    except KeyError as error:
        raise ValueError('Missing previous-season team input') from error
    if h[0] != a[0]:
        raise ValueError('Prior league mismatch')
    return np.array([[1, 1, h[1], a[2]], [1, 0, a[1], h[2]]]), h[0]


def build_design(games, totals):
    validate_data(games)
    priors = prior_inputs(totals)
    frame = games.sort_values(['official_date', 'game_id']).reset_index(drop=True).copy()
    inputs = [pair_design(priors, int(g.season), g.home_team_id, g.away_team_id) for g in frame.itertuples()]
    return frame, np.stack([x[0] for x in inputs]), np.array([x[1] for x in inputs])


def normalization(rates):
    rates = np.asarray(rates, dtype=float)
    if rates.shape[-1] != 2 or not np.isfinite(rates).all() or (rates <= 0).any():
        raise ValueError('Expected two finite positive Poisson rates')
    z = 2 * np.sqrt(rates[..., 0] * rates[..., 1])
    log_tie = -rates.sum(axis=-1) + z + np.log(i0e(z))
    normalizer = -np.expm1(log_tie)
    if not np.isfinite(normalizer).all() or (normalizer <= 0).any():
        raise ValueError('Unequal-score normalization failed')
    tied_mean = z / 2 * i1e(z) / i0e(z)
    return normalizer, np.exp(log_tie), tied_mean


def rates_from_model(model, design, offsets):
    beta = np.asarray(model['coefficients'], dtype=float)
    if beta.shape != (len(model['feature_names']),) or not np.isfinite(beta).all() or len(beta) not in (2, 4):
        raise ValueError('Invalid R0 coefficients')
    if model['feature_names'] != NAMES[:len(beta)]:
        raise ValueError('R0 feature order mismatch')
    rates = np.exp(np.asarray(offsets)[..., None] + np.asarray(design)[..., :len(beta)] @ beta)
    normalization(rates)
    return rates


def objective(beta, design, offsets, outcomes):
    eta = offsets[:, None] + design @ beta
    rates = np.exp(eta)
    norm, tie, tied_mean = normalization(rates)
    nll = (rates - outcomes * eta + gammaln(outcomes + 1)).sum(axis=1) + np.log(norm)
    derivative = rates - outcomes + (tie / norm)[:, None] * (rates - tied_mean[:, None])
    gradient = np.einsum('nsp,ns->p', design, derivative) / len(outcomes)
    return float(nll.mean()), gradient


def fit_model(design, offsets, outcomes, *, baseline=False):
    design, offsets, outcomes = map(np.asarray, (design, offsets, outcomes))
    if (design.ndim != 3 or design.shape[1:] != (2, 4) or offsets.shape != (len(design),)
            or outcomes.shape != (len(design), 2) or not len(design)
            or not np.isfinite(design).all() or not np.isfinite(offsets).all()
            or not np.isfinite(outcomes).all() or (outcomes < 0).any()
            or (outcomes % 1 != 0).any() or (outcomes[:, 0] == outcomes[:, 1]).any()):
        raise ValueError('Invalid paired fitting inputs')
    width = 2 if baseline else 4
    result = minimize(objective, np.zeros(width), args=(design[:, :, :width], offsets, outcomes),
        jac=True, method='L-BFGS-B', bounds=[(-5, 5)] * width,
        options={'maxiter': 2000, 'ftol': 1e-12, 'gtol': 1e-7})
    if not result.success or not np.isfinite(result.fun) or not np.isfinite(result.x).all() or (np.abs(result.x) >= 5 - 1e-6).any():
        raise ValueError(f'R0 fit failed: {result.message}; coefficients={result.x.tolist()}')
    return {'feature_names': NAMES[:width], 'coefficients': result.x.tolist(),
            'optimizer': {'success': bool(result.success), 'message': str(result.message),
                          'iterations': int(result.nit), 'mean_nll': float(result.fun),
                          'gradient_max_abs': float(np.max(np.abs(result.jac)))}}


def score_distribution(lambda_home, lambda_away):
    rates = np.array([lambda_home, lambda_away], dtype=float)
    norm, _, _ = normalization(rates)
    if max(rates) > 1000:
        raise ValueError('Rates exceed supported numerical score-grid budget')
    size = max(12, int(np.ceil(max(rates))))
    while True:
        tail = float(poisson.sf(size, rates).sum() / norm)
        if tail <= TAIL:
            break
        size += 8
    scores = np.arange(size + 1)
    joint = np.outer(poisson.pmf(scores, rates[0]), poisson.pmf(scores, rates[1]))
    np.fill_diagonal(joint, 0)
    joint /= joint.sum()
    home, away = np.indices(joint.shape)
    margin = np.bincount((home - away + size).ravel(), weights=joint.ravel(), minlength=2 * size + 1)
    total = np.bincount((home + away).ravel(), weights=joint.ravel(), minlength=2 * size + 1)
    return {'lambda_home': float(rates[0]), 'lambda_away': float(rates[1]),
            'expected_home_runs': float((home * joint).sum()), 'expected_away_runs': float((away * joint).sum()),
            'home_win_probability': float(margin[size + 1:].sum()), 'tail_mass_bound': tail,
            'margin': {'min': -size, 'probabilities': margin.tolist()},
            'total': {'min': 0, 'probabilities': total.tolist()}}


def market_probabilities(distribution, market, line):
    if isinstance(line, (bool, str)) or not isinstance(line, (int, float, np.integer, np.floating)) or not np.isfinite(line):
        raise ValueError('Line must be finite numeric')
    if market not in ('home_runline', 'away_runline', 'over', 'under'):
        raise ValueError('Unsupported market')
    key = 'margin' if market.endswith('runline') else 'total'
    marginal = distribution[key]
    p = np.asarray(marginal['probabilities'], dtype=float)
    if (p.ndim != 1 or not len(p) or not np.isfinite(p).all() or (p < 0).any()
            or not np.isclose(p.sum(), 1, atol=1e-10, rtol=0)
            or type(marginal['min']) is not int):
        raise ValueError('Invalid normalized PMF')
    values = marginal['min'] + np.arange(len(p))
    # Away handicap is signed for the away team, not the home team.
    difference = values + line if market == 'home_runline' else -values + line if market == 'away_runline' else values - line
    if market == 'under':
        difference = -difference
    return {'win': float(p[difference > 0].sum()), 'push': float(p[difference == 0].sum()),
            'loss': float(p[difference < 0].sum())}


def marginal_scores(marginal, observed):
    p = np.asarray(marginal['probabilities'])
    values = marginal['min'] + np.arange(len(p))
    mean = float(p @ values)
    variance = float(p @ ((values - mean) ** 2))
    cdf = np.cumsum(p)
    location = int(observed - marginal['min'])
    if location < 0 or location >= len(p) or p[location] <= 0:
        raise ValueError('Observed score exceeds evaluated numerical support')
    lo, hi = np.searchsorted(cdf, [.05, .95])
    return {'nll': float(-np.log(p[location])), 'rps': float(np.sum((cdf - (observed <= values)) ** 2)),
            'mean': mean, 'variance': variance, 'standardized_squared_error': float((observed - mean) ** 2 / variance),
            'interval_90': [int(values[lo]), int(values[hi])], 'covered_90': bool(values[lo] <= observed <= values[hi])}


def evaluate_rows(frame, rates):
    rows, cache = [], {}
    for game, pair in zip(frame.itertuples(), rates):
        key = tuple(pair)
        if key not in cache:
            cache[key] = score_distribution(*pair)
        dist = cache[key]
        home, away = int(game.home_score), int(game.away_score)
        margin, total = home - away, home + away
        norm, _, _ = normalization(pair)
        row = {'game_id': str(game.game_id), 'season': int(game.season), 'official_date': game.official_date,
               'home_team_id': game.home_team_id, 'away_team_id': game.away_team_id,
               'home_score': home, 'away_score': away, 'lambda_home': float(pair[0]), 'lambda_away': float(pair[1]),
               'joint_nll': float(-poisson.logpmf([home, away], pair).sum() + np.log(norm)),
               'home_runs_absolute_error': abs(home - dist['expected_home_runs']),
               'away_runs_absolute_error': abs(away - dist['expected_away_runs']), 'markets': []}
        for kind, observed in [('margin', margin), ('total', total)]:
            for field, value in marginal_scores(dist[kind], observed).items():
                row[kind + '_' + field] = value
        for market, line in LINES:
            prob = market_probabilities(dist, market, line)
            signed = margin + line if market == 'home_runline' else total - line
            result = 'win' if signed > 0 else 'loss' if signed < 0 else 'push'
            row['markets'].append({'probabilities': [prob[k] for k in ('win', 'push', 'loss')],
                                   'outcome': ('win', 'push', 'loss').index(result)})
        rows.append(row)
    return rows


def summarize(rows):
    fields = SCORES + ['home_runs_absolute_error', 'away_runs_absolute_error',
        'margin_standardized_squared_error', 'total_standardized_squared_error', 'margin_covered_90', 'total_covered_90']
    summary = {'n': len(rows), **{field: float(np.mean([r[field] for r in rows])) for field in fields}, 'market_diagnostics': []}
    for i, (market, line) in enumerate(LINES):
        p = np.array([r['markets'][i]['probabilities'] for r in rows])
        y = np.array([r['markets'][i]['outcome'] for r in rows])
        observed = np.eye(3)[y]
        item = {'market': market, 'line': line, 'brier_three_class': float(((p - observed) ** 2).sum(axis=1).mean()),
                'observed_counts': {k: int((y == j).sum()) for j, k in enumerate(('win', 'push', 'loss'))}, 'calibration': []}
        for j, outcome in enumerate(('win', 'push', 'loss')):
            bins = np.minimum((p[:, j] * 10).astype(int), 9)
            for b in range(10):
                mask = bins == b
                n = int(mask.sum())
                item['calibration'].append({'outcome': outcome, 'lower': b / 10, 'n': n, 'sparse': n < 100,
                    'mean_probability': float(p[mask, j].mean()) if n else None,
                    'observed_frequency': float(observed[mask, j].mean()) if n else None,
                    'gap': float((observed[mask, j] - p[mask, j]).mean()) if n else None})
        summary['market_diagnostics'].append(item)
    return summary


def paired_intervals(rows, baseline, block_days):
    if [r['game_id'] for r in rows] != [r['game_id'] for r in baseline]:
        raise ValueError('Unmatched comparison rows')
    draws = np.zeros((DRAWS, 4))
    block_counts = {}
    for season in sorted({r['season'] for r in rows}):
        indices = [i for i, r in enumerate(rows) if r['season'] == season]
        dates = np.array([rows[i]['official_date'] for i in indices], dtype='datetime64[D]')
        ids = (dates - dates.min()).astype(int) // block_days
        n_blocks = int(ids.max()) + 1
        differences = np.array([[1] + [rows[i][k] - baseline[i][k] for k in ('joint_nll', 'margin_rps', 'total_rps')] for i in indices])
        sums = np.column_stack([np.bincount(ids, weights=differences[:, j], minlength=n_blocks) for j in range(4)])
        weights = np.random.default_rng(SEED + season).multinomial(n_blocks, np.full(n_blocks, 1 / n_blocks), size=DRAWS)
        draws += weights @ sums
        block_counts[str(season)] = {'calendar_blocks': n_blocks, 'occupied_blocks': int((sums[:, 0] > 0).sum())}
    valid = draws[:, 0] > 0
    return {'block_days': block_days, 'draws': DRAWS, 'seed_rule': '20261113 + season', 'blocks': block_counts,
            'valid_draw_fraction': float(valid.mean()), 'intervals_95': {key: np.quantile(draws[valid, j + 1] / draws[valid, 0], [.025, .975]).tolist()
            for j, key in enumerate(('joint_nll', 'margin_rps', 'total_rps'))}}


def validation_decision(folds, pooled, reference, intervals):
    checks = {'joint_log_score_improvement': intervals['14']['intervals_95']['joint_nll'][1] < 0,
              'margin_rps_noninferiority': pooled['margin_rps'] <= reference['margin_rps'],
              'total_rps_noninferiority': pooled['total_rps'] <= reference['total_rps']}
    for season in ('2023', '2024'):
        for kind in ('margin', 'total'):
            score = folds[season]['model']
            checks[f'{season}_{kind}_dispersion'] = .8 <= score[kind + '_standardized_squared_error'] <= 1.25
            checks[f'{season}_{kind}_interval_coverage'] = .85 <= score[kind + '_covered_90'] <= .95
    gaps = [abs(b['gap']) for market in pooled['market_diagnostics'] for b in market['calibration'] if b['n'] >= 100]
    checks['market_calibration'] = bool(gaps) and max(gaps) <= .05
    return {'status': 'offline_checks_passed' if all(checks.values()) else 'offline_validation_failed',
            'offline_validation_passed': all(checks.values()), 'value_picks_eligible': False,
            'checks': checks, 'failed_checks': [k for k, v in checks.items() if not v],
            'maximum_populated_bin_gap': max(gaps) if gaps else None,
            'reason': 'Research-only model; no validated live price/settlement/issuance evidence.'}


def preserve_hashes():
    files = ['data/games.csv', 'data/manifest.json', 'data/preseason_team_totals.csv', 'data/preseason_manifest.json',
             'MODEL_PLAN.md', 'MODEL_PRESEASON_PLAN.md', 'MODEL_RESET_PLAN.md', 'prospective_endpoint_policy.json',
             'model_artifact.json', 'preseason_artifact.json', 'reset_artifact.json', 'model_metrics.json',
             'preseason_metrics.json', 'model_selection.json', 'preseason_selection.json',
             'holdout_predictions.csv', 'holdout_predictions.json', 'preseason_holdout_predictions.json',
             'reset_development_predictions.json', 'reset_exploratory_predictions.json']
    return {name: sha(ROOT / name) for name in files}


def run():
    preserved = preserve_hashes()
    totals, manifest = load_totals()
    games = load_data(ROOT / 'data/games.csv')
    games = games[games.season >= 2016]
    frame, design, offsets = build_design(games, totals[totals.season <= 2024])
    outcomes = frame[['home_score', 'away_score']].to_numpy()
    provenance = {'plan_sha256': sha(PLAN), 'code_sha256': sha(__file__), 'requirements_sha256': sha(ROOT / 'requirements.txt'),
                  'games_sha256': sha(ROOT / 'data/games.csv'), 'totals_sha256': sha(ROOT / 'data/preseason_team_totals.csv'),
                  'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT).decode().strip(),
                  'plan_commit': subprocess.check_output(['git', 'log', '-1', '--format=%H', '--', PLAN.name], cwd=ROOT).decode().strip(),
                  'numpy_version': np.__version__, 'scipy_version': scipy.__version__, 'preserved_sha256': preserved}
    folds, replay, pooled_rows, pooled_baseline = {}, [], [], []
    for year in (2023, 2024, 2025):
        train, test = (frame.season < year).to_numpy(), (frame.season == year).to_numpy()
        print(f'Fitting {year}: {int(train.sum())} training games, {int(test.sum())} evaluation games', flush=True)
        model = fit_model(design[train], offsets[train], outcomes[train])
        reference = fit_model(design[train], offsets[train], outcomes[train], baseline=True)
        rows = evaluate_rows(frame[test], rates_from_model(model, design[test], offsets[test]))
        baseline = evaluate_rows(frame[test], rates_from_model(reference, design[test], offsets[test]))
        intervals = {str(days): paired_intervals(rows, baseline, days) for days in (7, 14)}
        monthly = {month: {'model': summarize([r for r in rows if r['official_date'].startswith(month)]),
                          'reference': summarize([r for r in baseline if r['official_date'].startswith(month)])}
                   for month in sorted({r['official_date'][:7] for r in rows})}
        folds[str(year)] = {'training_seasons': list(range(2016, year)), 'evaluation_season': year,
                           'label': 'reused_development' if year == 2025 else 'chronological_development',
                           'fitted_model': model, 'fitted_reference': reference,
                           'model': summarize(rows), 'reference': summarize(baseline), 'intervals': intervals, 'monthly': monthly}
        replay.extend({'game': {k: v for k, v in row.items() if k != 'markets'},
                       'reference': {k: base[k] for k in ['lambda_home', 'lambda_away'] + SCORES}}
                      for row, base in zip(rows, baseline))
        if year < 2025:
            pooled_rows.extend(rows)
            pooled_baseline.extend(baseline)
    pooled, reference = summarize(pooled_rows), summarize(pooled_baseline)
    intervals = {str(days): paired_intervals(pooled_rows, pooled_baseline, days) for days in (7, 14)}
    decision = validation_decision(folds, pooled, reference, intervals)
    print(json.dumps(decision), flush=True)
    deploy = fit_model(design, offsets, outcomes)
    priors = prior_inputs(totals[totals.season == 2026])
    matchups = []
    for home in sorted(KNOWN_TEAM_IDS):
        for away in sorted(KNOWN_TEAM_IDS - {home}):
            x, offset = pair_design(priors, 2027, home, away)
            pair = rates_from_model(deploy, x, offset)
            matchups.append({'home_team_id': home, 'away_team_id': away, **score_distribution(*pair)})
    artifact = {'schema_version': 1, 'model_version': 'r0-poisson-' + provenance['code_sha256'][:12] + '-' + provenance['totals_sha256'][:12],
                'model_type': 'unequal_score_poisson', 'input_season': 2026, 'target_season': 2027,
                'trained_seasons': list(range(2016, 2026)), 'model': deploy, 'provenance': provenance,
                'source_fetched_at': next(s['fetched_at'] for s in manifest['seasons'] if s['season'] == 2026),
                'validation': decision, 'matchups': matchups,
                'limitations': ['Fixed prior-season team run rates; no current form, starters, roster, lineup or weather inputs.',
                                'Conditional Poisson approximation; run dispersion, dependence and innings are not modeled mechanistically.',
                                '2023/2024 development and already-exposed 2025 confirmation; no fresh holdout or 2027 outcomes.',
                                'No historical bookmaker quotes or settlement archive; no ROI or live value-pick validation.']}
    metrics = {'schema_version': 1, 'analysis_type': 'separate_run_distribution_development', 'provenance': provenance,
               'folds': folds, 'pooled_2023_2024': {'model': pooled, 'reference': reference, 'intervals': intervals},
               'validation': decision}
    if preserve_hashes() != preserved:
        raise ValueError('Existing frozen evidence changed during R0 run')
    write('run_distribution_artifact.json', artifact)
    write('run_distribution_metrics.json', metrics)
    write('run_distribution_replay.json', {'schema_version': 1, 'provenance': provenance, 'rows': replay})
    report(metrics, artifact)


def report(metrics, artifact):
    lines = ['# R0 run-distribution evaluation', '', 'Separate prior-season research model. No historical betting-return or 2027 performance claim.', '',
             '| Season | Scope | Games | Joint log score R0 / reference | Margin RPS R0 / reference | Total RPS R0 / reference |',
             '|---|---|---:|---:|---:|---:|']
    for year, fold in metrics['folds'].items():
        a, b = fold['model'], fold['reference']
        lines.append(f"| {year} | {fold['label']} | {a['n']} | {a['joint_nll']:.6f} / {b['joint_nll']:.6f} | {a['margin_rps']:.6f} / {b['margin_rps']:.6f} | {a['total_rps']:.6f} / {b['total_rps']:.6f} |")
    validation = metrics['validation']
    lines += ['', f"Offline validation: **{validation['status']}**. Value picks eligible: **false**.", '',
              'Failed checks: ' + (', '.join(validation['failed_checks']) or 'none') + '.', '',
              '| Season | Margin residual ratio | Total residual ratio | Margin 90% coverage | Total 90% coverage |',
              '|---|---:|---:|---:|---:|']
    for year, fold in metrics['folds'].items():
        m = fold['model']
        lines.append(f"| {year} | {m['margin_standardized_squared_error']:.3f} | {m['total_standardized_squared_error']:.3f} | {m['margin_covered_90']:.3%} | {m['total_covered_90']:.3%} |")
    lines += ['', f"Largest populated diagnostic calibration-bin gap (2023/24): {validation['maximum_populated_bin_gap']:.3%}.", '',
              'Paired pooled 2023/24 model-minus-reference intervals:', '']
    for days, interval in metrics['pooled_2023_2024']['intervals'].items():
        lines.append(f"- {days}-day blocks: {json.dumps(interval['intervals_95'])}; valid draws {interval['valid_draw_fraction']:.1%}; blocks {json.dumps(interval['blocks'])}.")
    lines += ['', 'Lower log/ranked scores are better. Residual ratios compare squared errors with the conditional predicted variance.',
              'The diagnostic line grid is not a historical odds archive. Month-level results, all fixed-bin counts,',
              'market win/push/loss scores and fitted fold coefficients are retained in `run_distribution_metrics.json`.',
              'Per-game evaluations are in `run_distribution_replay.json`; deployment-refit probabilities are separate.', '',
              'The 870 exported 2027 matchup distributions use a separate refit through 2025 and actual 2026 aggregates.',
              'Both marginals come from the same unequal-score joint PMF. Each exported truncation bound is <=1e-12.',
              'No runtime/UI integration or primary P0/T1 change was made. Statistical failure is retained without retuning.', '',
              '## Limitations', '']
    lines += ['- ' + item for item in artifact['limitations']]
    lines += ['', 'Historical exclusions and date-only source availability differ from bookmaker settlement rules.',
              'A genuinely issued forecast also needs game/start identity, actual quote observation time, named book,',
              'line/price/rules, model version and verified publication. Missing inputs mean unavailable, not invented picks.', '',
              '## Reproduction', '', 'Run `python run_distribution.py` using the pinned project environment after its focused tests.',
              'The script records frozen plan, code, input and dependency hashes, optimizer results and preserved evidence.',
              f"Plan commit: `{metrics['provenance']['plan_commit']}`. Code SHA256: `{metrics['provenance']['code_sha256']}`.",
              f"Source commit: `{metrics['provenance']['source_commit']}`. No new dependency or data retrieval.", '']
    (ROOT / 'RUN_DISTRIBUTION_REPORT.md').write_text('\n'.join(lines))


if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    run()
