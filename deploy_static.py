"""Publish the allowlisted static export without a Worker script or Functions."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from build_static import build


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
        config = root / 'wrangler.json'
        config.write_text(json.dumps({
            'name': 'mlbpredictions', 'compatibility_date': '2026-11-12',
            'workers_dev': True, 'preview_urls': False,
            'assets': {'directory': str(assets), 'not_found_handling': '404-page'},
        }))
        command = [str(Path(args.wrangler).resolve()), 'deploy', '--config', str(config)]
        if args.dry_run:
            command += ['--dry-run', '--outdir', str(root / 'dry-run')]
        # No main, bindings or run_worker_first: Wrangler uploads assets-only metadata, not server code.
        subprocess.run(command, cwd=root, env={**os.environ, 'WRANGLER_SEND_METRICS': 'false'}, check=True)


if __name__ == '__main__':
    main()
