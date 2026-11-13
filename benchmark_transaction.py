"""Synthetic full operator transaction; local Git/validators, substituted external services only."""
import argparse
import builtins
from datetime import datetime, timedelta, timezone
import functools
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import resource
import shutil
import signal
import subprocess
import sys
import tarfile
import time
import urllib.parse
import urllib.request
import urllib.error
import uuid

MARKER = 'SYNTHETIC_BENCHMARK.json'
STAGES = ('collect', 'commit_state', 'evaluate_current', 'write_reconciliation',
          'build_source', 'verify', 'finish_publication')


def write(path, value):
    temporary = path.with_name(path.name+'.tmp')
    temporary.write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')
    temporary.replace(path)


def fixture(root):
    root = Path(root).resolve()
    info = json.loads((root / MARKER).read_bytes())
    registered = False
    support = os.environ.get('MLB_TRANSACTION_SUPPORT')
    if support and (Path(support)/'registration.json').is_file():
        registration = json.loads((Path(support)/'registration.json').read_bytes())
        registered = (set(registration)=={'seed_root','active_root'}
                      and Path(registration['seed_root']).resolve()==Path(info['fixture_root']).resolve()
                      and Path(registration['active_root']).resolve()==root)
    if info.get('synthetic_only') is not True or (Path(info['fixture_root']).resolve() != root and not registered):
        raise ValueError('A marked, unmoved synthetic fixture is required')
    return info


def trace(stage, **fields):
    support = Path(os.environ['MLB_TRANSACTION_SUPPORT'])
    with (support / 'trace.jsonl').open('a') as stream:
        stream.write(json.dumps({'stage': stage, 'envelope': os.environ.get('MLB_TRANSACTION_ENVELOPE', 'ordinary'), **fields}) + '\n')


def install_hooks():
    """External test preload inherited by real Python build subprocesses, never shipped."""
    root = Path(os.environ['MLB_TRANSACTION_ROOT'])
    fixture(root)
    moment = datetime.fromisoformat(os.environ['MLB_TRANSACTION_AT'])
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return moment.astimezone(tz or timezone.utc)
    names = {'operate', 'capture_forecasts', 'capture_shadow', 'train_reset', 'build_static',
             'evaluate_prospective', 'prospective_endpoint', 'season_calendar', 'daily_picks', 'capture_markets'}
    original_import = builtins.__import__
    def importing(*args, **kwargs):
        result = original_import(*args, **kwargs)
        for name in (*names, '__main__'):
            module = sys.modules.get(name)
            if module and (name != '__main__' or Path(getattr(module, '__file__', '')).stem in names):
                if hasattr(module, 'datetime'):
                    module.datetime = Clock
        return result
    builtins.__import__ = importing
    def urlopen(request, *args, **kwargs):
        url = urllib.parse.urlparse(request.full_url if hasattr(request, 'full_url') else request)
        if url.geturl() == 'https://statsapi.mlb.com/api/v1/seasons/2027?sportId=1':
            content = b'{"seasons":[{"seasonId":"2027","regularSeasonEndDate":"2027-09-26"}]}'
            trace('source_http', path=url.path, bytes=len(content))
            return io.BytesIO(content)
        if url.geturl() == 'https://api.github.com/repos/synthetic/fixture':
            trace('repository_metadata', synthetic_only=True)
            return io.BytesIO(b'{"private":true,"full_name":"synthetic/fixture"}')
        if url.geturl() == 'https://api.cloudflare.com/client/v4/accounts/'+'0'*32+'/workers/scripts/mlbpredictions/deployments':
            state = json.loads((Path(os.environ['MLB_TRANSACTION_SUPPORT'])/'provider.json').read_bytes())
            trace('provider_metadata', synthetic_only=True)
            return io.BytesIO(json.dumps({'success':True,'result':[{'id':state['deployment_id'],
                'created_on':state['created_at'],'versions':[{'version_id':state['version_id'],'percentage':100}]}]}).encode())
        if url.netloc == 'statsapi.mlb.com' and url.path == '/api/v1/schedule':
            day = urllib.parse.parse_qs(url.query).get('date', [None])[0]
            if day == os.environ.get('MLB_TRANSACTION_FAIL_DAY'):
                trace('source_http', path=url.path, date=day, bytes=0, fault='synthetic_source_unavailable')
                raise urllib.error.URLError('Synthetic refresh outage')
            sources = json.loads((Path(os.environ['MLB_TRANSACTION_SUPPORT']) / 'sources.json').read_bytes())
            if day in sources:
                source = sources[day]
                if day==json.loads((root/MARKER).read_bytes())['benchmark_at'][:10] and day<moment.date().isoformat():
                    source = 'today-final.json'
                content = (root/source).read_bytes()
                trace('source_http', path=url.path, date=day, bytes=len(content))
                return io.BytesIO(content)
        raise ValueError('Unrecognized synthetic source request: ' + url.path)
    urllib.request.urlopen = urlopen


