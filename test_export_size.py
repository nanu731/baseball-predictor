"""Clearly synthetic season-size fixtures; never written into real ledgers or published."""
from datetime import date, timedelta
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_static


class ExportSizeTests(unittest.TestCase):
    def test_2400_shadow_records_keep_full_witnesses_and_raw_state_private(self):
        p0=json.loads((build_static.ROOT/'forecast_ledger.jsonl').read_text().splitlines()[0])
        status=json.loads((build_static.ROOT/'t1_capture_status.json').read_text())
        template={**p0,'forecast_type':'experimental_shadow_t1','state_sha256':'a'*64,
                  'witness_ledger_sha256':'b'*64,'witness_ids':['c'*64]*200,
                  'processed_through_date':'2027-03-31','intended_cutoff_at':p0['scheduled_start'],
                  'early_lead_minutes':0,'paired_p0':p0,'publication_verified':False,
                  'raw_state':{'private':'PRIVATE_STATE_MUST_NOT_EXPORT'}}
        rows=[{**template,'game_id':1000000+i,'event_id':f'{i:064x}'} for i in range(2400)]
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            raw=''.join(json.dumps(row,separators=(',',':'))+'\n' for row in rows)
            self.assertGreater(len(raw.encode()),25_000_000)
            (root/'t1_forecast_ledger.jsonl').write_text(raw)
            (root/'t1_capture_status.json').write_text(json.dumps({**status,'recorded_shadow_forecasts':2400}))
            with patch.object(build_static,'ROOT',root), patch('capture_shadow.validate_shadow_archive',return_value={'validated_forecasts':2400,'artifact_sha256':status['artifact_sha256']}), patch('capture_forecasts.read_ledger',return_value=rows):
                exported=build_static.public_shadow()
            body=json.dumps(exported,separators=(',',':'))
            self.assertLess(len(body.encode()),20_000_000)
            self.assertNotIn('witness_ids',body)
            self.assertNotIn('PRIVATE_STATE_MUST_NOT_EXPORT',body)
            self.assertTrue(all(row['witness_count']==200 for row in exported['forecasts']))

    def test_season_archive_partitions_bound_daily_loading(self):
        actual=build_static.public_forecasts()
        forecasts=[];observations=[];outcomes=[]
        for i in range(2400):
            day=(date(2027,4,1)+timedelta(days=i%162)).isoformat();game=1000000+i
            forecasts.append({**actual['forecasts'][0],'game_id':game,'official_date':day})
            for revision in range(5):
                observations.append({**actual['observations'][0],'game_id':game,'official_date':day,'event_id':f'{i*5+revision:064x}'})
            outcomes.append({**observations[-1],'kind':'outcome','state':'completed','home_score':1,'away_score':0,'home_win':1})
        archive={**actual,'forecasts':forecasts,'observations':observations,'outcomes':outcomes}
        self.assertLess(len(json.dumps(archive).encode()),20_000_000)
        days=build_static.forecast_days(archive,[],[])
        self.assertEqual(len(days),162)
        self.assertLess(max(len(json.dumps(day).encode()) for day in days.values()),512_000)


if __name__=='__main__':
    unittest.main()
