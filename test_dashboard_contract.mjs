import assert from 'node:assert/strict';
import {test} from 'node:test';
import {validatePicksDay,validateMarketsIndex} from './public_contract.mjs';

function snapshot(){
  const over={market:'totals',side:'over',line:8,decimal_price:2,model_win_probability:.8,push_probability:.1,
    model_loss_probability:.1,market_probability:.5,model_conditional_probability:8/9,edge:8/9-.5,expected_return:.7,line_delta:1};
  const under={...over,side:'under',model_win_probability:.1,model_loss_probability:.8,
    model_conditional_probability:1/9,edge:1/9-.5,expected_return:-.7};
  return {schema_version:1,official_date:'2027-04-01',issued_at:'2027-04-01T12:00:00Z',first_start:'2027-04-01T19:00:00Z',run_model_passed:true,
    games:[{game_id:1,official_date:'2027-04-01',scheduled_start:'2027-04-01T19:00:00Z',home_team_id:'NYA',away_team_id:'BOS',
      home_win_probability:.7,expected_home_runs:5,expected_away_runs:4,bookmaker:'DraftKings',quote_updated_at:'2027-04-01T11:55:00Z',comparisons:[over,under]}],
    picks:{winner:{game_id:1,side:'home',probability:.7},spread:null,total:{...over,game_id:1}}};
}

test('daily selections retain price arithmetic, winner identity and model gate',()=>{
  assert.equal(validatePicksDay(snapshot()).picks.winner.probability,.7);
  for(const change of [
    d=>d.picks.winner={game_id:1,side:'away',probability:.99},
    d=>d.games[0].comparisons[0].edge=.999,
    d=>d.games[0].comparisons[0].model_conditional_probability=.9,
    d=>d.games[0].comparisons[1].line=9,
    d=>d.games[0].comparisons[0].line_delta=99,
    d=>d.games[0].comparisons[0].side='home',
    d=>d.run_model_passed=false,
    d=>d.issued_at=d.first_start,
    d=>d.games[0].quote_updated_at='2027-04-01T10:00:00Z',
  ]){const d=snapshot();change(d);assert.throws(()=>validatePicksDay(d));}
});

test('empty market index is explicit and dated snapshots need identities',()=>{
  const index={schema_version:1,status:'not_started',bookmaker:'DraftKings',run_model_passed:false,run_model_version:'synthetic',checked_at:null,days:{}};
  assert.equal(validateMarketsIndex(index),index);
  index.days['2027-04-01']={sha256:'a'.repeat(64),issued_at:'2027-04-01T12:00:00Z',first_start:'2027-04-01T19:00:00Z'};
  validateMarketsIndex(index);
  index.days['2027-04-01'].sha256='invalid';assert.throws(()=>validateMarketsIndex(index));
});

test('multiple bookmakers retain their own paired lines, prices and timestamps',()=>{
  const d=snapshot();d.schema_version=2;
  for(const item of d.games[0].comparisons)Object.assign(item,{bookmaker:'DraftKings',bookmaker_key:'draftkings',quote_updated_at:'2027-04-01T11:55:00Z'});
  const second=d.games[0].comparisons.map(item=>({...item,bookmaker:'FanDuel',bookmaker_key:'fanduel',quote_updated_at:'2027-04-01T11:56:00Z'}));
  d.games[0].comparisons.push(...second);d.picks.total={...d.games[0].comparisons[0],game_id:1};
  validatePicksDay(d);
  for(const change of [
    x=>x.games[0].comparisons[2].bookmaker='DraftKings',
    x=>x.games[0].comparisons[3].bookmaker_key='unsupported',
    x=>Object.assign(x.games[0].comparisons[2],{bookmaker_key:'fanatics',bookmaker:'Fanatics'}),
    x=>x.games[0].comparisons[2].quote_updated_at='2027-04-01T10:00:00Z',
    x=>x.games[0].comparisons[3].quote_updated_at='2027-04-01T11:57:00Z',
    x=>x.games[0].comparisons.push({...x.games[0].comparisons[0]}),
    x=>x.picks.total.bookmaker='FanDuel',
    x=>x.games[0].comparisons[2].expected_return=99,
  ]){const modified=structuredClone(d);change(modified);assert.throws(()=>validatePicksDay(modified));}
  validateMarketsIndex({schema_version:2,status:'not_started',bookmakers:['DraftKings','FanDuel'],run_model_passed:false,run_model_version:'synthetic',checked_at:null,days:{}});
});
