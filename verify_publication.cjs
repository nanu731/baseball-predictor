// Verify the public assets before appending a real, non-backdated publication receipt.
const assert=require('node:assert/strict');
const {readFile,readdir,appendFile}=require('node:fs/promises');
const path=require('node:path');
const {createHash}=require('node:crypto');
const {chromium}=require(process.env.MLB_PLAYWRIGHT_MODULE??'playwright');

(async()=>{
 const [url,directory,sourceCommit,deploymentId]=process.argv.slice(2);
 assert.equal(new URL(url).origin,'https://mlbpredictions.happybuddha1008.workers.dev');
 assert.match(sourceCommit,/^[a-f0-9]{40,64}$/);
 assert.match(deploymentId,/^[a-f0-9-]{36}$/);
 assert.match(process.env.MLB_WRANGLER_VERSION??'',/^\d+\.\d+\.\d+$/);
 const files=(await readdir(directory,{recursive:true})).filter(name=>name!=='api'&&name!=='_headers');
 const hashes={};
 for(const name of files)hashes['/'+name]=createHash('sha256').update(await readFile(path.join(directory,name))).digest('hex');
 const browser=await chromium.launch({headless:true,...(process.env.MLB_BROWSER_EXECUTABLE?{executablePath:process.env.MLB_BROWSER_EXECUTABLE}:{})});
 let observed;
 try{
  const page=await browser.newPage();
  const response=await page.goto(url);
  assert.equal(response.status(),200);
  const headers=await response.allHeaders();
  assert.match(headers['content-security-policy'],/connect-src 'self' https:\/\/statsapi.mlb.com/);
  assert.equal(headers['x-content-type-options'],'nosniff');
  observed=await page.evaluate(async paths=>{
   const result={};
   for(const name of paths){
    const response=await fetch(name,{cache:'no-store'});
    if(!response.ok)throw new Error(`Public asset unavailable: ${name}`);
    result[name]=[...new Uint8Array(await crypto.subtle.digest('SHA-256',await response.arrayBuffer()))].map(x=>x.toString(16).padStart(2,'0')).join('');
   }
   return result;
  },Object.keys(hashes));
 }finally{await browser.close();}
 assert.deepEqual(observed,hashes,'Public release differs from the expected static export');
 const evidence=JSON.parse(await readFile(path.join(directory,'api/model.json'),'utf8'));
 const receipt={schema_version:1,kind:'verified_publication',public_url:new URL(url).origin,
  source_commit:sourceCommit,deployment_id:deploymentId,publisher:'wrangler_static_assets_only',publisher_version:process.env.MLB_WRANGLER_VERSION,
  verified_at:new Date().toISOString(),published_at:null,publication_time_basis:'verified_public_availability_upper_bound',
  artifact_sha256:evidence.preseason_artifact_sha256,ledger_sha256:evidence.forecast_archive.ledger_sha256,
  public_assets_sha256:hashes};
 await appendFile(path.join(__dirname,'publication_receipts.jsonl'),JSON.stringify(receipt)+'\n');
 console.log(JSON.stringify({public_url:receipt.public_url,verified_at:receipt.verified_at,assets_verified:Object.keys(hashes).length,receipt_appended:true}));
})().catch(error=>{console.error(error);process.exitCode=1;});
