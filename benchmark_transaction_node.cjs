// Synthetic external HTTP and clock only. Production validators run unchanged.
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(process.env.MLB_TRANSACTION_ROOT??'');
const support=process.env.MLB_TRANSACTION_SUPPORT;
const marker=JSON.parse(fs.readFileSync(path.join(root,'SYNTHETIC_BENCHMARK.json')));
let registered=false;
if(support&&fs.existsSync(path.join(support,'registration.json'))){
 const registration=JSON.parse(fs.readFileSync(path.join(support,'registration.json')));
 registered=path.resolve(registration.seed_root)===path.resolve(marker.fixture_root)&&path.resolve(registration.active_root)===root;
}
if(!support||!marker.synthetic_only||(path.resolve(marker.fixture_root)!==root&&!registered))throw Error('Marked transaction fixture required');
const RealDate=Date,fixed=RealDate.parse(process.env.MLB_TRANSACTION_AT);
if(!Number.isFinite(fixed))throw Error('Explicit synthetic clock required');
global.Date=class extends RealDate{constructor(...args){super(...(args.length?args:[fixed]));}static now(){return fixed;}};
const {requiredHeaders}=require(path.join(root,'publication_verification.cjs'));
global.fetch=async input=>{
 const url=new URL(input),state=JSON.parse(fs.readFileSync(path.join(support,'provider.json')));
 if(url.origin==='https://mlbpredictions.happybuddha1008.workers.dev'){
  const name=url.pathname==='/'?'index.html':url.pathname.slice(1);
  const file=path.resolve(state.assets,name);
  if(!file.startsWith(path.resolve(state.assets)+path.sep))throw Error('Public fixture path escaped');
  if(!fs.existsSync(file))return new Response('Missing synthetic asset',{status:404});
  const headers=requiredHeaders(fs.readFileSync(path.join(state.assets,'_headers'),'utf8'),url.pathname);
  let bytes=fs.readFileSync(file);
  if(state.corrupt_path===url.pathname)bytes=Buffer.concat([bytes,Buffer.from('corrupt')]);
  fs.appendFileSync(path.join(support,'trace.jsonl'),JSON.stringify({stage:'public_http',
   envelope:process.env.MLB_TRANSACTION_ENVELOPE??'ordinary',path:url.pathname,bytes:bytes.length})+'\n');
  return new Response(bytes,{headers});
 }
 if(url.href==='https://api.cloudflare.com/client/v4/accounts/'+'0'.repeat(32)+'/workers/scripts/mlbpredictions/deployments'){
  fs.appendFileSync(path.join(support,'trace.jsonl'),JSON.stringify({stage:'provider_metadata',
   envelope:process.env.MLB_TRANSACTION_ENVELOPE??'ordinary'})+'\n');
  return Response.json({success:true,result:[{id:state.deployment_id,created_on:state.created_at,
   versions:[{version_id:state.version_id,percentage:100}]}]});
 }
 throw Error('Unrecognized HTTP boundary: '+url.origin+url.pathname);
};
// Observe every real immutable extraction/build, including the verifier's build.
const verification=require(path.join(root,'publication_verification.cjs'));
const rebuild=verification.rebuildExport;
verification.rebuildExport=(...args)=>{
 const start=process.hrtime.bigint();let status='failed';
 try{const result=rebuild(...args);status='passed';return result;}
 finally{fs.appendFileSync(path.join(support,'trace.jsonl'),JSON.stringify({stage:'immutable_rebuild',
  envelope:process.env.MLB_TRANSACTION_ENVELOPE??'ordinary',status,source_commit:args[1],
  wall_seconds:Number(process.hrtime.bigint()-start)/1e9})+'\n');}
};
