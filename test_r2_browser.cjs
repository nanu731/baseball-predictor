const {replyWithSchedule}=require('./schedule_fixture.cjs');
const assert=require('node:assert/strict');
const {chromium}=require(process.env.MLB_PLAYWRIGHT_MODULE??'playwright');
const base=process.argv[2]??'http://127.0.0.1:8910';
const eventually=async check=>{let error;for(let n=0;n<30;n++){try{await check();return;}catch(e){error=e;}await new Promise(resolve=>setTimeout(resolve,50));}throw error;};

(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.MLB_BROWSER_EXECUTABLE?{executablePath:process.env.MLB_BROWSER_EXECUTABLE}:{})});
 try{
  const context=await browser.newContext();
  const evidence=await (await context.request.get(base+'/api/model.json')).json();
  const row=(await (await context.request.get(base+'/api/forecasts.json')).json()).forecasts[0];
  const {TEAM_IDS}=await import('./static_schedule.mjs');
  const numeric=code=>Number(Object.keys(TEAM_IDS).find(id=>TEAM_IDS[id]===code));
  let payload={totalGames:1,dates:[{date:row.official_date,totalGames:1,games:[{gamePk:row.game_id,officialDate:row.official_date,season:'2027',gameType:'R',gameDate:row.scheduled_start,status:{abstractGameState:'Preview',codedGameState:'S',detailedState:'Scheduled'},teams:{home:{team:{id:numeric(row.home_team_id),name:'Designated home'}},away:{team:{id:numeric(row.away_team_id),name:'Away'}}}}]}]};
  const page=await context.newPage();
  await page.clock.install({time:new Date(Date.parse(row.scheduled_start)-60000)});
  await page.route('**/api/schedule?*',route=>replyWithSchedule(route,payload));
  await page.goto(base);
  await page.locator('.quick-match').click();
  await eventually(async()=>assert.match(await page.locator('#games').innerText(),/Recorded preseason team estimate/));
  await page.locator('#tab-method').click();
  await page.locator('#method .method-copy > summary').click();
  assert.equal(await page.locator('#evidence-track').inputValue(),'preseason');
  assert.equal(await page.locator('#replay-track').inputValue(),'preseason');
  assert.match(await page.locator('#method-inputs').innerText(),/previous full season/);
  assert.match(await page.locator('#replay-download').getAttribute('href'),/replay-preseason/);
  assert.match(await page.locator('#freshness').innerText(),/includes manual selected-date captures/);
  assert.match(await page.locator('#operation-status').innerText(),/Activation and service availability are not confirmed/);
  await page.setViewportSize({width:390,height:844});
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  await page.screenshot({path:'/tmp/mlb-r3-default-mobile.png',fullPage:true});
  await page.setViewportSize({width:1440,height:1000});
  await page.screenshot({path:'/tmp/mlb-r3-default-desktop.png',fullPage:true});
  for(const track of ['daily','preseason']){
   await page.locator('#evidence-track').selectOption(track);
   await page.getByText('Training dates, model identity and limitations',{exact:true}).click();
   const groups=await page.locator('#model-results .evidence > div').allInnerTexts();
   assert.ok(groups.some(text=>text.includes('Evaluation fit through')&&text.includes('2024')));
   assert.ok(groups.some(text=>text.includes('Deployment refit through')&&text.includes('2025')));
  }
  await page.locator('#tab-schedule').click();
  assert.match(await page.locator('#games').innerText(),/Neutral-site and venue-specific advantages are not adjusted/);
  await page.clock.pauseAt(new Date(Date.parse(row.scheduled_start)-30000));
  await page.clock.fastForward(31000);
  await eventually(async()=>assert.match(await page.locator('#status').innerText(),/Schedule needs refreshing after a game start/));
  await page.locator('#games summary').first().click();
  assert.match(await page.locator('#games').innerText(),/Archived recorded pregame estimate/);
  assert.match(await page.locator('#games').innerText(),/status unverified/);
  await page.unroute('**/api/schedule?*');
  await page.route('**/api/schedule?*',route=>route.abort());
  await page.evaluate(()=>window.dispatchEvent(new Event('focus')));
  await eventually(async()=>assert.match(await page.locator('#games').innerText(),/Schedule unavailable/));
  assert.equal(await page.locator('#games .probability').count(),0);
  await page.unroute('**/api/schedule?*');
  payload={totalGames:8,dates:[]};
  await page.route('**/api/schedule?*',route=>replyWithSchedule(route,payload));
  await page.locator('#refresh').click();
  await eventually(async()=>assert.match(await page.locator('#games').innerText(),/Schedule unavailable/));
  assert.doesNotMatch(await page.locator('#games').innerText(),/No games on this date/);
  console.log('R2 browser checks passed: evaluation/refit labels, neutral limitation, timer expiry, activation failure and incomplete-schedule rejection.');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
