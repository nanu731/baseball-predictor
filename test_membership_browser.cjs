const {replyWithSchedule}=require('./schedule_fixture.cjs');
// Simulated later validated export; no real ledger, receipt or deployment is changed.
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {chromium}=require(process.env.MLB_PLAYWRIGHT_MODULE??'playwright');
const base=process.argv[2]??'http://127.0.0.1:8913';
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.MLB_BROWSER_EXECUTABLE?{executablePath:process.env.MLB_BROWSER_EXECUTABLE}:{})});
 try{
  const context=await browser.newContext();
  const data=await (await context.request.get(base+'/api/model.json')).json();
  delete data.prospective_evaluation; // The later evaluation is outside this presentation-only fixture.
  const day='2027-04-01';
  const detail=await (await context.request.get(base+`/api/forecast-days/${day}.json`)).json();
  const existing=detail.forecast_archive.forecasts[0];
  const extra=structuredClone(detail.forecast_archive.observations[0]);
  extra.game_id=999999;extra.state='cancelled';extra.status='Cancelled';extra.coded_game_state='C';extra.status_code='CO';
  delete extra.event_id;
  extra.event_id=createHash('sha256').update(JSON.stringify(Object.fromEntries(Object.entries(extra).sort(([a],[b])=>a.localeCompare(b))))).digest('hex');
  detail.forecast_archive.observations.push(extra);
  detail.forecast_archive.ledger_sha256['game_observations.jsonl']='f'.repeat(64);
  const dayBody=JSON.stringify(detail);
  data.archive_files[day]=createHash('sha256').update(dayBody).digest('hex');
  const body=JSON.stringify(data),hash=createHash('sha256').update(body).digest('hex');
  const page=await context.newPage();
  await page.route('**/evidence_identity.mjs',route=>route.fulfill({contentType:'text/javascript',body:`export const evidenceSha256='${hash}';`}));
  await page.route('**/api/forecast-days/*.json',route=>route.fulfill({contentType:'application/json',body:dayBody}));
  await page.route('**/api/model.json',route=>route.fulfill({contentType:'application/json',body}));
  const {TEAM_IDS}=await import('./static_schedule.mjs');
  const numeric=code=>Number(Object.keys(TEAM_IDS).find(key=>TEAM_IDS[key]===code));
  await page.route('**/api/schedule?*',route=>replyWithSchedule(route,{totalGames:1,dates:[{date:existing.official_date,games:[{gamePk:existing.game_id,season:'2027',officialDate:existing.official_date,gameType:'R',gameDate:existing.scheduled_start,status:{abstractGameState:'Preview',codedGameState:'S',detailedState:'Scheduled'},teams:{home:{team:{id:numeric(existing.home_team_id),name:'Home'}},away:{team:{id:numeric(existing.away_team_id),name:'Away'}}}}]}]}));
  await page.goto(base);
  await page.locator('.quick-match').click();
  await page.locator('#games .game').waitFor();
  assert.match(await page.locator('#games').innerText(),/public availability verified/);
  assert.doesNotMatch(await page.locator('#games').innerText(),/public verification pending/);
  console.log('Original forecast remains publicly verified after an unrelated observation changes the current archive hash.');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
