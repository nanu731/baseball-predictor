"""Prospective, flat-unit moneyline observations; never places bets or assumes settlement."""
import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlparse

from capture_forecasts import digest, encoded, schedule_games, timestamp
from capture_markets import verify_capture
from daily_picks import build_day

POLICY = {
    'version': 'moneyline-paper-v1',
    'selection': 'First observed pregame snapshot per game; highest positive P0 EV; ties bookmaker key then side.',
    'stake': 'One virtual unit per selected game; actual money zero.',
    'settlement': 'Operator-attested applicable contract and outcome required; otherwise unresolved.',
    'scope': 'Experimental quoted-price benchmark, not qualified betting recommendations.',
}


def verify_record(root, record):
    if digest(encoded(record['raw_schedule'])) != record['schedule_sha256'] or schedule_games(record['raw_schedule'],record['official_date']) != record['schedule']:
        raise ValueError('Paper schedule differs from source')
    models={}
    for name in ('preseason_artifact.json','run_distribution_artifact.json'):
        body=(root/name).read_bytes()
        if record['artifact_sha256'].get(name) != digest(body):
            raise ValueError('Paper model identity differs')
        models[name]=json.loads(body)
    verify_capture(root,record['quotes'],record['schedule'],record['issued_at'])
    return build_day(record,models['preseason_artifact.json'],models['run_distribution_artifact.json'])


def decisions(day):
    rows=[]
    for game in day['games']:
        offers=[item for item in game['comparisons'] if item['market']=='h2h']
        eligible=sorted((item for item in offers if item['expected_return']>0),
                        key=lambda item:(-item['expected_return'],item['bookmaker_key'],item['side']))
        row={key:game[key] for key in ('game_id','official_date','scheduled_start','home_team_id','away_team_id')}
        row.update(offers=offers,selection=eligible[0] if eligible else None,
                   reason='experimental_paper_selection' if eligible else 'nonpositive_ev' if offers else 'no_verified_moneyline')
        rows.append(row)
    return rows


def retain(path, value):
    body=encoded(value)+b'\n'
    path.parent.mkdir(parents=True,exist_ok=True)
    try:
        with path.open('xb') as output:
            os.fchmod(output.fileno(),0o600)
            output.write(body);output.flush();os.fsync(output.fileno())
    except FileExistsError:
        if path.read_bytes()!=body:
            raise ValueError('Conflicting immutable paper record')


def record_snapshot(root, record, recorded_at):
    root=Path(root);day=verify_record(root,record)
    if not timestamp(day['issued_at'])<=timestamp(recorded_at)<timestamp(day['first_start']):
        raise ValueError('Paper decisions must be recorded before the daily cutoff')
    value=dict(schema_version=1,policy=POLICY,recorded_at=recorded_at,source=record,decisions=decisions(day))
    identity=digest(encoded(value))
    retain(root/'cache/paper'/f'{identity}.snapshot.json',value)
    return identity


def read_decisions(root):
    snapshots=[]
    for path in (root/'cache/paper').glob('*.snapshot.json'):
        value=json.loads(path.read_bytes())
        if path.name!=digest(encoded(value))+'.snapshot.json' or value.get('policy')!=POLICY or value.get('schema_version')!=1:
            raise ValueError('Invalid paper snapshot identity or policy')
        day=verify_record(root,value['source'])
        if not timestamp(day['issued_at'])<=timestamp(value['recorded_at'])<timestamp(day['first_start']) or value['decisions']!=decisions(day):
            raise ValueError('Invalid paper timing or decisions')
        snapshots.append((value['recorded_at'],path.stem.split('.')[0],value))
    first={}
    for at,identity,value in sorted(snapshots,key=lambda row:(timestamp(row[0]),row[1])):
        for row in value['decisions']:
            if row['game_id'] not in first:
                first[row['game_id']]={**row,'recorded_at':at,'snapshot_id':identity,
                                      'selection_id':digest(encoded([POLICY['version'],identity,row['game_id']]))}
    return len(snapshots),list(first.values())


