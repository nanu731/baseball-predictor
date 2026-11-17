"""Save pregame selections and derive sportsbook comparisons from genuine quotes."""
from datetime import datetime, timezone, timedelta
import hashlib
import json
import math
from pathlib import Path
import urllib.request
from zoneinfo import ZoneInfo

from capture_forecasts import digest, encoded, schedule_games, timestamp

PUBLIC_REASONS = {'api_key_not_configured', 'free_plan_not_verified', 'local_quota_limit', 'provider_quota_limit',
                  'no_eligible_games', 'slot_already_attempted_without_snapshot', 'fetch_or_response_invalid',
                  'snapshot_invalid_or_stale', 'quotes_available', 'no_valid_quotes', 'unresolved_schedule',
                  'missed_daily_cutoff', 'capture_failed', 'schedule_unavailable'}


def public_reason(reason):
    return reason if reason is None or reason in PUBLIC_REASONS else 'source_unavailable'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def settlement(pmf, line, reverse=False):
    if not isinstance(line, (int, float)) or not math.isfinite(line) or line * 2 != round(line * 2):
        raise ValueError('Only integer and half-run straight lines are supported')
    probabilities = pmf['probabilities']
    if (not probabilities or any(type(p) not in (int, float) or not math.isfinite(p) or p < 0 for p in probabilities)
            or abs(sum(probabilities)-1) > 1e-9 or type(pmf['min']) is not int):
        raise ValueError('Invalid score distribution')
    win = sum(p for i,p in enumerate(probabilities) if pmf['min']+i > line)
    push = sum(p for i,p in enumerate(probabilities) if pmf['min']+i == line)
    loss = max(0, 1-win-push)
    return (loss,push,win) if reverse else (win,push,loss)


def comparison(market, side, line, probabilities, price, other_price):
    if any(type(d) not in (int,float) or not math.isfinite(d) or d <= 1 for d in (price,other_price)):
        raise ValueError('Invalid decimal price')
    win,push,loss = probabilities
    market_probability = (1/price)/(1/price+1/other_price)
    conditional = win/(win+loss) if win+loss else None
    return dict(market=market,side=side,line=line,decimal_price=price,
                model_win_probability=win,push_probability=push,model_loss_probability=loss,
                market_probability=market_probability,model_conditional_probability=conditional,
                edge=conditional-market_probability if conditional is not None else None,
                expected_return=win*(price-1)-loss)


