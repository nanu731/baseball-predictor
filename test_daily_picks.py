"""Market probabilities, pushes and daily selection boundaries."""
import unittest
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
from daily_picks import build_day, comparison, settlement, collect_daily_picks


class DailyPicksTest(unittest.TestCase):
    def test_expected_value_uses_actual_price_and_returns_push_stake(self):
        positive=comparison('h2h','home',None,(.6,0,.4),2,2)
        negative=comparison('h2h','home',None,(.6,0,.4),1.5,2)
        neutral=comparison('h2h','home',None,(.5,0,.5),2,2)
        self.assertAlmostEqual(positive['expected_return']*100,20)
        self.assertAlmostEqual(negative['expected_return']*100,-10)
        self.assertAlmostEqual(neutral['expected_return'],0)
        self.assertAlmostEqual(comparison('totals','over',8,(.45,.1,.45),2,2)['expected_return'],0)

    def test_books_keep_independent_prices_lines_and_selected_identity(self):
        import copy
        record,p0,runs=self.fixture();runs['validation']['offline_validation_passed']=True
        quote=copy.deepcopy(record['quotes']['games'][0])
        quote.update(bookmaker='FanDuel',bookmaker_key='fanduel')
        quote['markets']['totals'].update(point=7.5,over_decimal=2.1,under_decimal=1.9)
        record['quotes']['games'].append(quote)
        day=build_day(record,p0,runs)
        items=day['games'][0]['comparisons']
        self.assertEqual(day['schema_version'],2)
        self.assertEqual([(i['bookmaker_key'],i['line']) for i in items],[('draftkings',8)]*2+[('fanduel',7.5)]*2)
        self.assertEqual(day['picks']['total']['bookmaker'],'FanDuel')
        record['quotes']['games'].append(copy.deepcopy(quote))
        with self.assertRaisesRegex(ValueError,'duplicate'):build_day(record,p0,runs)

    def test_identical_selection_uses_best_payout_despite_other_side_vig(self):
        import copy
        record,p0,runs=self.fixture();runs['validation']['offline_validation_passed']=True
        better=copy.deepcopy(record['quotes']['games'][0])
        better.update(bookmaker='FanDuel',bookmaker_key='fanduel')
        record['quotes']['games'][0]['markets']['totals'].update(over_decimal=1.9,under_decimal=1.8)
        record['quotes']['games'].append(better)
        day=build_day(record,p0,runs)
        self.assertEqual(day['picks']['total']['bookmaker'],'FanDuel')
        self.assertAlmostEqual(day['picks']['total']['expected_return'],.7)

    def test_push_and_signed_handicap(self):
        margin={'min':-2,'probabilities':[.1,.1,.1,.2,.5]}
        self.assertEqual(settlement(margin,1),(.5,.2,.3))
        a=settlement(margin,1,True)
        self.assertAlmostEqual(a[0],.3)
        self.assertAlmostEqual(a[2],.5)
        with self.assertRaises(ValueError): settlement(margin,1.25)
        item=comparison('spreads','home',-1,settlement(margin,1),2,2)
        self.assertAlmostEqual(item['expected_return'],.2)
        self.assertAlmostEqual(item['edge'],.125)
        self.assertEqual(item['market_probability'],.5)

    def fixture(self):
        game=dict(game_id=1,official_date='2027-04-01',scheduled_start='2027-04-01T19:00:00Z',
                  home_team_id='NYA',away_team_id='BOS',state='upcoming')
        p0=dict(model_version='P0',preseason_matchups=[dict(home_team_id='NYA',away_team_id='BOS',home_win_probability=.7)])
        runs=dict(model_version='R0',validation={'offline_validation_passed':False},matchups=[dict(home_team_id='NYA',away_team_id='BOS',
             expected_home_runs=5,expected_away_runs=3,margin={'min':-1,'probabilities':[.1,0,.1,.8]},total={'min':7,'probabilities':[.1,.1,.8]})])
        quote={**game,'bookmaker':'DraftKings','last_update':'2027-04-01T11:55:00Z',
               'markets':{'totals':dict(point=8,over_decimal=2,under_decimal=2,last_update='2027-04-01T11:55:00Z')}}
        record=dict(official_date='2027-04-01',issued_at='2027-04-01T12:00:00Z',schedule=[game],quotes={'status':'available','games':[quote]})
        return record,p0,runs

    def test_failed_run_model_does_not_remove_winner_or_invent_value_pick(self):
        record,p0,runs=self.fixture()
        day=build_day(record,p0,runs)
        self.assertEqual(day['picks']['winner']['side'],'home')
        self.assertIsNone(day['picks']['total'])
        runs['validation']['offline_validation_passed']=True
        self.assertEqual(build_day(record,p0,runs)['picks']['total']['side'],'over')
        record['quotes']['games'][0]['markets']['totals']['over_decimal']=1.01
        self.assertIsNone(build_day(record,p0,runs)['picks']['total'])

    def test_late_or_mismatched_quotes_cannot_become_picks(self):
        record,p0,runs=self.fixture()
        runs['validation']['offline_validation_passed']=True
        record['quotes']['games'][0]['markets']['totals']['last_update']='2027-04-01T10:00:00Z'
        self.assertIsNone(build_day(record,p0,runs)['picks']['total'])
        record['quotes']['games'][0]['scheduled_start']='2027-04-01T20:00:00Z'
        with self.assertRaisesRegex(ValueError,'match'): build_day(record,p0,runs)
        record['issued_at']='2027-04-01T19:00:00Z'
        with self.assertRaisesRegex(ValueError,'before'): build_day(record,p0,runs)

    def test_response_crossing_original_cutoff_preserves_saved_day(self):
        from test_capture_forecasts import game, payload
        moment=datetime(2027,4,1,11,59,tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/'cache/picks/2027-04-01.json';path.parent.mkdir(parents=True)
            original=b'{"first_start":"2027-04-01T12:00:00Z"}\n';path.write_bytes(original)
            body=payload(game(start='2027-04-01T13:00:00Z'))
            with patch('daily_picks.urllib.request.urlopen',return_value=io.BytesIO(body)), \
                 patch('capture_markets.capture',return_value={'status':'unavailable','games':[]}), \
                 patch('daily_picks.datetime') as clock:
                clock.now.return_value=datetime(2027,4,1,12,1,tzinfo=timezone.utc)
                self.assertEqual(collect_daily_picks(root,moment)['status'],'locked')
            self.assertEqual(path.read_bytes(),original)

    def test_unavailable_quotes_cannot_hide_usable_prices(self):
        record,p0,runs=self.fixture();record['quotes']['status']='unavailable'
        with self.assertRaisesRegex(ValueError,'Unavailable'): build_day(record,p0,runs)

    def test_quote_expiring_during_capture_preserves_saved_day(self):
        import os
        import shutil
        from capture_forecasts import encoded
        from test_capture_forecasts import game, payload
        from test_capture_markets import Clock, odds
        moment=datetime(2027,4,1,12,tzinfo=timezone.utc)
        Clock.current=moment
        quote=odds(start='2027-04-01T12:00:03Z')
        for market in quote['bookmakers'][0]['markets']:
            market['last_update']='2027-04-01T11:00:01Z'
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/'cache/picks/2027-04-01.json';path.parent.mkdir(parents=True)
            for name in ('preseason_artifact.json','run_distribution_artifact.json'):
                shutil.copyfile(Path(__file__).parent/name,root/name)
            original=b'{"first_start":"2027-04-01T12:00:03Z"}\n';path.write_bytes(original)
            body=payload(game(start='2027-04-01T12:00:03Z'))
            with patch.dict(os.environ,{'ODDS_API_KEY':'synthetic','MLB_ODDS_FREE_PLAN_VERIFIED':'true'}), \
                 patch('daily_picks.urllib.request.urlopen',return_value=io.BytesIO(body)), \
                 patch('capture_markets.fetch_odds',return_value=(encoded([quote]),{'x-requests-remaining':'497','x-requests-used':'3','x-requests-last':'3'})), \
                 patch('capture_markets.datetime',Clock), patch('daily_picks.datetime') as clock:
                clock.now.return_value=datetime(2027,4,1,12,0,2,tzinfo=timezone.utc)
                result=collect_daily_picks(root,moment)
            self.assertEqual((result['status'],result['reason']),('unavailable','capture_failed'))
            self.assertEqual(path.read_bytes(),original)


if __name__ == '__main__': unittest.main()
