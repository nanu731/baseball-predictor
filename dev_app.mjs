import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {createHandler} from './worker.mjs';
async function optional(path,fallback){try{return JSON.parse(await readFile(new URL(path,import.meta.url),'utf8'));}catch(error){if(error.code==='ENOENT')return fallback;throw error;}}
const assets={};
for(const [name,type] of [['index.html','text/html'],['styles.css','text/css'],['app.mjs','text/javascript'],['static_schedule.mjs','text/javascript'],['public_contract.mjs','text/javascript'],['evidence_identity.mjs','text/javascript']])assets[name==='index.html'?'/':'/'+name]={body:await readFile(new URL(name,import.meta.url),'utf8'),type};
const handler=createHandler({assets,artifact:await optional('model_artifact.json',null),metrics:await optional('model_metrics.json',null),replay:await optional('holdout_predictions.json',[]),preseasonArtifact:await optional('preseason_artifact.json',null),preseasonMetrics:await optional('preseason_metrics.json',null),preseasonReplay:await optional('preseason_holdout_predictions.json',[])});
createServer(async(req,res)=>{try{const result=await handler(new Request('http://localhost:8787'+req.url,{method:req.method}));res.writeHead(result.status,Object.fromEntries(result.headers));res.end(Buffer.from(await result.arrayBuffer()));}catch{res.writeHead(500);res.end('Local server error');}}).listen(8787,'127.0.0.1',()=>console.log('MLB app: http://127.0.0.1:8787'));
