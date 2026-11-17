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
  if(data.archive_summary){
    const s=data.archive_summary;
    requireValue(s.schema_version===1&&s.capture_mode==='manual_selected_date'&&Number.isSafeInteger(s.forecast_records)&&s.forecast_records>=0&&Number.isSafeInteger(s.recorded_games)&&s.recorded_games>=0&&s.recorded_games<=s.forecast_records&&Number.isSafeInteger(s.published_forecast_records)&&s.published_forecast_records>=0&&s.published_forecast_records<=s.forecast_records,'archive summary');
    requireValue(Array.isArray(s.recorded_dates)&&s.recorded_dates.every(day=>validDate(day)&&day.startsWith('2027-')),'recorded date summary');
    requireValue(Object.entries(data.archive_files??{}).every(([day,hash])=>validDate(day)&&day.startsWith('2027-')&&/^[a-f0-9]{64}$/.test(hash)),'date archive identities');
  }
  if(data.shadow_summary){
    const s=data.shadow_summary;
    requireValue(s.forecast_type==='experimental_shadow_t1'&&s.promotion==='none'&&Number.isSafeInteger(s.recorded_forecasts)&&s.recorded_forecasts>=0&&s.capture_status?.recorded_shadow_forecasts===s.recorded_forecasts&&s.artifact_sha256===s.capture_status.artifact_sha256,'shadow summary');
  }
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
  if(data.preseason_team_context){
    const c=data.preseason_team_context,a=data.preseason_artifact;
    requireValue(c.input_season===a.input_season&&c.source_sha256===a.totals_sha256&&Object.keys(c.teams??{}).length===30,'matchup input identity');
    for(const [id,row] of Object.entries(c.teams))requireValue(teams.has(id)&&Number.isSafeInteger(row.games)&&row.games>0&&probability(row.adjusted_win_rate)&&['adjusted_run_difference','runs_scored_per_game','runs_allowed_per_game'].every(key=>finite(row[key]))&&row.runs_scored_per_game>=0&&row.runs_allowed_per_game>=0,'team context');
    for(const pair of a.preseason_matchups){
      const h=c.teams[pair.home_team_id],v=c.teams[pair.away_team_id],z=a.model.intercept+a.model.coefficients[0]*(h.adjusted_win_rate-v.adjusted_win_rate)+a.model.coefficients[1]*(h.adjusted_run_difference-v.adjusted_run_difference);
      const p=Math.min(a.model.probability_clip[1],Math.max(a.model.probability_clip[0],1/(1+Math.exp(-z))));
      requireValue(Math.abs(p-pair.home_win_probability)<1e-12,'matchup explanation parity');
    }
  }
  if(data.pitcher_research){
    const r=data.pitcher_research;requireValue(r.version==='pitcher-workload-v1'&&r.promotion==='none'&&r.scope==='retrospective_conditional_starters_reused_development'&&Object.keys(r.seasons??{}).sort().join(',')==='2023,2024,2025','pitcher research scope');
    for(const s of Object.values(r.seasons)){
      requireValue(Number.isSafeInteger(s.evaluated_games)&&s.evaluated_games>0&&s.possible_starters===2*s.evaluated_games&&s.prior_only_starters>=0&&s.prior_only_starters<=s.possible_starters&&Object.keys(s.models).sort().join(',')==='bullpen,daily_baseline,starter,starter_and_bullpen','pitcher research cohort');
      for(const m of Object.values(s.models))requireValue(finite(m.scores.log_loss)&&probability(m.scores.brier)&&probability(m.scores.accuracy)&&finite(m.log_loss_difference)&&Array.isArray(m.paired_daily_log_loss_95)&&m.paired_daily_log_loss_95.length===2&&m.paired_daily_log_loss_95.every(finite)&&m.paired_daily_log_loss_95[0]<=m.paired_daily_log_loss_95[1],'pitcher research scores');
    }
  }
  if(data.diagnostics){
    const d=data.diagnostics;
    requireValue(d.analysis_type==='post_evaluation_descriptive'&&d.evaluated_season===2025,'diagnostic scope');
    for(const [track,key] of [['daily','metrics'],['preseason','preseason_metrics']]){
      const t=d.tracks?.[track],m=data[key];
      requireValue(t?.n===m.holdout.n&&Array.isArray(t.calibration)&&t.calibration.reduce((n,row)=>n+row.n,0)===m.holdout.n,'calibration sample size');
      requireValue(t.calibration.length===m.holdout.calibration_bins.length,'calibration bands');
      for(const [index,row] of t.calibration.entries()){
        const original=m.holdout.calibration_bins[index];
        requireValue(Number.isSafeInteger(row.n)&&row.n>0&&probability(row.mean_probability)&&probability(row.observed_home_win_rate)&&row.n===original.n&&Math.abs(row.mean_probability-original.mean_probability)<1e-10&&Math.abs(row.observed_home_win_rate-original.observed_home_win_rate)<1e-10,'calibration agreement');
        requireValue(Array.isArray(row.wilson_95)&&row.wilson_95.length===2&&row.wilson_95.every(probability)&&row.wilson_95[0]<=row.wilson_95[1],'calibration interval');
        requireValue(row.block_gap_95===null||(Array.isArray(row.block_gap_95)&&row.block_gap_95.length===2&&row.block_gap_95.every(x=>finite(x)&&x>=-1&&x<=1)&&row.block_gap_95[0]<=row.block_gap_95[1]),'calibration block gap');
        requireValue(probability(row.valid_bootstrap_fraction)&&row.sparse===(row.n<d.settings.sparse_bin_threshold),'calibration denominator');
      }
      for(const days of ['7','14']){
        const b=t.blocks?.[days];requireValue(Number.isSafeInteger(b?.n_blocks)&&b.n_blocks>1,'calendar blocks');
        for(const name of ['log_loss_difference_vs_baseline','brier_difference_vs_baseline']){
          const ci=b.intervals_95?.[name];requireValue(Array.isArray(ci)&&ci.length===2&&ci.every(finite)&&ci[0]<=ci[1],'block score interval');
        }
      }
    }
  }
  if(data.forecast_archive)validateForecastArchive(data.forecast_archive,data);
  if(data.t1_forecast_archive){
    const a=data.t1_forecast_archive,s=a.capture_status;
    requireValue(a.schema_version===1&&a.forecast_type==='experimental_shadow_t1'&&a.promotion==='none'&&/^[a-f0-9]{64}$/.test(a.artifact_sha256)&&/^[a-f0-9]{64}$/.test(a.ledger_sha256)&&Array.isArray(a.forecasts),'shadow archive identity');
    requireValue(s&&s.artifact_sha256===a.artifact_sha256&&s.capture_mode==='manual_selected_date'&&s.recorded_shadow_forecasts===a.forecasts.length&&finite(Date.parse(s.checked_at))&&Date.parse(s.checked_at)<=Date.now()+60000,'shadow status identity');
    const ids=new Set();
    for(const row of a.forecasts){
      requireValue(row.forecast_type==='experimental_shadow_t1'&&row.artifact_sha256===a.artifact_sha256&&/^[a-f0-9]{64}$/.test(row.event_id)&&!ids.has(row.event_id)&&probability(row.home_win_probability),'shadow forecast identity');ids.add(row.event_id);
      requireValue(teams.has(row.home_team_id)&&teams.has(row.away_team_id)&&row.home_team_id!==row.away_team_id&&Number.isSafeInteger(row.game_id)&&row.game_id>0,'shadow game identity');
      requireValue(row.state==='upcoming'&&row.issued_at===row.recorded_at&&row.input_cutoff_at===row.issued_at&&finite(Date.parse(row.scheduled_start))&&Date.parse(row.intended_cutoff_at)===Date.parse(row.scheduled_start)-3600000&&Date.parse(row.issued_at)<=Date.parse(row.intended_cutoff_at),'shadow deadline');
      const prior=new Date(row.official_date+'T00:00:00Z');prior.setUTCDate(prior.getUTCDate()-1);
      requireValue(validDate(row.processed_through_date)&&row.processed_through_date===prior.toISOString().slice(0,10)&&['state_sha256','witness_ledger_sha256','schedule_sha256'].every(key=>/^[a-f0-9]{64}$/.test(row[key])),'shadow prior-date proof');
      requireValue(Number.isSafeInteger(row.witness_count)&&row.witness_count>=0&&!('witness_ids' in row),'bounded public witness identity');
      const p=row.paired_p0;
      requireValue(p?.forecast_type==='preseason_prior'&&p.issued_at===row.issued_at&&p.game_id===row.game_id&&p.scheduled_start===row.scheduled_start&&p.home_team_id===row.home_team_id&&p.away_team_id===row.away_team_id&&probability(p.home_win_probability),'shadow paired reference');
    }
  }
  if(data.publication_membership){
    requireValue(Array.isArray(data.publication_membership),'publication membership');
    for(const row of data.publication_membership){
      const receipt=data.publication_receipts?.find(r=>r.source_commit===row.source_commit&&r.deployment_id===row.deployment_id&&r.verified_at===row.verified_at);
      requireValue(receipt&&receipt.public_assets_sha256?.[row.public_path]===row.public_sha256&&/^[a-f0-9]{64}$/.test(row.forecast_event_id)&&/^[a-f0-9]{64}$/.test(row.artifact_sha256)&&['preseason_prior','experimental_shadow_t1'].includes(row.forecast_type),'verified record membership');
      requireValue(finite(Date.parse(row.issued_at))&&finite(Date.parse(row.verified_at))&&Date.parse(row.issued_at)<=Date.parse(row.verified_at),'publication membership chronology');
    }
  }
  if(data.prospective_evaluation){
    const p=data.prospective_evaluation;
    requireValue(p.schema_version===1&&p.coverage_scope==='selected_observed_dates'&&finite(Date.parse(p.evaluated_as_of))&&Date.parse(p.evaluated_as_of)<=Date.now()+60000,'prospective scope');
    requireValue(p.archive?.p0_forecast_records===(data.archive_summary?.forecast_records??data.forecast_archive?.forecasts.length)&&p.archive?.t1_forecast_records===(data.shadow_summary?.recorded_forecasts??data.t1_forecast_archive?.forecasts.length),'prospective archive agreement');
    if(p.archive.resolved_game_outcomes===0)requireValue(p.status==='insufficient_evidence'&&p.paired_scores?.preseason_prior===null&&p.paired_scores?.experimental_shadow_t1===null,'unresolved prospective scores');
  }
  if(data.experimental_research){
    const r=data.experimental_research;
    requireValue(r.status==='experimental_shadow_initialization_only'&&r.promotion==='none'&&r.evaluation_scope==='reused_development_data_not_untouched_test','research scope');
    requireValue(r.initialization?.observed_games===0&&r.initialization.processed_through_date===null&&r.initialization.live_state_verified===false,'research initialization');
    validateModel(r.model);
    const x=r.exploratory_2025,ci=x?.paired_14day_log_loss_difference_95;
    requireValue(x?.model?.n===2426&&probability(x.model.accuracy)&&finite(x.model.log_loss)&&probability(x.model.brier),'exploratory scores');
    requireValue(Array.isArray(ci)&&ci.length===2&&ci.every(finite)&&ci[0]<=ci[1]&&Number.isSafeInteger(x.n_blocks),'exploratory interval');
  }
  if(data.publication_receipts){
    requireValue(Array.isArray(data.publication_receipts),'publication receipts');
    for(const row of data.publication_receipts){
      requireValue(row.kind==='verified_publication'&&row.public_url==='https://mlbpredictions.happybuddha1008.workers.dev'&&row.publication_time_basis==='verified_public_availability_upper_bound'&&row.published_at===null,'publication scope');
      requireValue(finite(Date.parse(row.verified_at))&&Date.parse(row.verified_at)<=Date.now()+60000&&/^[a-f0-9-]{36}$/.test(row.deployment_id)&&/^[a-f0-9]{40,64}$/.test(row.source_commit),'publication identity/time');
      requireValue(/^[a-f0-9]{64}$/.test(row.artifact_sha256)&&['forecast_ledger.jsonl','game_observations.jsonl','outcome_ledger.jsonl'].every(name=>/^[a-f0-9]{64}$/.test(row.ledger_sha256?.[name])),'published archive identity');
    }
  }
  return data;
}

