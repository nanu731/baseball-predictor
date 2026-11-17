import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {validateEvidence,validateReplay} from './public_contract.mjs';
const read=async name=>JSON.parse(await readFile(new URL(name,import.meta.url),'utf8'));
const evidence={artifact:await read('model_artifact.json'),metrics:await read('model_metrics.json'),preseason_artifact:await read('preseason_artifact.json'),preseason_metrics:await read('preseason_metrics.json'),diagnostics:await read('robustness_metrics.json')};
evidence.preseason_artifact_sha256=createHash('sha256').update(await readFile(new URL('preseason_artifact.json',import.meta.url))).digest('hex');
const ledger=async name=>(await readFile(new URL(name,import.meta.url),'utf8')).split('\n').filter(Boolean).map(JSON.parse);
evidence.forecast_archive={schema_version:1,capture_mode:'manual_selected_date',forecasts:await ledger('forecast_ledger.jsonl'),observations:await ledger('game_observations.jsonl'),outcomes:await ledger('outcome_ledger.jsonl')};
evidence.forecast_archive.ledger_sha256=Object.fromEntries(await Promise.all(['forecast_ledger.jsonl','game_observations.jsonl','outcome_ledger.jsonl'].map(async name=>[name,createHash('sha256').update(await readFile(new URL(name,import.meta.url))).digest('hex')])));
validateEvidence(evidence);
for(const [track,name] of [['daily','holdout_predictions.json'],['preseason','preseason_holdout_predictions.json']]){
 const rows=await read(name);
 validateReplay(rows,track,evidence);
 for(const alter of [r=>{r[0].season=2026;},r=>{r[1].game_id=r[0].game_id;},r=>{r[0].home_win=1-r[0].home_win;},r=>{r[0].home_score=-1;},r=>{r[0].home_win_probability=0.99;},r=>{delete r[0][evidence[track==='daily'?'metrics':'preseason_metrics'].evaluated_model.feature_names[0]];}]){
  const broken=structuredClone(rows);alter(broken);assert.throws(()=>validateReplay(broken,track,evidence),/Invalid public model data/);
 }
}
for(const alter of [d=>{d.preseason_team_context={input_season:2026,teams:{}};},d=>{d.artifact.model.coefficients.pop();},d=>{d.preseason_artifact.preseason_matchups[1]=d.preseason_artifact.preseason_matchups[0];},d=>{d.preseason_artifact.input_season=2025;},d=>{d.metrics.holdout.n=0;},d=>{d.diagnostics.tracks.daily.calibration[0].n++;},d=>{d.diagnostics.tracks.preseason.calibration[0].wilson_95=[0.9,0.1];},d=>{d.diagnostics.tracks.daily.calibration[0].block_gap_95=[-2,0];},d=>{d.forecast_archive.forecasts[0].home_win_probability=0.99;},d=>{d.forecast_archive.forecasts[0].issued_at=d.forecast_archive.forecasts[0].scheduled_start;},d=>{d.forecast_archive.forecasts[0].observation_id='0'.repeat(64);},d=>{d.forecast_archive.forecasts.push(d.forecast_archive.forecasts[0]);}]){
 const broken=structuredClone(evidence);alter(broken);assert.throws(()=>validateEvidence(broken),/Invalid public model data/);
}
console.log('Public contract checks passed: actual artifacts/replays, dimensions, complete unique matchups, track parity, dates, duplicate IDs, scores and labels.');
