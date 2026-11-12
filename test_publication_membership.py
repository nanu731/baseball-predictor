"""Synthetic receipt cases stay local; historical release reconstruction is read-only."""
import copy
import json
from pathlib import Path
import unittest
from publication_membership import verified_membership

ROOT = Path(__file__).resolve().parent


class MembershipTests(unittest.TestCase):
    def receipt(self, at='2026-11-12T20:00:00Z'):
        return {'kind': 'verified_publication', 'public_url': 'https://mlbpredictions.happybuddha1008.workers.dev',
                'verified_at': at, 'source_commit': 'a' * 40, 'deployment_id': 'synthetic-test-only',
                'public_assets_sha256': {'/api/forecasts.json': 'b' * 64},
                'forecast_membership': [{'forecast_event_id': 'c' * 64, 'forecast_type': 'preseason_prior',
                   'artifact_sha256': 'd' * 64, 'issued_at': '2026-11-12T19:00:00Z',
                   'public_path': '/api/forecasts.json', 'public_sha256': 'b' * 64}]}

    def test_earliest_membership_survives_unrelated_capture_and_settlement(self):
        first = self.receipt()
        later = self.receipt('2026-11-12T21:00:00Z')
        later['ledger_sha256'] = {'outcome_ledger.jsonl': 'e' * 64}
        extra = copy.deepcopy(later['forecast_membership'][0]); extra['forecast_event_id'] = 'f' * 64
        later['forecast_membership'].append(extra)
        rows = verified_membership(receipts=[first, later])
        original = next(row for row in rows if row['forecast_event_id'] == 'c' * 64)
        self.assertEqual(original['verified_at'], first['verified_at'])
        self.assertEqual(len(rows), 2)
        self.assertEqual(len(verified_membership(receipts=[first, later], as_of='2026-11-12T20:30:00Z')), 1)

    def test_invalid_identity_public_bytes_or_chronology_rejected(self):
        for change in [lambda r: r.update(source_commit='short'),
                       lambda r: r['forecast_membership'][0].update(public_sha256='0' * 64),
                       lambda r: r['forecast_membership'][0].update(issued_at='2026-11-13T00:00:00Z')]:
            receipt = self.receipt(); change(receipt)
            with self.assertRaises(ValueError):
                verified_membership(receipts=[receipt])

    def test_actual_legacy_release_membership_rebuilt_without_rewriting_receipts(self):
        before = (ROOT / 'publication_receipts.jsonl').read_bytes()
        rows = verified_membership(ROOT)
        actual = [json.loads(line) for line in (ROOT / 'forecast_ledger.jsonl').read_text().splitlines()]
        self.assertEqual({row['forecast_event_id'] for row in rows}, {row['event_id'] for row in actual})
        self.assertTrue(all(row['verified_at'] == '2026-11-12T18:54:53.229Z' for row in rows))
        self.assertEqual((ROOT / 'publication_receipts.jsonl').read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
