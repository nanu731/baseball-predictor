"""Separate chronological starter/workload experiment; never changes deployed artifacts."""
import argparse
from collections import defaultdict, deque
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd
import sklearn

from analyze_robustness import analyze_track
from fetch_data import canonical_team_id
from train_model import FEATURES, build_features, fit, load_data, metrics, predict, write_json

EXTRA = ['starter_kbb_difference', 'relief_outs_3day_difference']


def load_pitching(path, games):
    columns=['gid','id','team','opp','date','p_seq','p_gs','stattype','gametype','p_bfp','p_k','p_w','p_ipouts','p_r']
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() or archive.namelist()!=['pitching.csv']:
            raise ValueError('Expected a valid single pitching.csv archive')
        with archive.open('pitching.csv') as stream:
            data=pd.read_csv(stream,usecols=columns,dtype=str,keep_default_na=False)
    data=data[(data.stattype=='value')&data.gametype.isin(['regular','playoff'])&data.gid.isin(games.game_id)].copy()
    for column in ['p_seq','p_gs','p_bfp','p_k','p_w','p_ipouts','p_r']:
        data[column]=pd.to_numeric(data[column].replace('', '0'),errors='raise')
        if ((data[column]<0)|(data[column]%1!=0)).any():raise ValueError('Invalid pitching counts')
    if data.duplicated(['gid','team','p_seq']).any() or data.duplicated(['gid','id']).any() or (data.p_seq<1).any():
        raise ValueError('Duplicate or invalid appearances')
    if (data.id=='').any() or not ((data.p_seq==1)==(data.p_gs==1)).all() or (data.p_k+data.p_w>data.p_bfp).any():
        raise ValueError('Invalid starter identity or batters-faced totals')
    data['team']=data.team.map(canonical_team_id);data['opp']=data.opp.map(canonical_team_id)
    data['date']=pd.to_datetime(data.date,format='%Y%m%d',errors='raise').dt.strftime('%Y-%m-%d')
    lookup=games.set_index('game_id')
    for row in data.itertuples():
        game=lookup.loc[row.gid]
        if row.date!=game.official_date or {row.team,row.opp}!={game.home_team_id,game.away_team_id}:
            raise ValueError('Pitching/game source identity mismatch')
    starters=data[data.p_seq==1]
    expected={(row.game_id,team) for row in games.itertuples() for team in [row.home_team_id,row.away_team_id]}
    if set(zip(starters.gid,starters.team))!=expected:raise ValueError(f'Incomplete eligible-game starter coverage: missing {sorted(expected-set(zip(starters.gid,starters.team)))[:20]}, extra {sorted(set(zip(starters.gid,starters.team))-expected)[:20]}')
    conceded=data.groupby(['gid','team']).p_r.sum()
    for game in games.itertuples():
        if conceded[game.game_id,game.home_team_id]!=game.away_score or conceded[game.game_id,game.away_team_id]!=game.home_score:
            raise ValueError('Pitching runs do not reconcile to retained game scores')
    return data


def build_pitcher_features(games, pitching, prior):
    state=defaultdict(deque);bullpen=defaultdict(deque);rows=[]
    by_game={gid:list(group.itertuples()) for gid,group in pitching.groupby('gid')}
    for day,group in games.sort_values(['official_date','game_id']).groupby('official_date'):
        today=date.fromisoformat(day)
        for game in group.itertuples():
            appearances=by_game[game.game_id];values=[];missing=0
            for team in [game.home_team_id,game.away_team_id]:
                starters=[row for row in appearances if row.team==team and row.p_seq==1]
                if len(starters)!=1:raise ValueError('Expected one starter per team')
                history=state[starters[0].id]
                while history and history[0][0]<today-timedelta(days=365):history.popleft()
                bf=sum(item[1] for item in history);kbb=sum(item[2] for item in history)
                missing+=bf==0
                relief=bullpen[team]
                while relief and relief[0][0]<today-timedelta(days=3):relief.popleft()
                values.append(((kbb+100*prior)/(bf+100),sum(item[1] for item in relief)))
            rows.append(dict(game_id=game.game_id,starter_kbb_difference=values[0][0]-values[1][0],
                             relief_outs_3day_difference=values[0][1]-values[1][1],prior_only_starters=missing))
        # Whole-date freeze: no same-day appearance can influence another game.
        for game in group.itertuples():
            for row in by_game[game.game_id]:
                state[row.id].append((today,row.p_bfp,row.p_k-row.p_w))
                if row.p_seq>1:bullpen[row.team].append((today,row.p_ipouts))
    return pd.DataFrame(rows)


def run(pitching_path, output):
    games=load_data('data/games.csv');games=games[games.season<=2025]
    pitching=load_pitching(pitching_path,games)
    warmup=pitching[pitching.date<'2016-01-01'];prior=float((warmup.p_k.sum()-warmup.p_w.sum())/warmup.p_bfp.sum())
    frame,_=build_features(games)
    frame=frame.merge(build_pitcher_features(games,pitching,prior),on='game_id',validate='one_to_one')
    frame=frame[frame.season>=2016]
    result={'version':'pitcher-workload-v1','scope':'retrospective_conditional_starters_reused_development',
            'promotion':'none','prior_2015_kbb_rate':prior,'source_url':'https://www.retrosheet.org/downloads/pitching.zip',
            'sha256':{label:hashlib.sha256(Path(path).read_bytes()).hexdigest() for label,path in [('pitching.zip',pitching_path),('games.csv','data/games.csv'),('protocol','docs/pitcher-experiment.md'),('runtime','train_pitcher.py')]},
            'versions':{'sklearn':sklearn.__version__,'pandas':pd.__version__,'numpy':np.__version__},'seasons':{}}
    variants={'daily_baseline':[], 'starter':EXTRA[:1], 'bullpen':EXTRA[1:], 'starter_and_bullpen':EXTRA}
    for year in [2023,2024,2025]:
        train=frame[frame.season<year];test=frame[frame.season==year];baseline=None
        season={'training_games':len(train),'evaluated_games':len(test),'prior_only_starters':int(test.prior_only_starters.sum()),'possible_starters':2*len(test),'models':{}}
        for name,extra in variants.items():
            spec={'family':'logistic','C':.01,'columns':FEATURES+extra}
            p=predict(spec,fit(spec,train),test)
            if baseline is None:baseline=p
            rows=[dict(game_id=row.game_id,official_date=row.official_date,home_win=int(row.home_win),home_win_probability=float(value),baseline_home_probability=float(reference)) for row,value,reference in zip(test.itertuples(),p,baseline)]
            diagnostics=analyze_track(rows)
            season['models'][name]={'scores':metrics(test.home_win,p),'paired_daily_log_loss_95':diagnostics['blocks']['14']['intervals_95']['log_loss_difference_vs_baseline'],
                                    'log_loss_difference':float(diagnostics['point_estimates']['log_loss_difference_vs_baseline']), 'calibration':diagnostics['calibration']}
            print(year,name,season['models'][name]['scores']['log_loss'],flush=True)
        result['seasons'][str(year)]=season
    write_json(output,result)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pitching',type=Path,required=True)
    parser.add_argument('--output',type=Path,default=Path('pitcher_research.json'))
    args=parser.parse_args();run(args.pitching,args.output)