def validate_settlement(value, decision):
    if value.get('result') not in ('win','loss','push','void') or not value.get('jurisdiction','').strip():
        raise ValueError('Settlement needs an explicit result and jurisdiction')
    if timestamp(value['reviewed_at'])<timestamp(decision['scheduled_start']):
        raise ValueError('Settlement review cannot precede game start')
    for key in ('rules_url','outcome_url'):
        parsed=urlparse(value.get(key,''))
        if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError('Settlement needs public HTTPS evidence URLs')


def settle(root, selection_id, result, *, jurisdiction, rules_url, outcome_url, reviewed_at):
    root=Path(root)
    _,rows=read_decisions(root)
    decision=next((row for row in rows if row['selection_id']==selection_id and row['selection']),None)
    if decision is None:
        raise ValueError('Unknown paper selection')
    value=dict(selection_id=selection_id,result=result,jurisdiction=jurisdiction,rules_url=rules_url,
               outcome_url=outcome_url,reviewed_at=reviewed_at,basis='operator_attestation')
    validate_settlement(value,decision)
    retain(root/'cache/paper'/f'{selection_id}.settlement.json',value)


def report(root):
    root=Path(root);observations,rows=read_decisions(root)
    net=0.;settled=refunds=0;peak=drawdown=0.;settlements=[]
    for row in rows:
        row['settlement_status']='not_selected' if not row['selection'] else 'unresolved'
        row['net_units']=None
        path=root/'cache/paper'/f"{row['selection_id']}.settlement.json"
        if path.exists():
            value=json.loads(path.read_bytes())
            if not row['selection'] or value.get('selection_id')!=row['selection_id'] or value.get('basis')!='operator_attestation':
                raise ValueError('Invalid settlement identity')
            validate_settlement(value,row)
            result=value['result'];profit=row['selection']['decimal_price']-1 if result=='win' else -1 if result=='loss' else 0
            row.update(settlement_status=result,net_units=profit,settlement_basis='operator_attestation')
            settlements.append((value['reviewed_at'],row['selection_id'],profit))
            net+=profit;settled+=1;refunds+=result in ('push','void')
    cumulative=0.
    for _,_,profit in sorted(settlements):
        cumulative+=profit;peak=max(peak,cumulative);drawdown=max(drawdown,peak-cumulative)
    known={row['selection_id']+'.settlement.json' for row in rows if row['selection']}
    if any(path.name not in known for path in (root/'cache/paper').glob('*.settlement.json')):
        raise ValueError('Orphan paper settlement')
    selected=sum(row['selection'] is not None for row in rows)
    coverage={}
    for book in ('DraftKings','FanDuel'):
        count=sum(any(offer['bookmaker']==book for offer in row['offers']) for row in rows)
        coverage[book]=dict(observed_games=len(rows),games_with_moneyline=count,games_without_moneyline=len(rows)-count)
    return dict(schema_version=1,policy=POLICY,book_coverage=coverage,observations=observations,observed_games=len(rows),
                selections=selected,passes=len(rows)-selected,unresolved=selected-settled,refunds=refunds,
                actual_stake=0,settled_stake_units=settled,net_units=net if settled else None,
                roi=net/settled if settled else None,max_drawdown_units=drawdown if settled else None,
                roi_denominator='One unit per attested settled selection, including refunded stakes; unresolved stakes excluded and counted separately.',
                status='paper_only_insufficient_for_profitability_claim',decisions=rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--settlement',type=Path,help='Append an operator-attested settlement JSON; never infer settlement from a score alone.')
    args=parser.parse_args()
    if args.settlement:
        settle(args.root,**json.loads(args.settlement.read_text()))
    print(json.dumps(report(args.root),indent=2,allow_nan=False))
