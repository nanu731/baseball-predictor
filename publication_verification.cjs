const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {createHash}=require('node:crypto');
const {execFileSync,spawnSync}=require('node:child_process');

function fileHashes(directory){
 const result={};
 for(const name of fs.readdirSync(directory,{recursive:true}).sort()){
  const file=path.join(directory,name);
  if(fs.statSync(file).isFile())result['/'+name]=createHash('sha256').update(fs.readFileSync(file)).digest('hex');
 }
 return result;
}

function rebuildExport(repository,sourceCommit,snapshot){
 assert.match(sourceCommit,/^[a-f0-9]{40,64}$/);
 assert.equal(execFileSync('git',['cat-file','-t',sourceCommit],{cwd:repository,encoding:'utf8'}).trim(),'commit');
 assert.equal(fs.readdirSync(snapshot).length,0,'Source reconstruction requires a fresh directory');
 const archive=execFileSync('git',['archive',sourceCommit],{cwd:repository,maxBuffer:128*1024*1024});
 const extract=spawnSync('tar',['-xf','-','-C',snapshot],{input:archive});
 assert.equal(extract.status,0,'Immutable source extraction failed');
 const output=path.join(snapshot,'verified-static-export');
 execFileSync('python3',[path.join(snapshot,'build_static.py'),'--output',output],{
  cwd:snapshot,env:{...process.env,PYTHONDONTWRITEBYTECODE:'1',MLB_HISTORY_REPOSITORY:repository,MLB_SOURCE_COMMIT:sourceCommit},maxBuffer:4*1024*1024
 });
 return output;
}

function assertSourceExport(expected,rebuilt){
 assert.deepEqual(fileHashes(expected),fileHashes(rebuilt),'Provided export does not reproduce from the supplied immutable source');
}

function requiredHeaders(text,publicPath){
 let route=null;const rules={};
 for(const line of text.split('\n')){
  if(!line.trim())continue;
  if(!/^\s/.test(line)){route=line.trim();assert.ok(['/*','/api/*'].includes(route),'Unsupported header rule');rules[route]??={};continue;}
  const separator=line.indexOf(':');assert.ok(route&&separator>0,'Invalid required header');
  rules[route][line.slice(0,separator).trim().toLowerCase()]=line.slice(separator+1).trim();
 }
 for(const name of ['content-security-policy','x-content-type-options','referrer-policy','permissions-policy'])assert.ok(rules['/*']?.[name],'Missing required security header');
 return {...rules['/*'],...(publicPath.startsWith('/api/')?rules['/api/*']:{} )};
}

function assertHeaders(actual,expected){
 for(const [name,value] of Object.entries(expected))assert.equal(actual[name]?.trim(),value,`Required header differs: ${name}`);
}

function deploymentIdentity(data,versionId){
 const rows=Array.isArray(data)?data:data?.deployments;
 assert.ok(Array.isArray(rows)&&rows.length,'No deployment metadata available');
 for(const row of rows)assert.ok(Number.isFinite(Date.parse(row.created_on)),'Invalid deployment time');
 const current=[...rows].sort((a,b)=>Date.parse(b.created_on)-Date.parse(a.created_on))[0];
 assert.match(current.id,/^[a-f0-9-]{36}$/);
 assert.ok(Date.parse(current.created_on)<=Date.now()+60000,'Deployment is dated in the future');
 assert.equal(current.versions?.length,1,'Review publication must have one fully active version');
 assert.equal(current.versions[0].version_id,versionId,'Supplied version is not the active deployment');
 assert.equal(current.versions[0].percentage,100,'Version does not receive all traffic');
 return {deployment_id:current.id,version_id:versionId,deployment_created_at:current.created_on};
}

function forecastMembership(evidence,hashes){
 const result=[];
 for(const [publicPath,rows] of [['/api/forecasts.json',evidence.forecast_archive.forecasts],['/api/t1-forecasts.json',evidence.t1_forecast_archive?.forecasts??[]]]){
  if(rows.length)assert.match(hashes[publicPath]??'',/^[a-f0-9]{64}$/,'Forecast archive must be a verified public asset');
  for(const row of rows){
   for(const record of [row,...(row.paired_p0?[row.paired_p0]:[])])result.push({forecast_event_id:record.event_id,forecast_type:record.forecast_type,artifact_sha256:record.artifact_sha256,issued_at:record.issued_at,public_path:publicPath,public_sha256:hashes[publicPath]});
  }
 }
 return result;
}

async function verifyPublicAssets(url,hashes,headerText,fetcher=fetch){
 for(const [name,expected] of [['/',hashes['/index.html']],...Object.entries(hashes)]){
  const response=await fetcher(new URL(name,url),{cache:'no-store',signal:AbortSignal.timeout(20000)});
  assert.equal(response.status,200,`Public asset unavailable: ${name}`);
  assertHeaders(Object.fromEntries(response.headers),requiredHeaders(headerText,name));
  const actual=createHash('sha256').update(Buffer.from(await response.arrayBuffer())).digest('hex');
  assert.equal(actual,expected,`Public asset differs: ${name}`);
 }
}

function validatePublicLock(directory,hashes,verifiedAt,priorVerifiedAt=null){
 const route='/api/prospective-lock.json',file=path.join(directory,route.slice(1));
 if(!fs.existsSync(file)){assert.equal(hashes[route],undefined,'Lock hash requires a public lock file');return;}
 const content=fs.readFileSync(file),lock=JSON.parse(content);
 assert.equal(createHash('sha256').update(content).digest('hex'),hashes[route],'Lock bytes differ from verified public asset');
 assert.equal(lock.kind,'prospective_lock');assert.equal(lock.schema_version,1);
 const recorded=Date.parse(lock.recorded_at),verified=Date.parse(verifiedAt);
 const firstVerified=Date.parse(priorVerifiedAt??verifiedAt);
 assert.ok(Number.isFinite(recorded)&&Number.isFinite(verified)&&Number.isFinite(firstVerified)&&recorded<=firstVerified&&firstVerified<=verified&&firstVerified<Date.parse('2027-01-01T00:00:00Z'),'Public lock must be recorded and verified before its fixed deadline');
}

module.exports={fileHashes,rebuildExport,assertSourceExport,requiredHeaders,assertHeaders,deploymentIdentity,forecastMembership,verifyPublicAssets,validatePublicLock};
