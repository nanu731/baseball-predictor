"""R1 likelihood, dispersion, chronology and joint-PMF checks; synthetic only."""
import unittest
import json
from pathlib import Path
import tempfile
from unittest.mock import patch

import numpy as np
from scipy.stats import nbinom

import run_distribution as r0
import run_distribution_nb as r1


class NegativeBinomialTests(unittest.TestCase):
    def inputs(self, n=40):
        rng = np.random.default_rng(23)
        x = rng.normal(0, .15, (n, 2, 4))
        x[:, :, 0] = 1
        x[:, 0, 1], x[:, 1, 1] = 1, 0
        offset = np.full(n, np.log(4.2))
        y = np.array([[i % 8, (i+3) % 8] for i in range(n)])
        return x, offset, y

    def test_joint_gradient_including_dispersion_matches_finite_difference(self):
        x, offset, y = self.inputs()
        for alpha in (.04, .3, 1.2):
            theta = np.array([.04, -.07, .7, .4, np.log(alpha)])
            value, derivative = r1.objective(theta, x, offset, y)
            step = 1e-5
            numeric = np.array([(r1.objective(theta + np.eye(5)[j]*step, x, offset, y)[0] -
                                 r1.objective(theta - np.eye(5)[j]*step, x, offset, y)[0])/(2*step) for j in range(5)])
            self.assertTrue(np.isfinite(value))
            np.testing.assert_allclose(derivative, numeric, atol=2e-7, rtol=1e-5)

    def test_nb_parameterization_and_conditional_joint(self):
        means = np.array([[4.3, 3.8]])
        alpha = .35
        _, shape, p = r1.parameters(means, alpha)
        actual_mean, variance = nbinom.stats(shape, p, moments='mv')
        np.testing.assert_allclose(actual_mean, means, atol=1e-12)
        np.testing.assert_allclose(variance, means + alpha*means**2, atol=1e-12)
        d = r1.score_distribution(*means[0], alpha)
        k = np.arange(600)
        joint = nbinom.pmf(k, shape, p[0,0])[:,None]*nbinom.pmf(k, shape, p[0,1])[None,:]
        norm = joint.sum()-np.trace(joint)
        np.fill_diagonal(joint,0)
        joint /= joint.sum()
        h,a = np.indices(joint.shape)
        expected_norm = r1.normalizer(means, alpha)[0][0]
        self.assertAlmostEqual(norm, expected_norm, places=12)
        self.assertAlmostEqual(d['expected_home_runs'], float((h*joint).sum()), places=10)
        self.assertAlmostEqual(d['expected_away_runs'], float((a*joint).sum()), places=10)
        self.assertAlmostEqual(d['home_win_probability'], float(joint[h>a].sum()), places=12)
        self.assertEqual(d['dispersion_alpha'], alpha)
        self.assertEqual(d['margin']['probabilities'][-d['margin']['min']], 0)
        self.assertLessEqual(d['tail_mass_bound'],1e-12)
        for kind in ('margin','total'):
            self.assertAlmostEqual(sum(d[kind]['probabilities']),1,places=12)

    def test_poisson_limit_and_more_dispersed_tail(self):
        original = r0.score_distribution(4.5,4)
        self.assertEqual(r1.score_distribution(4.5,4,0), original)
        close = r1.score_distribution(4.5,4,1e-6)
        self.assertAlmostEqual(close['home_win_probability'],original['home_win_probability'],places=5)
        self.assertAlmostEqual(close['expected_home_runs'],original['expected_home_runs'],places=5)
        dispersed = r1.score_distribution(4.5,4,.4)
        self.assertGreater(r0.market_probabilities(dispersed,'over',15)['win'],
                           r0.market_probabilities(original,'over',15)['win'])

    def test_pushes_signs_complements_and_support(self):
        d = r1.score_distribution(15,12,.7)
        self.assertGreater(len(d['total']['probabilities']),100)
        for line in (-1.5,-1,0,1,1.5,2.123,-1000,1000):
            h = r0.market_probabilities(d,'home_runline',line)
            a = r0.market_probabilities(d,'away_runline',-line)
            self.assertAlmostEqual(sum(h.values()),1)
            self.assertAlmostEqual(h['win'],a['loss'])
            self.assertAlmostEqual(h['push'],a['push'])
            if line != int(line): self.assertEqual(h['push'],0)
        over, under = r0.market_probabilities(d,'over',8), r0.market_probabilities(d,'under',8)
        self.assertAlmostEqual(over['win'],under['loss'])
        self.assertAlmostEqual(over['push'],d['total']['probabilities'][8])
        for alpha in (-.1,np.nan,np.inf):
            with self.assertRaises(ValueError): r1.score_distribution(4,3,alpha)
        with self.assertRaises(ValueError): r1.score_distribution(1e5,1e5,1)

    def test_training_only_dispersion_and_exported_coefficients(self):
        rng = np.random.default_rng(51)
        x, offset, _ = self.inputs(700)
        y = rng.negative_binomial(2.5,2.5/(2.5+4.2),size=(700,2))
        while (y[:,0]==y[:,1]).any():
            mask=y[:,0]==y[:,1]
            y[mask]=rng.negative_binomial(2.5,2.5/(2.5+4.2),size=(mask.sum(),2))
        fit = r1.fit_model(x[:600],offset[:600],y[:600],baseline=True)
        y[600:]=[100,101]
        repeated=r1.fit_model(x[:600],offset[:600],y[:600],baseline=True)
        self.assertEqual(fit,repeated)
        self.assertGreater(fit['dispersion_alpha'],0)
        self.assertLess(fit['dispersion_alpha'],5)
        rates=r0.rates_from_model(fit,x[600:],offset[600:])
        expected=np.array([[np.exp(offset[n+600]+sum(v*b for v,b in zip(side,fit['coefficients']))) for side in pair]
                           for n,pair in enumerate(x[600:])])
        np.testing.assert_allclose(rates,expected,atol=1e-12,rtol=0)
        d=r1.score_distribution(*rates[0],fit['dispersion_alpha'])
        self.assertEqual(d['dispersion_alpha'],fit['dispersion_alpha'])

    def test_nonconverged_fit_and_bad_pairs_refuse(self):
        x,offset,y=self.inputs()
        with patch('run_distribution_nb.minimize') as minimize:
            minimize.return_value.success=False
            minimize.return_value.message='synthetic failure'
            minimize.return_value.x=np.zeros(5)
            with self.assertRaisesRegex(ValueError,'fit failed'): r1.fit_model(x,offset,y)
        y[0]=[1,1]
        with self.assertRaisesRegex(ValueError,'paired fitting'): r1.fit_model(x,offset,y)

    def test_failed_checks_never_replace_alias_and_pass_preserves_exact_original(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            alias=root/'run_distribution_artifact.json'
            original=b'{"model_type": "unequal_score_poisson", "synthetic": true}\n'
            alias.write_bytes(original)
            artifact={'validation':{'offline_validation_passed':False},'model_type':'unequal_score_negative_binomial'}
            r1.publish_if_passed(artifact,original,root)
            self.assertEqual(alias.read_bytes(),original)
            self.assertFalse((root/'run_distribution_r0_artifact.json').exists())
            artifact['validation']['offline_validation_passed']=True
            r1.publish_if_passed(artifact,original,root)
            self.assertEqual((root/'run_distribution_r0_artifact.json').read_bytes(),original)
            self.assertEqual(json.loads(alias.read_bytes()),artifact)
            with self.assertRaisesRegex(ValueError,'alias changed'):
                r1.publish_if_passed(artifact,original,root)


if __name__=='__main__':
    unittest.main()
