"""Synthetic harness boundaries only; real transaction validation is the smoke/season run."""
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import benchmark_transaction as benchmark


class TransactionHarnessTests(unittest.TestCase):
    def setUp(self):
        self.directory=tempfile.TemporaryDirectory();self.addCleanup(self.directory.cleanup)
        self.root=Path(self.directory.name)/'fixture';self.root.mkdir()
        self.support=Path(self.directory.name)/'support';self.support.mkdir()
        benchmark.write(self.root/benchmark.MARKER,{'synthetic_only':True,'fixture_root':str(self.root)})
        self.env=benchmark.environment(self.root,self.support,'2027-09-08T16:00:00+00:00')
        shutil.copyfile(benchmark.__file__,self.support/'sitecustomize.py')

    def test_credentials_are_replaced_and_unmarked_roots_are_rejected(self):
        with patch.dict(os.environ,{'ODDS_API_KEY':'DO_NOT_INHERIT','GITHUB_TOKEN':'DO_NOT_INHERIT','CLOUDFLARE_API_TOKEN':'DO_NOT_INHERIT',
                                   'MLB_HISTORY_REPOSITORY':'DO_NOT_INHERIT'}):
            env=benchmark.environment(self.root,self.support,'2027-09-08T16:00:00+00:00')
        self.assertNotIn('DO_NOT_INHERIT',json.dumps(env))
        self.assertNotIn('MLB_HISTORY_REPOSITORY',env)
        benchmark.write(self.root/benchmark.MARKER,{'synthetic_only':False,'fixture_root':str(self.root)})
        with self.assertRaises(ValueError):benchmark.fixture(self.root)

    def test_clock_preload_reaches_new_python_process_without_patching_runtime_bytes(self):
        content='from datetime import datetime\nimport json\ndef now(): return datetime.now().isoformat()\n'
        (self.root/'operate.py').write_text(content)
        result=subprocess.check_output([sys.executable,'-c','import operate; print(operate.now())'],
                                      cwd=self.root,env=self.env,text=True)
        self.assertEqual(result.strip(),'2027-09-08T16:00:00+00:00')
        self.assertEqual((self.root/'operate.py').read_text(),content)

    def test_only_explicitly_registered_fresh_clone_can_reuse_fixture_identity(self):
        clone=self.support/'clone';clone.mkdir()
        shutil.copyfile(self.root/benchmark.MARKER,clone/benchmark.MARKER)
        with self.assertRaises(ValueError):benchmark.fixture(clone)
        benchmark.write(self.support/'registration.json',{'seed_root':str(self.root),'active_root':str(clone)})
        with patch.dict(os.environ,self.env):
            self.assertTrue(benchmark.fixture(clone)['synthetic_only'])

    def test_publisher_boundary_copies_exact_assets_and_rejects_bindings(self):
        assets=self.root/'assets';assets.mkdir();(assets/'index.html').write_bytes(b'synthetic fixture')
        config={'name':'mlbpredictions','compatibility_date':'2026-11-12','workers_dev':True,'preview_urls':False,
                'assets':{'directory':str(assets),'not_found_handling':'404-page'}}
        path=self.support/'config.json';benchmark.write(path,config);benchmark.write(self.support/'provider.json',{})
        with patch.dict(os.environ,self.env),redirect_stdout(io.StringIO()) as output:
            benchmark.publisher(['deploy','--config',str(path)])
            self.assertIn('Current Version ID:',output.getvalue())
            state=json.loads((self.support/'provider.json').read_bytes())
            self.assertEqual((Path(state['assets'])/'index.html').read_bytes(),b'synthetic fixture')
            benchmark.write(path,{**config,'kv_namespaces':[]})
            with self.assertRaises(ValueError):benchmark.publisher(['deploy','--config',str(path)])

    def test_seeded_historical_receipts_bind_real_fixture_commit_bodies(self):
        import hashlib
        content=b'{"synthetic_only":true,"forecasts":[]}'
        identity=hashlib.sha256(content).hexdigest()
        cache=self.root/'cache/synthetic_public';cache.mkdir(parents=True)
        (cache/(identity+'.json')).write_bytes(content)
        names=('forecast_ledger.jsonl','game_observations.jsonl','outcome_ledger.jsonl')
        for name in (*names,'t1_forecast_ledger.jsonl'):(self.root/name).write_bytes(b'')
        receipt={'public_assets_sha256':{'/api/t1-forecasts.json':identity},'source_commit':'a'*40,
                 'forecast_membership':[],'ledger_sha256':{name:hashlib.sha256(b'').hexdigest() for name in names}}
        (self.root/'publication_receipts.jsonl').write_text(json.dumps(receipt)+'\n')
        def git(*args):
            return subprocess.check_output(['git','-c','user.name=Synthetic Fixture','-c','user.email=fixture@example.invalid',
                '-c','commit.gpgsign=false','-c','core.hooksPath=/dev/null',*args],cwd=self.root,text=True).strip()
        git('init','-q');git('add','--all');git('commit','-qm','Seed synthetic transport body')
        source=git('rev-parse','HEAD')
        result=benchmark.rebind_seed_receipts(self.root,source)
        self.assertTrue(result['body_hashes_checked'])
        updated=json.loads((self.root/'publication_receipts.jsonl').read_text())
        self.assertEqual(updated['source_commit'],source)
        self.assertTrue(updated['synthetic_only'])
        updated['public_assets_sha256']['/api/t1-forecasts.json']='b'*64
        (self.root/'publication_receipts.jsonl').write_text(json.dumps(updated)+'\n')
        with self.assertRaises(KeyError):benchmark.rebind_seed_receipts(self.root,source)

    def test_node_transport_runs_real_byte_header_validation_and_denies_other_urls(self):
        shutil.copyfile(Path(benchmark.__file__).with_name('benchmark_transaction_node.cjs'),self.support/'node.cjs')
        shutil.copyfile(Path(benchmark.__file__).with_name('publication_verification.cjs'),self.root/'publication_verification.cjs')
        assets=self.support/'assets';assets.mkdir();(assets/'index.html').write_text('synthetic fixture')
        (assets/'_headers').write_text("/*\n  Content-Security-Policy: default-src 'self'\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=()\n/api/*\n  Cache-Control: no-cache\n")
        benchmark.write(self.support/'provider.json',{'assets':str(assets)})
        script="""const fs=require('node:fs'),assert=require('node:assert/strict');
const {fileHashes,verifyPublicAssets}=require('./publication_verification.cjs');
const folder=process.argv[1],state=process.argv[2];
(async()=>{const hashes=fileHashes(folder);delete hashes['/_headers'];
await verifyPublicAssets('https://mlbpredictions.happybuddha1008.workers.dev',hashes,fs.readFileSync(folder+'/_headers','utf8'));
const provider=JSON.parse(fs.readFileSync(state));provider.corrupt_path='/index.html';fs.writeFileSync(state,JSON.stringify(provider));
await assert.rejects(verifyPublicAssets('https://mlbpredictions.happybuddha1008.workers.dev',hashes,fs.readFileSync(folder+'/_headers','utf8')),/Public asset differs/);
await assert.rejects(fetch('https://example.invalid'),/Unrecognized HTTP/);
})().catch(e=>{console.error(e);process.exitCode=1;});"""
        subprocess.run(['node','-e',script,str(assets),str(self.support/'provider.json')],
                       cwd=self.root,env=self.env,check=True,capture_output=True,text=True)

    def test_rehashed_seed_bodies_cannot_change_committed_probabilities_or_paired_records(self):
        from capture_forecasts import digest,encoded,event
        p0=event('forecast',{'forecast_type':'preseason_prior','artifact_sha256':'a'*64,
                 'issued_at':'2027-04-01T16:00:00Z','home_win_probability':.6})
        t1=event('forecast',{'forecast_type':'experimental_shadow_t1','artifact_sha256':'b'*64,
                 'issued_at':p0['issued_at'],'home_win_probability':.7,'paired_p0':p0})
        ledgers={'forecast_ledger.jsonl':encoded(p0)+b'\n','t1_forecast_ledger.jsonl':encoded(t1)+b'\n',
                 'game_observations.jsonl':b'','outcome_ledger.jsonl':b''}
        for name,content in ledgers.items():(self.root/name).write_bytes(content)
        cache=self.root/'cache/synthetic_public';cache.mkdir(parents=True)
        def store(records):
            content=encoded({'synthetic_only':True,'forecasts':records});identity=digest(content)
            (cache/(identity+'.json')).write_bytes(content)
            receipt={'public_assets_sha256':{'/api/t1-forecasts.json':identity},
                'ledger_sha256':{name:digest(content) for name,content in ledgers.items() if name!='t1_forecast_ledger.jsonl'},
                'forecast_membership':[{'forecast_event_id':row['event_id'],'forecast_type':row['forecast_type'],
                    'artifact_sha256':row['artifact_sha256'],'issued_at':row['issued_at'],
                    'public_path':'/api/t1-forecasts.json','public_sha256':identity} for row in records]}
            (self.root/'publication_receipts.jsonl').write_bytes(encoded(receipt)+b'\n')
        def git(*args):
            return subprocess.check_output(['git','-c','user.name=Synthetic Fixture','-c','user.email=fixture@example.invalid',
                '-c','commit.gpgsign=false','-c','core.hooksPath=/dev/null',*args],cwd=self.root,text=True).strip()
        git('init','-q');store([t1,p0]);git('add','--all');git('commit','-qm','Seed canonical paired records')
        self.assertTrue(benchmark.rebind_seed_receipts(self.root,git('rev-parse','HEAD'))['canonical_events_and_complete_private_records_checked'])
        for mutation in ('unchanged_event_id','rehashed_event','altered_nested_pair'):
            records=json.loads(json.dumps([t1,p0]))
            if mutation=='altered_nested_pair':
                records[0]['paired_p0']['home_win_probability']=.9
                records[0]['event_id']=digest(encoded({k:v for k,v in records[0].items() if k!='event_id'}))
            else:
                records[1]['home_win_probability']=.9
                if mutation=='rehashed_event':
                    records[1]['event_id']=digest(encoded({k:v for k,v in records[1].items() if k!='event_id'}))
            store(records);git('add','--all');git('commit','-qm','Retain deliberately altered synthetic body')
            with self.subTest(mutation=mutation),self.assertRaisesRegex(ValueError,'Invalid event identity|committed private forecast'):
                benchmark.rebind_seed_receipts(self.root,git('rev-parse','HEAD'))


if __name__=='__main__':
    unittest.main()
