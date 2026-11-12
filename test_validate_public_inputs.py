import copy
import json
from pathlib import Path
import unittest
from validate_public_inputs import validate_artifact, validate_metrics, validate_inputs

ROOT = Path(__file__).resolve().parent
read = lambda name: json.loads((ROOT / name).read_text())


class InputMathTests(unittest.TestCase):
    def test_unchanged_frozen_evidence_reproduces(self):
        validate_inputs(ROOT)

    def test_independent_probability_and_parameter_mutations_fail(self):
        for name in ('model_artifact.json', 'preseason_artifact.json'):
            original = read(name)
            for mutate in (lambda d: d['preseason_matchups'][0].update(home_win_probability=.99),
                           lambda d: d['model'].update(intercept=d['model']['intercept'] + .1),
                           lambda d: d['model']['coefficients'].pop()):
                broken = copy.deepcopy(original); mutate(broken)
                with self.assertRaises(ValueError):
                    validate_artifact(broken)

    def test_reported_metric_mutations_fail(self):
        rows = read('holdout_predictions.json')
        for key in ('log_loss', 'brier', 'accuracy', 'roc_auc', 'ece'):
            metrics = read('model_metrics.json'); metrics['holdout'][key] += .01
            with self.assertRaises(ValueError):
                validate_metrics(metrics, rows)


if __name__ == '__main__':
    unittest.main()
