"""INACTIVE legacy dynamic publisher. Use deploy_static.py for the supported $0 site."""
import argparse
import json
from pathlib import Path
import re
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parent
ACCOUNT = '1404ccd7b11a86f39532ef6a6b4bcf7a'
SCRIPT = 'mlbpredictions'


def build_entry():
    assets = {}
    for name, mime in [('index.html', 'text/html; charset=utf-8'), ('styles.css', 'text/css; charset=utf-8'), ('app.mjs', 'text/javascript; charset=utf-8')]:
        assets['/' if name == 'index.html' else '/' + name] = {'body': (ROOT / name).read_text(), 'type': mime}
    artifacts = {}
    for key, filename in [('artifact', 'model_artifact.json'), ('metrics', 'model_metrics.json'), ('replay', 'holdout_predictions.json'), ('preseasonArtifact', 'preseason_artifact.json'), ('preseasonMetrics', 'preseason_metrics.json'), ('preseasonReplay', 'preseason_holdout_predictions.json')]:
        artifacts[key] = json.loads((ROOT / filename).read_text())
    assert artifacts['artifact'] and artifacts['metrics'] and artifacts['replay'], 'Real model artifacts required for publishing'
    return 'import {createHandler} from "./worker.mjs";\nconst handler=createHandler(' + json.dumps({'assets': assets, **artifacts}, separators=(',', ':')) + ');\nexport default {fetch:handler};\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    entry = build_entry()
    print('Deployment bundle bytes:', len(entry.encode()))
    if args.check:
        return
    raise RuntimeError('Legacy dynamic publishing is inactive. Use deploy_static.py for static-only hosting.')
    config = Path.home() / 'Library/Preferences/.wrangler/config/default.toml'
    match = re.search(r'^oauth_token\s*=\s*"([^"]+)"', config.read_text(), re.M)
    if not match:
        raise RuntimeError('Existing Cloudflare OAuth login required')
    token = match[1]

    def api(path, method='GET', data=None, content_type='application/json'):
        request = urllib.request.Request('https://api.cloudflare.com/client/v4/accounts/' + ACCOUNT + path, method=method, data=data, headers={'Authorization': 'Bearer ' + token, 'Content-Type': content_type})
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.load(response)
        if not result.get('success'):
            raise RuntimeError('Cloudflare rejected deployment: ' + str(result.get('errors')))
        return result.get('result')

    subdomain = api('/workers/subdomain')['subdomain']
    # This account's existing NBA Worker is never written by this script.
    boundary = uuid.uuid4().hex
    parts = []
    def part(name, content, mime):
        parts.append((f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; filename="{name}"\r\nContent-Type: {mime}\r\n\r\n' + content + '\r\n').encode())
    part('metadata', json.dumps({'main_module': 'entry.mjs', 'compatibility_date': '2026-11-12', 'bindings': []}), 'application/json')
    part('entry.mjs', entry, 'application/javascript+module')
    part('worker.mjs', (ROOT / 'worker.mjs').read_text(), 'application/javascript+module')
    api('/workers/scripts/' + SCRIPT, 'PUT', b''.join(parts) + f'--{boundary}--\r\n'.encode(), 'multipart/form-data; boundary=' + boundary)
    api('/workers/scripts/' + SCRIPT + '/subdomain', 'POST', json.dumps({'enabled': True, 'previews_enabled': False}).encode())
    print('Published https://' + SCRIPT + '.' + subdomain + '.workers.dev/')


if __name__ == '__main__':
    main()