export function validateForecastArchive(archive,evidence){
  requireValue(archive?.schema_version===1&&archive.capture_mode==='manual_selected_date','forecast archive scope');
  const hash=value=>typeof value==='string'&&/^[a-f0-9]{64}$/.test(value);
  const timestamp=value=>typeof value==='string'&&/[T].*(?:Z|[+-]\d{2}:\d{2})$/.test(value)&&finite(Date.parse(value));
  requireValue(hash(evidence.preseason_artifact_sha256)&&['forecast_ledger.jsonl','game_observations.jsonl','outcome_ledger.jsonl'].every(name=>hash(archive.ledger_sha256?.[name])),'archive file identity');
  const observations=new Map();
  for(const [key,kind] of [['observations','schedule_observation'],['forecasts','forecast'],['outcomes','outcome']]){
    requireValue(Array.isArray(archive[key]),'archive rows');
    const seen=new Set();
    for(const row of archive[key]){
      requireValue(row.schema_version===1&&row.kind===kind&&hash(row.event_id)&&!seen.has(row.event_id),'archive event identity');seen.add(row.event_id);
      requireValue(Number.isSafeInteger(row.game_id)&&row.game_id>0&&row.season===2027&&validDate(row.official_date)&&row.official_date.startsWith('2027-'),'archive game identity');
      requireValue(teams.has(row.home_team_id)&&teams.has(row.away_team_id)&&row.home_team_id!==row.away_team_id,'archive teams');
      requireValue(timestamp(row.recorded_at)&&Date.parse(row.recorded_at)<=Date.now()+60000&&hash(row.schedule_sha256)&&['upcoming','cancelled','postponed','suspended','started','completed','unknown'].includes(row.state),'archive observation');
      if(key==='observations'){observations.set(row.event_id,row);continue;}
      const observation=observations.get(row.observation_id);
      requireValue(observation&&['game_id','official_date','scheduled_start','home_team_id','away_team_id','state'].every(name=>observation[name]===row[name]),'archive observation link');
      if(key==='forecasts'){
        requireValue(row.forecast_type==='preseason_prior'&&row.input_season===2026&&row.target_season===2027&&row.state==='upcoming'&&!row.start_time_tbd&&timestamp(row.scheduled_start),'recorded forecast scope');
        requireValue(timestamp(row.issued_at)&&row.issued_at===row.recorded_at&&Date.parse(row.issued_at)<Date.parse(row.scheduled_start)&&timestamp(row.source_fetched_at)&&Date.parse(row.source_fetched_at)<=Date.parse(row.issued_at),'forecast chronology');
        requireValue(probability(row.home_win_probability)&&hash(row.artifact_sha256)&&/^[a-f0-9]{40,64}$/.test(row.artifact_git_commit),'forecast probability/model identity');
        if(row.artifact_sha256===evidence.preseason_artifact_sha256){
          const match=evidence.preseason_artifact.preseason_matchups.find(x=>x.home_team_id===row.home_team_id&&x.away_team_id===row.away_team_id);
          requireValue(match&&Math.abs(match.home_win_probability-row.home_win_probability)<1e-12,'recorded forecast parity');
        }
      }else{
        requireValue(row.state==='completed'&&Number.isSafeInteger(row.home_score)&&row.home_score>=0&&Number.isSafeInteger(row.away_score)&&row.away_score>=0&&row.home_win===(row.home_score===row.away_score?null:Number(row.home_score>row.away_score)),'recorded outcome');
      }
    }
  }
  return archive;
}

