"""INACTIVE legacy dynamic publisher. Use deploy_static.py for the supported $0 site."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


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


if __name__ == '__main__':
    main()
