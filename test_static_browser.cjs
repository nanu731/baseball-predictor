const assert=require('node:assert/strict');
// Use an existing Playwright installation; this check installs nothing.
const {chromium}=require(process.env.MLB_PLAYWRIGHT_MODULE??'playwright');

(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.MLB_BROWSER_EXECUTABLE?{executablePath:process.env.MLB_BROWSER_EXECUTABLE}:{})});
 try {
  const context=await browser.newContext({timezoneId:'America/New_York',viewport:{width:1440,height:1000}});
  const page=await context.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  const base=process.argv[2]??'http://127.0.0.1:8898';
  const evidence=await (await context.request.get(base+'/api/model.json')).json();
  const scheduleResponse=page.waitForResponse(r=>r.url().startsWith('https://statsapi.mlb.com/api/v1/schedule'));
  await page.goto(base);
  const upstream=await scheduleResponse;
  assert.equal(upstream.status(),200);
  await page.waitForFunction(()=>document.querySelector('#games').getAttribute('aria-busy')==='false');
  assert.equal(await page.locator('#games .game').count(),8);
  assert.match(await page.locator('#forecast-notice').innerText(),/2027 recorded preseason estimates/);
  const raw=await upstream.json();
  assert.equal(raw.totalGames,8);
  assert.ok(raw.dates[0].games.some(g=>g.gameDate));
  const first=await page.locator('#games .game').first().innerText();
  assert.match(first,/\d+\.\d%/);
  assert.match(first,/preseason team estimate/i);
  await page.locator('#games details').first().locator('summary').click();
  assert.match(await page.locator('#games details').first().innerText(),/Not announced/);
  await page.screenshot({path:'/tmp/mlb-static-desktop.png',fullPage:true});
  await page.locator('#team').selectOption('LAN');
  assert.equal(await page.locator('#games .game').count(),1);
  await page.locator('#team').selectOption('all');
  await page.locator('#tab-method').click();
  for(const [track,key] of [['daily','metrics'],['preseason','preseason_metrics']]){
   await page.locator('#evidence-track').selectOption(track);
   assert.match(await page.locator('#model-results').innerText(),new RegExp((100*evidence[key].holdout.accuracy).toFixed(1).replace('.','\\.')+'%'));
   assert.match(await page.locator('#model-results').innerText(),/2,426/);
  }
  await page.locator('#tab-replay').click();
  await page.locator('#archive-mode').selectOption('historical');
  await page.waitForFunction(()=>document.querySelector('#replay-games .game'));
  for(const track of ['daily','preseason']){
   const replayResponse=page.waitForResponse(r=>r.url().includes(`/api/replay-${track}.json`));
   await page.locator('#replay-track').selectOption(track);
   await replayResponse;
   await page.waitForFunction(()=>document.querySelector('#replay-games .game'));
   assert.match(await page.locator('#replay-games').innerText(),/Retrospective replay/);
   assert.match(await page.locator('#replay-games').innerText(),/Final result:/);
  }
  const dailyRows=await (await context.request.get(base+'/api/replay-daily.json')).json();
  const preseasonRows=await (await context.request.get(base+'/api/replay-preseason.json')).json();
  const preseasonPct=(100*preseasonRows[0].home_win_probability).toFixed(1)+'%';
  let dailyStarted;
  const started=new Promise(resolve=>{dailyStarted=resolve;});
  await page.route('**/api/replay-daily.json',async route=>{dailyStarted();await new Promise(resolve=>setTimeout(resolve,300));await route.fulfill({json:dailyRows});});
  await page.route('**/api/replay-preseason.json',route=>route.fulfill({json:preseasonRows}));
  await page.locator('#replay-track').selectOption('daily');
  await started;
  await page.locator('#replay-track').selectOption('preseason');
  await page.waitForFunction(value=>document.querySelector('#replay-games').innerText.includes(value),preseasonPct);
  await new Promise(resolve=>setTimeout(resolve,400));
  assert.ok((await page.locator('#replay-games').innerText()).includes(preseasonPct));
  await page.unroute('**/api/replay-daily.json');
  await page.unroute('**/api/replay-preseason.json');
  await page.locator('#tab-schedule').click();
  await page.setViewportSize({width:390,height:844});
  await page.screenshot({path:'/tmp/mlb-static-mobile.png',fullPage:true});
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth),false);
  await page.locator('#schedule-date').fill('2027-01-01');
  await page.locator('#schedule-date').dispatchEvent('change');
  await page.waitForFunction(()=>document.querySelector('#games').getAttribute('aria-busy')==='false');
  assert.match(await page.locator('#games').innerText(),/No games on this date/);
  assert.equal(await page.locator('#previous').isDisabled(),true);
  await page.route('https://statsapi.mlb.com/**',r=>r.abort());
  await page.locator('#refresh').click();
  await page.waitForFunction(()=>document.querySelector('#games').innerText.includes('Schedule unavailable'));
  assert.match(await page.locator('#status').innerText(),/could not be loaded/);
  await page.unroute('https://statsapi.mlb.com/**');
  const fixture={totalGames:1,dates:[{date:'2027-04-01',games:[{gamePk:1,season:'2027',officialDate:'2027-04-01',gameType:'R',gameDate:'2027-04-01T17:00:00Z',status:{abstractGameState:'Preview',codedGameState:'S',detailedState:'Scheduled'},teams:{home:{team:{id:119,name:'Los Angeles Dodgers'}},away:{team:{id:112,name:'Chicago Cubs'}}}}]}]};
  await page.route('https://statsapi.mlb.com/**',r=>r.fulfill({json:fixture}));
  await page.locator('#schedule-date').fill('2027-04-01');
  await page.locator('#schedule-date').dispatchEvent('change');
  await page.waitForFunction(()=>document.querySelector('#games').getAttribute('aria-busy')==='false');
  assert.match(await page.locator('#games').innerText(),/1:00 PM EDT/);
  assert.match(await page.locator('#games').innerText(),/Unrecorded model preview — excluded from prospective scoring/); // Synthetic ID 1 has no recorded forecast.
  assert.equal(await page.locator('#games [data-forecast-id]').count(),0);
  fixture.dates[0].games[0].status.startTimeTBD=true;
  await page.locator('#refresh').click();
  await page.waitForFunction(()=>document.querySelector('#games').innerText.includes('Time to be announced'));
  await page.route('**/api/model.json',route=>route.abort());
  await page.locator('#refresh').click();
  await page.waitForFunction(()=>document.querySelector('#forecast-notice strong').innerText==='Current forecasts unavailable');
  await page.waitForFunction(()=>document.querySelector('#games').getAttribute('aria-busy')==='false');
  assert.doesNotMatch(await page.locator('#games').innerText(),/\d+\.\d%/);
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({base,realScheduleGames:raw.totalGames,cors:'direct browser fetch succeeded',preseasonProbabilities:'real artifact match',replays:'daily and preseason',results:'both 2426-game holdouts',mobileOverflow:false,errors,checked:'team filter, empty schedule, previous boundary, unavailable schedule, TBD pitchers/time, America/New_York conversion, replay request race, failed model evidence clears probabilities'}));
 } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