def build_day(record, preseason, runs):
    """Recompute display values from saved inputs; stored prices never become features."""
    issued = timestamp(record['issued_at'])
    games = record['schedule']
    first = min(timestamp(g['scheduled_start']) for g in games if g['state'] not in ('cancelled','postponed'))
    first = min(first,timestamp(record.get('first_start',first.isoformat())))
    if issued >= first:
        raise ValueError('Daily picks must be issued before the first game')
    p0 = {(r['home_team_id'],r['away_team_id']):r['home_win_probability'] for r in preseason['preseason_matchups']}
    run_pairs = {(r['home_team_id'],r['away_team_id']):r for r in runs['matchups']}
    if record['quotes']['status'] not in ('available','unavailable') or (record['quotes']['status']=='unavailable' and record['quotes']['games']):
        raise ValueError('Unavailable quote capture cannot contain prices')
    books = {'draftkings':'DraftKings','fanduel':'FanDuel'}
    quotes = {}
    for quote in record['quotes']['games']:
        key = quote.get('bookmaker_key','draftkings')
        identity = quote['game_id'],key
        if books.get(key) != quote['bookmaker'] or identity in quotes:
            raise ValueError('Unknown or duplicate bookmaker quote')
        quotes[identity] = quote
    result = []
    for game in games:
        if game['state'] != 'upcoming' or not game['scheduled_start']:
            continue
        pair = game['home_team_id'],game['away_team_id']
        probability = p0[pair]
        run = run_pairs[pair]
        row = {key:game[key] for key in ('game_id','official_date','scheduled_start','home_team_id','away_team_id')}
        row.update(home_win_probability=probability,expected_home_runs=run['expected_home_runs'],
                   expected_away_runs=run['expected_away_runs'],comparisons=[],bookmaker=None,quote_updated_at=None)
        for key in books:
            quote = quotes.get((game['game_id'],key))
            if not quote:
                continue
            if any(quote[key] != row[key] for key in ('official_date','scheduled_start','home_team_id','away_team_id')):
                raise ValueError('Quote does not match the scheduled game')
            for market,values in quote['markets'].items():
                age = issued-timestamp(values['last_update'])
                if age < timedelta(0) or age > timedelta(hours=1):
                    continue
                if market == 'h2h':
                    options = [('home',None,(probability,0,1-probability),values['home_decimal'],values['away_decimal']),
                               ('away',None,(1-probability,0,probability),values['away_decimal'],values['home_decimal'])]
                elif market == 'spreads':
                    line = values['home_point']
                    if values['away_point'] != -line:
                        raise ValueError('Run-line sides must be complements')
                    options = [('home',line,settlement(run['margin'],-line),values['home_decimal'],values['away_decimal']),
                               ('away',-line,settlement(run['margin'],-line,True),values['away_decimal'],values['home_decimal'])]
                elif market == 'totals':
                    line = values['point']
                    options = [('over',line,settlement(run['total'],line),values['over_decimal'],values['under_decimal']),
                               ('under',line,settlement(run['total'],line,True),values['under_decimal'],values['over_decimal'])]
                else:
                    continue
                for side,line,probabilities,price,other in options:
                    item = comparison(market,side,line,probabilities,price,other)
                    item.update(bookmaker=quote['bookmaker'],bookmaker_key=key,quote_updated_at=values['last_update'])
                    item['line_delta'] = (run['expected_home_runs']+run['expected_away_runs']-line) if market=='totals' else None
                    row['comparisons'].append(item)
        result.append(row)
    winner = max(result,key=lambda row:(max(row['home_win_probability'],1-row['home_win_probability']),-row['game_id']),default=None)
    picks = {'winner':None,'spread':None,'total':None}
    if winner and winner['home_win_probability'] != .5:
        picks['winner'] = dict(game_id=winner['game_id'],side='home' if winner['home_win_probability']>.5 else 'away',
                               probability=max(winner['home_win_probability'],1-winner['home_win_probability']))
    if runs['validation']['offline_validation_passed']:
        for key,market in [('spread','spreads'),('total','totals')]:
            candidates = [{**item,'game_id':row['game_id']} for row in result for item in row['comparisons']
                          if item['market']==market]
            # Opposite-side vig cannot make a worse payout preferable for the identical bet.
            candidates = [item for item in candidates if not any(
                (other['game_id'],other['side'],other['line']) == (item['game_id'],item['side'],item['line'])
                and other['decimal_price'] > item['decimal_price'] for other in candidates)]
            candidates = [item for item in candidates if item['edge'] is not None and item['edge']>0 and item['expected_return']>0]
            # Total selection follows the requested run delta; price must still imply positive model value.
            picks[key] = max(candidates,key=lambda item:(abs(item['line_delta']) if key=='total' else item['edge'],
                                                         item['edge'],-item['game_id']),default=None)
    return dict(schema_version=2,official_date=record['official_date'],issued_at=record['issued_at'],
                first_start=first.isoformat(),model_version=preseason['model_version'],run_model_version=runs['model_version'],
                run_model_passed=runs['validation']['offline_validation_passed'],quote_status=record['quotes']['status'],
                quote_reason=public_reason(record['quotes'].get('reason')),games=result,picks=picks,
                selection_rule='Maximum P0 win chance; positive-price run-line edge; greatest absolute total-run delta with positive-price edge.',
                limitations='Preseason research estimates. No pitcher, lineup or weather adjustment. No demonstrated betting return.')


