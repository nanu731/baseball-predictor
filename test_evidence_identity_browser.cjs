const {replyWithSchedule}=require('./schedule_fixture.cjs');
const assert=require('node:assert/strict');
const {chromium}=require(process.env.MLB_PLAYWRIGHT_MODULE??'playwright');
const base=process.argv[2]??'http://127.0.0.1:8912';
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.MLB_BROWSER_EXECUTABLE?{executablePath:process.env.MLB_BROWSER_EXECUTABLE}:{})});
 try{
  const context=await browser.newContext();
  const original=await (await context.request.get(base+'/api/model.json')).json();
  const page=await context.newPage();
  await page.route('**/api/schedule?*',route=>replyWithSchedule(route,{totalGames:0,dates:[]}));
  for(const mutate of [
   d=>{d.preseason_artifact.preseason_matchups[0].home_win_probability=.99;},
   d=>{d.artifact.model.intercept+=.1;},
   d=>{d.metrics.holdout.log_loss+=.1;},
   d=>{d.preseason_artifact_sha256='f'.repeat(64);}
  ]){
   const data=structuredClone(original);mutate(data);
   await page.route('**/api/model.json',route=>route.fulfill({json:data}));
   await page.goto(base);
   await page.locator('#model-results').filter({hasText:'Model evidence unavailable'}).waitFor({state:'attached'});
   assert.match(await page.locator('#model-results').innerText(),/does not match this validated release/);
   assert.equal(await page.locator('.probability').count(),0);
   await page.unroute('**/api/model.json');
  }
  await page.goto(base);
  await page.locator('#model-results table').first().waitFor({state:'attached'});
  console.log('Browser rejected independent probability, parameter, metric and artifact-identity mutations; unchanged evidence loads.');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
