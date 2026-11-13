// Verify the public assets before appending a real, non-backdated publication receipt.
const assert=require('node:assert/strict');
const {readFile,appendFile}=require('node:fs/promises');
const path=require('node:path');
const os=require('node:os');
const fs=require('node:fs');
const {execFileSync}=require('node:child_process');
const {fileHashes,rebuildExport,assertSourceExport,verifyPublicAssets,deploymentIdentity,forecastMembership,validatePublicLock}=require('./publication_verification.cjs');

(async()=>{
 const [url,directory,sourceCommit,versionId]=process.argv.slice(2);
 assert.equal(new URL(url).origin,'https://mlbpredictions.happybuddha1008.workers.dev');
 assert.match(sourceCommit,/^[a-f0-9]{40,64}$/);
 assert.match(versionId,/^[a-f0-9-]{36}$/);
 assert.match(process.env.MLB_WRANGLER_VERSION??'',/^\d+\.\d+\.\d+$/);
 const repository=process.env.MLB_HISTORY_REPOSITORY??__dirname;
 const snapshot=fs.mkdtempSync(path.join(os.tmpdir(),'mlb-receipt-source-'));
 let allHashes,priorLockVerifiedAt=null;
 try{
  const rebuilt=rebuildExport(repository,sourceCommit,snapshot);assertSourceExport(directory,rebuilt);allHashes=fileHashes(rebuilt);
  if(allHashes['/api/prospective-lock.json']&&Date.now()>=Date.parse('2027-01-01T00:00:00Z')){
   // Later releases require the same lock's independently validated pre-deadline receipt.
   const proof=execFileSync('python3',['-c',"import sys; from pathlib import Path; from prospective_endpoint import load_lock; print(load_lock(Path.cwd(), sys.argv[1])['receipt']['verified_at'])",new Date().toISOString()],{
    cwd:snapshot,encoding:'utf8',env:{...process.env,PYTHONDONTWRITEBYTECODE:'1',MLB_HISTORY_REPOSITORY:repository,MLB_SOURCE_COMMIT:sourceCommit}
   });
   priorLockVerifiedAt=proof.trim();
  }
 }
 finally{fs.rmSync(snapshot,{recursive:true,force:true});}
 const hashes=Object.fromEntries(Object.entries(allHashes).filter(([name])=>name!=='/_headers'));
 const headerText=await readFile(path.join(directory,'_headers'),'utf8');
 await verifyPublicAssets(url,hashes,headerText);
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
 const archive=JSON.parse(await readFile(path.join(directory,'api/forecasts.json'),'utf8'));
 const shadow=JSON.parse(await readFile(path.join(directory,'api/t1-forecasts.json'),'utf8'));
 const members=JSON.parse(await readFile(path.join(directory,'api/publication-membership.json'),'utf8'));
 const seen=new Set(members.map(row=>row.forecast_event_id+':'+row.forecast_type+':'+row.artifact_sha256));
 const newMembers=forecastMembership({forecast_archive:archive,t1_forecast_archive:shadow},hashes).filter(row=>!seen.has(row.forecast_event_id+':'+row.forecast_type+':'+row.artifact_sha256));
 const verifiedAt=new Date().toISOString();
 validatePublicLock(directory,hashes,verifiedAt,priorLockVerifiedAt);
 const receipt={schema_version:1,kind:'verified_publication',public_url:new URL(url).origin,
  source_commit:sourceCommit,...deployment,publisher:'wrangler_static_assets_only',publisher_version:process.env.MLB_WRANGLER_VERSION,
  verified_at:verifiedAt,published_at:null,publication_time_basis:'verified_public_availability_upper_bound',
  source_export_verified:true,deployment_metadata_verified:true,required_headers_verified:true,
  artifact_sha256:evidence.preseason_artifact_sha256,ledger_sha256:archive.ledger_sha256,
  shadow_identity:{artifact_sha256:shadow.artifact_sha256,ledger_sha256:shadow.ledger_sha256},
  public_assets_sha256:hashes,export_files_sha256:allHashes,forecast_membership:newMembers};
 await appendFile(path.join(__dirname,'publication_receipts.jsonl'),JSON.stringify(receipt)+'\n');
 console.log(JSON.stringify({public_url:receipt.public_url,verified_at:receipt.verified_at,assets_verified:Object.keys(hashes).length,receipt_appended:true}));
})().catch(error=>{console.error(error);process.exitCode=1;});
