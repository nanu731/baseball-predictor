const {replyWithSchedule}=require('./schedule_fixture.cjs');
const assert=require('node:assert/strict');
const {chromium}=require(process.env.MLB_PLAYWRIGHT_MODULE??'playwright');
const base=process.argv[2]??'http://127.0.0.1:8900';
const fixtureGame=(id,status={abstractGameState:'Preview',codedGameState:'S',detailedState:'Scheduled'})=>({gamePk:id,season:'2027',officialDate:'2027-04-01',gameType:'R',gameDate:'2027-04-01T17:00:00Z',status,teams:{home:{team:{id:119,name:'Dodgers'}},away:{team:{id:112,name:'Cubs'}}}});

(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.MLB_BROWSER_EXECUTABLE?{executablePath:process.env.MLB_BROWSER_EXECUTABLE}:{})});
 const failures=[];
 try{
  const context=await browser.newContext();
  const page=await context.newPage();
  let games=[fixtureGame(1)];
  await page.route('**/api/schedule?*',route=>replyWithSchedule(route,{totalGames:new Set(games.map(game=>game.gamePk)).size,dates:[{date:'2027-04-01',games}]}));
  await page.goto(base);
  await page.waitForFunction(()=>document.querySelector('#games').getAttribute('aria-busy')==='false');
  await page.locator('#tab-replay').click();
  await page.locator('#archive-mode').selectOption('historical');
  await page.locator('#replay-track').selectOption('preseason');
  await page.waitForFunction(()=>document.querySelector('#replay-games .game'));
  const before=await page.locator('#replay-games').innerText();
  let started,release;
  const begun=new Promise(resolve=>{started=resolve;});
  const gate=new Promise(resolve=>{release=resolve;});
  await page.route('**/api/replay-daily.json',async route=>{started();await gate;await route.abort();});
  await page.locator('#replay-track').selectOption('daily');
  await begun;
  try{assert.equal(await page.locator('#replay-games .game').count(),0,'old preseason cards under daily selection');}catch(error){failures.push(error.message);}
  await page.locator('#replay-date').dispatchEvent('change');
  try{assert.match(await page.locator('#replay-games').innerText(),/Loading/,'date change must preserve loading state');}catch(error){failures.push(error.message);}
  release();
  await page.waitForFunction(()=>document.querySelector('#replay-games').innerText.includes('Replay unavailable'));
  try{assert.match(await page.locator('#status').innerText(),/replay.*unavailable/i,'replay failure must be announced');}catch(error){failures.push(error.message);}
  await page.unroute('**/api/replay-daily.json');
  await page.locator('#tab-method').click();
  await page.locator('#method .method-copy > summary').click();
  await page.locator('#evidence-track').selectOption('preseason');
  try{
   assert.match(await page.locator('#method .method-copy').innerText(),/three logistic regularization/);
   assert.match(await page.locator('#experimental-research').innerText(),/not a new untouched test/);
   assert.match(await page.locator('#experimental-research').innerText(),/includes zero/);
   await page.getByText('Statistical details and uncertainty',{exact:true}).click();
   assert.match(await page.locator('#model-results').innerText(),/Post-evaluation descriptive diagnostics/);
   assert.match(await page.locator('#model-results').innerText(),/independent-binomial approximation/);
   const data=await (await context.request.get(base+'/api/model.json')).json();
   const firstBin=data.diagnostics.tracks.preseason.calibration[0];
   const calibration=page.locator('#model-results table').filter({hasText:'2025 reliability by predicted probability band'});
   const cells=await calibration.locator('tbody tr').first().locator('td').allTextContents();
   assert.match(cells[0],new RegExp('^'+firstBin.n));
   assert.equal(cells[1],(100*firstBin.mean_probability).toFixed(1)+'%');
   assert.equal(cells[2],(100*firstBin.observed_home_win_rate).toFixed(1)+'%');
   assert.match(await page.getByRole('link',{name:'Download held-out replay'}).getAttribute('href'),/preseason/);
  }catch(error){failures.push('model-specific methodology/download: '+error.message);}
  games=[fixtureGame(1),fixtureGame(2,{abstractGameState:'Final',codedGameState:'C',detailedState:'Cancelled'}),fixtureGame(3,{abstractGameState:'Final',codedGameState:'D',detailedState:'Postponed'}),fixtureGame(4,{abstractGameState:'Live',codedGameState:'I',detailedState:'In Progress'}),fixtureGame(5,{abstractGameState:'Final',codedGameState:'F',detailedState:'Final'})];
  await page.locator('#tab-schedule').click();
  await page.locator('#refresh').click();
  await page.waitForFunction(()=>document.querySelectorAll('#games .game').length===5&&document.querySelector('#games').getAttribute('aria-busy')==='false');
  for(const status of ['Cancelled','Postponed','In Progress','Final']){
   const card=page.locator('#games .game').filter({has:page.locator('.tag',{hasText:new RegExp('^'+status+'$')})});
   try{assert.doesNotMatch(await card.locator('.probability').allTextContents().then(x=>x.join(' ')),/\d+\.\d%/);}catch{failures.push('ineligible probability: '+status);}
  }
  assert.equal(await page.locator('#games .tag').filter({hasText:'Scheduled'}).count(),1);
  assert.equal(await page.locator('#games [data-forecast-status=unrecorded_preview]').count(),1);
  assert.equal(await page.locator('#games [data-forecast-status=unavailable]').count(),4);
  const evidence=await (await context.request.get(base+'/api/model.json')).json();
  const record=(await (await context.request.get(base+'/api/forecasts.json')).json()).forecasts[0];
  const {TEAM_IDS}=await import('./static_schedule.mjs');
  const numeric=code=>Number(Object.keys(TEAM_IDS).find(id=>TEAM_IDS[id]===code));
  const actual={...fixtureGame(record.game_id),gameDate:record.scheduled_start,teams:{home:{team:{id:numeric(record.home_team_id),name:'Recorded home team'}},away:{team:{id:numeric(record.away_team_id),name:'Recorded away team'}}}};
  async function refreshGame(game){games=[game];await page.locator('#refresh').click();await page.waitForFunction(()=>document.querySelector('#games').getAttribute('aria-busy')==='false');}
  await refreshGame(actual);
  await page.locator('.quick-match').click();
  assert.match(await page.locator('#games').innerText(),/Recorded preseason team estimate/);
  assert.ok((await page.locator('#games').innerText()).includes((100*record.home_win_probability).toFixed(1)+'%'));
  const changedModel=structuredClone(evidence);changedModel.preseason_artifact_sha256='f'.repeat(64);
  await page.route('**/api/model.json',route=>route.fulfill({json:changedModel}));
  await refreshGame(actual);
  assert.match(await page.locator('#model-results').innerText(),/Model evidence unavailable/);
  assert.equal(await page.locator('#games [data-forecast-id]').count(),0);
  await page.unroute('**/api/model.json');
  const rescheduledStart=new Date(record.scheduled_start);rescheduledStart.setUTCHours(rescheduledStart.getUTCHours()+1);
  await refreshGame({...actual,gameDate:rescheduledStart.toISOString()});
  await page.locator('#games summary').first().click();
  assert.match(await page.locator('#games').innerText(),/Unrecorded model preview/);
  assert.equal(await page.locator('#games [data-forecast-id]').count(),0);
  assert.match(await page.locator('#games').innerText(),/excluded from prospective scoring/);
  for(const status of [{abstractGameState:'Final',codedGameState:'C',detailedState:'Cancelled: Rain'},{abstractGameState:'Final',codedGameState:'D',detailedState:'Postponed: Rain'},{abstractGameState:'Live',codedGameState:'T',detailedState:'Suspended: Rain'}]){
   await refreshGame({...actual,status});
   assert.doesNotMatch((await page.locator('#games .probability').allTextContents()).join(' '),/\d+\.\d%/);
  }
  await refreshGame({...actual,status:{abstractGameState:'Final',codedGameState:'F',detailedState:'Final'}});
  await page.locator('#games summary').first().click();
  assert.match(await page.locator('#games').innerText(),/Archived recorded pregame estimate/);
  assert.equal(await page.locator('#games .tag').innerText(),'Final');
  assert.equal(await page.locator('#games .tag').filter({hasText:'Scheduled'}).count(),0);
  assert.equal(await page.locator('#games [data-forecast-status=unrecorded_preview]').count(),0);
  await refreshGame({...actual,gamePk:undefined,officialDate:'2026-04-01',season:'2026'});
  assert.match(await page.locator('#games').innerText(),/Schedule unavailable/);
  assert.equal(await page.locator('#games .probability').count(),0);
  console.log(JSON.stringify({base,previousReplayText:before.slice(0,90),failures},null,2));
  assert.deepEqual(failures,[]);
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