export function validateMarketsIndex(data){
  requireValue([1,2].includes(data?.schema_version)&&typeof data.status==='string'&&typeof data.run_model_passed==='boolean'&&typeof data.run_model_version==='string'&&data.days&&typeof data.days==='object'&&!Array.isArray(data.days),'market index');
  requireValue(data.schema_version===1?data.bookmaker==='DraftKings':JSON.stringify(data.bookmakers)===JSON.stringify(['DraftKings','FanDuel']),'market bookmakers');
  requireValue(data.checked_at===null||finite(Date.parse(data.checked_at)),'market collection time');
  for(const [day,row] of Object.entries(data.days))requireValue(validDate(day)&&day.startsWith('2027-')&&/^[a-f0-9]{64}$/.test(row.sha256)&&finite(Date.parse(row.issued_at))&&Date.parse(row.issued_at)<Date.parse(row.first_start),'daily snapshot identity');
  if(data.paper_study){
    const p=data.paper_study;
    requireValue(p.schema_version===1&&p.actual_stake===0&&['observations','observed_games','selections','passes','unresolved','refunds','settled_stake_units'].every(key=>Number.isSafeInteger(p[key])&&p[key]>=0)&&p.selections+p.passes===p.observed_games&&p.unresolved+p.settled_stake_units===p.selections,'paper study counts');
    requireValue(p.settled_stake_units===0?p.roi===null&&p.net_units===null:finite(p.roi)&&finite(p.net_units)&&Math.abs(p.roi-p.net_units/p.settled_stake_units)<1e-10,'paper return denominator');
  }
  return data;
}

