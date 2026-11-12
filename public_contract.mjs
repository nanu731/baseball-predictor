import {TEAM_IDS,validDate} from './static_schedule.mjs';

const teams=new Set(Object.values(TEAM_IDS));
const finite=Number.isFinite;
function requireValue(ok,message){if(!ok)throw new Error(`Invalid public model data: ${message}.`);}
const probability=value=>finite(value)&&value>=0&&value<=1;

function validateModel(model){
  requireValue(model?.type==='logistic'&&Array.isArray(model.feature_names)&&model.feature_names.length>0,'model type/features');
  requireValue(new Set(model.feature_names).size===model.feature_names.length&&model.feature_names.every(x=>typeof x==='string'&&x.length>0),'feature names');
  requireValue(Array.isArray(model.coefficients)&&model.coefficients.length===model.feature_names.length&&model.coefficients.every(finite)&&finite(model.intercept),'coefficient dimensions');
  requireValue(Array.isArray(model.probability_clip)&&model.probability_clip.length===2&&model.probability_clip.every(probability)&&model.probability_clip[0]<model.probability_clip[1],'probability clipping');
}

export function validateEvidence(data){
  for(const [artifactKey,metricsKey] of [['artifact','metrics'],['preseason_artifact','preseason_metrics']]){
    const a=data?.[artifactKey],m=data?.[metricsKey];
    validateModel(a?.model);validateModel(m?.evaluated_model);
    requireValue(a.target_season===2027,'target season');
    if(artifactKey==='preseason_artifact')requireValue(a.input_season===2026&&a.projection_status==='preseason_prior','preseason scope');
    else requireValue(validDate(a.data_through_date)&&a.data_through_date<'2027-01-01','daily data cutoff');
    requireValue(Array.isArray(a.preseason_matchups)&&a.preseason_matchups.length===870,'complete matchup table');
    const pairs=new Set();
    for(const row of a.preseason_matchups){
      requireValue(teams.has(row.home_team_id)&&teams.has(row.away_team_id)&&row.home_team_id!==row.away_team_id&&probability(row.home_win_probability),'matchup');
      const key=row.home_team_id+':'+row.away_team_id;requireValue(!pairs.has(key),'duplicate matchup');pairs.add(key);
    }
    requireValue(m?.split?.holdout?.length===1&&m.split.holdout[0]===2025,'held-out season');
    requireValue(Number.isSafeInteger(m?.holdout?.n)&&m.holdout.n>0&&probability(m.holdout.accuracy)&&probability(m.holdout.brier)&&finite(m.holdout.log_loss)&&m.holdout.log_loss>=0,'held-out scores');
    requireValue(JSON.stringify(m.evaluated_model.feature_names)===JSON.stringify(a.model.feature_names),'track feature agreement');
  }
  return data;
}

export function validateReplay(rows,track,evidence){
  requireValue(['daily','preseason'].includes(track)&&Array.isArray(rows)&&rows.length>0,'replay track/rows');
  const m=track==='preseason'?evidence.preseason_metrics:evidence.metrics;
  requireValue(rows.length===m.holdout.n,'replay sample size');
  const ids=new Set();
  for(const row of rows){
    requireValue(typeof row.game_id==='string'&&row.game_id.length>0&&!ids.has(row.game_id),'replay game identity');ids.add(row.game_id);
    requireValue(row.season===2025&&validDate(row.official_date)&&row.official_date.startsWith('2025-'),'replay season/date');
    requireValue(teams.has(row.home_team_id)&&teams.has(row.away_team_id)&&row.home_team_id!==row.away_team_id,'replay teams');
    requireValue(Number.isSafeInteger(row.home_score)&&row.home_score>=0&&Number.isSafeInteger(row.away_score)&&row.away_score>=0&&row.home_score!==row.away_score&&row.home_win===Number(row.home_score>row.away_score),'replay score/label');
    requireValue(probability(row.home_win_probability)&&probability(row.baseline_home_probability),'replay probability');
    const model=m.evaluated_model;
    requireValue(model.feature_names.every(name=>finite(row[name])),'replay feature vector');
    const z=model.intercept+model.coefficients.reduce((total,weight,i)=>total+weight*row[model.feature_names[i]],0);
    const p=Math.max(model.probability_clip[0],Math.min(model.probability_clip[1],1/(1+Math.exp(-z))));
    requireValue(Math.abs(p-row.home_win_probability)<1e-10,'replay model/track agreement');
  }
  return rows;
}

if(typeof process!=='undefined'&&process.argv[1]?.split(/[\\/]/).at(-1)==='public_contract.mjs'){
  const {readFile}=await import('node:fs/promises');
  const folder=process.argv[2];
  const read=async name=>JSON.parse(await readFile(`${folder}/${name}`,'utf8'));
  const evidence=validateEvidence(await read('model.json'));
  for(const track of ['daily','preseason'])validateReplay(await read(`replay-${track}.json`),track,evidence);
  console.log('Public evidence and replay contracts passed.');
}
