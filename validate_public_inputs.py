"""Recompute exported inference and scores without fitting models or adding dependencies."""
import hashlib
import json
import math
from pathlib import Path
from frozen_documents import read_frozen_bytes


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def same(actual, expected, label):
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            raise ValueError(f'Invalid {label}')
        for key, value in expected.items():
            same(actual.get(key), value, f'{label}.{key}')
    elif isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            raise ValueError(f'Invalid {label} dimensions')
        for left, right in zip(actual, expected):
            same(left, right, label)
    elif number(expected):
        if not number(actual) or abs(actual - expected) > 1e-10:
            raise ValueError(f'Inconsistent {label}')
    elif actual != expected:
        raise ValueError(f'Inconsistent {label}')


def validate_model(model):
    names = model.get('feature_names', [])
    coefficients = model.get('coefficients', [])
    clip = model.get('probability_clip', [])
    if (model.get('type') != 'logistic' or not names or len(set(names)) != len(names)
            or any(not isinstance(name, str) or not name for name in names)
            or len(coefficients) != len(names) or not all(number(x) for x in coefficients)
            or not number(model.get('intercept')) or len(clip) != 2
            or not all(number(x) for x in clip) or not 0 < clip[0] < clip[1] < 1):
        raise ValueError('Invalid model parameters')


def infer(model, vector):
    if len(vector) != len(model['coefficients']) or not all(number(x) for x in vector):
        raise ValueError('Invalid model feature vector')
    z = model['intercept'] + sum(a * b for a, b in zip(model['coefficients'], vector))
    p = 1 / (1 + math.exp(-z)) if z >= 0 else math.exp(z) / (1 + math.exp(z))
    return max(model['probability_clip'][0], min(model['probability_clip'][1], p))


def validate_artifact(artifact):
    model = artifact['model']; validate_model(model)
    pairs = set()
    for row in artifact['preseason_matchups']:
        pair = row['home_team_id'], row['away_team_id']
        if pair in pairs or pair[0] == pair[1]:
            raise ValueError('Invalid matchup identity')
        pairs.add(pair)
        same(row['home_win_probability'], infer(model, row['features']), 'matchup probability')
    if len(pairs) != 870:
        raise ValueError('Incomplete matchup table')


def scores(rows, probabilities):
    y = [row['home_win'] for row in rows]
    if not rows or any(type(value) is not int or value not in (0, 1) for value in y):
        raise ValueError('Invalid evaluation outcomes')
    if len(probabilities) != len(y) or any(not number(p) or not 0 < p < 1 for p in probabilities):
        raise ValueError('Invalid evaluation probabilities')
    n = len(y); confusion = [[0, 0], [0, 0]]; bins = []
    for observed, p in zip(y, probabilities):
        confusion[observed][int(p >= .5)] += 1
    for band in range(10):
        ids = [i for i, p in enumerate(probabilities) if min(int(p * 10), 9) == band]
        if ids:
            bins.append({'lower': band / 10, 'upper': band / 10 + .1, 'n': len(ids),
                         'mean_probability': sum(probabilities[i] for i in ids) / len(ids),
                         'observed_home_win_rate': sum(y[i] for i in ids) / len(ids)})
    ordered = sorted(zip(probabilities, y)); rank_sum = 0; i = 0
    while i < n:
        end = i + 1
        while end < n and ordered[end][0] == ordered[i][0]:
            end += 1
        rank_sum += sum(outcome for _, outcome in ordered[i:end]) * (i + 1 + end) / 2
        i = end
    positive = sum(y); negative = n - positive
    return {'n': n, 'accuracy': (confusion[0][0] + confusion[1][1]) / n,
            'log_loss': -sum(a * math.log(p) + (1 - a) * math.log1p(-p) for a, p in zip(y, probabilities)) / n,
            'brier': sum((a - p) ** 2 for a, p in zip(y, probabilities)) / n,
            'roc_auc': (rank_sum - positive * (positive + 1) / 2) / (positive * negative) if positive and negative else None,
            'confusion_matrix': confusion, 'calibration_bins': bins,
            'ece': sum(b['n'] * abs(b['mean_probability'] - b['observed_home_win_rate']) for b in bins) / n}


def validate_metrics(metrics, rows):
    model = metrics['evaluated_model']; validate_model(model)
    probabilities = []
    for row in rows:
        p = infer(model, [row[name] for name in model['feature_names']])
        same(row['home_win_probability'], p, 'evaluated probability')
        # Preserve the saved tie structure after checking exported inference parity.
        probabilities.append(row['home_win_probability'])
    same(metrics['holdout'], scores(rows, probabilities), 'held-out metrics')
    same(metrics['baselines']['home_frequency'], scores(rows, [row['baseline_home_probability'] for row in rows]), 'home baseline')
    if 'elo' in metrics['baselines']:
        # The frozen comparison in train_model.predict uses +35 home Elo and a 400-point scale.
        elo = [max(.01, min(.99, 1 / (1 + 10 ** (-(row['elo_difference'] + 35) / 400)))) for row in rows]
        same(metrics['baselines']['elo'], scores(rows, elo), 'Elo baseline')
    for month, summary in metrics.get('monthly', {}).items():
        ids = [i for i, row in enumerate(rows) if row['official_date'].startswith(month)]
        same(summary, scores([rows[i] for i in ids], [probabilities[i] for i in ids]), 'monthly metrics')


def validate_inputs(root):
    root = Path(root)
    read = lambda name: json.loads((root / name).read_text())
    for artifact, metrics, replay in [('model_artifact.json', 'model_metrics.json', 'holdout_predictions.json'),
                                      ('preseason_artifact.json', 'preseason_metrics.json', 'preseason_holdout_predictions.json')]:
        validate_artifact(read(artifact))
        validate_metrics(read(metrics), read(replay))
    anchor = read('robustness_metrics.json')['preserved_artifact_hashes']
    for name in ('MODEL_PLAN.md', 'MODEL_PRESEASON_PLAN.md', 'model_selection.json', 'preseason_selection.json',
                 'model_metrics.json', 'preseason_metrics.json', 'model_artifact.json', 'preseason_artifact.json',
                 'holdout_predictions.csv', 'holdout_predictions.json', 'preseason_holdout_predictions.json'):
        if hashlib.sha256(read_frozen_bytes(root / name, root=root)).hexdigest() != anchor.get(name):
            raise ValueError(f'Frozen original evidence changed: {name}')
