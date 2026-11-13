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
    def test_optional_lock_is_absent_or_copied_as_exact_validated_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);api=root/'api';api.mkdir()
            with patch.object(build_static,'ROOT',root):
                build_static.export_prospective_lock(api)
                self.assertFalse((api/'prospective-lock.json').exists())
                content=b'{"synthetic_test_only": true}\n'
                (root/'prospective_lock.json').write_bytes(content)
                with patch('prospective_endpoint.validate_lock_content',create=True) as validate:
                    build_static.export_prospective_lock(api)
                    self.assertEqual(validate.call_args.args[:2],(root,content))
                    self.assertEqual((api/'prospective-lock.json').read_bytes(),content)
                with patch('prospective_endpoint.validate_lock_content',create=True,side_effect=ValueError('Invalid lock')):
                    with self.assertRaisesRegex(ValueError,'Invalid lock'):
                        build_static.export_prospective_lock(api)

    def test_lock_export_uses_shared_policy_and_source_validation(self):
        from capture_forecasts import digest, encoded, event
        from prospective_endpoint import POLICY, REQUIRED_LOCK_FILES
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);api=root/'api';api.mkdir()
            files={name:b'SYNTHETIC temporary source fixture' for name in REQUIRED_LOCK_FILES}
            files[POLICY['decision_evidence_path']]=b'SYNTHETIC temporary decision fixture'
            files['prospective_endpoint_policy.json']=encoded(POLICY)
            for name,content in files.items():
                (root/name).parent.mkdir(parents=True,exist_ok=True)
                (root/name).write_bytes(content)
            lock=event('prospective_lock',{'recorded_at':'2026-01-01T00:00:00Z','source_commit':'a'*40,
                'files_sha256':{name:digest(content) for name,content in files.items()},'policy':POLICY,
                'regular_season_end':'2027-09-26'})
            content=encoded(lock)+b'\n';(root/'prospective_lock.json').write_bytes(content)
            with patch.object(build_static,'ROOT',root), patch('prospective_endpoint.git',side_effect=lambda root,*args:files[args[-1].split(':',1)[1]]):
                build_static.export_prospective_lock(api)
                self.assertEqual((api/'prospective-lock.json').read_bytes(),content)
                (root/'capture_forecasts.py').write_bytes(b'changed synthetic source')
                with self.assertRaisesRegex(ValueError,'Frozen source identity changed'):
                    build_static.export_prospective_lock(api)

    def test_export_is_static_and_has_real_both_model_results(self):
        with tempfile.TemporaryDirectory() as folder:
            output = build_static.build(folder)
            names = {str(path.relative_to(output)) for path in output.rglob('*') if path.is_file()}
            self.assertEqual(names, {'index.html', 'styles.css', 'app.mjs', 'static_schedule.mjs', 'public_contract.mjs', 'evidence_identity.mjs',
                                    'api/model.json', 'api/forecasts.json', 'api/publications.json', 'api/reset-research.json', 'api/t1-forecasts.json', 'api/prospective-evaluation.json', 'api/publication-membership.json', 'api/replay-daily.json', 'api/replay-preseason.json',
                                    '_headers', '404.html', 'api/forecast-days/2027-04-01.json'})
            data = json.loads((output / 'api/model.json').read_text())
            self.assertNotIn('/Users/', json.dumps(data))
            archive=json.loads((output / 'api/forecasts.json').read_text())
            shadow=json.loads((output / 'api/t1-forecasts.json').read_text())
            members=json.loads((output / 'api/publication-membership.json').read_text())
            self.assertLess((output / 'api/model.json').stat().st_size, 512_000)
            self.assertNotIn('forecast_archive', data)
            self.assertNotIn('publication_receipts', data)
            self.assertEqual(len(archive['forecasts']), 5)
            self.assertEqual(len(archive['observations']), 8)
            self.assertEqual(archive['capture_mode'], 'manual_selected_date')
            self.assertEqual(shadow['forecasts'], [])
            self.assertEqual(shadow['capture_status']['status'], 'not_ready')
            self.assertEqual(len(members), 5)
            self.assertTrue(all(row['verified_at']=='2026-11-12T18:54:53.229Z' for row in members))
            self.assertEqual(data['prospective_evaluation']['archive']['resolved_game_outcomes'], 0)
            self.assertIsNone(data['prospective_evaluation']['paired_scores']['preseason_prior'])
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
            if '--config' not in command:
                return run_command(command, **options)
            config = json.loads(Path(command[command.index('--config') + 1]).read_text())
            self.assertEqual(set(config), {'name', 'compatibility_date', 'workers_dev', 'preview_urls', 'assets'})
            self.assertEqual(config['assets']['not_found_handling'], '404-page')
            self.assertNotIn('run_worker_first', config['assets'])
            self.assertTrue((Path(config['assets']['directory']) / 'index.html').is_file())
            self.assertTrue(options['check'])
            return deploy_static.subprocess.CompletedProcess(command, 0, stdout='synthetic dry-run output\n', stderr='')
        with patch('sys.argv', ['deploy_static.py', '--wrangler', '/tmp/existing-wrangler']), patch.object(deploy_static.subprocess, 'run', side_effect=check) as run:
            deploy_static.main()
            self.assertEqual(sum('--config' in call.args[0] for call in run.call_args_list), 1)

    def test_legacy_publisher_cannot_publish(self):
        with patch('sys.argv', ['deploy_app.py']), patch.object(deploy_app, 'build_entry', return_value='legacy'), patch.object(deploy_app.urllib.request, 'urlopen') as request:
            with self.assertRaisesRegex(RuntimeError, 'inactive'):
                deploy_app.main()
            request.assert_not_called()

    def test_publish_supplied_assets_does_not_rebuild_or_accept_server_entry(self):
        with tempfile.TemporaryDirectory() as folder:
            assets=Path(folder);(assets/'index.html').write_text('synthetic local fixture')
            def publish(command, **options):
                config=json.loads(Path(command[command.index('--config')+1]).read_text())
                self.assertEqual(config['assets']['directory'],str(assets.resolve()))
                return deploy_static.subprocess.CompletedProcess(command,0,stdout='synthetic version output',stderr='')
            with patch.object(deploy_static,'build',side_effect=AssertionError('Must not rebuild')), patch.object(deploy_static.subprocess,'run',side_effect=publish):
                self.assertEqual(deploy_static.publish_assets(assets,'/tmp/existing-wrangler'),'synthetic version output')
                (assets/'_worker.js').write_text('synthetic forbidden fixture')
                with self.assertRaisesRegex(ValueError,'no server entry'):
                    deploy_static.publish_assets(assets,'/tmp/existing-wrangler')


if __name__ == '__main__':
    unittest.main()
