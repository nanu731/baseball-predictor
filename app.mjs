import {validateEvidence,validateReplay} from './public_contract.mjs';
import {evidenceSha256} from './evidence_identity.mjs';
const $ = id => document.getElementById(id);
const names = {ANA:'Los Angeles Angels',ARI:'Arizona Diamondbacks',ATL:'Atlanta Braves',BAL:'Baltimore Orioles',BOS:'Boston Red Sox',CHA:'Chicago White Sox',CHN:'Chicago Cubs',CIN:'Cincinnati Reds',CLE:'Cleveland Guardians',COL:'Colorado Rockies',DET:'Detroit Tigers',HOU:'Houston Astros',KCA:'Kansas City Royals',LAN:'Los Angeles Dodgers',MIA:'Miami Marlins',MIL:'Milwaukee Brewers',MIN:'Minnesota Twins',NYA:'New York Yankees',NYN:'New York Mets',ATH:'Athletics',PHI:'Philadelphia Phillies',PIT:'Pittsburgh Pirates',SDN:'San Diego Padres',SEA:'Seattle Mariners',SFN:'San Francisco Giants',SLN:'St. Louis Cardinals',TBA:'Tampa Bay Rays',TEX:'Texas Rangers',TOR:'Toronto Blue Jays',WAS:'Washington Nationals'};
const featureLabels = {elo_difference:'Team strength (Elo difference)',season_win_pct_difference:'Season win percentage difference',season_run_diff_difference:'Runs per game difference',recent_run_diff_difference:'Recent form difference',rest_days_difference:'Rest days difference',prior_win_pct_difference:'Prior-season win percentage difference',prior_run_diff_difference:'Prior-season runs per game difference'};
let evidence = null, replay = null, schedule = null, scheduleRequest = 0, replayRequest = 0, replayLoading = false, scheduleExpiryTimer = null;
function el(tag, text, className) {const node=document.createElement(tag); if(text!==undefined)node.textContent=text;if(className)node.className=className;return node;}
const pct = value => Number.isFinite(value) ? `${(100*value).toFixed(1)}%` : 'Unavailable';
const decimal = value => Number.isFinite(value) ? value.toFixed(4) : 'Unavailable';
function empty(parent,title,text){const box=el('div',undefined,'empty');box.append(el('h3',title),el('p',text));parent.replaceChildren(box);}
async function get(path,expectedHash=null){
  const response=await fetch(path,{cache:'no-store',signal:AbortSignal.timeout(20000)});
  if(!response.ok)throw new Error('Data could not be loaded. Try Refresh data.');
  const text=await response.text();
  const expected=expectedHash??(['/api/model','/api/model.json'].includes(path)?evidenceSha256:null);
  if(expected){
    const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text)))].map(x=>x.toString(16).padStart(2,'0')).join('');
    if(hash!==expected)throw new Error('Model evidence does not match this validated release. Refresh data to try again.');
  }
  return JSON.parse(text);
}
function teamRow(name,side,probability){const row=el('div',undefined,'team-row'), label=el('div',name,'team-name');label.append(el('span',side,'team-side'));row.append(label,el('span',probability,'probability'));return row;}
function currentGame(game){
  const cutoff=game.time?Date.parse(game.time):Date.parse(game.date+'T00:00:00Z');
  return game.state==='upcoming'&&cutoff<=Date.now()?{...game,state:'awaiting_update',status:'Start-time cutoff passed — status unverified'}:game;
}
function armScheduleExpiry(){
  clearTimeout(scheduleExpiryTimer);
  if(!schedule)return;
  const future=schedule.games.filter(game=>game.state==='upcoming').map(game=>game.time?Date.parse(game.time):Date.parse(game.date+'T00:00:00Z')).filter(time=>time>Date.now());
  if(future.length)scheduleExpiryTimer=setTimeout(()=>{
    const expired=schedule?.games.some(game=>game.state==='upcoming'&&currentGame(game).state==='awaiting_update');
    renderSchedule();setStatus('schedule',scheduleSummary());
    if(expired)loadSchedule();else armScheduleExpiry();
  },Math.min(Math.min(...future)-Date.now()+10,2147483647));
}
function activateSchedule(){
  if(document.visibilityState==='visible'&&schedule){renderSchedule();setStatus('schedule',scheduleSummary());loadSchedule();}
}
function recordedForecast(game){
  if(!['upcoming','started','completed','awaiting_update'].includes(game.state))return null;
  const records=(evidence?.forecast_archive?.forecasts??[]).filter(row=>row.game_id===game.id&&row.home_team_id===game.home.id&&row.away_team_id===game.away.id&&game.time&&Date.parse(row.issued_at)<Date.parse(game.time));
  const eligible=game.state==='upcoming'?records.filter(row=>Date.parse(game.time)>Date.now()&&row.official_date===game.date&&Date.parse(row.scheduled_start)===Date.parse(game.time)&&row.artifact_sha256===evidence.preseason_artifact_sha256):records;
  return eligible.sort((a,b)=>Date.parse(b.issued_at)-Date.parse(a.issued_at))[0]??null;
}
function modelPreview(game){
  const future=game.time?Date.parse(game.time)>Date.now():Date.parse(game.date+'T00:00:00Z')>Date.now();
  if(game.state!=='upcoming'||!future)return null;
  return evidence?.preseason_artifact?.preseason_matchups?.find(row=>row.home_team_id===game.home.id&&row.away_team_id===game.away.id)??null;
}
function publicationReceipt(record){
  if(!record)return null;
  return (evidence?.publication_membership??[]).find(row=>row.forecast_event_id===record.event_id&&row.forecast_type===record.forecast_type&&row.artifact_sha256===record.artifact_sha256)??null;
}
function card(game,historical=false){
  if(!historical)game=currentGame(game);
  const article=el('article',undefined,'game');const home=historical?{name:names[game.home_team_id]??game.home_team_id}:game.home;const away=historical?{name:names[game.away_team_id]??game.away_team_id}:game.away;
  article.setAttribute('aria-label',`${away.name} at ${home.name}`);
  const top=el('div',undefined,'game-top');let time='Time to be announced';if(game.time&&!Number.isNaN(Date.parse(game.time)))time=new Intl.DateTimeFormat(undefined,{hour:'numeric',minute:'2-digit',timeZoneName:'short'}).format(new Date(game.time));top.append(el('span',historical?game.official_date:time),el('span',historical?'Retrospective replay':game.status,'tag'));article.append(top);
  const recorded=historical?null:recordedForecast(game),archived=recorded&&game.state!=='upcoming',preview=!historical&&!recorded?modelPreview(game):null;
  if(!historical){article.dataset.gameId=String(game.id);article.dataset.forecastStatus=recorded?'recorded':preview?'unrecorded_preview':'unavailable';}
  if(recorded)article.dataset.forecastId=recorded.event_id;
  const probability=historical?game.home_win_probability:recorded?.home_win_probability??preview?.home_win_probability;const hasProbability=Number.isFinite(probability)&&probability>=0&&probability<=1;
  article.append(teamRow(away.name,'Away',hasProbability?pct(1-probability):'—'),teamRow(home.name,'Home',hasProbability?pct(probability):'—'));
  const forecastNote=historical?'':recorded?`${archived?'Archived recorded pregame estimate':'Recorded preseason team estimate'} · 2026 team totals only. Recorded ${new Date(recorded.issued_at).toLocaleString()}; ${publicationReceipt(recorded)?`public availability verified ${new Date(publicationReceipt(recorded).verified_at).toLocaleString()}`:'public verification pending'}. Not updated for pitchers, lineups or 2027 results.`:preview?`Unrecorded model preview — excluded from prospective scoring. 2026 team totals only; not updated for pitchers, lineups or 2027 results.${game.time?'':' Start time unannounced.'}`:`No current pregame forecast: game is ${game.state??'unverified'} or its start-time cutoff has been reached.`;
  article.append(el('p',historical?`Final result: ${away.name} ${game.away_score}, ${home.name} ${game.home_score}. ${$('replay-track').value==='preseason'?'Preseason probabilities used the previous full season’s totals only.':'Daily probabilities used only earlier completed dates.'}`:forecastNote,'game-note'));
  const detail=el('details'),summary=el('summary','See matchup details');detail.append(summary);
  if(!historical){detail.append(el('p',`Away probable pitcher: ${away.pitcher??'Not announced'}`),el('p',`Home probable pitcher: ${home.pitcher??'Not announced'}`));if(game.venue)detail.append(el('p',`Ballpark: ${game.venue}`));const scenario=evidence?.artifact?.preseason_matchups?.find(x=>x.home_team_id===home.id&&x.away_team_id===away.id);if(scenario&&recorded&&game.state==='upcoming'){detail.append(el('p',`Historical model scenario: ${home.name} ${pct(scenario.home_win_probability)}. Uses team results through ${evidence.artifact.data_through_date}; not a current 2027 forecast. Pitchers and roster changes are excluded.`));}}
  else {const dl=el('dl');for(const name of ($('replay-track').value==='preseason'?evidence?.preseason_artifact:evidence?.artifact)?.feature_names??[]){if(Number.isFinite(game[name]))dl.append(el('dt',featureLabels[name]??name.replaceAll('_',' ')),el('dd',game[name].toFixed(3)));}detail.append(dl);detail.append(el('p','These are input differences (home minus away), not percentage-point contributions to the probability.'));}
  article.append(el('p','Home means the designated home team. Neutral-site and venue-specific advantages are not adjusted.','game-note'));
  article.append(detail);return article;
}
function renderSchedule(){if(!schedule)return;const games=schedule?.games??[],team=$('team').value;const filtered=games.filter(g=>team==='all'||g.home.id===team||g.away.id===team);$('games').replaceChildren(...filtered.map(g=>card(g)));if(!filtered.length)empty($('games'),games.length?'No games for this team':'No games on this date','Choose another date or select All teams to browse more matchups.');}
function scheduleSummary(){if(!schedule)return 'Schedule unavailable.';const upcoming=schedule.games.filter(game=>currentGame(game).state==='upcoming').length,recorded=schedule.games.filter(game=>currentGame(game).state==='upcoming'&&recordedForecast(currentGame(game))).length,previews=schedule.games.filter(game=>!recordedForecast(currentGame(game))&&modelPreview(currentGame(game))).length;const stale=schedule.games.some(game=>currentGame(game).state==='awaiting_update');return `${stale?'Schedule status is stale after a start-time cutoff. ':''}${schedule.games.length} games listed for ${schedule.date}; ${upcoming} upcoming; ${recorded} recorded preseason estimates; ${previews} unrecorded model previews. Daily forecasts unavailable.`;}
function setStatus(view,text){if(!$(view).hidden)$('status').textContent=text;}
async function loadRecordedDate(date){
  if(!evidence?.archive_summary)return null;
  const hash=evidence.archive_files?.[date];
  const data=hash?await get(`/api/forecast-days/${date}.json`,hash):{
    forecast_archive:{schema_version:1,capture_mode:'manual_selected_date',ledger_sha256:evidence.archive_summary.ledger_sha256,forecasts:[],observations:[],outcomes:[]},
    publication_membership:[],publication_receipts:[]};
  validateEvidence({...evidence,...data});
  return data;
}
async function loadSchedule(){
  const date=$('schedule-date').value;
  if(!$('schedule-date').checkValidity()){setStatus('schedule','Choose a valid game date in 2027.');return;}
  const request=++scheduleRequest;
  clearTimeout(scheduleExpiryTimer);schedule=null;
  empty($('games'),'Loading schedule…','Checking game identity and current status.');
  $('games').setAttribute('aria-busy','true');
  setStatus('schedule','Loading the MLB schedule…');
  $('previous').disabled=date==='2027-01-01';$('next').disabled=date==='2027-12-31';
  try{
    const data=await get(`/api/schedule?date=${encodeURIComponent(date)}`);
    const recorded=await loadRecordedDate(date);
    if(request!==scheduleRequest)return;
    if(recorded)Object.assign(evidence,recorded);
    schedule=data;renderSchedule();armScheduleExpiry();
    $('schedule-source').textContent=`Source: ${data.source}. Retrieved ${new Date(data.retrieved_at).toLocaleString()}. Schedule responses may be cached for up to 15 minutes.`;
    setStatus('schedule',scheduleSummary());
  }catch(error){
    if(request!==scheduleRequest)return;
    schedule=null;empty($('games'),'Schedule unavailable',error.message);$('schedule-source').textContent='';setStatus('schedule',error.message);
  }finally{if(request===scheduleRequest)$('games').setAttribute('aria-busy','false');}
}
function renderReplay(){
  if(replayLoading||!replay)return;
  const date=$('replay-date').value,rows=replay.filter(x=>x.official_date===date);
  $('replay-games').replaceChildren(...rows.map(x=>card(x,true)));
  if(!rows.length)empty($('replay-games'),'No evaluated games on this date','Choose another date within the held-out season. Postponed, tied or timing-ambiguous games may be excluded.');
}
async function loadReplay(){
  if(replay){renderReplay();setStatus('replay',`${$('replay-track').selectedOptions[0].text} replay loaded.`);return;}
  const request=++replayRequest,track=$('replay-track').value,label=$('replay-track').selectedOptions[0].text;
  replayLoading=true;replay=null;
  $('replay-games').setAttribute('aria-busy','true');$('replay-date').disabled=true;
  empty($('replay-games'),`Loading ${label} replay…`,'Previous model values are cleared while this model loads.');
  setStatus('replay',`Loading ${label} replay…`);
  try{
    const data=await get(`/api/replay?model=${$('replay-track').value}`);
    if(request!==replayRequest)return;
    if(!evidence)throw new Error('Load valid model evidence before opening its replay.');
    replay=validateReplay(data,track,evidence);replayLoading=false;
    const dates=replay.map(x=>x.official_date).sort();
    $('replay-date').min=dates[0];$('replay-date').max=dates.at(-1);$('replay-date').value=dates[0];renderReplay();
    setStatus('replay',`${label} replay loaded: ${replay.length.toLocaleString()} evaluated games.`);
  }catch(error){
    if(request===replayRequest){replay=null;replayLoading=false;empty($('replay-games'),'Replay unavailable',error.message);setStatus('replay',`${label} replay unavailable. ${error.message}`);}
  }finally{if(request===replayRequest){$('replay-games').setAttribute('aria-busy','false');$('replay-date').disabled=!replay;}}
}
function renderOperations(){
  const operation=evidence?.operations;
  const configured=operation?.schedule_configured?'Scheduled collection is configured for 2027. Activation and service availability are not confirmed here. ':'Scheduled collection configuration is unavailable. ';
  let capture='Scheduled capture status is unavailable.';
  if(operation?.capture_status==='no_attempt_recorded')capture='No scheduled capture attempt has been recorded.';
  if(operation?.capture_status==='attempt_recorded'){
    const attempt=operation.last_attempt;
    const outcome={observed:'observations recorded',partial:'incomplete collection',checkpoint_only:'collection closed for the final assessment'}[attempt.status];
    capture=`Last recorded scheduled attempt: ${new Date(attempt.attempted_at).toLocaleString()}; ${outcome}. This does not confirm published forecasts or continuous service.`;
  }
  $('operation-status').textContent=configured+capture;
}
function renderMethod(){
  const preseason=$('evidence-track').value==='preseason';
  $('method-experiment').textContent=preseason?'The preseason experiment compared three logistic regularization settings (C = 0.01, 0.1 and 1), selected using 2023 and 2024 validation seasons before evaluating 2025 once.':'The separate daily experiment compared team-strength and home-field baselines with regression, trees, random forests, boosting and a small neural network. Model selection used 2023 and 2024 validation seasons before evaluating 2025 once.';
  $('method-inputs').textContent=preseason?'Preseason inputs are the previous full season’s win-percentage and runs-per-game differences. The 2025 evaluation uses 2024 totals; 2027 preseason estimates use 2026 totals and remain fixed by home/away pairing. Starting pitchers, lineups, roster changes and current-season results are excluded.':'Daily inputs use only games completed on strictly earlier dates: Elo strength, season win percentage, season run differential, recent run differential and rest differences. The saved 2025 replay uses evaluated coefficients. The older daily model state cannot supply current 2027 daily forecasts. Starting pitchers, lineups, injuries and weather are excluded.';
  $('replay-download').href=preseason?'/api/replay?model=preseason':'/api/replay?model=daily';
  const research=$('experimental-research'),r=evidence?.experimental_research;
  research.replaceChildren();
  if(r){
    const x=r.exploratory_2025,ci=x.paired_14day_log_loss_difference_95;
    research.append(el('h3','Experimental research — not the primary forecast'),el('p','A separate seasonal-reset challenger remains experimental and unpromoted. All 2023–2025 results are reused development evidence, not a new untouched test. It has no verified current 2027 state and supplies no game predictions here.'));
    research.append(el('p',`Exploratory 2025: ${pct(x.model.accuracy)} accuracy, ${decimal(x.model.log_loss)} log loss and ${decimal(x.model.brier)} Brier score. The 14-day paired log-loss difference interval versus preseason is ${decimal(ci[0])} to ${decimal(ci[1])}${ci[0]<=0&&ci[1]>=0?' and includes zero':''}; superiority is not established.`));
    const shadow=evidence.shadow_summary;
    if(shadow){
      research.append(el('p',`Experimental archive: ${shadow.capture_status.status.replaceAll('_',' ')}; ${shadow.recorded_forecasts} real shadow records. Last checked ${new Date(shadow.capture_status.checked_at).toLocaleString()}. ${shadow.capture_status.reason}.`));
      const archiveLink=el('a','Download experimental shadow archive (unpromoted)');archiveLink.href='/api/t1-forecasts.json';research.append(archiveLink);
    }
    const evaluation=evidence.prospective_evaluation;
    if(evaluation){
      research.append(el('p',`Prospective evaluation as of ${new Date(evaluation.evaluated_as_of).toLocaleString()}: ${evaluation.archive.expected_games} games on selected observed dates, ${evaluation.archive.resolved_game_outcomes} resolved outcomes. Full-season coverage is ${evaluation.full_season_coverage}; ${evaluation.status.replaceAll('_',' ')}. Scheduling does not establish continuous service or complete coverage.`));
      const evaluationLink=el('a','Download read-only prospective evaluation');evaluationLink.href='/api/prospective-evaluation.json';research.append(evaluationLink);
    }
    const link=el('a','Download sanitized experimental research evidence');link.href='/api/reset-research.json';research.append(link);
  }
}
function renderEvidence(){renderMethod();setStatus('method',`${$('evidence-track').selectedOptions[0].text} retrospective held-out results.`);const root=$('model-results'),preseason=$('evidence-track').value==='preseason',a=preseason?evidence?.preseason_artifact:evidence?.artifact,m=preseason?evidence?.preseason_metrics:evidence?.metrics;if(!a||!m){$('freshness').textContent='Model data is not published. Current forecasts remain unavailable.';empty(root,'Model results unavailable','No training results have been published. Refresh data to try again.');return;}const dl=el('dl',undefined,'evidence');for(const [label,value] of [['Selected model',m.selected?.name??a.model?.type],['Held-out season',m.split?.holdout?.join(', ')],['Evaluated games',m.holdout?.n?.toLocaleString()],['Evaluation fit through',Math.max(...m.split.training)],['Deployment refit through',Math.max(...a.trained_seasons)],[preseason?'2027 preseason input season':'Deployment state cutoff',preseason?a.input_season:a.data_through_date]]){const group=el('div');group.append(el('dt',label),el('dd',value??'Unavailable'));dl.append(group);}root.replaceChildren(dl);const table=el('table',undefined,'metrics');table.append(el('caption','Held-out probability quality — lower log loss and Brier score are better'));const head=el('tr');for(const title of ['Model','Accuracy','Log loss','Brier'])head.append(el('th',title));const thead=el('thead');thead.append(head);table.append(thead);const tbody=el('tbody');for(const [name,row] of [[m.selected?.name??'Selected model',m.holdout],...Object.entries(m.baselines??{})]){const tr=el('tr');tr.append(el('th',name),el('td',pct(row.accuracy)),el('td',decimal(row.log_loss)),el('td',decimal(row.brier)));tbody.append(tr);}table.append(tbody);const scroll=el('div',undefined,'table-scroll');scroll.append(table);root.append(scroll);const ci=m.confidence_intervals_95?.accuracy;if(ci)root.append(el('p',`Accuracy 95% interval: ${pct(ci[0])}–${pct(ci[1])}. Date-cluster bootstrap; this describes the evaluated season, not future-season certainty.`,'source'));root.append(el('p',`Validation seasons: ${m.split?.validation?.join(', ')??'Unavailable'}. Held-out evaluation uses the pre-evaluation fitted model. The deployed research model is subsequently refitted with the held-out season included.`,'source'));if(a.limitations)root.append(el('p',a.limitations.join(' '),'source'));renderDiagnostics(root,preseason);}
function renderDiagnostics(root,preseason){
  const m=preseason?evidence.preseason_metrics:evidence.metrics;
  for(const [name,key] of [['Log loss','log_loss'],['Brier score','brier']]){
    const interval=m.confidence_intervals_95?.[key];
    if(interval)root.append(el('p',`${name} 95% interval: ${decimal(interval[0])}–${decimal(interval[1])}. Original date-cluster bootstrap; historical sampling uncertainty.`, 'source'));
  }
  const d=evidence.diagnostics?.tracks?.[preseason?'preseason':'daily'];
  if(!d){root.append(el('p','Supplementary calibration uncertainty is unavailable for this view.','source'));return;}
  root.append(el('h3','Calibration and uncertainty'),el('p','Post-evaluation descriptive diagnostics; models and original results unchanged. Intervals describe historical sampling uncertainty, not future-season or individual-game certainty.','source'));
  const table=el('table',undefined,'metrics');table.append(el('caption','2025 reliability by predicted probability band; sparse means fewer than 100 games'));
  const head=el('tr');for(const title of ['Predicted band','Games','Mean estimate','Observed home wins','Observed rate 95% interval','Block gap 95% interval'])head.append(el('th',title));const thead=el('thead');thead.append(head);table.append(thead);
  const tbody=el('tbody');
  for(const bin of d.calibration){
    const row=el('tr'),gap=bin.block_gap_95;
    row.append(el('th',`${pct(bin.lower)}–${pct(bin.upper)}`),el('td',`${bin.n}${bin.sparse?' · sparse':''}`),el('td',pct(bin.mean_probability)),el('td',pct(bin.observed_home_win_rate)),el('td',`${pct(bin.wilson_95[0])}–${pct(bin.wilson_95[1])}`),el('td',gap?`${(100*gap[0]).toFixed(1)} to ${(100*gap[1]).toFixed(1)} percentage points; ${pct(bin.valid_bootstrap_fraction)} valid draws`:'Unavailable'));
    tbody.append(row);
  }
  table.append(tbody);const scroll=el('div',undefined,'table-scroll');scroll.append(table);root.append(scroll);
  root.append(el('p','Observed-rate intervals use the Wilson independent-binomial approximation. Block gaps are observed minus mean predicted rates, using 14-calendar-day resampling to allow dependence within blocks; resamples with no games in a bin are excluded. Positive gaps mean home-win probabilities were too low. Tables scroll horizontally on small screens.','source'));
  const weaker=(d.monthly??[]).filter(row=>row.log_loss_difference_vs_baseline>0).map(row=>row.month);
  if(weaker.length)root.append(el('p',`The model had worse log loss than the home-frequency baseline in ${weaker.join(', ')}. Aggregate improvement was not consistent in every month.`,'source'));
  for(const days of ['7','14']){
    const b=d.blocks[days],ci=b.intervals_95;
    root.append(el('p',`${days}-day blocks (${b.n_blocks} blocks): model-minus-home-baseline log-loss difference 95% interval ${decimal(ci.log_loss_difference_vs_baseline[0])} to ${decimal(ci.log_loss_difference_vs_baseline[1])}; Brier difference ${decimal(ci.brier_difference_vs_baseline[0])} to ${decimal(ci.brier_difference_vs_baseline[1])}. Negative differences favor the model; this is a descriptive sensitivity check.`, 'source'));
  }
}
async function loadEvidence(){try{evidence=validateEvidence(await get('/api/model'));renderEvidence();renderOperations();const prior=evidence.preseason_artifact;if(prior?.projection_status==='preseason_prior'&&prior.input_season===2026&&prior.target_season===2027){$('forecast-notice').querySelector('strong').textContent='2027 recorded preseason estimates';const summary=evidence.archive_summary??{recorded_dates:[],recorded_games:0,published_forecast_records:0},recordedDates=summary.recorded_dates,recordedGames=summary.recorded_games;$('freshness').textContent=`Recorded coverage: ${recordedGames} games on ${recordedDates.join(', ')||'no captured dates'}. Other eligible future games show unrecorded model previews, excluded from prospective scoring. This archive includes manual selected-date captures; operation status is reported separately. Only records matching the current game, start time and model count as recorded forecasts. ${summary.published_forecast_records} recorded forecast revisions have verified public membership; other records remain pending. Recording time is separate from public publication. Based on 2026 team totals. Not updated for roster changes, starting pitchers, lineups or 2027 game results. Source snapshot retrieved ${prior.source_fetched_at?new Date(prior.source_fetched_at).toLocaleString():'at an unavailable time'}.`;}else{$('freshness').textContent=`Daily model data ends ${evidence.artifact?.data_through_date??'at an unknown date'}. Current forecasts are unavailable. Pitchers and roster changes are excluded.`;}const teams=Object.keys(evidence.artifact?.team_state??names).sort((a,b)=>(names[a]??a).localeCompare(names[b]??b));$('team').replaceChildren(new Option('All teams','all'),...teams.map(id=>new Option(names[id]??id,id)));}catch(error){evidence=null;$('operation-status').textContent='Operation status unavailable: model evidence could not be loaded.';$('forecast-notice').querySelector('strong').textContent='Current forecasts unavailable';$('freshness').textContent='Model evidence could not be loaded. Refresh data to try again.';$('status').textContent=error.message;empty($('model-results'),'Model evidence unavailable',error.message);}}
function show(view){for(const id of ['schedule','replay','method']){$(id).hidden=id!==view;$(`tab-${id}`).setAttribute('aria-pressed',String(id===view));}if(view==='replay')loadReplay();else if(view==='schedule')$('status').textContent=$('games').getAttribute('aria-busy')==='true'?'Loading schedule…':scheduleSummary();else setStatus('method',`${$('evidence-track').selectedOptions[0].text} retrospective held-out results.`);}
document.addEventListener('visibilitychange',activateSchedule);
window.addEventListener('focus',activateSchedule);
for(const button of document.querySelectorAll('[data-view]'))button.addEventListener('click',()=>show(button.dataset.view));
$('schedule-date').addEventListener('change',loadSchedule);$('team').addEventListener('change',renderSchedule);$('replay-date').addEventListener('change',renderReplay);$('replay-track').addEventListener('change',()=>{replay=null;loadReplay();});$('evidence-track').addEventListener('change',renderEvidence);
for(const [id,delta] of [['previous',-1],['next',1]])$(id).addEventListener('click',()=>{if(!$('schedule-date').value||!$('schedule-date').checkValidity()){$('status').textContent='Choose a valid game date in 2027 first.';return;}const date=new Date(`${$('schedule-date').value}T12:00:00Z`);date.setUTCDate(date.getUTCDate()+delta);$('schedule-date').value=date.toISOString().slice(0,10);loadSchedule();});
$('refresh').addEventListener('click',async()=>{$('refresh').disabled=true;evidence=null;schedule=null;empty($('games'),'Refreshing data…','Loading model evidence and schedule.');$('games').setAttribute('aria-busy','true');empty($('model-results'),'Refreshing model evidence…','Waiting for the current evidence file.');replay=null;++replayRequest;replayLoading=false;$('replay-date').disabled=true;empty($('replay-games'),'Refreshing replay…','Previous model values are cleared during refresh.');await loadEvidence();await loadSchedule();if(!$('replay').hidden)await loadReplay();$('refresh').disabled=false;});
await loadEvidence();await loadSchedule();
