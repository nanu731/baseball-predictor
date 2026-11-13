const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const {rebuildExport,assertSourceExport,requiredHeaders,assertHeaders,deploymentIdentity}=require('./publication_verification.cjs');

// Synthetic local source/deployment/header fixtures; nothing here publishes a site.
const policy="/*\n  Content-Security-Policy: default-src 'self'; connect-src 'self' https://statsapi.mlb.com\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n/api/*\n  Cache-Control: no-cache\n";
const headers=requiredHeaders(policy,'/');
assertHeaders(headers,headers);
for(const key of Object.keys(headers))assert.throws(()=>assertHeaders({...headers,[key]:key==='content-security-policy'?headers[key]+"; script-src 'unsafe-inline'":'weakened'},headers));
assert.throws(()=>assertHeaders({...headers,'cache-control':'public'},requiredHeaders(policy,'/api/model.json')));

const version='22222222-2222-4222-8222-222222222222';
const old={id:'11111111-1111-4111-8111-111111111111',created_on:'2020-01-01T00:00:00Z',versions:[{version_id:'33333333-3333-4333-8333-333333333333',percentage:100}]};
const latest={id:'44444444-4444-4444-8444-444444444444',created_on:'2021-01-01T00:00:00Z',versions:[{version_id:version,percentage:100}]};
assert.equal(deploymentIdentity([old,latest],version).deployment_id,latest.id);
assert.throws(()=>deploymentIdentity([old,latest],old.versions[0].version_id));
assert.throws(()=>deploymentIdentity([{...latest,versions:[{version_id:version,percentage:50}]}],version));

const folder=fs.mkdtempSync(path.join(os.tmpdir(),'mlb-verifier-test-'));
try{
 const {validatePublicLock}=require('./publication_verification.cjs');
 const {createHash}=require('node:crypto');
 const route='/api/prospective-lock.json';
 validatePublicLock(folder,{},'2026-11-12T00:00:00Z');
 assert.throws(()=>validatePublicLock(folder,{[route]:'a'.repeat(64)},'2026-11-12T00:00:00Z'));
 fs.mkdirSync(path.join(folder,'api'));
 const lock=Buffer.from(JSON.stringify({kind:'prospective_lock',schema_version:1,recorded_at:'2026-11-12T00:00:00Z'})+'\n');
 fs.writeFileSync(path.join(folder,'api/prospective-lock.json'),lock);
 const lockHashes={[route]:createHash('sha256').update(lock).digest('hex')};
 validatePublicLock(folder,lockHashes,'2026-11-12T00:00:00Z');
 assert.throws(()=>validatePublicLock(folder,{[route]:'a'.repeat(64)},'2026-11-12T00:00:00Z'),/Lock bytes differ/);
 assert.throws(()=>validatePublicLock(folder,lockHashes,'2026-11-11T23:59:59Z'),/fixed deadline/);
 assert.throws(()=>validatePublicLock(folder,lockHashes,'2027-01-01T00:00:00Z'),/fixed deadline/);
 validatePublicLock(folder,lockHashes,'2027-04-01T00:00:00Z','2026-12-01T00:00:00Z');
 assert.throws(()=>validatePublicLock(folder,lockHashes,'2027-04-01T00:00:00Z','2027-01-01T00:00:00Z'),/fixed deadline/);
 assert.throws(()=>validatePublicLock(folder,lockHashes,'2026-12-01T00:00:00Z','2026-12-02T00:00:00Z'),/fixed deadline/);
 const repository=path.join(folder,'source');fs.mkdirSync(repository);
 const git=args=>execFileSync('git',['-c','user.name=Local Fixture','-c','user.email=fixture@example.invalid','-c','commit.gpgsign=false','-c','core.hooksPath=/dev/null',...args],{cwd:repository,encoding:'utf8'}).trim();
 git(['init','-q']);
 const script=value=>`import argparse\nfrom pathlib import Path\np=argparse.ArgumentParser();p.add_argument('--output');a=p.parse_args();o=Path(a.output);o.mkdir();(o/'index.html').write_text('${value}');(o/'_headers').write_text('fixture')\n`;
 fs.writeFileSync(path.join(repository,'build_static.py'),script('first'));
 git(['add','build_static.py']);git(['commit','-qm','First synthetic source']);const first=git(['rev-parse','HEAD']);
 fs.writeFileSync(path.join(repository,'build_static.py'),script('second'));
 git(['add','build_static.py']);git(['commit','-qm','Second synthetic source']);const second=git(['rev-parse','HEAD']);
 const snapshots=['first','second'].map(name=>{const dir=path.join(folder,name);fs.mkdirSync(dir);return dir;});
 const actual=rebuildExport(repository,first,snapshots[0]),wrong=rebuildExport(repository,second,snapshots[1]);
 assertSourceExport(actual,actual);
 assert.throws(()=>assertSourceExport(actual,wrong),/does not reproduce/);
}finally{fs.rmSync(folder,{recursive:true,force:true});}
console.log('Publication verifier rejected wrong immutable source, active version, traffic allocation and weakened required headers.');

(async()=>{
 const {createHash}=require('node:crypto');
 const {verifyPublicAssets}=require('./publication_verification.cjs');
 const hash=createHash('sha256').update('fixture').digest('hex');
 const expected={'/index.html':hash,'/api/model.json':hash};
 const good=async url=>new Response('fixture',{headers:requiredHeaders(policy,url.pathname)});
 await verifyPublicAssets('https://example.invalid',expected,policy,good);
 await assert.rejects(verifyPublicAssets('https://example.invalid',expected,policy,async()=>new Response('unavailable',{status:503})),/Public asset unavailable/);
 await assert.rejects(verifyPublicAssets('https://example.invalid',expected,policy,async url=>new Response('different',{headers:requiredHeaders(policy,url.pathname)})),/Public asset differs/);
 console.log('Built-in HTTP verification fails visibly on unavailable or changed public assets.');
})().catch(error=>{console.error(error);process.exitCode=1;});