def load_days(root):
    from capture_markets import verify_capture
    root = Path(root)
    preseason = json.loads((root/'preseason_artifact.json').read_bytes())
    runs = json.loads((root/'run_distribution_artifact.json').read_bytes())
    days = {}
    for path in sorted((root/'cache/picks').glob('????-??-??.json')):
        record = json.loads(path.read_bytes())
        if record['official_date'] != path.stem or not path.stem.startswith('2027-'):
            raise ValueError('Invalid daily snapshot date')
        if digest(encoded(record['raw_schedule'])) != record['schedule_sha256'] or schedule_games(record['raw_schedule'],path.stem) != record['schedule']:
            raise ValueError('Daily snapshot differs from its observed schedule')
        verify_capture(root,record['quotes'],record['schedule'],record['issued_at'])
        for name,expected in record['artifact_sha256'].items():
            if name not in ('preseason_artifact.json','run_distribution_artifact.json') or sha(root/name)!=expected:
                raise ValueError('Daily snapshot model identity changed')
        if set(record['artifact_sha256']) != {'preseason_artifact.json','run_distribution_artifact.json'}:
            raise ValueError('Daily snapshot omits a model identity')
        days[path.stem] = build_day(record,preseason,runs)
    return days


def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_bytes(encoded(value)+b'\n')
    temporary.replace(path)


def collect_daily_picks(root, moment):
    from capture_markets import capture, verify_capture
    root = Path(root)
    day = moment.astimezone(ZoneInfo('America/New_York')).date().isoformat()
    status = dict(schema_version=1,checked_at=moment.isoformat(),official_date=day,status='unavailable',reason='schedule_unavailable')
    try:
        request = urllib.request.Request('https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R&date='+day,
                                         headers={'User-Agent':'MLBPredictor/1.0','Accept':'application/json'})
        with urllib.request.urlopen(request,timeout=20) as response:
            raw_schedule = json.load(response)
            games = schedule_games(raw_schedule,day)
        active = [game for game in games if game['state'] not in ('cancelled','postponed')]
        path = root/'cache/picks'/f'{day}.json'
        if not active:
            status.update(status='no_games',reason=None)
        elif any(not game['scheduled_start'] or game['state'] not in ('upcoming','started','completed') for game in active):
            status['reason']='unresolved_schedule'
        elif moment >= min(timestamp(game['scheduled_start']) for game in active):
            status.update(status='locked' if path.exists() else 'unavailable',reason=None if path.exists() else 'missed_daily_cutoff')
        else:
            cutoff = min(timestamp(game['scheduled_start']) for game in active)
            if path.exists():
                previous = json.loads(path.read_bytes())
                cutoff = min(cutoff,timestamp(previous['first_start']))
                if moment >= timestamp(previous['first_start']):
                    status.update(status='locked',reason=None)
                    save(root/'markets_status.json',status)
                    return status
            quotes = capture(root,moment,games)
            issued = datetime.now(timezone.utc)
            if issued >= cutoff:
                status.update(status='locked' if path.exists() else 'unavailable',reason='missed_daily_cutoff')
                save(root/'markets_status.json',status)
                return status
            verify_capture(root,quotes,games,issued.isoformat())
            record = dict(schema_version=1,official_date=day,issued_at=issued.isoformat(),
                          first_start=cutoff.isoformat(), raw_schedule=raw_schedule,schedule_sha256=digest(encoded(raw_schedule)),
                          schedule=games,quotes=quotes,artifact_sha256={name:sha(root/name) for name in
                          ('preseason_artifact.json','run_distribution_artifact.json')})
            build_day(record,json.loads((root/'preseason_artifact.json').read_bytes()),
                      json.loads((root/'run_distribution_artifact.json').read_bytes()))
            from paper_study import record_snapshot
            record_snapshot(root,record,datetime.now(timezone.utc).isoformat())
            save(path,record)
            status.update(status='saved',reason=quotes.get('reason'))
    except (OSError,ValueError,KeyError):
        status.update(status='unavailable',reason='capture_failed')
    save(root/'markets_status.json',status)
    return status
