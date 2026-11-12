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
  await page.route('https://statsapi.mlb.com/**',route=>route.fulfill({json:{dates:[{date:'2027-04-01',games}]}}));
  await page.goto(base);
  await page.waitForFunction(()=>document.querySelector('#games').getAttribute('aria-busy')==='false');
  await page.locator('#tab-replay').click();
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
  await page.locator('#evidence-track').selectOption('preseason');
  try{
   assert.match(await page.locator('.method-copy').innerText(),/three logistic regularization/);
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
  try{assert.match(await page.locator('#status').innerText(),/1 upcoming/);}catch{failures.push('upcoming count includes ineligible games');}
  console.log(JSON.stringify({base,previousReplayText:before.slice(0,90),failures},null,2));
  assert.deepEqual(failures,[]);
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
