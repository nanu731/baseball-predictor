"""R1: one training-fitted NB dispersion; shared R0 features and fixed checks."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.optimize import minimize
from scipy.special import digamma, gammaln
from scipy.stats import nbinom

import run_distribution as r0

ROOT = r0.ROOT
PLAN = ROOT / 'RUN_DISTRIBUTION_R1_PLAN.md'
R0_FILES = ['run_distribution.py', 'test_run_distribution.py', 'RUN_DISTRIBUTION_PLAN.md',
            'RUN_DISTRIBUTION_REPORT.md', 'run_distribution_metrics.json', 'run_distribution_replay.json']
ALPHA_BOUNDS = (1e-4, 5.)


def parameters(rates, alpha):
    rates = np.asarray(rates, dtype=float)
    if (rates.ndim != 2 or rates.shape[1] != 2 or not np.isfinite(rates).all() or (rates <= 0).any()
            or not np.isfinite(alpha) or alpha <= 0):
        raise ValueError('Expected positive paired NB means and common dispersion')
    shape = 1 / alpha
    return rates, shape, shape / (shape + rates)


def support(rates, shape, probability):
    last = nbinom.isf(1e-14, shape, float(probability.min()))
    if not np.isfinite(last) or last > 4096:
        raise ValueError('NB score support exceeds numerical budget')
    return np.arange(max(12, int(last)) + 1)


def normalizer(rates, alpha):
    """Tie mass and its log-mean/log-alpha derivatives, summed before conditioning."""
    rates, shape, p = parameters(rates, alpha)
    k = support(rates, shape, p)
    logp, logq = np.log(p), np.log1p(-p)
    common = gammaln(k + shape) - gammaln(shape) - gammaln(k + 1)
    weights = np.exp(2 * common[None, :] + shape * logp.sum(axis=1)[:, None] + logq.sum(axis=1)[:, None] * k)
    tie, weighted_k = weights.sum(axis=1), weights @ k
    norm = 1 - tie
    tail = nbinom.sf(k[-1], shape, p)
    if (norm <= 0).any() or not np.isfinite(norm).all() or (tail.sum(axis=1) / norm > r0.TAIL / 2).any():
        raise ValueError('NB conditioning precision unavailable')
    d_eta = (weighted_k[:, None] - rates * tie[:, None]) / (1 + alpha * rates)
    weighted_psi = weights @ digamma(k + shape)
    d_alpha = -shape * (2 * weighted_psi - 2 * digamma(shape) * tie + logp.sum(axis=1) * tie
              + (rates / (shape + rates)).sum(axis=1) * tie - (1 / (shape + rates)).sum(axis=1) * weighted_k)
    return norm, d_eta, d_alpha


def objective(theta, design, offsets, outcomes):
    beta, alpha = theta[:-1], np.exp(theta[-1])
    rates = np.exp(offsets[:, None] + design @ beta)
    _, shape, p = parameters(rates, alpha)
    norm, d_tie_eta, d_tie_alpha = normalizer(rates, alpha)
    nll = -nbinom.logpmf(outcomes, shape, p).sum(axis=1) + np.log(norm)
    d_eta = (rates - outcomes) / (1 + alpha * rates) - d_tie_eta / norm[:, None]
    d_logalpha = shape * (digamma(outcomes + shape) - digamma(shape) + np.log(p)
                         + (rates - outcomes) / (shape + rates)).sum(axis=1) - d_tie_alpha / norm
    gradient = np.r_[np.einsum('nsp,ns->p', design, d_eta) / len(outcomes), d_logalpha.mean()]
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
    bounds = [(-5, 5)] * width + [tuple(np.log(ALPHA_BOUNDS))]
    result = minimize(objective, np.r_[np.zeros(width), np.log(.2)],
        args=(design[:, :, :width], offsets, outcomes), jac=True, method='L-BFGS-B', bounds=bounds,
        options={'maxiter': 2000, 'ftol': 1e-12, 'gtol': 1e-7})
    if (not result.success or not np.isfinite(result.fun) or not np.isfinite(result.x).all()
            or any(min(abs(v - lo), abs(v - hi)) < 1e-6 for v, (lo, hi) in zip(result.x, bounds))):
        raise ValueError(f'R1 fit failed: {result.message}; parameters={result.x.tolist()}')
    return {'feature_names': r0.NAMES[:width], 'coefficients': result.x[:-1].tolist(),
            'dispersion_alpha': float(np.exp(result.x[-1])),
            'optimizer': {'success': bool(result.success), 'message': str(result.message), 'iterations': int(result.nit),
                          'mean_nll': float(result.fun), 'gradient_max_abs': float(np.max(np.abs(result.jac)))}}


def score_distribution(mu_home, mu_away, alpha):
    if alpha == 0:
        return r0.score_distribution(mu_home, mu_away)
    rates, shape, p = parameters(np.array([[mu_home, mu_away]]), alpha)
    k = support(rates, shape, p)
    h_pmf, a_pmf = nbinom.pmf(k, shape, p[0, 0]), nbinom.pmf(k, shape, p[0, 1])
    tie = h_pmf @ a_pmf
    tails = nbinom.sf(k[-1], shape, p[0])
    norm_lower = 1 - tie - np.prod(tails)
    tail_bound = float(tails.sum() / norm_lower)
    if norm_lower <= 0 or not np.isfinite(tail_bound) or tail_bound > r0.TAIL:
        raise ValueError('NB exported conditional tail precision unavailable')
    joint = np.outer(h_pmf, a_pmf)
    np.fill_diagonal(joint, 0)
    joint /= joint.sum()
    home, away = np.indices(joint.shape)
    size = int(k[-1])
    margin = np.bincount((home - away + size).ravel(), weights=joint.ravel(), minlength=2*size+1)
    total = np.bincount((home + away).ravel(), weights=joint.ravel(), minlength=2*size+1)
    return {'lambda_home': float(mu_home), 'lambda_away': float(mu_away), 'dispersion_alpha': float(alpha),
            'expected_home_runs': float((home * joint).sum()), 'expected_away_runs': float((away * joint).sum()),
            'home_win_probability': float(margin[size+1:].sum()), 'tail_mass_bound': tail_bound,
            'margin': {'min': -size, 'probabilities': margin.tolist()},
            'total': {'min': 0, 'probabilities': total.tolist()}}


def evaluate_rows(frame, rates, alpha):
    rows, cache = [], {}
    shape = 1 / alpha
    norms, _, _ = normalizer(rates, alpha)
    for game, pair, norm in zip(frame.itertuples(), rates, norms):
        key = tuple(pair)
        if key not in cache:
            cache[key] = score_distribution(*pair, alpha)
        dist = cache[key]
        home, away = int(game.home_score), int(game.away_score)
        margin, total = home - away, home + away
        row = {'game_id': str(game.game_id), 'season': int(game.season), 'official_date': game.official_date,
               'home_team_id': game.home_team_id, 'away_team_id': game.away_team_id,
               'home_score': home, 'away_score': away, 'lambda_home': float(pair[0]), 'lambda_away': float(pair[1]),
               'dispersion_alpha': float(alpha),
               'joint_nll': float(-nbinom.logpmf([home, away], shape, shape/(shape+pair)).sum() + np.log(norm)),
               'home_runs_absolute_error': abs(home - dist['expected_home_runs']),
               'away_runs_absolute_error': abs(away - dist['expected_away_runs']), 'markets': []}
        for kind, observed in [('margin', margin), ('total', total)]:
            for field, value in r0.marginal_scores(dist[kind], observed).items():
                row[kind + '_' + field] = value
        for market, line in r0.LINES:
            prob = r0.market_probabilities(dist, market, line)
            signed = margin + line if market == 'home_runline' else total - line
            outcome = 0 if signed > 0 else 2 if signed < 0 else 1
            row['markets'].append({'probabilities': [prob[k] for k in ('win', 'push', 'loss')], 'outcome': outcome})
        rows.append(row)
    return rows


def preserved_hashes():
    return {**r0.preserve_hashes(), **{name: r0.sha(ROOT / name) for name in R0_FILES}}


def publish_if_passed(artifact, original_bytes, root=ROOT):
    if not artifact['validation']['offline_validation_passed']:
        return
    alias, archive = root / 'run_distribution_artifact.json', root / 'run_distribution_r0_artifact.json'
    if alias.read_bytes() != original_bytes:
        raise ValueError('Artifact alias changed before publication')
    if archive.exists() and archive.read_bytes() != original_bytes:
        raise ValueError('Existing R0 archive differs; refusing replacement')
    if json.loads(original_bytes)['model_type'] != 'unequal_score_poisson':
        raise ValueError('Expected original R0 artifact before first R1 publication')
    if not archive.exists():
        with archive.open('xb') as out:
            out.write(original_bytes)
    temporary = alias.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(artifact, allow_nan=False, separators=(',', ':')) + '\n')
    temporary.replace(alias)


def run():
    preserved = preserved_hashes()
    original_artifact = (ROOT / 'run_distribution_artifact.json').read_bytes()
    totals, manifest = r0.load_totals()
    games = r0.load_data(ROOT / 'data/games.csv')
    frame, design, offsets = r0.build_design(games[games.season >= 2016], totals[totals.season <= 2024])
    outcomes = frame[['home_score', 'away_score']].to_numpy()
    provenance = {'plan_sha256': r0.sha(PLAN), 'code_sha256': r0.sha(__file__), 'r0_code_sha256': r0.sha(r0.__file__),
                  'requirements_sha256': r0.sha(ROOT / 'requirements.txt'),
                  'games_sha256': r0.sha(ROOT / 'data/games.csv'), 'totals_sha256': r0.sha(ROOT / 'data/preseason_team_totals.csv'),
                  'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT).decode().strip(),
                  'plan_commit': subprocess.check_output(['git', 'log', '-1', '--format=%H', '--', PLAN.name], cwd=ROOT).decode().strip(),
                  'numpy_version': np.__version__, 'scipy_version': r0.scipy.__version__, 'preserved_sha256': preserved,
                  'original_alias_sha256': r0.hashlib.sha256(original_artifact).hexdigest()}
    folds, replay, pooled_rows, pooled_baseline = {}, [], [], []
    for year in (2023, 2024, 2025):
        train, test = (frame.season < year).to_numpy(), (frame.season == year).to_numpy()
        print(f'R1 fitting {year}: {int(train.sum())} training games, {int(test.sum())} reused evaluation games', flush=True)
        model = fit_model(design[train], offsets[train], outcomes[train])
        print(f'R1 {year} alpha={model["dispersion_alpha"]:.6f}', flush=True)
        reference = fit_model(design[train], offsets[train], outcomes[train], baseline=True)
        rows = evaluate_rows(frame[test], r0.rates_from_model(model, design[test], offsets[test]), model['dispersion_alpha'])
        baseline = evaluate_rows(frame[test], r0.rates_from_model(reference, design[test], offsets[test]), reference['dispersion_alpha'])
        folds[str(year)] = {'training_seasons': list(range(2016, year)), 'evaluation_season': year, 'label': 'reused_development',
                           'fitted_model': model, 'fitted_reference': reference,
                           'model': r0.summarize(rows), 'reference': r0.summarize(baseline),
                           'intervals': {str(days): r0.paired_intervals(rows, baseline, days) for days in (7,14)},
                           'monthly': {month: {'model': r0.summarize([r for r in rows if r['official_date'].startswith(month)]),
                                               'reference': r0.summarize([r for r in baseline if r['official_date'].startswith(month)])}
                                       for month in sorted({r['official_date'][:7] for r in rows})}}
        replay.extend({'game': {k:v for k,v in row.items() if k != 'markets'},
                       'reference': {k:base[k] for k in ['lambda_home','lambda_away','dispersion_alpha']+r0.SCORES}}
                       for row,base in zip(rows,baseline))
        if year < 2025:
            pooled_rows.extend(rows)
            pooled_baseline.extend(baseline)
    pooled, reference = r0.summarize(pooled_rows), r0.summarize(pooled_baseline)
    intervals = {str(days): r0.paired_intervals(pooled_rows, pooled_baseline, days) for days in (7,14)}
    decision = r0.validation_decision(folds, pooled, reference, intervals)
    decision['value_picks_eligible'] = decision['offline_validation_passed']
    decision['reason'] = ('Offline checks pass on reused development; experimental comparisons require fresh matched quotes and rules; selection rule unvalidated.'
                          if decision['offline_validation_passed'] else 'Failed offline guards: ' + ', '.join(decision['failed_checks']))
    print(json.dumps(decision), flush=True)
    deploy = fit_model(design, offsets, outcomes)
    priors = r0.prior_inputs(totals[totals.season == 2026])
    matchups = []
    for home in sorted(r0.KNOWN_TEAM_IDS):
        for away in sorted(r0.KNOWN_TEAM_IDS - {home}):
            x, offset = r0.pair_design(priors, 2027, home, away)
            pair = r0.rates_from_model(deploy, x, offset)
            matchups.append({'home_team_id': home, 'away_team_id': away, **score_distribution(*pair, deploy['dispersion_alpha'])})
    artifact = {'schema_version': 1, 'model_version': 'r1-nb-' + provenance['code_sha256'][:12] + '-' + provenance['totals_sha256'][:12],
                'model_type': 'unequal_score_negative_binomial', 'input_season': 2026, 'target_season': 2027,
                'trained_seasons': list(range(2016, 2026)), 'model': deploy, 'provenance': provenance,
                'source_fetched_at': next(s['fetched_at'] for s in manifest['seasons'] if s['season'] == 2026),
                'validation': decision, 'matchups': matchups,
                'limitations': ['Fixed prior-season inputs; no current form, starters, roster, lineup, venue or weather adjustment.',
                                'One common NB dispersion and unequal-score conditioning; no mechanistic innings or shared game-state process.',
                                'Family chosen after R0 failure; 2023/2024/2025 are reused development, not independent confirmation.',
                                'Positive model edge is an unvalidated selection rule; no historical ROI or demonstrated 2027 performance.']}
    metrics = {'schema_version': 1, 'analysis_type': 'r1_reused_development', 'provenance': provenance, 'folds': folds,
               'pooled_2023_2024': {'model': pooled, 'reference': reference, 'intervals': intervals}, 'validation': decision}
    if preserved_hashes() != preserved or (ROOT / 'run_distribution_artifact.json').read_bytes() != original_artifact:
        raise ValueError('Prior evidence changed during R1 run')
    r0.write('run_distribution_r1_artifact.json', artifact)
    r0.write('run_distribution_r1_metrics.json', metrics)
    r0.write('run_distribution_r1_replay.json', {'schema_version': 1, 'provenance': provenance, 'rows': replay})
    write_report(metrics, artifact)
    publish_if_passed(artifact, original_artifact)


def write_report(metrics, artifact):
    d = metrics['validation']
    lines = ['# R1 negative-binomial evaluation', '',
             'One common training-fitted dispersion parameter was added after the R0 Poisson failure.',
             'All evaluation seasons are reused development. No fresh holdout, historical ROI or demonstrated 2027 skill.', '',
             '| Season | Games | Alpha | Joint log score R1 / reference | Margin RPS R1 / reference | Total RPS R1 / reference |',
             '|---|---:|---:|---:|---:|---:|']
    for year, fold in metrics['folds'].items():
        a,b=fold['model'],fold['reference']
        lines.append(f"| {year} | {a['n']} | {fold['fitted_model']['dispersion_alpha']:.6f} | {a['joint_nll']:.6f} / {b['joint_nll']:.6f} | {a['margin_rps']:.6f} / {b['margin_rps']:.6f} | {a['total_rps']:.6f} / {b['total_rps']:.6f} |")
    lines += ['', f"Offline decision: **{d['status']}**. Failed checks: {', '.join(d['failed_checks']) or 'none'}.", '',
              '| Season | Margin residual ratio | Total residual ratio | Margin 90% coverage | Total 90% coverage |',
              '|---|---:|---:|---:|---:|']
    for year,fold in metrics['folds'].items():
        m=fold['model']
        lines.append(f"| {year} | {m['margin_standardized_squared_error']:.3f} | {m['total_standardized_squared_error']:.3f} | {m['margin_covered_90']:.3%} | {m['total_covered_90']:.3%} |")
    lines += ['', f"Maximum populated 2023/24 diagnostic calibration-bin gap: {d['maximum_populated_bin_gap']:.3%}.", '',
              'Pooled paired 14-day intervals for model-minus-reference:']
    for key,interval in metrics['pooled_2023_2024']['intervals']['14']['intervals_95'].items():
        lines.append(f'- {key}: [{interval[0]:.6f}, {interval[1]:.6f}].')
    lines += ['', 'The reference also fits dispersion using training data only; it omits team-strength features.',
              'Seven-day sensitivities, all fixed market bins, month-level scores and optimizer details are in',
              '`run_distribution_r1_metrics.json`. Per-game evaluated predictions are in `run_distribution_r1_replay.json`.', '',
              'The 870-matchup research artifact refits through 2025 and uses actual 2026 priors.',
              'Its conditional margin/total PMFs share one NB joint distribution and retain push mass.',
              'A passed offline check permits only experimental comparisons using genuine fresh matched quotes and rules;',
              'positive model edge remains an unvalidated selection rule. A failure leaves the production alias unchanged.', '',
              '## Limitations', '']
    lines += ['- ' + item for item in artifact['limitations']]
    lines += ['', '## Reproduction', '', 'Run `python run_distribution_nb.py` with the pinned project environment after focused tests.',
              'R0 outputs and all P0/T1 evidence remain preserved. No new dependencies, features or source retrieval.',
              f"Plan commit: `{metrics['provenance']['plan_commit']}`. Source commit: `{metrics['provenance']['source_commit']}`.",
              f"Code SHA256: `{metrics['provenance']['code_sha256']}`.", '']
    (ROOT / 'RUN_DISTRIBUTION_R1_REPORT.md').write_text('\n'.join(lines))


if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    run()
