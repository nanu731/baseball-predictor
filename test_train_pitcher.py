"""Public feature outputs must not depend on same-date or future results."""
import unittest
import tempfile
import zipfile
from pathlib import Path
import pandas as pd
from train_pitcher import build_pitcher_features, load_pitching


class PitcherChronologyTests(unittest.TestCase):
    def test_retained_tiebreakers_require_complete_pitching_and_matching_scores(self):
        games=pd.DataFrame([dict(game_id='LAN201810010',official_date='2018-10-01',home_team_id='LAN',away_team_id='COL',home_score=5,away_score=2)])
        columns='gid,id,team,opp,date,p_seq,p_gs,stattype,gametype,p_bfp,p_k,p_w,p_ipouts,p_r\n'
        rows=['LAN201810010,home,LAN,COL,20181001,1,1,value,playoff,35,8,2,27,2', 'LAN201810010,away,COL,LAN,20181001,1,1,value,playoff,38,7,3,24,5']
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'pitching.zip'
            def write(lines):
                with zipfile.ZipFile(path,'w') as archive:archive.writestr('pitching.csv',columns+'\n'.join(lines))
            write(rows);self.assertEqual(len(load_pitching(path,games)),2)
            write(rows[:1])
            with self.assertRaises(ValueError):load_pitching(path,games)
            write([rows[0],rows[1][:-1]+'4'])
            with self.assertRaises(ValueError):load_pitching(path,games)

    def test_same_date_freeze_future_independence_and_expiry(self):
        games=pd.DataFrame([dict(game_id=key,official_date=day,home_team_id='LAN',away_team_id='CHN') for key,day in [('a','2020-04-01'),('b','2020-04-02'),('c','2020-04-02'),('d','2021-04-03')]])
        rows=[]
        for game in games.itertuples():
            for team in ['LAN','CHN']:
                rows.append(dict(gid=game.game_id,team=team,id=team,p_seq=1,p_bfp=20,p_k=8 if team=='LAN' else 2,p_w=2,p_ipouts=18))
                rows.append(dict(gid=game.game_id,team=team,id=team+'relief',p_seq=2,p_bfp=4,p_k=1,p_w=0,p_ipouts=3 if team=='LAN' else 6))
        pitching=pd.DataFrame(rows)
        first=build_pitcher_features(games,pitching,.15).set_index('game_id')
        self.assertEqual(first.loc['a','starter_kbb_difference'],0)
        self.assertAlmostEqual(first.loc['b','starter_kbb_difference'],.05)
        self.assertEqual(first.loc['b','relief_outs_3day_difference'],-3)
        pd.testing.assert_series_equal(first.loc['b'],first.loc['c'],check_names=False)
        self.assertEqual(first.loc['d','prior_only_starters'],2)
        self.assertEqual(first.loc['d','relief_outs_3day_difference'],0)
        pitching.loc[pitching.gid.isin(['b','c','d']),'p_k']=0
        changed=build_pitcher_features(games,pitching,.15).set_index('game_id')
        pd.testing.assert_frame_equal(first.loc[['a','b','c']],changed.loc[['a','b','c']])


if __name__=='__main__':unittest.main()
