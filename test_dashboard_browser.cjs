// Browser-only synthetic responses; no production forecast, quote, result or receipt is written.
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {chromium}=require(process.env.MLB_PLAYWRIGHT_MODULE??'playwright');
const hash=text=>createHash('sha256').update(text).digest('hex');
const base=process.argv[2]??'http://127.0.0.1:8951';
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.MLB_BROWSER_EXECUTABLE?{executablePath:process.env.MLB_BROWSER_EXECUTABLE}:{})});
 try{
  const context=await browser.newContext({viewport:{width:1440,height:1000}});
  const evidence=await (await context.request.get(base+'/api/model.json')).json();
  const archive=await (await context.request.get(base+'/api/recorded-archive.json')).json();
  const forecast=(await (await context.request.get(base+'/api/forecasts.json')).json()).forecasts[0];
  const {TEAM_IDS}=await import('./static_schedule.mjs'),numeric=code=>Number(Object.keys(TEAM_IDS).find(id=>TEAM_IDS[id]===code));
  const schedule={totalGames:1,dates:[{date:forecast.official_date,games:[{gamePk:forecast.game_id,season:'2027',officialDate:forecast.official_date,gameType:'R',gameDate:forecast.scheduled_start,status:{abstractGameState:'Preview',codedGameState:'S',detailedState:'Scheduled'},teams:{home:{team:{id:numeric(forecast.home_team_id),name:'Recorded home'}},away:{team:{id:numeric(forecast.away_team_id),name:'Recorded away'}}}}]}]};
  const page=await context.newPage(),errors=[];page.on('pageerror',error=>errors.push(error.message));
  await page.route('https://statsapi.mlb.com/**',route=>route.fulfill({json:schedule}));
  await page.goto(base);await page.locator('#games .game').waitFor();
  await page.waitForFunction(()=>[...document.querySelectorAll('#games .team-logo img')].every(image=>image.complete&&image.naturalWidth>0));
  assert.equal(await page.locator('#games .probability-bar').count(),1);
  await page.locator('#tab-guide').focus();await page.keyboard.press('Enter');
  assert.equal(await page.locator('#guide').isVisible(),true);
  assert.equal(await page.locator('main>section:visible').count(),1);
  assert.equal(await page.locator('#tab-guide').getAttribute('aria-pressed'),'true');
  assert.match(await page.locator('#guide').innerText(),/Recent form, rest and 2027 game results do not update P0/);
  const guideSummary=page.locator('#guide summary').first();
  await guideSummary.focus();await page.keyboard.press('Enter');
  assert.equal(await page.locator('#guide details').first().getAttribute('open'),'');
  assert.equal((await context.request.get(new URL(await page.locator('#guide a').first().getAttribute('href'),base).href)).status(),200);
  await page.screenshot({path:'/tmp/mlb-guide-desktop.png',fullPage:true});
  await page.setViewportSize({width:390,height:844});
  await page.locator('#guide details').evaluateAll(nodes=>nodes.forEach(node=>node.open=true));
  for(const size of ['100%','200%']){
   await page.evaluate(size=>document.documentElement.style.fontSize=size,size);
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  }
  await page.evaluate(()=>document.documentElement.style.fontSize='100%');
  await page.screenshot({path:'/tmp/mlb-guide-mobile.png',fullPage:true});
  await page.setViewportSize({width:1440,height:1000});
  await page.locator('#tab-method').click();
  assert.equal(await page.locator('#guide').isHidden(),true);
  for(const track of ['preseason','daily']){
   await page.locator('#evidence-track').selectOption(track);
   const points=await page.locator('#model-results circle[data-mean]').evaluateAll(nodes=>nodes.map(node=>({mean:Number(node.dataset.mean),observed:Number(node.dataset.observed),n:Number(node.dataset.count)})));
   assert.deepEqual(points,evidence.diagnostics.tracks[track].calibration.map(row=>({mean:row.mean_probability,observed:row.observed_home_win_rate,n:row.n})));
   const bars=await page.locator('#model-results rect[data-month]').evaluateAll(nodes=>nodes.map(node=>({month:node.dataset.month,value:Number(node.dataset.difference)})));
   assert.deepEqual(bars,evidence.diagnostics.tracks[track].monthly.map(row=>({month:row.month,value:row.log_loss_difference_vs_baseline})));
  }
  await page.locator('#evidence-track').selectOption('preseason');
  await page.screenshot({path:'/tmp/mlb-dashboard-results-desktop.png',fullPage:true});
  await page.setViewportSize({width:390,height:844});
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  await page.screenshot({path:'/tmp/mlb-dashboard-results-mobile.png',fullPage:true});
  await page.locator('#tab-picks').click();
  await page.locator('#tab-replay').click();await page.locator('#archive-records .game').first().waitFor();
  assert.match(await page.locator('#status').innerText(),/Recorded archive: .*observed games.*graded/);
  assert.equal(await page.locator('#archive-mode').inputValue(),'recorded');
  const graded=archive.games.filter(row=>['correct','incorrect'].includes(row.score_status)).length;
  assert.match(await page.locator('#archive-summary').innerText(),new RegExp(`${graded} graded`));
  await page.locator('#archive-chart [role=button]').first().focus();await page.keyboard.press('Enter');
  assert.ok(await page.evaluate(()=>document.activeElement.matches('#archive-records .game')));
  await page.screenshot({path:'/tmp/mlb-dashboard-recorded-mobile.png',fullPage:true});
  await page.locator('#archive-mode').selectOption('historical');await page.locator('#replay-games .game').first().waitFor();
  assert.match(await page.locator('#archive-summary').innerText(),/retrospective replay/);
  const historicalRows=await (await context.request.get(base+'/api/replay-preseason.json')).json();
  assert.deepEqual(await page.locator('#archive-range option').evaluateAll(options=>options.map(option=>option.value)),['date','all',...[...new Set(historicalRows.map(row=>row.official_date.slice(0,7)))].sort()]);
  await page.locator('#archive-range').selectOption('2025-04');
  assert.ok((await page.locator('#replay-games .game-top').allTextContents()).every(text=>text.includes('2025-04-')));
  assert.equal(await page.locator('#archive-records').isHidden(),true);
  await page.locator('#archive-range').selectOption('all');
  assert.match(await page.locator('#archive-page').innerText(),/1–24 of/);
  await page.locator('#archive-next').click();assert.match(await page.locator('#archive-page').innerText(),/25–48 of/);
  await page.locator('#archive-search').fill('Nonexistent synthetic team');assert.equal(await page.locator('#replay-games .game').count(),0);
  await page.locator('#archive-search').fill('');
  await page.locator('#archive-mode').selectOption('recorded');await page.locator('#archive-records .game').first().waitFor();
  const originalArchive=await (await context.request.get(base+'/api/recorded-archive.json')).text();
  await page.route('**/api/recorded-archive.json',route=>route.fulfill({contentType:'application/json',body:originalArchive+' '}));
  await page.locator('#refresh').click();await page.waitForFunction(()=>document.querySelector('#archive-records').innerText.includes('Recorded archive unavailable'));
  assert.match(await page.locator('#status').innerText(),/Recorded archive unavailable/);
  assert.equal(await page.locator('#archive-chart svg').count(),0);
  assert.equal(await page.locator('#archive-records .game').count(),0);
  await page.unroute('**/api/recorded-archive.json');
  await page.route('**/assets/team-logos/**',route=>route.abort());
  await page.locator('#tab-schedule').click();await page.locator('#refresh').click();await page.locator('#games .game').waitFor();
  await page.locator('#games .team-logo img').evaluateAll(images=>images.forEach(image=>image.src+='?failed-logo-check'));
  await page.waitForFunction(()=>document.querySelectorAll('#games .team-logo img').length===0);
  assert.equal(await page.locator('#games .team-logo').count(),2);
  await page.evaluate(()=>document.documentElement.style.fontSize='200%');
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  await page.locator('#tab-picks').click();await page.waitForFunction(()=>document.querySelector('#daily-picks').getAttribute('aria-busy')==='false');
  assert.match(await page.locator('#daily-picks').innerText(),/2027 season has not started|No saved snapshot/);
  assert.deepEqual(errors,[]);

  // Validated synthetic market-day responses exercise availability gates and saved-price labeling.
  for(const passed of [false,true]){
   const data={schema_version:2,official_date:'2027-04-01',issued_at:'2027-04-01T16:00:00Z',first_start:'2027-04-01T20:00:00Z',model_version:'synthetic_p0',run_model_version:'synthetic_run_model',run_model_passed:passed,quote_status:'available',quote_reason:'quotes_available',games:[],picks:{winner:null,spread:null,total:null}};
   function pair(book,key,market,line,win,push,homePrice,awayPrice){
    const loss=1-win-push,conditional=win/(1-push),bookProbability=(1/homePrice)/(1/homePrice+1/awayPrice),first={bookmaker:book,bookmaker_key:key,quote_updated_at:'2027-04-01T15:55:00Z',market,side:market==='totals'?'over':'home',line,decimal_price:homePrice,model_win_probability:win,push_probability:push,model_loss_probability:loss,market_probability:bookProbability,model_conditional_probability:conditional,edge:conditional-bookProbability,expected_return:win*(homePrice-1)-loss,line_delta:market==='totals'?8.3-line:null};
    return [first,{...first,side:market==='totals'?'under':'away',line:market==='spreads'?-line:line,decimal_price:awayPrice,model_win_probability:loss,model_loss_probability:win,market_probability:1-bookProbability,model_conditional_probability:loss/(1-push),edge:loss/(1-push)-(1-bookProbability),expected_return:loss*(awayPrice-1)-win}];
   }
   const spread=pair('DraftKings','draftkings','spreads',-1.5,.6,0,2,2),comparisons=[...pair('DraftKings','draftkings','h2h',null,.6,0,2,2),...pair('FanDuel','fanduel','h2h',null,.6,0,2.5,1.6),...spread,...pair('FanDuel','fanduel','spreads',-2.5,.4,0,3,1.5),...pair('DraftKings','draftkings','totals',8,.4,.2,2,2)];
   const game={game_id:forecast.game_id,official_date:data.official_date,scheduled_start:data.first_start,home_team_id:forecast.home_team_id,away_team_id:forecast.away_team_id,home_win_probability:.6,expected_home_runs:4.5,expected_away_runs:3.8,bookmaker:null,quote_updated_at:null,comparisons};data.games=[game];data.picks.winner={game_id:game.game_id,side:'home',probability:.6};if(passed)data.picks.spread={...spread[0],game_id:game.game_id};
   const day=JSON.stringify(data),index=JSON.stringify({schema_version:2,status:'available',reason:'quotes_available',checked_at:data.issued_at,bookmakers:['DraftKings','FanDuel'],run_model_passed:passed,run_model_version:data.run_model_version,days:{[data.official_date]:{sha256:hash(day),issued_at:data.issued_at,first_start:data.first_start,verified_at:passed?'2027-04-01T16:05:00Z':null}}});
   const model=JSON.stringify({...evidence,markets_sha256:hash(index)}),testPage=await context.newPage(),requests=[];
   let releaseInitial;
   const initialModelGate=new Promise(resolve=>{releaseInitial=resolve;});
   await testPage.clock.install({time:new Date('2027-04-01T17:00:00Z')});
   testPage.on('request',request=>requests.push(request.url()));
   await testPage.route('https://statsapi.mlb.com/**',route=>route.fulfill({json:{totalGames:0,dates:[]}}));
   await testPage.route('**/api/model.json',async route=>{await initialModelGate;await route.fulfill({contentType:'application/json',body:model});});
   await testPage.route('**/evidence_identity.mjs',route=>route.fulfill({contentType:'text/javascript',body:`export const evidenceSha256='${hash(model)}';`}));
   await testPage.route('**/api/markets.json',route=>route.fulfill({contentType:'application/json',body:index}));
   await testPage.route('**/api/picks-days/*.json',route=>route.fulfill({contentType:'application/json',body:day}));
   await testPage.goto(base);await testPage.locator('#tab-markets').click();releaseInitial();
   await testPage.locator('.comparison-table').first().waitFor();
   await testPage.locator('#tab-picks').click();await testPage.locator('.pick-name').first().waitFor();
   assert.match(await testPage.locator('#daily-picks').innerText(),/60.0% win chance/);
   assert.match(await testPage.locator('#picks-source').innerText(),/archived prices, not current odds/);
   assert.match(await testPage.locator('#picks-source').innerText(),passed?/Publication before the first game verified/:/Pregame publication not yet verified/);
   if(passed)assert.equal(await testPage.locator('#daily-picks .pick-name').count(),2);
   else{assert.equal(await testPage.locator('#daily-picks .pick-name').count(),1);assert.match(await testPage.locator('#daily-picks').innerText(),/offline checks/);}
   await testPage.locator('#tab-markets').click();await testPage.locator('.comparison-table').first().waitFor();
   assert.match(await testPage.locator('#market-comparison').innerText(),/not a market consensus/);
   assert.match(await testPage.locator('#market-comparison').innerText(),/Run line · research/);
   assert.equal(requests.some(url=>url.endsWith('/api/run-distribution.json')),false);
   const homeDK=testPage.locator('tr[data-bookmaker="DraftKings"][data-market="h2h"][data-side="home"]'),homeFD=testPage.locator('tr[data-bookmaker="FanDuel"][data-market="h2h"][data-side="home"]');
   assert.match(await homeDK.innerText(),/\+100/);assert.match(await homeDK.innerText(),/50.0%/);assert.match(await homeDK.innerText(),/\+\$20.00/);assert.match(await homeDK.innerText(),/\+20.00%/);assert.match(await homeDK.innerText(),/Positive estimate/);
   assert.match(await homeFD.innerText(),/\+150/);assert.match(await homeFD.innerText(),/40.0%/);assert.match(await homeFD.innerText(),/\+\$50.00/);assert.equal(await homeFD.locator('.best-price').innerText(),'Best saved price');assert.equal(await homeDK.locator('.best-price').count(),0);
   assert.equal(await testPage.locator('tr[data-market="spreads"] .best-price').count(),0,'different lines are never ranked together');
   assert.match(await testPage.locator('tr[data-bookmaker="DraftKings"][data-market="h2h"][data-side="away"]').innerText(),/Negative estimate/);
   assert.match(await testPage.locator('tr[data-market="totals"]').first().innerText(),/Neutral estimate/);
   if(!passed)assert.match(await testPage.locator('tr[data-market="spreads"]').first().innerText(),/Research only/);
   assert.equal(await testPage.locator('.book-availability li').count(),2);
   assert.match(await testPage.locator('#market-comparison').innerText(),/Total · research: no verified quote for FanDuel/);
   await testPage.screenshot({path:`/tmp/mlb-multi-book-${passed?'eligible':'research'}-desktop.png`,fullPage:true});
   await testPage.setViewportSize({width:390,height:844});assert.equal(await testPage.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
   assert.ok(await homeFD.locator('td[data-label="Expected net / $100"]').evaluate(cell=>{const box=cell.getBoundingClientRect();return box.left>=0&&box.right<=innerWidth;}));
   await testPage.screenshot({path:`/tmp/mlb-multi-book-${passed?'eligible':'research'}-mobile.png`,fullPage:true});
   let started,release;
   const begun=new Promise(resolve=>{started=resolve;}),gate=new Promise(resolve=>{release=resolve;});
   const delayedModel=async route=>{started();await gate;await route.fulfill({contentType:'application/json',body:model});};
   await testPage.route('**/api/model.json',delayedModel);
   await testPage.locator('#refresh').click();await begun;
   try{
    for(const id of ['daily-picks','market-comparison'])assert.equal(await testPage.locator('#'+id).getAttribute('aria-busy'),'true');
    assert.equal(await testPage.locator('.pick-name,.comparison-table').count(),0);
    assert.equal(await testPage.locator('#picks-source').innerText(),'');assert.equal(await testPage.locator('#market-source').innerText(),'');
   }finally{release();}
   await testPage.waitForFunction(()=>!document.querySelector('#refresh').disabled);await testPage.locator('.comparison-table').first().waitFor();
   await testPage.unroute('**/api/model.json',delayedModel);
   await testPage.route('**/api/picks-days/*.json',route=>route.fulfill({contentType:'application/json',body:day+' '}));
   await testPage.locator('#market-date').dispatchEvent('change');await testPage.waitForFunction(()=>document.querySelector('#market-comparison').innerText.includes('Saved snapshot unavailable'));
   assert.equal(await testPage.locator('.comparison-table').count(),0);
   await testPage.close();
  }
  console.log('Dashboard checks passed: real chart parity, logo fallback, archive separation/filtering/pagination/hash failure, keyboard selection, mobile/zoom, offseason and gated saved-market fixtures.');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