def environment(root, support, moment):
    env = {key: value for key, value in os.environ.items() if not key.startswith(('CLOUDFLARE_', 'GITHUB_', 'MLB_')) and key != 'ODDS_API_KEY'}
    env.update(MLB_TRANSACTION_ROOT=str(root), MLB_TRANSACTION_SUPPORT=str(support), MLB_TRANSACTION_AT=moment,
               PYTHONPATH=str(support), NODE_OPTIONS='--require=' + str(support / 'node.cjs'),
               PYTHONDONTWRITEBYTECODE='1', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
               CLOUDFLARE_ACCOUNT_ID='0'*32, CLOUDFLARE_API_TOKEN='synthetic-not-a-credential',
               GIT_AUTHOR_DATE=moment, GIT_COMMITTER_DATE=moment,
               GITHUB_REPOSITORY='synthetic/fixture', GITHUB_TOKEN='synthetic-not-a-credential', MLB_ZERO_SPEND_VERIFIED='true')
    # rebuildExport invokes python3; use the same already-installed environment.
    env['PATH'] = str(support/'bin') + os.pathsep + str(Path(sys.executable).parent) + os.pathsep + env.get('PATH', '')
    return env


def publisher(arguments):
    root = Path(os.environ['MLB_TRANSACTION_ROOT']);fixture(root)
    if arguments == ['--version']:
        print('4.158.0');return
    if not arguments or arguments[0] != 'deploy' or '--config' not in arguments:
        raise ValueError('Only the synthetic publisher boundary is supported')
    config = json.loads(Path(arguments[arguments.index('--config')+1]).read_bytes())
    if set(config) != {'name', 'compatibility_date', 'workers_dev', 'preview_urls', 'assets'} or set(config['assets']) != {'directory', 'not_found_handling'}:
        raise ValueError('Publisher must receive the production static-only configuration')
    source = Path(config['assets']['directory'])
    if not (source/'index.html').is_file() or (source/'_worker.js').exists() or (source/'functions').exists():
        raise ValueError('Only exact static assets may reach the synthetic provider')
    support = Path(os.environ['MLB_TRANSACTION_SUPPORT'])
    state = json.loads((support/'provider.json').read_bytes())
    version = str(uuid.uuid4())
    target = support / ('assets-' + version)
    shutil.copytree(source, target)
    write(support/'provider.json', {'assets': str(target), 'version_id': version,
          'deployment_id': str(uuid.uuid4()), 'created_at': os.environ['MLB_TRANSACTION_AT']})
    trace('publisher', status='simulated_upload', version_id=version)
    print('Current Version ID: ' + version)


def git_transport(arguments):
    """Only remote identity is simulated; every actual Git operation uses the local bare origin."""
    root = Path(os.environ['MLB_TRANSACTION_ROOT']);fixture(root)
    support = Path(os.environ['MLB_TRANSACTION_SUPPORT'])
    real = (support/'real-git').read_text()
    remote = subprocess.check_output([real,'config','--get','remote.origin.url'],cwd=root,text=True).strip()
    if Path(remote).resolve() != support/'origin.git':
        raise ValueError('Only a local disposable Git transport is permitted')
    trace('git', arguments=arguments)
    if arguments == ['remote','get-url','origin']:
        print('https://github.com/synthetic/fixture');return
    if arguments and arguments[0]=='archive':
        process = subprocess.Popen([real,*arguments],stdout=subprocess.PIPE)
        total = 0
        while chunk := process.stdout.read(1024*1024):
            sys.stdout.buffer.write(chunk);total += len(chunk)
        sys.stdout.buffer.flush();process.wait()
        trace('git_archive', bytes=total, returncode=process.returncode)
        raise SystemExit(process.returncode)
    os.execv(real,[real,*arguments])


