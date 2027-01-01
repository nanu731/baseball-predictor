"""Check the actual export and reject nested private provenance."""
import json
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_public
import build_static
import deploy_static
import deploy_app

# Original manual forecasts from frozen release 6b3634d; later archives may grow.
ORIGINAL_MANUAL_IDS = {
    '7b2502c6f0b82c0ec405b6ab5d37ca69f0dc09f3a192c59bc7cfc2f11f9b6f00',
    'c453c69ff7ff10a807f9c72d36fc0ff2d4aca4c5f1b9b5d8f4965c397f1b6a2d',
    'c11d73aadf1e6b6d65f054aec183dc26c42694fbc09069bc8ed12edb38390579',
    '70ad811b35d4f5ac1fc9ccc6afcccbe74f24971c7fca905cbd84d1cbabf69f47',
    '3cf3749c58a3ec4519f57bfd085cbcd0d87d6199962b013da9338dbc40535ed5',
}


class StaticExportTest(unittest.TestCase):
    def test_paper_export_preserves_decision_identity_without_private_sources(self):
        from test_paper_study import PaperStudyTests
        from paper_study import record_snapshot
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);api=root/'api';api.mkdir()
            record=PaperStudyTests().fixture(root)
            identity=record_snapshot(root,record,record['issued_at'])
            (root/'publication_receipts.jsonl').write_text('')
            with patch.object(build_static,'ROOT',root):
                build_static.export_markets(api,lambda name,value:(api/name).write_text(json.dumps(value)),
                    {'validation':{'offline_validation_passed':False},'model_version':'synthetic'})
            public=json.loads((api/'markets.json').read_text())['paper_study']
            self.assertEqual(public['decisions'][0]['snapshot_id'],identity)
            self.assertEqual(public['decisions'][0]['selection']['decimal_price'],2)
            self.assertEqual(public['decisions'][0]['settlement_status'],'unresolved')
            self.assertNotIn('raw_schedule',json.dumps(public))
            self.assertNotIn('offers',json.dumps(public))

    def test_public_matchup_inputs_reproduce_frozen_probabilities(self):
        import math
        artifact=json.loads((build_static.ROOT/'preseason_artifact.json').read_bytes())
        with tempfile.TemporaryDirectory() as folder:
            output = build_public.build_public(folder)
            context = json.loads((output / 'api/model.json').read_bytes())['preseason_team_context']
            self.assertEqual((output / 'evidence_identity.mjs').read_text(),
                             f"export const evidenceSha256='{build_public.MODEL_SHA256}';\n")
        self.assertEqual(len(context['teams']),30)
        for pair in artifact['preseason_matchups']:
            home=context['teams'][pair['home_team_id']];away=context['teams'][pair['away_team_id']]
            values=[home['adjusted_win_rate']-away['adjusted_win_rate'],home['adjusted_run_difference']-away['adjusted_run_difference']]
            z=artifact['model']['intercept']+sum(a*b for a,b in zip(artifact['model']['coefficients'],values))
            self.assertAlmostEqual(1/(1+math.exp(-z)),pair['home_win_probability'],places=12)
        self.assertNotIn('source_fetched_at',context['teams']['LAN'])

    def test_run_model_export_omits_nested_private_fields(self):
        data=json.loads((build_static.ROOT/'run_distribution_artifact.json').read_bytes())
        data['matchups'][0]['private_secret']='TEST_ONLY_PRIVATE_SENTINEL'
        data['matchups'][0]['margin']['raw_path']='TEST_ONLY_PRIVATE_SENTINEL'
        data['validation']['private_path']='TEST_ONLY_PRIVATE_SENTINEL'
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/'run_distribution_artifact.json';path.write_text(json.dumps(data))
            with patch.object(build_static,'ROOT',root):
                self.assertNotIn('TEST_ONLY_PRIVATE_SENTINEL',json.dumps(build_static.public_run_distribution()))
                data['matchups'][0]['expected_home_runs']='TEST_ONLY_PRIVATE_SENTINEL';path.write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError,'expectation'): build_static.public_run_distribution()

    def test_public_operation_status_requires_matching_actual_attempt_evidence(self):
        from operate import append_event, encoded
        moment=datetime(2027,4,2,tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);workflow=root/'.github/workflows';workflow.mkdir(parents=True)
            (workflow/'forecast.yml').write_text('on:\n  schedule:\n    - cron: synthetic\n')
            with patch.object(build_static,'ROOT',root), patch.object(build_static,'datetime',wraps=datetime) as clock, patch('operate.now',return_value=moment):
                clock.now.return_value=moment
                result=build_static.public_operations()
                self.assertTrue(result['schedule_configured'])
                self.assertEqual(result['activation'],'unverified')
                self.assertEqual(result['capture_status'],'unavailable')
                append_event('publication_intent',root,source_commit='a'*40)
                self.assertEqual(build_static.public_operations()['capture_status'],'no_attempt_recorded')
                status={'schema_version':1,'mode':'scheduled_attempt','attempted_at':'2027-04-01T12:00:00Z',
                        'operating_window':['2027-01-02','2027-10-04'],'status':'partial',
                        'continuous_service_guaranteed':False,'private':'DO_NOT_EXPORT',
                        'attempts':[{'private':'DO_NOT_EXPORT'}]}
                (root/'operation_status.json').write_bytes(encoded(status))
                self.assertEqual(build_static.public_operations()['capture_status'],'unavailable')
                append_event('capture_attempt',root,summary=status)
                result=build_static.public_operations()
                self.assertEqual(result['capture_status'],'attempt_recorded')
                self.assertEqual(result['last_attempt'],{'attempted_at':status['attempted_at'],'status':'partial'})
                self.assertNotIn('DO_NOT_EXPORT',json.dumps(result))
                self.assertFalse(result['continuous_service_guaranteed'])
                (root/'operation_status.json').write_bytes(encoded({**status,'status':'observed'}))
                self.assertEqual(build_static.public_operations()['capture_status'],'unavailable')
                (root/'operation_status.json').write_bytes(encoded(status))
                clock.now.return_value=datetime(2026,11,12,tzinfo=timezone.utc)
                self.assertEqual(build_static.public_operations()['capture_status'],'unavailable')
                clock.now.return_value=moment
                journal=root/'operation_journal.jsonl'
                journal.write_text(journal.read_text().replace('DO_NOT_EXPORT','changed'))
                self.assertEqual(build_static.public_operations()['capture_status'],'unavailable')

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
            read_ledger=lambda name:[json.loads(line) for line in (build_static.ROOT/name).read_text().splitlines()]
            actual={key:read_ledger(name) for key,name in [('forecasts','forecast_ledger.jsonl'),
                    ('observations','game_observations.jsonl'),('outcomes','outcome_ledger.jsonl')]}
            names = {str(path.relative_to(output)) for path in output.rglob('*') if path.is_file()}
            expected = {'index.html', 'styles.css', 'app.mjs', 'static_schedule.mjs', 'public_contract.mjs', 'evidence_identity.mjs',
                                    'api/model.json', 'api/forecasts.json', 'api/publications.json', 'api/reset-research.json', 'api/t1-forecasts.json', 'api/prospective-evaluation.json', 'api/publication-membership.json', 'api/replay-daily.json', 'api/replay-preseason.json',
                                    '_headers', '404.html'}
            expected.update(('api/recorded-archive.json','api/markets.json','api/run-distribution.json'))
            from capture_forecasts import MLB_TEAM_IDS
            expected.update(f'assets/team-logos/{team_id}.svg' for team_id in MLB_TEAM_IDS)
            expected.update('api/picks-days/'+path.name for path in (build_static.ROOT/'cache/picks').glob('????-??-??.json'))
            expected.update(f"api/forecast-days/{row['official_date']}.json" for rows in actual.values() for row in rows)
            lock = build_static.ROOT / 'prospective_lock.json'
            if lock.exists():
                expected.add('api/prospective-lock.json')
                self.assertEqual((output/'api/prospective-lock.json').read_bytes(), lock.read_bytes())
            self.assertEqual(names, expected)
            data = json.loads((output / 'api/model.json').read_text())
            self.assertNotIn('/Users/', json.dumps(data))
            archive=json.loads((output / 'api/forecasts.json').read_text())
            shadow=json.loads((output / 'api/t1-forecasts.json').read_text())
            members=json.loads((output / 'api/publication-membership.json').read_text())
            self.assertLess((output / 'api/model.json').stat().st_size, 512_000)
            self.assertNotIn('forecast_archive', data)
            self.assertNotIn('publication_receipts', data)
            for key,rows in actual.items():
                self.assertEqual([row['event_id'] for row in archive[key]], [row['event_id'] for row in rows])
            self.assertEqual(archive['capture_mode'], 'manual_selected_date')
            self.assertEqual([row['event_id'] for row in shadow['forecasts']], [row['event_id'] for row in read_ledger('t1_forecast_ledger.jsonl')])
            actual_status=json.loads((build_static.ROOT/'t1_capture_status.json').read_text())
            self.assertEqual(shadow['capture_status']['status'], actual_status['status'])
            original=[row for row in members if row['forecast_event_id'] in ORIGINAL_MANUAL_IDS]
            self.assertEqual({row['forecast_event_id'] for row in original}, ORIGINAL_MANUAL_IDS)
            self.assertTrue(all(row['verified_at']=='2026-11-12T18:54:53.229Z' for row in original))
            report=json.loads((build_static.ROOT/'prospective_evaluation.json').read_text())
            self.assertEqual(data['prospective_evaluation']['archive'], report['archive'])
            if not actual['outcomes']:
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
            self.assertNotIn('fetchSchedule(date)', app)
            self.assertIn('/api/schedule?', app)
            self.assertIn('15 minutes', app)
            self.assertNotIn('https://statsapi.mlb.com', (output / '_headers').read_text())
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

    def test_publisher_routes_only_schedule_to_worker(self):
        run_command = deploy_static.subprocess.run
        def check(command, **options):
            if '--config' not in command:
                return run_command(command, **options)
            config = json.loads(Path(command[command.index('--config') + 1]).read_text())
            self.assertEqual(set(config), {'name', 'compatibility_date', 'workers_dev', 'preview_urls', 'assets', 'main'})
            self.assertEqual(config['assets']['not_found_handling'], '404-page')
            self.assertEqual(config['assets']['run_worker_first'], ['/api/schedule'])
            self.assertEqual(config['main'], 'schedule_worker.mjs')
            self.assertTrue((Path(config['assets']['directory']) / 'index.html').is_file())
            self.assertTrue(options['check'])
            return deploy_static.subprocess.CompletedProcess(command, 0, stdout='synthetic dry-run output\n', stderr='')
        with patch('sys.argv', ['deploy_static.py', '--wrangler', '/tmp/existing-wrangler']), patch.object(deploy_static.subprocess, 'run', side_effect=check) as run:
            deploy_static.main()
            self.assertEqual(sum('--config' in call.args[0] for call in run.call_args_list), 1)

    def test_legacy_publisher_cannot_publish(self):
        with patch('sys.argv', ['deploy_app.py']), patch.object(deploy_app, 'build_entry', return_value='legacy'), patch('urllib.request.urlopen') as request:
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
