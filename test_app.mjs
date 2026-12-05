import assert from 'node:assert/strict';
import {createHandler,validDate} from './worker.mjs';
assert.equal(validDate('2027-02-29'),false);
assert.equal(validDate('2028-02-29'),true);
assert.equal(validDate('2027-04-01'),true);
let calls=0;
const handler=createHandler({assets:{'/':{body:'<h1>MLB</h1>',type:'text/html'}},fetcher:async()=>{calls++;return Response.json({totalGames:1,dates:[{date:'2027-04-01',games:[{gamePk:1,season:'2027',officialDate:'2027-04-01',gameType:'R',gameDate:'2027-04-01T17:00:00Z',status:{abstractGameState:'Preview',codedGameState:'S',detailedState:'Scheduled',startTimeTBD:true},teams:{home:{team:{id:119,name:'Dodgers'}},away:{team:{id:112,name:'Cubs'}}}}]}]});}});
const read=path=>handler(new Request('https://example.test'+path));
assert.equal((await read('/api/schedule?date=2027-02-30')).status,400);
assert.equal((await read('/api/schedule?date=2026-04-01')).status,400);
assert.equal(calls,0);
const schedule=await (await read('/api/schedule?date=2027-04-01')).json();
assert.equal(schedule.games[0].prediction,null);
assert.equal(schedule.games[0].time,null);
assert.equal(schedule.current_forecasts_available,false);
assert.equal(schedule.games[0].home.id,'LAN');
assert.equal(schedule.games[0].home.pitcher,null);
assert.equal((await read('/')).headers.get('X-Content-Type-Options'),'nosniff');
assert.equal((await read('/missing')).status,404);
assert.equal((await handler(new Request('https://example.test/',{method:'POST'}))).status,405);
const broken=createHandler({assets:{},fetcher:async()=>{throw new Error('network');}});
assert.equal((await broken(new Request('https://example.test/api/schedule?date=2027-04-01'))).status,503);
console.log('App checks passed: dates, stale forecast gating, mapping, missing pitchers, errors, methods and security headers.');

// Only the server's explicit header may reach the upstream fetch call.
for (const ip of ['192.0.2.173', '2001:db8::173']) {
  let outbound;
  const schedule = createHandler({assets:{}, fetcher:async (url, options) => {
    outbound = new Request(url, options);
    return Response.json({dates:[], totalGames:0});
  }});
  const headers = Object.fromEntries(['CF-Connecting-IP','CF-Connecting-IPv6','True-Client-IP',
    'X-Forwarded-For','Forwarded','X-Real-IP','X-Custom','Cookie','Referer'].map(key => [key,ip]));
  const response = await schedule(new Request('https://example.test/api/schedule?date=2027-04-01',{headers}));
  assert.equal(response.status,200);
  assert.equal(outbound.url,'https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R&date=2027-04-01&hydrate=probablePitcher');
  assert.deepEqual([...outbound.headers],[['accept','application/json']]);
}
