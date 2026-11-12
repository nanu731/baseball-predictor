import assert from 'node:assert/strict';
import {fetchSchedule} from './static_schedule.mjs';

let calls=0;
const fetcher=async()=>{calls++;return Response.json({totalGames:1,dates:[{date:'2027-04-01',games:[{gamePk:1,season:'2027',officialDate:'2027-04-01',gameType:'R',gameDate:'2027-04-01T17:00:00Z',status:{abstractGameState:'Preview',codedGameState:'S',detailedState:'Scheduled',startTimeTBD:true},teams:{home:{team:{id:119,name:'Dodgers'}},away:{team:{id:112,name:'Cubs'}}}}]}]});};
await assert.rejects(fetchSchedule('2027-02-30',fetcher),/valid game date/);
await assert.rejects(fetchSchedule('2026-04-01',fetcher),/valid game date/);
assert.equal(calls,0);
const schedule=await fetchSchedule('2027-04-01',fetcher);
assert.equal(schedule.games[0].home.id,'LAN');
assert.equal(schedule.games[0].time,null);
assert.equal(schedule.games[0].home.pitcher,null);
assert.equal(schedule.games[0].prediction,undefined);
assert.equal((await fetchSchedule('2027-04-01',async()=>Response.json({totalGames:0,dates:[]}))).games.length,0);
await assert.rejects(fetchSchedule('2027-04-01',async()=>Response.json({dates:null})),/could not be loaded/);
await assert.rejects(fetchSchedule('2027-04-01',async()=>new Response('Unavailable',{status:503})),/could not be loaded/);
await assert.rejects(fetchSchedule('2027-04-01',async()=>{throw new Error('network');}),/could not be loaded/);
console.log('Static schedule checks passed: valid dates, team mapping, TBD times, absent pitchers, empty schedules, invalid responses and network errors.');