def observe_operator():
    import operate
    for name in STAGES:
        original = getattr(operate, name)
        def wrap(function, stage):
            @functools.wraps(function)
            def observed(*args, **kwargs):
                previous = os.environ.get('MLB_TRANSACTION_ENVELOPE', 'ordinary')
                if stage == 'finish_publication' and kwargs.get('recovering'):
                    os.environ['MLB_TRANSACTION_ENVELOPE'] = 'recovery'
                start = time.perf_counter();status = 'failed'
                try:
                    result = function(*args, **kwargs);status = 'passed';return result
                finally:
                    trace(stage, status=status, wall_seconds=time.perf_counter()-start)
                    os.environ['MLB_TRANSACTION_ENVELOPE'] = previous
            return observed
        setattr(operate, name, wrap(original, name))


def refresh_fault(root, operate):
    from capture_forecasts import read_ledger
    journal=root/'operation_journal.jsonl'
    rows=[json.loads(line) for line in journal.read_text().splitlines()] if journal.exists() else []
    selected,_ = operate.collection_dates(operate.now(),read_ledger(root/'cache/t1/day_witnesses.jsonl','verified_day'),rows,'2027-09-26')
    yesterday = (operate.now()-timedelta(days=1)).date().isoformat()
    os.environ['MLB_TRANSACTION_FAIL_DAY'] = next(day for day in selected if day != yesterday)


def rebind_seed_receipts(root, source):
    """Constructed historical transport receipts bind retained bodies, not rebuilt historical sites."""
    from capture_forecasts import digest, encoded
    from evaluate_prospective import validate_event
    names=('forecast_ledger.jsonl','game_observations.jsonl','outcome_ledger.jsonl')
    archived = subprocess.check_output(['git','archive',source,'cache/synthetic_public','t1_forecast_ledger.jsonl',*names],cwd=root)
    with tarfile.open(fileobj=io.BytesIO(archived)) as archive:
        bodies = {item.name:archive.extractfile(item).read() for item in archive if item.isfile()}
    prefixes={}
    for name in names:
        checksum=hashlib.sha256();prefixes[name]={checksum.hexdigest()}
        for line in bodies[name].splitlines(keepends=True):
            checksum.update(line);prefixes[name].add(checksum.hexdigest())
    private={}
    for name in ('forecast_ledger.jsonl','t1_forecast_ledger.jsonl'):
        for line in bodies[name].splitlines():
            row=json.loads(line)
            for record in (row,*([row['paired_p0']] if 'paired_p0' in row else [])):
                validate_event(record,'forecast')
                if record['event_id'] in private and private[record['event_id']]!=record:
                    raise ValueError('Conflicting committed forecast identity')
                private[record['event_id']]=record
    rows = [json.loads(line) for line in (root/'publication_receipts.jsonl').read_text().splitlines()]
    for row in rows:
        represented=set()
        for route,expected in row['public_assets_sha256'].items():
            content = bodies['cache/synthetic_public/'+expected+'.json']
            if digest(content)!=expected:
                raise ValueError('Seeded historical receipt body differs from its immutable fixture commit')
            for record in json.loads(content)['forecasts']:
                validate_event(record,'forecast')
                if private.get(record['event_id'])!=record:
                    raise ValueError('Seeded public record differs from committed private forecast')
            represented.update((record['event_id'],record['forecast_type'],record['artifact_sha256'],record['issued_at'],route,expected)
                               for record in json.loads(content)['forecasts'])
        members={(entry['forecast_event_id'],entry['forecast_type'],entry['artifact_sha256'],entry['issued_at'],
                  entry['public_path'],entry['public_sha256']) for entry in row['forecast_membership']}
        if members!=represented or len(members)!=len(row['forecast_membership']):
            raise ValueError('Seeded membership differs from retained public body')
        if any(row['ledger_sha256'][name] not in prefixes[name] for name in names):
            raise ValueError('Seeded receipt ledger hash is not a retained immutable prefix')
        row.update(source_commit=source,synthetic_only=True)
    (root/'publication_receipts.jsonl').write_bytes(b''.join(encoded(row)+b'\n' for row in rows))
    return {'source_commit':source,'receipts':len(rows),'body_hashes_checked':True,'membership_and_ledger_prefix_hashes_checked':True,
            'canonical_events_and_complete_private_records_checked':True,
            'scope':'constructed historical transport bodies retained in Git; historical full-site builds not executed'}


