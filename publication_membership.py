"""Read-only membership in verified public releases, independent of later ledger appends."""
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent
PUBLIC_URL = 'https://mlbpredictions.happybuddha1008.workers.dev'


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.tzinfo is None:
        raise ValueError('Publication time requires a timezone')
    return parsed.astimezone(timezone.utc)


@lru_cache(maxsize=16)
def legacy_archive(root, source_commit):
    """Only pre-membership receipts need an exact historical rebuild."""
    content = subprocess.check_output(['git', 'archive', source_commit], cwd=root)
    with tempfile.TemporaryDirectory(prefix='mlb-publication-membership-') as folder:
        snapshot = Path(folder)
        with tarfile.open(fileobj=io.BytesIO(content)) as archive:
            archive.extractall(snapshot)
        output = snapshot / 'verified-export'
        subprocess.run([sys.executable, str(snapshot / 'build_static.py'), '--output', str(output)],
                       check=True, capture_output=True, text=True,
                       env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
        path = output / 'api/forecasts.json'
        return path.read_bytes() if path.exists() else None


def verified_membership(root=ROOT, receipts=None, as_of=None):
    root = Path(root)
    history = os.environ.get('MLB_HISTORY_REPOSITORY', str(root))
    if receipts is None:
        path = root / 'publication_receipts.jsonl'
        receipts = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    cutoff = timestamp(as_of) if isinstance(as_of, str) else as_of
    memberships = {}
    for receipt in receipts:
        if receipt.get('kind') != 'verified_publication' or receipt.get('public_url') != PUBLIC_URL:
            raise ValueError('Unsupported publication receipt')
        verified = timestamp(receipt['verified_at'])
        if cutoff is not None and verified > cutoff:
            continue
        source = receipt['source_commit']
        if not re.fullmatch(r'[a-f0-9]{40,64}', source):
            raise ValueError('Publication source must be an immutable full commit')
        entries = receipt.get('forecast_membership')
        if entries is None:
            expected = receipt.get('public_assets_sha256', {}).get('/api/forecasts.json')
            if not expected:
                continue
            content = legacy_archive(history, source)
            if content is None or hashlib.sha256(content).hexdigest() != expected:
                raise ValueError('Historical public archive does not match its receipt')
            archive = json.loads(content)
            if archive['ledger_sha256'] != receipt['ledger_sha256']:
                raise ValueError('Historical ledger identity differs from its receipt')
            entries = [{'forecast_event_id': row['event_id'], 'forecast_type': row['forecast_type'],
                        'artifact_sha256': row['artifact_sha256'], 'issued_at': row['issued_at'],
                        'public_path': '/api/forecasts.json', 'public_sha256': expected}
                       for row in archive['forecasts']]
        for entry in entries:
            if (not re.fullmatch(r'[a-f0-9]{64}', entry['forecast_event_id'])
                    or not re.fullmatch(r'[a-f0-9]{64}', entry['artifact_sha256'])
                    or entry['forecast_type'] not in ('preseason_prior', 'experimental_shadow_t1')
                    or receipt['public_assets_sha256'].get(entry['public_path']) != entry['public_sha256']
                    or timestamp(entry['issued_at']) > verified):
                raise ValueError('Invalid verified forecast membership')
            key = entry['forecast_event_id'], entry['forecast_type'], entry['artifact_sha256']
            record = {**entry, 'verified_at': receipt['verified_at'], 'source_commit': source,
                      'deployment_id': receipt['deployment_id'], 'public_url': PUBLIC_URL}
            if key not in memberships or verified < timestamp(memberships[key]['verified_at']):
                memberships[key] = record
    return sorted(memberships.values(), key=lambda row: (row['forecast_type'], row['forecast_event_id']))
