"""Refresh-volume stress must preserve old forecast proofs and use real witnesses."""
from datetime import date, timedelta
import json
from pathlib import Path
import tempfile
import unittest

from benchmark_season import add_refresh_witnesses, MARKER, write
from capture_forecasts import read_ledger
from capture_shadow import save_day
from test_capture_shadow import source


class BenchmarkRefreshTests(unittest.TestCase):
    def test_cadence_stress_preserves_prefix_forecasts_and_valid_identities(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cache = root / 'cache/t1'
            cutoff = '2027-03-25T16:00:00+00:00'
            write(root / MARKER, {'synthetic_only': True, 'fixture_root': str(root), 'benchmark_at': cutoff})
            day = date(2027, 1, 1)
            while day < date(2027, 3, 25):
                save_day(source(day.isoformat()), day.isoformat(),
                         (day + timedelta(days=1)).isoformat() + 'T10:00:00+00:00', cache)
                day += timedelta(days=1)
            ledger = cache / 'day_witnesses.jsonl'
            before = ledger.read_bytes()
            forecasts = root / 't1_forecast_ledger.jsonl'
            forecasts.write_bytes(b'')
            add_refresh_witnesses(root)
            rows = read_ledger(ledger, 'verified_day')
            info = json.loads((root / MARKER).read_bytes())['witness_stress']
            self.assertTrue(ledger.read_bytes().startswith(before))
            self.assertEqual(forecasts.read_bytes(), b'')
            # Jan 2–Mar 23: 81 daily attempts. Mar 24: four. Mar 25 before 16:00: three.
            self.assertEqual(info['planned_attempts'], 88)
            self.assertEqual(info['total_witness_count'], len(rows))
            added = rows[info['base_witness_count']:]
            self.assertEqual(len(added), info['additional_refresh_count'])
            self.assertGreater(len({row['batch']['official_date'] for row in added}), 70)
            self.assertLess(info['refresh_observed_through'], cutoff)
            for row in added:
                self.assertTrue(row['batch']['batch_complete'])
                self.assertLess(row['batch']['official_date'], row['recorded_at'][:10])
                self.assertTrue((cache / (row['batch']['source_sha256'] + '.json')).exists())
            self.assertEqual(info['witness_bytes'], ledger.stat().st_size)


if __name__ == '__main__':
    unittest.main()