def worker(root, action):
    fixture(root);os.chdir(root);sys.path.insert(0, str(root))
    import operate
    support = Path(os.environ['MLB_TRANSACTION_SUPPORT'])
    wrangler = str(support/'publisher')
    if action == 'seed':
        from capture_forecasts import digest, encoded, event
        from prospective_endpoint import POLICY, REQUIRED_LOCK_FILES
        from season_calendar import capture_calendar
        from deploy_static import publish_assets
        write(support/'seeded-receipts.json',rebind_seed_receipts(root,operate.git('rev-parse','HEAD')))
        source = operate.git('rev-parse', 'HEAD')
        lock = event('prospective_lock', {'recorded_at':'2026-12-01T00:00:00Z', 'source_commit':source,
            'files_sha256':{name:digest((root/name).read_bytes()) for name in REQUIRED_LOCK_FILES},
            'policy':POLICY, 'regular_season_end':'2027-09-26'})
        (root/'prospective_lock.json').write_bytes(encoded(lock)+b'\n')
        operate.git('add', 'prospective_lock.json')
        subprocess.run(['git','commit','-m','Seal synthetic test-only protocol lock'],cwd=root,check=True,
            env={**os.environ,'GIT_AUTHOR_DATE':'2026-12-01T00:00:00Z','GIT_COMMITTER_DATE':'2026-12-01T00:00:00Z'})
        release = operate.git('rev-parse', 'HEAD')
        receipt = {'schema_version':1, 'kind':'verified_publication', 'synthetic_only':True,
            'public_url':operate.PUBLIC_URL, 'source_commit':release, 'deployment_id':str(uuid.uuid4()),
            'publication_time_basis':'verified_public_availability_upper_bound','published_at':None,
            'verified_at':'2026-12-01T00:01:00Z', 'artifact_sha256':digest((root/'preseason_artifact.json').read_bytes()),
            'ledger_sha256':{name:digest((root/name).read_bytes()) for name in
                ('forecast_ledger.jsonl','game_observations.jsonl','outcome_ledger.jsonl')},
            'public_assets_sha256':{'/api/prospective-lock.json':digest((root/'prospective_lock.json').read_bytes())},
            'forecast_membership':[]}
        with (root/'publication_receipts.jsonl').open('ab') as stream:stream.write(encoded(receipt)+b'\n')
        capture_calendar(root)
        captured = operate.commit_state('Preserve synthetic benchmark capture')
        operate.append_event('capture_durable', source_commit=captured)
        operate.commit_state('Preserve synthetic local push acknowledgment')
        build = operate.build_source
        def capture_assets(*args, **kwargs):
            assets = build(*args, **kwargs)
            publish_assets(assets,wrangler)
            provider = json.loads((support/'provider.json').read_bytes());provider['corrupt_path']='/index.html'
            write(support/'provider.json',provider)
            return assets
        commit = operate.commit_state
        def interrupt_after_push(message, *args, **kwargs):
            result = commit(message,*args,**kwargs)
            if message=='Record immutable export intent before static deployment':
                intent = operate.pending_intent(root)
                if operate.git('rev-parse','HEAD')!=operate.git('rev-parse','refs/remotes/origin/'+operate.BRANCH):
                    raise ValueError('Intent must be pushed before interruption')
                write(support/'initial.json', {'intent':intent, 'receipt_count':len((root/'publication_receipts.jsonl').read_text().splitlines()),
                    'prefixes':{name:{'bytes':(root/name).stat().st_size,'sha256':digest((root/name).read_bytes())}
                    for name in ('forecast_ledger.jsonl','t1_forecast_ledger.jsonl','game_observations.jsonl',
                                 'outcome_ledger.jsonl','publication_receipts.jsonl','operation_journal.jsonl')}})
                write(support/'interrupt-ready.json',{'intent_id':intent['event_id'],'head':result})
                time.sleep(3600)  # External supervisor kills the actual main process at this boundary.
            return result
        operate.build_source=capture_assets;operate.commit_state=interrupt_after_push
        refresh_fault(root,operate)
        sys.argv=['operate.py','operate','--wrangler',wrangler]
        operate.main()
    elif action == 'run':
        refresh_fault(root,operate)
        observe_operator()
        sys.argv = ['operate.py', 'operate', '--wrangler', wrangler]
        operate.main()
        scale = 1 if sys.platform=='darwin' else 1024
        trace('worker_memory',self_high_water_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*scale,
              child_high_water_bytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*scale,
              scope='individual process high-water; not concurrent tree total')
    elif action == 'inspect':
        from capture_forecasts import read_ledger
        pending = operate.pending_intent(root)
        rows = [json.loads(line) for line in (root/'operation_journal.jsonl').read_text().splitlines()]
        receipts = [json.loads(line) for line in (root/'publication_receipts.jsonl').read_text().splitlines()]
        report = json.loads((root/'prospective_evaluation.json').read_bytes())
        current = {name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in report['input_sha256']}
        p0 = read_ledger(root/'forecast_ledger.jsonl','forecast');t1 = read_ledger(root/'t1_forecast_ledger.jsonl','forecast')
        reconciliation = json.loads((root/'correction_reconciliation.json').read_bytes())
        initial = json.loads((support/'initial.json').read_bytes())
        print(json.dumps({'pending':pending, 'receipts':len(receipts), 'p0':len(p0), 't1':len(t1),
              'duplicate_forecast_ids':len(p0)+len(t1)-len({row['event_id'] for row in p0+t1}),
              'completed_intents':[row['intent_id'] for row in rows if row['kind']=='publication_verified'],
              'report_inputs_current':report['input_sha256']==current, 'head':operate.git('rev-parse','HEAD'),
              'reconciliation':{key:reconciliation[key] for key in ('acknowledged_source_commit',
                  'evidence_changed_since_acknowledgment','durability_verified_by_cutoff','status')},
              'failed_refresh_results':sum(row['failed_or_incomplete_results'] for row in reconciliation['dates']),
              'witnesses':len(read_ledger(root/'cache/t1/day_witnesses.jsonl','verified_day')),
              'outcomes':len(read_ledger(root/'outcome_ledger.jsonl','outcome')),
              'prefixes_preserved':all(hashlib.sha256((root/name).read_bytes()[:value['bytes']]).hexdigest()==value['sha256']
                   for name,value in initial['prefixes'].items()),
              'membership_forecasts':sum(len(row.get('forecast_membership',[])) for row in receipts),
              'remote_head':operate.git('rev-parse','refs/remotes/origin/'+operate.BRANCH),
              'clean':not bool(operate.git('status','--porcelain'))}))


