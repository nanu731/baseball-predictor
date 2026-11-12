// Verify the public assets before appending a real, non-backdated publication receipt.
const assert=require('node:assert/strict');
const {readFile,appendFile}=require('node:fs/promises');
const path=require('node:path');
const os=require('node:os');
const fs=require('node:fs');
const {fileHashes,rebuildExport,assertSourceExport,requiredHeaders,assertHeaders,deploymentIdentity,forecastMembership}=require('./publication_verification.cjs');
const {chromium}=require(process.env.MLB_PLAYWRIGHT_MODULE??'playwright');

(async()=>{
 const [url,directory,sourceCommit,versionId]=process.argv.slice(2);
 assert.equal(new URL(url).origin,'https://mlbpredictions.happybuddha1008.workers.dev');
 assert.match(sourceCommit,/^[a-f0-9]{40,64}$/);
 assert.match(versionId,/^[a-f0-9-]{36}$/);
 assert.match(process.env.MLB_WRANGLER_VERSION??'',/^\d+\.\d+\.\d+$/);
 const repository=process.env.MLB_HISTORY_REPOSITORY??__dirname;
 const snapshot=fs.mkdtempSync(path.join(os.tmpdir(),'mlb-receipt-source-'));
 let allHashes;
 try{const rebuilt=rebuildExport(repository,sourceCommit,snapshot);assertSourceExport(directory,rebuilt);allHashes=fileHashes(rebuilt);}
 finally{fs.rmSync(snapshot,{recursive:true,force:true});}
 const hashes=Object.fromEntries(Object.entries(allHashes).filter(([name])=>name!=='/_headers'));
 const headerText=await readFile(path.join(directory,'_headers'),'utf8');
 const browser=await chromium.launch({headless:true,...(process.env.MLB_BROWSER_EXECUTABLE?{executablePath:process.env.MLB_BROWSER_EXECUTABLE}:{})});
 let observed;
 try{
  const page=await browser.newPage();
  const response=await page.goto(url);
  assert.equal(response.status(),200);
  const headers=await response.allHeaders();
  assertHeaders(headers,requiredHeaders(headerText,'/'));
  observed=await page.evaluate(async paths=>{
   const result={};
   for(const name of paths){
    const response=await fetch(name,{cache:'no-store'});
    if(!response.ok)throw new Error(`Public asset unavailable: ${name}`);
    result[name]={hash:[...new Uint8Array(await crypto.subtle.digest('SHA-256',await response.arrayBuffer()))].map(x=>x.toString(16).padStart(2,'0')).join(''),headers:Object.fromEntries(response.headers)};
   }
   return result;
  },Object.keys(hashes));
 }finally{await browser.close();}
 for(const [name,expected] of Object.entries(hashes)){assert.equal(observed[name].hash,expected,`Public asset differs: ${name}`);assertHeaders(observed[name].headers,requiredHeaders(headerText,name));}
 const evidence=JSON.parse(await readFile(path.join(directory,'api/model.json'),'utf8'));
 const account=process.env.CLOUDFLARE_ACCOUNT_ID;
 assert.match(account??'',/^[a-f0-9]{32}$/,'Existing account identity is required for read-only deployment verification');
 let token=process.env.CLOUDFLARE_API_TOKEN;
 if(!token){
  const config=await readFile(path.join(os.homedir(),'Library/Preferences/.wrangler/config/default.toml'),'utf8');
  token=config.match(/^oauth_token\s*=\s*"([^"]+)"/m)?.[1];
 }
 assert.ok(token,'Existing hosting authentication required');
 const metadataResponse=await fetch(`https://api.cloudflare.com/client/v4/accounts/${account}/workers/scripts/mlbpredictions/deployments`,{headers:{Authorization:'Bearer '+token},signal:AbortSignal.timeout(20000)});
 assert.equal(metadataResponse.status,200,'Read-only deployment metadata could not be verified');
 const metadata=await metadataResponse.json();assert.equal(metadata.success,true,'Deployment metadata lookup failed');
 const deployment=deploymentIdentity(metadata.result,versionId);
 const receipt={schema_version:1,kind:'verified_publication',public_url:new URL(url).origin,
  source_commit:sourceCommit,...deployment,publisher:'wrangler_static_assets_only',publisher_version:process.env.MLB_WRANGLER_VERSION,
  verified_at:new Date().toISOString(),published_at:null,publication_time_basis:'verified_public_availability_upper_bound',
  source_export_verified:true,deployment_metadata_verified:true,required_headers_verified:true,
  artifact_sha256:evidence.preseason_artifact_sha256,ledger_sha256:evidence.forecast_archive.ledger_sha256,
  shadow_identity:evidence.t1_forecast_archive?{artifact_sha256:evidence.t1_forecast_archive.artifact_sha256,ledger_sha256:evidence.t1_forecast_archive.ledger_sha256}:null,
  public_assets_sha256:hashes,export_files_sha256:allHashes,forecast_membership:forecastMembership(evidence,hashes)};
 await appendFile(path.join(__dirname,'publication_receipts.jsonl'),JSON.stringify(receipt)+'\n');
 console.log(JSON.stringify({public_url:receipt.public_url,verified_at:receipt.verified_at,assets_verified:Object.keys(hashes).length,receipt_appended:true}));
})().catch(error=>{console.error(error);process.exitCode=1;});