export function validatePicksDay(data){
  requireValue([1,2].includes(data?.schema_version)&&validDate(data.official_date)&&data.official_date.startsWith('2027-')&&finite(Date.parse(data.issued_at))&&Date.parse(data.issued_at)<Date.parse(data.first_start)&&typeof data.run_model_passed==='boolean'&&Array.isArray(data.games)&&data.picks,'daily picks');
  const ids=new Set();
  for(const row of data.games){
    requireValue(Number.isSafeInteger(row.game_id)&&row.game_id>0&&!ids.has(row.game_id)&&row.official_date===data.official_date,'pick game identity');ids.add(row.game_id);
    requireValue(teams.has(row.home_team_id)&&teams.has(row.away_team_id)&&row.home_team_id!==row.away_team_id&&probability(row.home_win_probability)&&Date.parse(row.scheduled_start)>=Date.parse(data.first_start),'pick matchup');
    requireValue(finite(row.expected_home_runs)&&row.expected_home_runs>=0&&finite(row.expected_away_runs)&&row.expected_away_runs>=0&&Array.isArray(row.comparisons),'score estimates');
    if(data.schema_version===1&&row.comparisons.length)requireValue(row.bookmaker==='DraftKings'&&finite(Date.parse(row.quote_updated_at))&&Date.parse(row.quote_updated_at)<=Date.parse(data.issued_at)&&Date.parse(data.issued_at)-Date.parse(row.quote_updated_at)<=3600000,'dated bookmaker quote');
    const quoteIds=new Set();
    for(const item of row.comparisons){
      if(data.schema_version===2){
        requireValue(({draftkings:'DraftKings',fanduel:'FanDuel'})[item.bookmaker_key]===item.bookmaker&&typeof item.bookmaker==='string','named bookmaker');
        requireValue(finite(Date.parse(item.quote_updated_at))&&Date.parse(item.quote_updated_at)<=Date.parse(data.issued_at)&&Date.parse(data.issued_at)-Date.parse(item.quote_updated_at)<=3600000,'dated bookmaker quote');
      }
      const quoteId=JSON.stringify([item.bookmaker_key,item.market,item.side]);
      requireValue(!quoteIds.has(quoteId),'duplicate bookmaker selection');quoteIds.add(quoteId);
      requireValue(['h2h','spreads','totals'].includes(item.market)&&['home','away','over','under'].includes(item.side)&&finite(item.decimal_price)&&item.decimal_price>1,'market quote');
      requireValue(item.market==='h2h'?item.line===null:finite(item.line)&&Number.isInteger(item.line*2),'straight market line');
      requireValue(item.market==='totals'?item.line>0&&finite(item.line_delta)&&Math.abs(item.line_delta-(row.expected_home_runs+row.expected_away_runs-item.line))<1e-9:item.line_delta===null,'model total difference');
      requireValue(['model_win_probability','push_probability','model_loss_probability','market_probability'].every(key=>probability(item[key]))&&Math.abs(item.model_win_probability+item.push_probability+item.model_loss_probability-1)<1e-9,'market probabilities');
      requireValue(item.model_conditional_probability===null||probability(item.model_conditional_probability),'conditional win chance');
      requireValue(item.edge===null||(finite(item.edge)&&Math.abs(item.edge)<=1),'market difference');
      requireValue((item.market==='totals'?['over','under']:['home','away']).includes(item.side),'market side');
      const decided=item.model_win_probability+item.model_loss_probability;
      const conditional=decided?item.model_win_probability/decided:null;
      requireValue(conditional===null?item.model_conditional_probability===null&&item.edge===null:
        Math.abs(item.model_conditional_probability-conditional)<1e-9&&Math.abs(item.edge-(conditional-item.market_probability))<1e-9,'market probability arithmetic');
      requireValue(finite(item.expected_return)&&Math.abs(item.expected_return-(item.model_win_probability*(item.decimal_price-1)-item.model_loss_probability))<1e-9,'price comparison');
      if(item.market==='h2h')requireValue(item.push_probability===0&&Math.abs(item.model_win_probability-(item.side==='home'?row.home_win_probability:1-row.home_win_probability))<1e-9,'moneyline model probability');
      const opposite=row.comparisons.filter(other=>other.market===item.market&&other.side!==item.side&&(data.schema_version===1||other.bookmaker_key===item.bookmaker_key));
      requireValue(opposite.length===1,'paired market quote');
      const other=opposite[0];
      if(data.schema_version===2)requireValue(item.quote_updated_at===other.quote_updated_at,'paired quote timestamp');
      requireValue(item.market==='h2h'||(item.market==='spreads'?item.line===-other.line:item.line===other.line),'paired market line');
      requireValue(Math.abs(item.market_probability-(1/item.decimal_price)/(1/item.decimal_price+1/other.decimal_price))<1e-9&&Math.abs(item.model_win_probability-other.model_loss_probability)<1e-9&&Math.abs(item.push_probability-other.push_probability)<1e-9,'paired market arithmetic');
    }
  }
  const winner=data.picks.winner;
  if(winner!==null){
    const game=data.games.find(row=>row.game_id===winner.game_id);
    requireValue(game&&['home','away'].includes(winner.side)&&probability(winner.probability)&&winner.probability>.5,'daily winner');
    requireValue(winner.side===(game.home_win_probability>.5?'home':'away')&&Math.abs(winner.probability-Math.max(game.home_win_probability,1-game.home_win_probability))<1e-9&&data.games.every(row=>Math.max(row.home_win_probability,1-row.home_win_probability)<=winner.probability+1e-9),'maximum winner probability');
  }
  for(const [key,market] of [['spread','spreads'],['total','totals']]){
    const item=data.picks[key];
    if(item===null)continue;
    requireValue(data.run_model_passed&&ids.has(item.game_id)&&item.market===market&&finite(item.edge)&&item.edge>0&&item.expected_return>0,'daily value selection');
    const game=data.games.find(row=>row.game_id===item.game_id);
    requireValue(game.comparisons.some(row=>Object.keys(row).every(field=>row[field]===item[field])),'selection quote membership');
    const quotes=data.games.flatMap(row=>row.comparisons.map(quote=>({...quote,game_id:row.game_id}))).filter(row=>row.market===market);
    const candidates=quotes.filter(row=>row.edge>0&&row.expected_return>0&&!quotes.some(other=>other.game_id===row.game_id&&other.side===row.side&&other.line===row.line&&other.decimal_price>row.decimal_price));
    requireValue(!quotes.some(other=>other.game_id===item.game_id&&other.side===item.side&&other.line===item.line&&other.decimal_price>item.decimal_price),'best identical selection price');
    requireValue(candidates.every(row=>key==='total'?Math.abs(row.line_delta)<=Math.abs(item.line_delta)+1e-9:row.edge<=item.edge+1e-9),'maximum market difference');
  }
  return data;
}