def prepare(root, days):
    import benchmark_season
    started = time.perf_counter()
    support = root.parent/(root.name+'-transaction-support')
    if support.exists():raise ValueError('Use a new support directory')
    benchmark_season.prepare(root, days)
    # Legacy lock fixtures retain their exact historical documents only inside the isolated test clone.
    from prospective_endpoint import LEGACY_LOCK_DOCUMENTS
    for name in LEGACY_LOCK_DOCUMENTS:
        (root/name).write_bytes(subprocess.check_output(
            ['git','show','93c21787697a7cf4a0ed968b4adebf7abe6f4d3d:'+name],cwd=root))
    # The base fixture excludes raw caches; do not inherit a real calendar ledger without its raw bytes.
    (root/'season_calendar_witnesses.jsonl').write_bytes(b'')
    support.mkdir()
    for source, name in ((Path(__file__),'benchmark_transaction.py'), (Path(__file__),'sitecustomize.py'),
                         (Path(__file__).with_name('benchmark_transaction_node.cjs'),'node.cjs')):
        shutil.copyfile(source, support/name)
    publisher_path = support/'publisher'
    publisher_path.write_text('#!'+sys.executable+'\nfrom benchmark_transaction import publisher\nimport sys\npublisher(sys.argv[1:])\n')
    publisher_path.chmod(0o755)
    (support/'bin').mkdir();(support/'real-git').write_text(shutil.which('git'))
    git_wrapper = support/'bin/git'
    git_wrapper.write_text('#!'+sys.executable+'\nfrom benchmark_transaction import git_transport\nimport sys\ngit_transport(sys.argv[1:])\n')
    git_wrapper.chmod(0o755)
    sources = {}
    for line in (root/'cache/t1/day_witnesses.jsonl').read_text().splitlines():
        batch = json.loads(line)['batch'];sources[batch['official_date']] = 'cache/t1/'+batch['source_sha256']+'.json'
    info = fixture(root);sources[info['benchmark_at'][:10]] = 'next-source.json'
    yesterday = (datetime.fromisoformat(info['benchmark_at'])-timedelta(days=1)).date().isoformat()
    corrected = json.loads((root/sources[yesterday]).read_bytes())
    game = corrected['dates'][0]['games'][0]
    game['teams']['home']['score'] += 1 + int(game['teams']['home']['score']+1==game['teams']['away']['score'])
    write(root/'next-correction.json',corrected);sources[yesterday] = 'next-correction.json'
    today = json.loads((root/'next-source.json').read_bytes())
    for game in today['dates'][0]['games']:
        game['status'].update(detailedState='Final',codedGameState='F',abstractGameState='Final',statusCode='F')
        game['teams']['home']['score']=5;game['teams']['away']['score']=3
    write(root/'today-final.json',today)
    tomorrow = (datetime.fromisoformat(info['benchmark_at'])+timedelta(days=1)).date().isoformat()
    planned = json.loads((root/'next-source.json').read_bytes());planned['dates'][0]['date']=tomorrow
    for game in planned['dates'][0]['games']:
        game['gamePk']+=1000;game['officialDate']=tomorrow;game['gameDate']=tomorrow+'T20:00:00Z'
    write(root/'tomorrow-source.json',planned);sources[tomorrow]='tomorrow-source.json'
    write(support/'sources.json', sources);write(support/'provider.json', {})
    def git(*args):subprocess.run(['git',*args],cwd=root,check=True,stdout=subprocess.DEVNULL)
    subprocess.run(['git','init','--bare','--quiet',str(support/'origin.git')],check=True)
    git('remote','set-url','origin',str(support/'origin.git'))
    git('update-ref','refs/heads/codex/operations',info['source_commit'])
    git('symbolic-ref','HEAD','refs/heads/codex/operations')
    for name,value in (('user.name','Synthetic Benchmark'),('user.email','fixture@example.invalid'),
                       ('commit.gpgsign','false'),('core.hooksPath','/dev/null')):git('config',name,value)
    git('add','-f','--all')
    subprocess.run(['git','commit','-qm','Seed isolated synthetic transaction fixture'],cwd=root,check=True,
                   env={**os.environ,'GIT_AUTHOR_DATE':'2026-12-01T00:00:00Z','GIT_COMMITTER_DATE':'2026-12-01T00:00:00Z'})
    git('push','--quiet','--set-upstream','origin','HEAD:codex/operations')
    env = environment(root,support,info['benchmark_at'])
    write(support/'registration.json',{'seed_root':str(root),'active_root':str(root)})
    with (support/'preparation.log').open('w') as output:
        process = subprocess.Popen([sys.executable,str(support/'benchmark_transaction.py'),'worker',str(root),'--stage','seed'],
            cwd=root,env=env,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
        started = time.perf_counter()
        while not (support/'interrupt-ready.json').exists():
            if process.poll() is not None:raise RuntimeError('Fixture seed failed; inspect '+str(support/'preparation.log'))
            if time.perf_counter()-started > 540:os.killpg(process.pid,signal.SIGTERM);process.wait();raise TimeoutError('Fixture setup exceeded 540 seconds')
            time.sleep(.1)
        os.killpg(process.pid,signal.SIGTERM);process.wait()
    try:
        os.killpg(process.pid,0)
        raise RuntimeError('Interrupted process group remains alive')
    except ProcessLookupError:
        pass
    write(support/'interruption.json',{'synthetic_only':True,'fault_injection':'external SIGTERM after actual local intent push',
          'returncode':process.returncode,'process_group_gone':True,'receipt_not_appended':True,
          'preparation_wall_seconds':time.perf_counter()-started,'not_a_ten_minute_timeout_measurement':True})
    (support/'trace.jsonl').write_text('')
    return support


def tree_rss(pid):
    """Linux sampled descendant RSS; other platforms report child high-water separately."""
    if not Path('/proc').is_dir():return None
    rows = {}
    for folder in Path('/proc').iterdir():
        if not folder.name.isdigit():continue
        try:
            fields = dict(line.split(':',1) for line in (folder/'status').read_text().splitlines() if ':' in line)
            rows[int(folder.name)] = (int(fields['PPid']),int(fields.get('VmRSS','0 kB').split()[0])*1024)
        except (OSError,ValueError,KeyError):continue
    selected = {pid}
    while True:
        children = {child for child,(parent,_) in rows.items() if parent in selected}
        added = children-selected
        if not added:break
        selected.update(added)
    return sum(rows.get(child,(0,0))[1] for child in selected)


def run(root, support, moment, seconds, log_name):
    env = environment(root,support,moment);start = time.perf_counter();peak = None;timeout = False
    with (support/log_name).open('w') as output:
        process = subprocess.Popen([sys.executable,str(support/'benchmark_transaction.py'),'worker',str(root),'--stage','run'],
                                   cwd=root,env=env,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
        while process.poll() is None:
            rss = tree_rss(process.pid)
            if rss is not None:peak = max(peak or 0,rss)
            if time.perf_counter()-start >= seconds:
                timeout = True;os.killpg(process.pid,signal.SIGTERM);break
            time.sleep(.1)
        process.wait()
    return {'wall_seconds':time.perf_counter()-start,'returncode':process.returncode,'timed_out':timeout,
            'sampled_peak_tree_rss_bytes':peak,
            'log':log_name}


def inspect(root,support,moment):
    content = subprocess.check_output([sys.executable,str(support/'benchmark_transaction.py'),'worker',str(root),'--stage','inspect'],
                cwd=root,env=environment(root,support,moment),text=True)
    return json.loads(content.splitlines()[-1])


def measure(root, support, seconds):
    info = fixture(root);moment = datetime.fromisoformat(info['benchmark_at'])+timedelta(days=1)
    cloning = time.perf_counter()
    recovered = support/'fresh-clone'
    subprocess.run(['git','clone','--quiet','--branch','codex/operations',str(support/'origin.git'),str(recovered)],check=True)
    for name,value in (('user.name','Synthetic Benchmark'),('user.email','fixture@example.invalid'),
                       ('commit.gpgsign','false'),('core.hooksPath','/dev/null')):
        subprocess.run(['git','config',name,value],cwd=recovered,check=True)
    write(support/'registration.json',{'seed_root':str(root),'active_root':str(recovered)})
    root = recovered
    clone_seconds = time.perf_counter()-cloning
    os.environ['MLB_TRANSACTION_SUPPORT'] = str(support)
    before = inspect(root,support,moment.isoformat())
    initial = json.loads((support/'initial.json').read_bytes())
    assert before['pending']==initial['intent'] and before['receipts']==initial['receipt_count'],before
    first = run(root,support,moment.isoformat(),seconds,'transaction.log')
    if first['returncode']:
        report = {'synthetic_only':True,'status':'timed_out' if first['timed_out'] else 'failed',
                  'measurement':first,'source_commit':info['source_commit'],'hardware':platform.platform(),
                  'stages':[json.loads(line) for line in (support/'trace.jsonl').read_text().splitlines()]}
        write(support/'transaction_report.json',report)
        print(json.dumps({'status':report['status'],'report':str(support/'transaction_report.json')}))
        raise SystemExit(1)
    state = inspect(root,support,moment.isoformat())
    stages = [json.loads(line) for line in (support/'trace.jsonl').read_text().splitlines()]
    counts = {envelope:{name:sum(row['stage']==name and row['envelope']==envelope for row in stages)
              for name in ('immutable_rebuild','evaluate_current','write_reconciliation','publisher')}
              for envelope in ('ordinary','recovery')}
    assert counts['ordinary']=={'immutable_rebuild':3,'evaluate_current':2,'write_reconciliation':2,'publisher':1},counts
    assert counts['recovery']=={'immutable_rebuild':3,'evaluate_current':1,'write_reconciliation':1,'publisher':1},counts
    assert state['pending'] is None and state['report_inputs_current'] and state['clean'] and state['head']==state['remote_head'],state
    assert state['receipts']==initial['receipt_count']+2 and initial['intent']['event_id'] in state['completed_intents'] and state['duplicate_forecast_ids']==0,state
    assert state['prefixes_preserved'] and state['failed_refresh_results']>0,state
    assert state['reconciliation']['acknowledged_source_commit'] and state['reconciliation']['durability_verified_by_cutoff'] and not state['reconciliation']['evidence_changed_since_acknowledgment'],state
    assert state['membership_forecasts']>before['membership_forecasts'],state
    assert len([row for row in stages if row['stage']=='verify' and row['status']=='failed'])==1,stages
    assert 'Public asset differs: /index.html' in (support/'transaction.log').read_text()
    ordinary = first['wall_seconds']-sum(row['wall_seconds'] for row in stages if row['stage']=='finish_publication' and row['envelope']=='recovery')
    report = {'synthetic_only':True,'status':'passed','source_commit':info['source_commit'],'hardware':platform.platform(),
        'cpu_count':os.cpu_count(),'fresh_clone_setup_seconds':clone_seconds,
        'harness_sha256':{name:hashlib.sha256((support/name).read_bytes()).hexdigest() for name in ('benchmark_transaction.py','node.cjs')},
        'fixture_manifest_sha256':hashlib.sha256((root/MARKER).read_bytes()).hexdigest(),
        'seeded_receipt_provenance':json.loads((support/'seeded-receipts.json').read_bytes()),
        'python':sys.version,'fixture':{'base_games':info['base_games'],'witness_stress':info.get('witness_stress')},
        'successful_recovery_then_ordinary':first,'ordinary_estimated_wall_seconds':ordinary,'stage_counts':counts,
        'stages':stages,'final_success_state':state,'interruption':json.loads((support/'interruption.json').read_bytes()),
        'fresh_clone_retained_original_intent':True,
        'bytes':{name:(root/name).stat().st_size for name in ('forecast_ledger.jsonl','t1_forecast_ledger.jsonl',
         'game_observations.jsonl','outcome_ledger.jsonl','cache/t1/day_witnesses.jsonl')},
        'git_bytes':sum(path.stat().st_size for path in (root/'.git').rglob('*') if path.is_file()),
        'local_bare_remote_bytes':sum(path.stat().st_size for path in (support/'origin.git').rglob('*') if path.is_file()),
        'git_archive_calls':sum(row['stage']=='git_archive' for row in stages),
        'git_archive_bytes':sum(row.get('bytes',0) for row in stages if row['stage']=='git_archive'),
        'public_bytes':sum(path.stat().st_size for path in Path(json.loads((support/'provider.json').read_bytes())['assets']).rglob('*') if path.is_file()),
        'public_asset_count':sum(path.is_file() for path in Path(json.loads((support/'provider.json').read_bytes())['assets']).rglob('*')),
        'request_counts':{kind:sum(row['stage']==kind for row in stages) for kind in
            ('source_http','public_http','provider_metadata','repository_metadata')},
        'request_response_bytes':{kind:sum(row.get('bytes',0) for row in stages if row['stage']==kind)
            for kind in ('source_http','public_http')},
        'projected_ordinary_rounded_job_minutes':math.ceil(ordinary/60),
        'external_substitutions':['GitHub repository metadata/remote identity with real private-writer decisions and local bare transport','cached source HTTP','publisher executable/local assets',
          'public HTTP/provider metadata','Python/Node clocks and synthetic Git dates'],
        'validators_mocked':False,'excludes':['fixture preparation','hosted hardware/setup','network latency/provider behavior',
          'actual GitHub privacy/durability/billing','primary checkpoint/bootstrap']}
    write(support/'transaction_report.json',report)
    print(json.dumps({'report':str(support/'transaction_report.json'),'wall_seconds':first['wall_seconds'],
          'ordinary_seconds':ordinary,'interrupted_intent_recovered_from_fresh_clone':True},indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('prepare','measure','all','worker'))
    parser.add_argument('fixture',type=Path)
    parser.add_argument('--days',type=int,default=160)
    parser.add_argument('--seconds',type=float,default=540)
    parser.add_argument('--stage',choices=('seed','run','inspect'))
    args = parser.parse_args();root = args.fixture.resolve()
    if not math.isfinite(args.seconds) or args.seconds<=0:
        parser.error('--seconds must be positive and finite')
    support = root.parent/(root.name+'-transaction-support')
    if args.action in ('prepare','all'):
        support = prepare(root,args.days)
        print(json.dumps({'status':'synthetic_interruption_prepared','fixture':str(root),'support':str(support)}))
    if args.action in ('measure','all'):measure(root,support,args.seconds)
    if args.action=='worker':worker(root,args.stage)


if __name__=='sitecustomize':
    install_hooks()
elif __name__=='__main__':
    main()
