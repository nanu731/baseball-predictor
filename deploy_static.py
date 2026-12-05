"""Publish the allowlisted static export with the schedule Worker."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from build_static import build


def publish_assets(assets, wrangler, dry_run=False, source=Path(__file__).resolve().parent):
    assets = Path(assets).resolve()
    if not (assets / 'index.html').is_file() or (assets / '_worker.js').exists() or (assets / 'functions').exists():
        raise ValueError('Publish a validated static export with no server entry or Functions')
    with tempfile.TemporaryDirectory(prefix='mlb-static-config-') as folder:
        root = Path(folder)
        config = root / 'wrangler.json'
        settings = {
            'name': 'mlbpredictions', 'compatibility_date': '2026-11-12',
            'workers_dev': True, 'preview_urls': False,
            'assets': {'directory': str(assets), 'not_found_handling': '404-page'},
        }
        entry = Path(source) / 'schedule_worker.mjs'
        if entry.is_file():  # Earlier immutable releases were assets-only.
            for name in ('schedule_worker.mjs', 'worker.mjs', 'static_schedule.mjs'):
                shutil.copyfile(entry.parent / name, root / name)
            settings['main'] = entry.name
            settings['assets']['run_worker_first'] = ['/api/schedule']
        config.write_text(json.dumps(settings))
        command = [str(Path(wrangler).resolve()), 'deploy', '--config', str(config)]
        if dry_run:
            command += ['--dry-run', '--outdir', str(root / 'dry-run')]
        # The asset directory contains only the validated export.
        result = subprocess.run(command, cwd=root, env={**os.environ, 'WRANGLER_SEND_METRICS': 'false'},
                                check=True, capture_output=True, text=True)
        return result.stdout + result.stderr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wrangler', default=shutil.which('wrangler'), help='Existing Wrangler executable; no packages are installed')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if not args.wrangler:
        parser.error('Provide --wrangler pointing to an existing installation.')
    with tempfile.TemporaryDirectory(prefix='mlb-static-publish-') as folder:
        root = Path(folder)
        assets = build(root / 'public')
        print(publish_assets(assets, args.wrangler, args.dry_run), end='')


if __name__ == '__main__':
    main()