export function validateRecordedArchive(data){
  requireValue(data?.schema_version===1&&data.coverage_scope==='selected_observed_dates'&&finite(Date.parse(data.updated_at))&&Array.isArray(data.games),'recorded archive');
  const ids=new Set();
  for(const row of data.games){
    requireValue(Number.isSafeInteger(row.game_id)&&row.game_id>0&&!ids.has(row.game_id),'archive game identity');ids.add(row.game_id);
    requireValue(validDate(row.official_date)&&row.official_date.startsWith('2027-')&&teams.has(row.home_team_id)&&teams.has(row.away_team_id)&&row.home_team_id!==row.away_team_id,'archive game');
    requireValue(['correct','incorrect','pending','excluded','unavailable'].includes(row.score_status)&&row.forecast_type==='preseason_prior','archive grading status');
    requireValue(row.scheduled_start===null||finite(Date.parse(row.scheduled_start)),'archive start');
    requireValue(row.home_win_probability===null||probability(row.home_win_probability),'archive probability');
    for(const key of ['home_score','away_score'])requireValue(row[key]===null||(Number.isSafeInteger(row[key])&&row[key]>=0),'archive score');
    if(row.forecast_event_id!==null){
      requireValue(/^[a-f0-9]{64}$/.test(row.forecast_event_id)&&probability(row.home_win_probability)&&finite(Date.parse(row.issued_at))&&finite(Date.parse(row.verified_at))&&Date.parse(row.issued_at)<=Date.parse(row.verified_at)&&Date.parse(row.verified_at)<=Date.parse(row.scheduled_start)-3600000,'archive timely forecast');
    }else requireValue(row.home_win_probability===null&&row.issued_at===null&&row.verified_at===null,'archive missing forecast');
    if(['correct','incorrect'].includes(row.score_status))requireValue(row.forecast_event_id!==null&&row.outcome_event_id!==null&&row.home_score!==null&&row.away_score!==null&&row.home_score!==row.away_score&&row.reason===null,'archive resolved selection');
    if(['correct','incorrect'].includes(row.score_status))requireValue(row.home_win_probability!==.5&&row.score_status===((row.home_win_probability>.5)===(row.home_score>row.away_score)?'correct':'incorrect'),'archive grade arithmetic');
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
  validateEvidence({...evidence,forecast_archive:await read('forecasts.json'),t1_forecast_archive:await read('t1-forecasts.json'),publication_receipts:await read('publications.json'),publication_membership:await read('publication-membership.json')});
  const {createHash}=await import('node:crypto');
  if(evidence.recorded_archive_sha256){
    const text=await readFile(`${folder}/recorded-archive.json`,'utf8');
    requireValue(createHash('sha256').update(text).digest('hex')===evidence.recorded_archive_sha256,'recorded archive identity');
    validateRecordedArchive(JSON.parse(text));
  }
  if(evidence.markets_sha256){
    const text=await readFile(`${folder}/markets.json`,'utf8');
    requireValue(createHash('sha256').update(text).digest('hex')===evidence.markets_sha256,'market index identity');
    const markets=validateMarketsIndex(JSON.parse(text));
    for(const [day,row] of Object.entries(markets.days)){
      const body=await readFile(`${folder}/picks-days/${day}.json`,'utf8');
      requireValue(createHash('sha256').update(body).digest('hex')===row.sha256,'daily picks identity');
      const snapshot=validatePicksDay(JSON.parse(body));
      requireValue(snapshot.official_date===day&&snapshot.issued_at===row.issued_at&&snapshot.first_start===row.first_start,'daily index agreement');
    }
  }
  for(const [day,hash] of Object.entries(evidence.archive_files??{})){
    requireValue(validDate(day)&&day.startsWith('2027-'),'forecast file date');
    const text=await readFile(`${folder}/forecast-days/${day}.json`,'utf8');
    requireValue(createHash('sha256').update(text).digest('hex')===hash,'forecast file identity');
    validateEvidence({...evidence,...JSON.parse(text)});
  }
  for(const track of ['daily','preseason'])validateReplay(await read(`replay-${track}.json`),track,evidence);
  console.log('Public evidence and replay contracts passed.');
}
