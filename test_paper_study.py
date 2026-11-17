import copy
import json
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from capture_forecasts import digest, encoded, schedule_games
from test_capture_forecasts import game, payload
from test_capture_markets import Clock, odds
import test_daily_picks


class PaperStudyTests(unittest.TestCase):
    def fixture(self, root, game_ids=(1001,)):
        from capture_markets import capture
        raw=json.loads(payload(*[game(game_id=identity,start=f'2027-04-01T{19+index}:00:00Z') for index,identity in enumerate(game_ids)]))
        games=schedule_games(raw,'2027-04-01')
        _,p0,runs=test_daily_picks.DailyPicksTest().fixture()
        for rows in (p0['preseason_matchups'],runs['matchups']):
            rows[0].update(home_team_id='LAN',away_team_id='CHN')
        for name,value in [('preseason_artifact.json',p0),('run_distribution_artifact.json',runs)]:
            (root/name).write_bytes(encoded(value))
        Clock.current=datetime(2027,4,1,12,tzinfo=timezone.utc)
        quotes_input=[odds(identity=f'synthetic-{index}',start=item['scheduled_start']) for index,item in enumerate(games)]
        for quote in quotes_input:quote['bookmakers'][0]['markets'][0]['outcomes'][0]['price']=100
        with patch.dict(os.environ,{'ODDS_API_KEY':'synthetic','MLB_ODDS_FREE_PLAN_VERIFIED':'true'}), patch('capture_markets.datetime',Clock), patch('capture_markets.fetch_odds',return_value=(encoded(quotes_input),{'x-requests-remaining':'497','x-requests-used':'3','x-requests-last':'3'})):
            quotes=capture(root,Clock.current,games)
        return dict(official_date='2027-04-01',issued_at=Clock.current.isoformat(),raw_schedule=raw,
                    schedule=games,schedule_sha256=digest(encoded(raw)),quotes=quotes,
                    artifact_sha256={name:digest((root/name).read_bytes()) for name in ('preseason_artifact.json','run_distribution_artifact.json')})

    def test_first_observed_decision_survives_later_snapshot_and_unknown_settlement(self):
        from paper_study import record_snapshot, report
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);record=self.fixture(root)
            first=record_snapshot(root,record,record['issued_at'])
            changed=copy.deepcopy(record);changed['issued_at']='2027-04-01T12:05:00Z'
            record_snapshot(root,changed,changed['issued_at'])
            result=report(root)
            self.assertEqual(result['observations'],2)
            self.assertEqual(result['selections'],1)
            self.assertEqual(result['decisions'][0]['selection']['decimal_price'],2)
            self.assertEqual(result['unresolved'],1)
            self.assertEqual(result['book_coverage']['DraftKings']['games_with_moneyline'],1)
            self.assertEqual(result['book_coverage']['FanDuel']['games_without_moneyline'],1)
            self.assertIsNone(result['roi'])
            self.assertEqual(result['actual_stake'],0)
            self.assertEqual(result['decisions'][0]['snapshot_id'],first)
            with self.assertRaises(ValueError):record_snapshot(root,record,'2027-04-01T20:00:00Z')
            path=next((root/'cache/paper').glob('*.snapshot.json'))
            path.write_text('{}')
            with self.assertRaises(ValueError):report(root)

    def test_scores_use_matched_games_without_settling_bets(self):
        from paper_study import report, record_snapshot
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);record=self.fixture(root)
            record_snapshot(root,record,record['issued_at'])
            decision=report(root)['decisions'][0]
            outcome={key:decision[key] for key in ('game_id','official_date','home_team_id','away_team_id','scheduled_start')}
            outcome.update(home_win=1,recorded_at='2027-04-02T12:00:00Z')
            result=report(root,[outcome])
            self.assertEqual(result['probability_comparisons']['DraftKings']['n'],1)
            self.assertEqual(result['probability_comparisons']['selected']['n'],1)
            self.assertIsNone(result['probability_comparisons']['DraftKings']['paired_log_loss_95'])
            self.assertIsNone(result['probability_comparisons']['DraftKings']['calibration'][0]['block_gap_95'])
            from paper_study import occupied_blocks
            self.assertEqual(occupied_blocks(['2027-04-01','2027-06-01']),2)
            self.assertIsNone(result['roi'])
            self.assertEqual(result['unresolved'],1)
            self.assertEqual(result['observed_price_movement'],[])
            outcome['scheduled_start']='2027-04-02T19:00:00Z'
            self.assertIsNone(report(root,[outcome])['probability_comparisons']['DraftKings'])

    def test_wins_losses_and_pushes_use_flat_units(self):
        from paper_study import settle, report, record_snapshot
        for result,profit in [('win',1),('loss',-1),('push',0)]:
            with self.subTest(result=result),tempfile.TemporaryDirectory() as folder:
                root=Path(folder);record=self.fixture(root)
                record_snapshot(root,record,record['issued_at'])
                selection=report(root)['decisions'][0]['selection_id']
                settle(root,selection,result,jurisdiction='synthetic',rules_url='https://example.com/rules',outcome_url='https://example.com/result',reviewed_at='2027-04-02T12:00:00Z')
                self.assertEqual(report(root)['net_units'],profit)
                self.assertEqual(report(root)['roi'],profit)

    def test_drawdown_orders_settlement_times_across_utc_offsets(self):
        from paper_study import settle, report, record_snapshot
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);record=self.fixture(root,(1001,1002,1003))
            record_snapshot(root,record,record['issued_at'])
            rows=report(root)['decisions']
            for row,result,at in zip(rows,['win','loss','loss'],['2027-04-02T03:00:00Z','2027-04-02T05:00:00+01:00','2027-04-02T02:00:00-03:00']):
                settle(root,row['selection_id'],result,jurisdiction='synthetic',rules_url='https://example.com/rules',outcome_url='https://example.com/result',reviewed_at=at)
            self.assertEqual(report(root)['max_drawdown_units'],2)

    def test_refunds_and_conflicting_settlements(self):
        from paper_study import settle, report, record_snapshot
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);record=self.fixture(root)
            record_snapshot(root,record,record['issued_at'])
            selection=report(root)['decisions'][0]['selection_id']
            evidence=dict(jurisdiction='synthetic test jurisdiction',rules_url='https://example.com/rules',outcome_url='https://example.com/result',reviewed_at='2027-04-02T12:00:00Z')
            settle(root,selection,'void',**evidence)
            result=report(root)
            self.assertEqual(result['refunds'],1)
            self.assertEqual(result['net_units'],0)
            self.assertEqual(result['settled_stake_units'],1)
            self.assertEqual(result['roi'],0)
            with self.assertRaises(ValueError):settle(root,selection,'win',**evidence)
            with self.assertRaises(ValueError):settle(root,'missing','loss',**evidence)


if __name__=='__main__':unittest.main()
