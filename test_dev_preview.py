"""The supported local preview must serve actual public evidence, never source."""
import json
import os
from pathlib import Path
import re
import selectors
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent


class PreviewTests(unittest.TestCase):
    def test_preview_exports_retained_evidence_and_cleans_up(self):
        process = subprocess.Popen(
            ['node', str(ROOT / 'dev_app.mjs'), '0'], cwd=ROOT,
            env={**os.environ, 'MLB_PYTHON': sys.executable},
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)
        output = b''
        export = None
        match = None
        try:
            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ)
                deadline = time.monotonic() + 60
                while time.monotonic() < deadline:
                    if selector.select(timeout=1):
                        chunk = os.read(process.stdout.fileno(), 65536)
                        if not chunk:
                            break
                        output += chunk
                    match = re.search(rb'http://127\.0\.0\.1:(\d+)/', output)
                    if match:
                        break
                self.assertIsNotNone(match, output.decode())
            base = 'http://127.0.0.1:' + match[1].decode()
            export = Path(re.search(rb'Static export: ([^\r\n]+)', output)[1].decode())
            def read(path):
                with urlopen(base + path, timeout=5) as response:
                    return response.read()
            archive = json.loads(read('/api/forecasts.json'))
            actual = [json.loads(line) for line in (ROOT / 'forecast_ledger.jsonl').read_text().splitlines()]
            self.assertEqual([r['event_id'] for r in archive['forecasts']], [r['event_id'] for r in actual])
            model = json.loads(read('/api/model.json'))
            self.assertEqual(model['archive_summary']['forecast_records'], len(actual))
            for day in model['archive_files']:
                self.assertEqual(read('/api/forecast-days/' + day + '.json'), (export / 'api/forecast-days' / (day + '.json')).read_bytes())
            self.assertEqual(read('/app.mjs'), (export / 'app.mjs').read_bytes())
            for path in ('/.git/config', '/operate.py', '/data/preseason_team_totals.csv'):
                with self.assertRaises(HTTPError) as error:
                    read(path)
                self.assertEqual(error.exception.code, 404)
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            process.stdout.close()
        self.assertEqual(process.returncode, 0)
        self.assertFalse(export.exists())

    def test_invalid_port_fails_before_build(self):
        result = subprocess.run(['node', str(ROOT / 'dev_app.mjs'), '65536'], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Usage:', result.stderr)

    def test_missing_interpreter_reports_failure_and_removes_temporary_export(self):
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(
                ['node', str(ROOT / 'dev_app.mjs')], capture_output=True, text=True, timeout=10,
                env={**os.environ, 'MLB_PYTHON': str(Path(folder) / 'missing-python'), 'TMPDIR': folder})
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Preview failed:', result.stderr)
            self.assertEqual(list(Path(folder).iterdir()), [])


if __name__ == '__main__':
    unittest.main()
