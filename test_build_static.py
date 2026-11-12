"""Check the actual export and reject nested private provenance."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_static
import deploy_static
import deploy_app


class StaticExportTest(unittest.TestCase):
    def test_export_is_static_and_has_real_both_model_results(self):
        with tempfile.TemporaryDirectory() as folder:
            output = build_static.build(folder)
            names = {str(path.relative_to(output)) for path in output.rglob('*') if path.is_file()}
            self.assertEqual(names, {'index.html', 'styles.css', 'app.mjs', 'static_schedule.mjs', 'public_contract.mjs', 'evidence_identity.mjs',
                                    'api/model.json', 'api/forecasts.json', 'api/publications.json', 'api/reset-research.json', 'api/replay-daily.json', 'api/replay-preseason.json',
                                    '_headers', '404.html'})
            data = json.loads((output / 'api/model.json').read_text())
            self.assertNotIn('/Users/', json.dumps(data))
            self.assertEqual(len(data['forecast_archive']['forecasts']), 5)
            self.assertEqual(len(data['forecast_archive']['observations']), 8)
            self.assertEqual(data['forecast_archive']['capture_mode'], 'manual_selected_date')
            self.assertNotIn('team_state', data['artifact'])
            research=data['experimental_research']
            self.assertEqual(research['promotion'], 'none')
            self.assertNotIn('initial_state', research)
            self.assertNotIn('initialization_vectors', research)
            self.assertEqual(research['initialization']['observed_games'], 0)
            self.assertEqual(research['exploratory_2025']['model']['n'], 2426)
            self.assertNotIn('data_manifest', data['preseason_metrics'])
            self.assertEqual(data['preseason_artifact']['input_season'], 2026)
            self.assertEqual(len(data['preseason_artifact']['preseason_matchups']), 870)
            for row in data['preseason_artifact']['preseason_matchups']:
                self.assertEqual(set(row), {'home_team_id', 'away_team_id', 'home_win_probability'})
                self.assertTrue(0 <= row['home_win_probability'] <= 1)
            for track, key in [('daily', 'metrics'), ('preseason', 'preseason_metrics')]:
                rows = json.loads((output / f'api/replay-{track}.json').read_text())
                self.assertEqual(len(rows), data[key]['holdout']['n'])
                self.assertTrue(all(row['season'] == 2025 for row in rows))
                self.assertIn('Retrosheet', data[key]['attribution'])
            app = (output / 'app.mjs').read_text()
            self.assertIn('fetchSchedule(date)', app)
            self.assertNotIn('/api/schedule?', app)
            self.assertNotIn('15 minutes', app)
            self.assertIn('https://statsapi.mlb.com', (output / '_headers').read_text())
            with self.assertRaisesRegex(ValueError, 'empty output'):
                build_static.build(folder)

    def test_unknown_nested_provenance_is_not_public(self):
        metrics = json.loads((build_static.ROOT / 'preseason_metrics.json').read_text())
        metrics['data_manifest'] = {'private_path': '/private/local/snapshot', 'credential': 'DO_NOT_EXPORT'}
        metrics['selected']['private_path'] = 'DO_NOT_EXPORT'
        metrics['holdout']['credential'] = 'DO_NOT_EXPORT'
        metrics['holdout']['calibration_bins'][0]['credential'] = 'DO_NOT_EXPORT'
        self.assertNotIn('DO_NOT_EXPORT', json.dumps(build_static.public_metrics(metrics)))
        self.assertNotIn('/private/local', json.dumps(build_static.public_metrics(metrics)))

    def test_publisher_has_no_server_entry_or_bindings(self):
        run_command = deploy_static.subprocess.run
        def check(command, **options):
            if command[0] == 'node':
                return run_command(command, **options)
            config = json.loads(Path(command[command.index('--config') + 1]).read_text())
            self.assertEqual(set(config), {'name', 'compatibility_date', 'workers_dev', 'preview_urls', 'assets'})
            self.assertEqual(config['assets']['not_found_handling'], '404-page')
            self.assertNotIn('run_worker_first', config['assets'])
            self.assertTrue((Path(config['assets']['directory']) / 'index.html').is_file())
            self.assertTrue(options['check'])
        with patch('sys.argv', ['deploy_static.py', '--wrangler', '/tmp/existing-wrangler']), patch.object(deploy_static.subprocess, 'run', side_effect=check) as run:
            deploy_static.main()
            self.assertEqual(sum('--config' in call.args[0] for call in run.call_args_list), 1)

    def test_legacy_publisher_cannot_publish(self):
        with patch('sys.argv', ['deploy_app.py']), patch.object(deploy_app, 'build_entry', return_value='legacy'), patch.object(deploy_app.urllib.request, 'urlopen') as request:
            with self.assertRaisesRegex(RuntimeError, 'inactive'):
                deploy_app.main()
            request.assert_not_called()


if __name__ == '__main__':
    unittest.main()
