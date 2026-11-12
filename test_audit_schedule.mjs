import assert from 'node:assert/strict';
import {fetchSchedule} from './static_schedule.mjs';

// Synthetic contract fixtures, not real MLB games or archived forecasts.
const game=(extra={})=>({gamePk:1,season:'2027',officialDate:'2027-04-01',gameType:'R',gameDate:'2027-04-01T17:00:00Z',status:{abstractGameState:'Preview',codedGameState:'S',detailedState:'Scheduled'},teams:{home:{team:{id:119,name:'Dodgers'}},away:{team:{id:112,name:'Cubs'}}},...extra});
const body=games=>({totalGames:new Set(games.map(game=>game.gamePk)).size,dates:[{date:'2027-04-01',games}]});
const read=data=>fetchSchedule('2027-04-01',async()=>Response.json(data));
const failures=[];
for(const [name,fixture] of [
  ['positive count empty',{totalGames:8,dates:[]}],
  ['omitted game',{...body([game()]),totalGames:2}],
  ['duplicate count',{...body([game(),game()]),totalGames:2}],
  ['missing count',{dates:[]}],
  ['wrong date',body([game({officialDate:'2026-04-01',season:'2026'})])],
  ['missing ID',body([game({gamePk:undefined})])],
  ['wrong game type',body([game({gameType:'S'})])],
  ['wrong source day',{dates:[{date:'2026-04-01',games:[game()]}]}],
  ['malformed day',{dates:[{}]}],
  ['unknown team',body([game({teams:{home:{team:{id:999,name:'Unknown'}},away:{team:{id:112,name:'Cubs'}}}})])],
  ['same team',body([game({teams:{home:{team:{id:112,name:'Cubs'}},away:{team:{id:112,name:'Cubs'}}}})])],
  ['conflicting duplicate',body([game(),game({gameDate:'2027-04-01T20:00:00Z'})])],
]){try{await assert.rejects(read(fixture),/could not be loaded/);}catch{failures.push(name);}}
try{assert.equal((await read(body([game(),game()]))).games.length,1);}catch{failures.push('identical duplicate deduplication');}
assert.equal((await read(body([game(),game({gamePk:2,gameDate:'2027-04-01T20:00:00Z'})]))).games.length,2);
assert.equal((await read({totalGames:0,dates:[]})).games.length,0);
assert.deepEqual(failures,[],`Audit schedule regressions: ${failures.join(', ')}`);
console.log('Audit schedule contract regressions passed.');
