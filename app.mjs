import {TEAM_IDS} from './static_schedule.mjs';
import {validateEvidence,validateReplay,validateRecordedArchive,validateMarketsIndex,validatePicksDay} from './public_contract.mjs';
import {evidenceSha256} from './evidence_identity.mjs';
const $ = id => document.getElementById(id);
const appearance=$('appearance'),themeChoices=['light','dark','system'],systemTheme=matchMedia('(prefers-color-scheme: dark)');
let themeChoice='light';
try{const saved=localStorage.getItem('mlb-appearance');if(themeChoices.includes(saved))themeChoice=saved;}catch{}
function applyAppearance(){
  const dark=themeChoice==='dark'||(themeChoice==='system'&&systemTheme.matches);
  document.documentElement.dataset.theme=dark?'dark':'light';
  document.querySelector('meta[name="theme-color"]').content=dark?'#101113':'#f5f8fc';
  appearance.value=themeChoice;
}
applyAppearance();
appearance.addEventListener('change',()=>{themeChoice=themeChoices.includes(appearance.value)?appearance.value:'light';applyAppearance();try{localStorage.setItem('mlb-appearance',themeChoice);}catch{}});
systemTheme.addEventListener('change',()=>{if(themeChoice==='system')applyAppearance();});
window.addEventListener('storage',event=>{if(event.key==='mlb-appearance'||event.key===null){themeChoice=themeChoices.includes(event.newValue)?event.newValue:'light';applyAppearance();}});

const names = {ANA:'Los Angeles Angels',ARI:'Arizona Diamondbacks',ATL:'Atlanta Braves',BAL:'Baltimore Orioles',BOS:'Boston Red Sox',CHA:'Chicago White Sox',CHN:'Chicago Cubs',CIN:'Cincinnati Reds',CLE:'Cleveland Guardians',COL:'Colorado Rockies',DET:'Detroit Tigers',HOU:'Houston Astros',KCA:'Kansas City Royals',LAN:'Los Angeles Dodgers',MIA:'Miami Marlins',MIL:'Milwaukee Brewers',MIN:'Minnesota Twins',NYA:'New York Yankees',NYN:'New York Mets',ATH:'Athletics',PHI:'Philadelphia Phillies',PIT:'Pittsburgh Pirates',SDN:'San Diego Padres',SEA:'Seattle Mariners',SFN:'San Francisco Giants',SLN:'St. Louis Cardinals',TBA:'Tampa Bay Rays',TEX:'Texas Rangers',TOR:'Toronto Blue Jays',WAS:'Washington Nationals'};
const featureLabels = {elo_difference:'Team strength (Elo difference)',season_win_pct_difference:'Season win percentage difference',season_run_diff_difference:'Runs per game difference',recent_run_diff_difference:'Recent form difference',rest_days_difference:'Rest days difference',prior_win_pct_difference:'Prior-season win percentage difference',prior_run_diff_difference:'Prior-season runs per game difference'};
let evidence = null, replay = null, schedule = null, scheduleRequest = 0, replayRequest = 0, replayLoading = false, scheduleExpiryTimer = null;
let archiveRows=[],recordedArchive=null,archiveRequest=0,archivePage=0,archiveReady=false,chartId=0,rangeMode=null;
let marketsIndex=null,marketRequest=0;
const pageSize=24;
const urlControls={date:'schedule-date',team:'team',archive:'archive-mode',model:'replay-track',results:'evidence-track',range:'archive-range',recordedDate:'archive-date',historicalDate:'replay-date',archiveTeam:'archive-team'};
let restoringLocation=false,requestedRange=null,navigationChanged=false;
function saveLocation(replace=false){
  if(restoringLocation)return;
  const url=new URL(location.pathname,location.origin),view=document.querySelector('[data-view][aria-selected="true"]').dataset.view;
  url.searchParams.set('view',view);
  for(const [key,id] of Object.entries(urlControls))if($(id).value||key==='range'&&requestedRange)url.searchParams.set(key,key==='range'&&requestedRange?requestedRange:$(id).value);
  if(archivePage)url.searchParams.set('page',String(archivePage));
  if(url.href!==location.href)history[replace?'replaceState':'pushState'](null,'',url);
}
function readLocation(){
  const params=new URL(location.href).searchParams,priorTrack=$('replay-track').value;
  for(const [key,id] of Object.entries(urlControls)){
    const control=$(id),value=params.get(key);
    if(value===null)continue;
    if(key==='range'){requestedRange=value;continue;}
    const previous=control.value;control.value=value;
    if(!control.checkValidity()||(control.tagName==='SELECT'&&!control.value))control.value=previous;
  }
  if(priorTrack!==$('replay-track').value){replay=null;++replayRequest;replayLoading=false;}
  for(const id of ['picks-date','market-date'])$(id).value=$('schedule-date').value;
  archivePage=/^\d{1,5}$/.test(params.get('page')??'')?Number(params.get('page')):0;
  rangeMode=null;
  return ['schedule','picks','replay','markets','method','guide'].includes(params.get('view'))?params.get('view'):'schedule';
}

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
function svg(tag,attributes={},text){const node=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [name,value] of Object.entries(attributes))node.setAttribute(name,String(value));if(text!==undefined)node.textContent=text;return node;}
function teamLogo(code){
  const badge=el('span',code??'MLB','team-logo');badge.setAttribute('aria-hidden','true');
  const id=Object.keys(TEAM_IDS).find(id=>TEAM_IDS[id]===code);
  if(id){const image=el('img');image.alt='';image.width=40;image.height=40;image.loading='lazy';image.decoding='async';image.src=`/assets/team-logos/${id}.svg`;image.addEventListener('error',()=>image.remove());badge.append(image);}
  return badge;
}
function teamRow(name,side,probability,code,favored=false){const row=el('div',undefined,`team-row${favored?' is-favored':''}`),label=el('div',name,'team-name');label.prepend(el('span',`${side}${favored?' · Favored':''}`,'team-side'));row.append(teamLogo(code),label,el('span',probability,'probability'));return row;}
function forecastTable(...rows){
  const table=el('table',undefined,'forecast-table'),head=el('thead'),heading=el('tr'),body=el('tbody');
  for(const text of ['Team','Win chance']){const cell=el('th',text);cell.scope='col';heading.append(cell);}
  head.append(heading);
  for(const source of rows){
    const row=el('tr',undefined,source.className),team=el('th'),identity=el('div',undefined,'forecast-team'),chance=el('td');team.scope='row';
    const [logo,name,probability]=source.children;identity.append(logo,name);chance.append(probability);team.append(identity);row.append(team,chance);body.append(row);
  }
  table.append(head,body);return table;
}

function probabilityBar(homeProbability){
  const bar=svg('svg',{viewBox:'0 0 100 5',preserveAspectRatio:'none','aria-hidden':'true',class:'probability-bar'});
  bar.append(svg('rect',{width:100,height:5,class:`probability-home${homeProbability>.5?' is-favored':''}`}),svg('rect',{width:100*(1-homeProbability),height:5,class:`probability-away${homeProbability<.5?' is-favored':''}`}),svg('line',{x1:50,x2:50,y1:0,y2:5,class:'probability-midpoint'}));
  return bar;
}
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
function matchupExplanation(home,away){
  const c=evidence?.preseason_team_context;if(!c)return el('p','Matchup input details unavailable.');
  const h=c.teams[home.id],a=c.teams[away.id],model=evidence.preseason_artifact.model;
  const box=el('section');box.append(el('h4','Why this win chance?'),el('p',`${c.input_season} full-season team records, adjusted toward an average team by 30 games. Home-field advantage is the same across all matchups.`));
  const table=el('table',undefined,'metrics'),head=el('tr');for(const title of ['Prior-season input',away.id,home.id])head.append(el('th',title));table.append(head);
  for(const [label,key,format] of [['Adjusted win rate','adjusted_win_rate',pct],['Adjusted run difference / game','adjusted_run_difference',x=>x.toFixed(2)],['Runs scored / game (context)','runs_scored_per_game',x=>x.toFixed(2)],['Runs allowed / game (context)','runs_allowed_per_game',x=>x.toFixed(2)]]){const row=el('tr');row.append(el('th',label),el('td',format(a[key])),el('td',format(h[key])));table.append(row);}
  box.append(table,el('p','Scoring and prevention rates describe last season; they are not projected scores or additional model inputs.'));
  const terms=[['Home field',model.intercept],['Win-record difference',model.coefficients[0]*(h.adjusted_win_rate-a.adjusted_win_rate)],['Run-difference advantage',model.coefficients[1]*(h.adjusted_run_difference-a.adjusted_run_difference)]];
  const math=el('details');math.append(el('summary','Exact probability calculation'));
  for(const [label,value] of terms)math.append(el('p',`${label}: ${value.toFixed(4)} log-odds (${value>=0?home.id:away.id} direction).`));
  math.append(el('p','Add these terms, then apply 1 / (1 + exp(−sum)). These are model associations in log-odds, not causal effects or percentage-point contributions.'));box.append(math);return box;
}
function card(game,historical=false){
  if(!historical)game=currentGame(game);
  const article=el('article',undefined,'game');const home=historical?{id:game.home_team_id,name:names[game.home_team_id]??game.home_team_id}:game.home;const away=historical?{id:game.away_team_id,name:names[game.away_team_id]??game.away_team_id}:game.away;
  article.dataset.gameId=String(historical?game.game_id:game.id);article.tabIndex=-1;
  article.setAttribute('aria-label',`${away.name} at ${home.name}`);
  const top=el('div',undefined,'game-top');let time='Time TBD';if(game.time&&!Number.isNaN(Date.parse(game.time)))time=new Intl.DateTimeFormat(undefined,{hour:'numeric',minute:'2-digit',timeZoneName:'short'}).format(new Date(game.time));top.append(el('span',historical?game.official_date:time),el('span',historical?'Retrospective replay':game.status,'tag'));article.append(top);
  if(!historical&&schedule.games.some(g=>g.id!==game.id&&g.home.id===home.id&&g.away.id===away.id&&g.time===game.time)){
    top.firstChild.textContent+=` · MLB game ${game.id}`;
  }
  const recorded=historical?null:recordedForecast(game),archived=recorded&&game.state!=='upcoming',preview=!historical&&!recorded?modelPreview(game):null;
  if(!historical){article.dataset.gameId=String(game.id);article.dataset.forecastStatus=recorded?'recorded':preview?'unrecorded_preview':'unavailable';}
  if(recorded)article.dataset.forecastId=recorded.event_id;
  const probability=historical?game.home_win_probability:recorded?.home_win_probability??preview?.home_win_probability;const hasProbability=Number.isFinite(probability)&&probability>=0&&probability<=1;
  const awayChance=hasProbability?pct(1-probability):'—',homeChance=hasProbability?pct(probability):'—';
  article.append(forecastTable(teamRow(away.name,'Away',awayChance,away.id,hasProbability&&probability<.5),teamRow(home.name,'Home',homeChance,home.id,hasProbability&&probability>.5)));
  const forecastNote=historical?'':recorded?`${archived?'Archived recorded pregame estimate':'Recorded preseason team estimate'} · 2026 team totals only. Recorded ${new Date(recorded.issued_at).toLocaleString()}; ${publicationReceipt(recorded)?`public availability verified ${new Date(publicationReceipt(recorded).verified_at).toLocaleString()}`:'public verification pending'}. Not updated for pitchers, lineups or 2027 results.`:preview?`Unrecorded model preview — excluded from prospective scoring. 2026 team totals only; not updated for pitchers, lineups or 2027 results.${game.time?'':' Start time unannounced.'}`:`No current pregame forecast: game is ${game.state??'unverified'} or its start-time cutoff has been reached.`;
  const summaryNote=el('p',historical?`Final result: ${away.name} ${game.away_score}, ${home.name} ${game.home_score}. ${$('replay-track').value==='preseason'?'Preseason probabilities used the previous full season’s totals only.':'Daily probabilities used only earlier completed dates.'}`:recorded?`Saved · ${publicationReceipt(recorded)?'publication verified':'publication unverified'}`:preview?'Preview · excluded from track record':'Forecast unavailable','game-note');
  article.append(summaryNote);
  if(!historical){
    const row=el('button',undefined,'quick-match');
    row.type='button';
    const arrow=el('span','›');
    arrow.setAttribute('aria-hidden','true');
    const info=[top.firstChild.textContent,game.status==='Scheduled'?'':game.status,summaryNote.textContent].filter(Boolean).join(' · ');
    row.append(el('span',away.name),el('strong',awayChance),el('span',home.name),el('strong',homeChance),el('small',info),arrow);
    article.append(row);
  }
  const detail=el('details'),summary=el('summary','Why this estimate?');summary.setAttribute('aria-label',`Why this estimate? ${away.name} at ${home.name}`);detail.append(summary);if(!historical){
    detail.append(el('p',forecastNote),el('h4','Baseball context · not model inputs'),el('p',`Probable pitchers and venue checked ${schedule?.retrieved_at?new Date(schedule.retrieved_at).toLocaleString():'at an unavailable time'}. A probable pitcher is not a confirmed starter. Pitcher statistics and lineup confirmation are not collected here.`));
    const links=el('p');for(const [label,path] of [['Check MLB lineups','starting-lineups'],['Compare MLB probable pitchers','probable-pitchers']]){const link=el('a',label);link.href=`https://www.mlb.com/${path}/${game.date}`;link.target='_blank';link.rel='noopener noreferrer';links.append(link,document.createTextNode(' · '));}detail.append(links);

  }
  if(!historical){if(hasProbability&&(!recorded||recorded.artifact_sha256===evidence.preseason_artifact_sha256))detail.append(matchupExplanation(home,away));detail.append(el('p',`Away probable pitcher: ${away.pitcher??'Not announced'}`),el('p',`Home probable pitcher: ${home.pitcher??'Not announced'}`));if(game.venue)detail.append(el('p',`Ballpark: ${game.venue}`));}

  else {const dl=el('dl');for(const name of ($('replay-track').value==='preseason'?evidence?.preseason_artifact:evidence?.artifact)?.feature_names??[]){if(Number.isFinite(game[name]))dl.append(el('dt',featureLabels[name]??name.replaceAll('_',' ')),el('dd',game[name].toFixed(3)));}detail.append(dl);detail.append(el('p','These are input differences (home minus away), not percentage-point contributions to the probability.'));}
  if(hasProbability){const legend=el('div',undefined,'probability-legend');legend.append(el('span','Away win chance'),el('span','Home win chance'));detail.append(legend,probabilityBar(probability));}
  detail.append(el('p','Home means the designated home team. Neutral-site and venue-specific advantages are not adjusted.','game-note'));
  article.append(detail);if(!historical&&(!marketsIndex||marketsIndex.days[game.date]))article.append(matchupPrices(game));return article;
}
function matchupPrices(game){
  const detail=el('details',undefined,'matchup-prices'),body=el('div'),status=el('p',undefined,'source');status.setAttribute('role','status');detail.append(el('summary','Saved sportsbook prices'),status,body);
  detail.addEventListener('toggle',async()=>{
    if(!detail.open||detail.dataset.loaded)return;
    detail.dataset.loaded='true';status.textContent='Loading saved prices…';body.replaceChildren();
    try{
      if(!evidence?.markets_sha256)throw new Error('Saved prices unavailable.');
      const index=marketsIndex??validateMarketsIndex(await get('/api/markets.json',evidence.markets_sha256)),entry=index.days[game.date];
      if(!entry){status.textContent='No saved prices for this game date.';return;}
      const data=validatePicksDay(await get(`/api/picks-days/${game.date}.json`,entry.sha256));
      if(data.official_date!==game.date)throw new Error('The saved snapshot belongs to another date.');
      const match=data.games.find(row=>row.game_id===game.id&&row.home_team_id===game.home.id&&row.away_team_id===game.away.id&&row.scheduled_start===game.time);
      if(!match){status.textContent='No matching saved prices for this matchup and start time.';return;}
      const quotes=el('div');renderMarketGames({...data,games:[match]},quotes,true);
      status.textContent='Saved prices loaded. Research only; not live offers.';
      body.replaceChildren(el('p',`Saved ${new Date(data.issued_at).toLocaleString()}. ${entry.verified_at&&Date.parse(entry.verified_at)>=Date.parse(data.issued_at)&&Date.parse(entry.verified_at)<Date.parse(data.first_start)?'Pregame publication verified.':'Pregame publication unverified.'} Archived prices, not live offers. Preseason estimates exclude pitchers, lineups, roster changes and current-season results. Research only — not a validated betting recommendation.`),quotes);
    }catch(error){body.replaceChildren();status.textContent=error.message+' Close and reopen to retry.';delete detail.dataset.loaded;}
  });return detail;
}
function renderCoverage(){
  const target=$('coverage-summary'),detail=$('coverage-detail');
  if(!schedule||!evidence){target.textContent='Coverage unavailable until schedule and model evidence load.';detail.replaceChildren();return;}
  const records=schedule.games.map(game=>recordedForecast(currentGame(game))).filter(Boolean),published=records.filter(publicationReceipt);
  target.textContent=`${schedule.date}: ${schedule.games.length} scheduled · ${records.length} recorded · ${published.length} publicly verified. Schedule checked ${new Date(schedule.retrieved_at).toLocaleTimeString([], {hour:'numeric',minute:'2-digit'})}.`;
  const evaluation=evidence.prospective_evaluation,cohort=evaluation?.observed_cohort,shadow=evidence.t1_forecast_archive?.capture_status??evidence.shadow_summary?.capture_status;
  const summary=el('dl',undefined,'evidence');
  const values=[['Evidence scope','Selected observed dates, not full-season coverage'],['Observed games',cohort?.observed_games??'Unknown'],['Timely published preseason records',cohort?.p0_timely_public_records??'Unknown'],['Timely published experimental T1 records',cohort?.t1_timely_public_records??'Unknown'],['T1 verified results through',shadow?.processed_through_date??'Unknown; no verified daily state'],['Bookmaker collection last checked',marketsIndex?.checked_at?new Date(marketsIndex.checked_at).toLocaleString():'No check recorded'],['Saved market dates',marketsIndex?Object.keys(marketsIndex.days).length:'Unknown'],['Current sportsbook prices','Not observed live by this page']];
  for(const [label,value] of values){const group=el('div');group.append(el('dt',label),el('dd',String(value)));summary.append(group);}
  for(const [book,value] of Object.entries(marketsIndex?.paper_study?.book_coverage??{}))summary.append(el('dt',`${book} first paper observations`),el('dd',`${value.games_with_moneyline} games with moneylines; ${value.games_without_moneyline} without, of ${value.observed_games} observed games. Missing or stale quotes are excluded.`));
  const coverage=evaluation?.cutoff_passed_coverage;
  if(coverage)summary.append(el('dt','Games whose forecast deadline has passed'),el('dd',String(coverage.eligible_games)),el('dt','Missing timely preseason / T1 forecasts'),el('dd',`${coverage.preseason_prior.missing_forecasts} / ${coverage.experimental_shadow_t1.missing_forecasts}`));
  detail.replaceChildren(summary,el('p','A recorded forecast is not automatically timely public coverage. Missing observations do not count as a complete season.'));
}
function renderSchedule(){if(!schedule)return;renderCoverage();$('schedule-prices-status').hidden=!(marketsIndex&&!marketsIndex.days[schedule.date]);$('schedule-prices-status').textContent='No saved sportsbook prices for this date.';const games=schedule?.games??[],team=$('team').value;const filtered=games.filter(g=>team==='all'||g.home.id===team||g.away.id===team);$('games').replaceChildren(...filtered.map(g=>card(g)));if(!filtered.length)empty($('games'),games.length?'No games for this team':'No games on this date','Choose another date or select All teams to browse more matchups.');}
function scheduleSummary(){if(!schedule)return 'Schedule unavailable.';const matching=schedule.games.filter(g=>$('team').value==='all'||g.home.id===$('team').value||g.away.id===$('team').value).length;const stale=schedule.games.some(game=>currentGame(game).state==='awaiting_update');return `${stale?'Schedule needs refreshing after a game start. ':''}${matching===schedule.games.length?`${matching} ${matching===1?'game':'games'}`:`${matching} of ${schedule.games.length} games`}`;}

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
  const request=++scheduleRequest;
  clearTimeout(scheduleExpiryTimer);
  schedule=null;
  renderCoverage();
  $('schedule-prices-status').hidden=true;
  $('schedule-source').textContent='';
  if(!$('schedule-date').checkValidity()){
    $('games').replaceChildren();
    $('games').setAttribute('aria-busy','false');
    setStatus('schedule','Choose a valid game date in 2027.');
    return;
  }
  empty($('games'),'Loading schedule…','');
  $('games').setAttribute('aria-busy','true');
  setStatus('schedule','Loading the MLB schedule…');
  $('previous').disabled=date==='2027-01-01';$('next').disabled=date==='2027-12-31';
  try{
    const data=await get(`/api/schedule?date=${encodeURIComponent(date)}`);
    const recorded=await loadRecordedDate(date);
    if(request!==scheduleRequest)return;
    if(recorded)Object.assign(evidence,recorded);
    schedule=data;renderSchedule();armScheduleExpiry();
    $('schedule-source').textContent=`Schedule: ${data.source} · checked ${new Date(data.retrieved_at).toLocaleString()}. Schedule responses may be cached for up to 15 minutes.`;
    setStatus('schedule',scheduleSummary());
  }catch(error){
    if(request!==scheduleRequest)return;
    schedule=null;empty($('games'),'Schedule unavailable',error.message);$('schedule-source').textContent='';setStatus('schedule',error.message);
  }finally{if(request===scheduleRequest)$('games').setAttribute('aria-busy','false');}
}
function archiveRange(dates,mode){
  const unique=[...new Set(dates)].sort(),months=[...new Set(unique.map(date=>date.slice(0,7)))];
  const options=[new Option('Selected date','date'),new Option('Full available archive','all'),...months.map(month=>new Option(new Intl.DateTimeFormat(undefined,{month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(month+'-15T12:00:00Z')),month))];
  if(rangeMode!==mode){$('archive-range').replaceChildren(...options);$('archive-range').value=mode==='historical'?'date':months.at(-1)??'all';rangeMode=mode;if(requestedRange&&options.some(option=>option.value===requestedRange))$('archive-range').value=requestedRange;requestedRange=null;}
  const input=$(mode==='historical'?'replay-date':'archive-date');
  if(unique.length){input.min=unique[0];input.max=unique.at(-1);if(!input.value||input.value<input.min||input.value>input.max)input.value=mode==='historical'?unique[0]:unique.at(-1);}
}
function archiveFilter(rows){
  const mode=$('archive-mode').value,range=$('archive-range').value,date=$(mode==='historical'?'replay-date':'archive-date').value,team=$('archive-team').value;
  return rows.filter(row=>(range==='all'||(range==='date'?row.official_date===date:row.official_date.startsWith(range)))&&(team==='all'||row.home_team_id===team||row.away_team_id===team)).sort((a,b)=>a.official_date.localeCompare(b.official_date)||a.game_id-b.game_id);
}
function filteredArchiveRows(){return archiveFilter($('archive-mode').value==='historical'?(replay??[]):archiveRows);}
function archiveAnalysis(rows){
  $('archive-export').disabled=!rows.length;
  const target=$('archive-team-summary');target.replaceChildren();
  const completed=rows.filter(row=>Number.isFinite(row.home_win_probability)&&Number.isInteger(row.home_score)&&Number.isInteger(row.away_score)&&row.home_score!==row.away_score&&($('archive-mode').value==='historical'||['correct','incorrect'].includes(row.score_status)));
  target.parentElement.hidden=!completed.length;
  if(!completed.length)return;
  const table=el('table',undefined,'metrics');table.append(el('caption','Expected and actual wins on the same completed games — descriptive, not a new test'));
  const head=el('tr');for(const label of ['Team','Games','Expected wins','Actual wins','Difference'])head.append(el('th',label));table.append(head);
  const totals=new Map();
  for(const row of completed)for(const side of ['home','away']){const id=row[side+'_team_id'],prior=totals.get(id)??{n:0,expected:0,wins:0};prior.n++;prior.expected+=side==='home'?row.home_win_probability:1-row.home_win_probability;prior.wins+=Number(side==='home'?row.home_score>row.away_score:row.away_score>row.home_score);totals.set(id,prior);}
  for(const [id,value] of [...totals].sort((a,b)=>names[a[0]].localeCompare(names[b[0]]))){const row=el('tr');row.append(el('th',names[id]),el('td',String(value.n)),el('td',value.expected.toFixed(1)),el('td',String(value.wins)),el('td',(value.wins-value.expected).toFixed(1)));table.append(row);}
  target.append(table,el('p','All filtered rows contribute, including games on other pages. Each game appears once for each participating team. Small differences may be chance.'));
}
function downloadArchive(){
  const rows=filteredArchiveRows(),historical=$('archive-mode').value==='historical';if(!rows.length)return;
  const columns=['scope','model','game_id','official_date','away_team_id','home_team_id','home_win_probability','away_score','home_score','score_status','issued_at','verified_at','forecast_event_id'];
  const quote=value=>'"'+String(value??'').replaceAll('"','""')+'"';
  const lines=[columns.join(','),...rows.map(row=>columns.map(key=>quote(key==='scope'?historical?'retrospective_2025':'recorded_2027':key==='model'?historical?$('replay-track').value:'preseason':row[key])).join(','))];
  const url=URL.createObjectURL(new Blob([lines.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'})),link=el('a');link.href=url;link.download=`mlb-${historical?'historical':'recorded'}-filtered.csv`;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
function archivePagination(rows){
  const selectedDate=$('archive-range').value==='date';
  $('recorded-controls').hidden=$('archive-mode').value!=='recorded'||!selectedDate;
  $('replay-date').parentElement.hidden=!selectedDate;
  $('archive-clear').hidden=$('archive-range').value==='all'&&$('archive-team').value==='all';
  archivePage=Math.min(archivePage,Math.max(0,Math.ceil(rows.length/pageSize)-1));
  $('archive-page').parentElement.hidden=!rows.length;
  $('archive-previous').hidden=$('archive-next').hidden=rows.length<=pageSize;
  $('archive-previous').disabled=archivePage===0;$('archive-next').disabled=(archivePage+1)*pageSize>=rows.length;
  $('archive-page').textContent=rows.length?`${archivePage*pageSize+1}–${Math.min(rows.length,(archivePage+1)*pageSize)} of ${rows.length} games`:'0 games';
  return rows.slice(archivePage*pageSize,(archivePage+1)*pageSize);
}
function chartFrame(title,description){
  const figure=el('figure',undefined,'chart-panel'),heading=el('h3',title),canvas=svg('svg',{viewBox:'0 0 560 310',role:'img',class:'data-chart'}),id=`chart-${++chartId}`;
  const name=svg('title',{id},title),desc=svg('desc',{id:id+'-description'},description);canvas.setAttribute('aria-labelledby',`${id} ${id}-description`);canvas.append(name,desc);const viewport=el('div',undefined,'chart-viewport');viewport.append(canvas);figure.append(heading,viewport);return {figure,canvas};
}
function chartText(canvas,x,y,text,attributes={}){canvas.append(svg('text',{x,y,...attributes},text));}
function chartAxes(canvas,xLabel,yLabel){
  for(const value of [0,.25,.5,.75,1]){const y=260-value*215;canvas.append(svg('line',{x1:55,x2:530,y1:y,y2:y,class:'chart-grid-line'}));chartText(canvas,52,y+4,`${value*100}%`,{'text-anchor':'end'});}
  chartText(canvas,55,23,yLabel);chartText(canvas,292,301,xLabel,{'text-anchor':'middle'});
}
function probabilityChart(rows,historical){
  const {figure,canvas}=chartFrame(historical?'Historical home win chances':'Recorded home win chances','Each circle is an original home-win probability. Select a circle with click, Enter or Space to focus its game card. Results and exact values are also listed below.');
  canvas.setAttribute('role','group');
  chartAxes(canvas,'Games in date order · this page','Home win chance');
  const targets=[];
  rows.forEach((row,index)=>{
    const probability=row.home_win_probability;if(!Number.isFinite(probability))return;
    const x=rows.length===1?292:65+index*455/(rows.length-1),point=svg('g',{class:'chart-point-control',tabindex:0,role:'button','aria-label':`${names[row.away_team_id]} at ${names[row.home_team_id]}, ${pct(probability)} home win chance`,'data-game-id':row.game_id,'data-probability':probability});
    point.append(svg('circle',{cx:x,cy:260-probability*215,r:22,fill:'transparent'}),svg('circle',{cx:x,cy:260-probability*215,r:5,class:'chart-point'}));
    const select=()=>{const parent=$(historical?'replay-games':'archive-records'),target=parent.querySelector(`[data-game-id="${row.game_id}"]`);target?.focus({preventScroll:true});target?.scrollIntoView({block:'nearest'});};
    targets.push({x,y:260-probability*215,select});point.addEventListener('keydown',event=>{if(['Enter',' '].includes(event.key)){event.preventDefault();select();}});point.append(svg('title',{},`${row.official_date}: ${names[row.away_team_id]} at ${names[row.home_team_id]} · Home ${pct(probability)}`));canvas.append(point);
    if(rows.length<=12||index%4===0)chartText(canvas,x,281,String(archivePage*pageSize+index+1),{'text-anchor':'middle'});
    if(row.home_score!==null&&row.home_score!==undefined&&row.away_score!==null&&row.away_score!==undefined){const homeWon=row.home_score>row.away_score;canvas.append(svg('path',{d:`M${x-4},${homeWon?35:267} h8`,class:'chart-result'}));}
  });
  canvas.addEventListener('click',event=>{const position=canvas.createSVGPoint();position.x=event.clientX;position.y=event.clientY;const local=position.matrixTransform(canvas.getScreenCTM().inverse());const nearest=targets.map(point=>({...point,distance:Math.hypot(point.x-local.x,point.y-local.y)})).sort((a,b)=>a.distance-b.distance)[0];if(nearest?.distance<=22)nearest.select();});
  figure.append(el('p','Circles: saved home-win chance. Amber marks at the top/bottom: home won/lost. Games without a saved estimate have no circle.','chart-note'));return figure;
}
function recordedCard(row){
  const article=el('article',undefined,'game archive-game');article.dataset.gameId=String(row.game_id);article.tabIndex=-1;
  const top=el('div',undefined,'game-top'),status={correct:'Correct',incorrect:'Incorrect',pending:'Awaiting result',excluded:'Not graded',unavailable:'No eligible recorded forecast'};
  top.append(el('span',row.official_date),el('span',`${status[row.score_status]??'Unavailable'}${row.reason?` — ${row.reason.replaceAll('_',' ')}`:''}`,'tag'));article.append(top);
  const hasProbability=Number.isFinite(row.home_win_probability);
  article.append(forecastTable(teamRow(names[row.away_team_id],'Away',hasProbability?pct(1-row.home_win_probability):'—',row.away_team_id,hasProbability&&row.home_win_probability<.5),teamRow(names[row.home_team_id],'Home',hasProbability?pct(row.home_win_probability):'—',row.home_team_id,hasProbability&&row.home_win_probability>.5)));
  if(hasProbability)article.append(probabilityBar(row.home_win_probability));
  if(row.home_score!==null&&row.away_score!==null)article.append(el('p',`Final: ${names[row.away_team_id]} ${row.away_score}, ${names[row.home_team_id]} ${row.home_score}.`,'game-note'));
  if(row.issued_at)article.append(el('p',row.verified_at?'Saved · publication verified':'Saved · publication unverified','source'));
  const details=el('details'),summary=el('summary',`Forecast history: ${row.away_team_id} at ${row.home_team_id}`),body=el('div');details.append(summary,body);
  details.addEventListener('toggle',async()=>{if(!details.open||details.dataset.loaded)return;details.dataset.loaded='true';body.textContent='Loading the original record…';try{const data=await loadRecordedDate(row.official_date);const record=data?.forecast_archive.forecasts.find(record=>record.event_id===row.forecast_event_id);body.replaceChildren(el('p',record?`Model: ${record.model_version}. Original home-win probability: ${pct(record.home_win_probability)}. Scheduled start at issuance: ${new Date(record.scheduled_start).toLocaleString()}.`:'No original preseason record is available in this date file. The archived selection above remains separate from an unrecorded preview.'));const revisions=(data?.forecast_archive.forecasts??[]).filter(item=>item.game_id===row.game_id).sort((a,b)=>Date.parse(a.issued_at)-Date.parse(b.issued_at));
      const list=el('ol');for(const revision of revisions){const proof=(data.publication_membership??[]).find(item=>item.forecast_event_id===revision.event_id);list.append(el('li',`${new Date(revision.issued_at).toLocaleString()}: ${pct(revision.home_win_probability)} home; scheduled ${new Date(revision.scheduled_start).toLocaleString()}. ${proof?'Publicly verified '+new Date(proof.verified_at).toLocaleString():'Publication unverified'}.${revision.event_id===row.forecast_event_id?' Selected for this archive row.':''}`));}body.append(list,el('p','Revisions retained on this recorded date; this is not a complete record of every schedule or price change.'));}catch(error){body.textContent='Original record unavailable. Close and reopen to retry.';delete details.dataset.loaded;}});
  article.append(details);return article;
}
function renderArchive(){
  if($('archive-mode').value==='historical'){renderReplay();return;}
  if(!archiveReady)return;
  const rows=archiveFilter(archiveRows),page=archivePagination(rows),graded=rows.filter(row=>['correct','incorrect'].includes(row.score_status));
  archiveAnalysis(rows);$('archive-chart').parentElement.hidden=!graded.length;$('archive-records').replaceChildren(...page.map(recordedCard));
  $('archive-chart').replaceChildren(...(page.some(row=>Number.isFinite(row.home_win_probability))?[probabilityChart(page,false)]:[]));
  $('archive-summary').textContent=`${rows.length} observed games · ${graded.length} graded${graded.length?` · ${graded.filter(row=>row.score_status==='correct').length} correct`:''}. Selected dates only—not full-season coverage.${graded.length?'':' Performance summaries appear after games are graded.'}`;
  setStatus('replay','Recorded forecasts loaded.');
  if(!page.length)empty($('archive-records'),'No recorded games match','Change the date range or team. Historical evaluation is available in the Archive selector.');
}
async function loadArchive(){
  const historical=$('archive-mode').value==='historical';$('recorded-controls').hidden=historical;$('replay-controls').hidden=!historical;$('archive-records').hidden=historical;$('replay-games').hidden=!historical;
  ++archiveRequest;archiveAnalysis([]);$('archive-page').parentElement.hidden=true;$('archive-previous').hidden=$('archive-next').hidden=true;$('archive-page').textContent='';$('archive-chart').parentElement.hidden=true;
  if(historical){if(replay)archiveRange(replay.map(row=>row.official_date),'historical');await loadReplay();return;}
  setStatus('replay','Loading recorded archive…');
  const request=archiveRequest;archiveReady=false;$('archive-chart').replaceChildren();empty($('archive-records'),'Loading recorded forecasts…','');$('archive-records').setAttribute('aria-busy','true');
  try{
    if(!evidence?.recorded_archive_sha256)throw new Error('The recorded archive is unavailable in this release.');
    const data=recordedArchive??validateRecordedArchive(await get('/api/recorded-archive.json',evidence.recorded_archive_sha256));
    if(request!==archiveRequest)return;
    recordedArchive=data;archiveRows=data.games;archiveReady=true;archiveRange(archiveRows.map(row=>row.official_date),'recorded');renderArchive();
  }catch(error){if(request===archiveRequest){archiveRows=[];setStatus('replay',`Recorded archive unavailable. ${error.message}`);$('archive-summary').textContent='Recorded archive unavailable.';empty($('archive-records'),'Recorded archive unavailable',error.message);}}
  finally{if(request===archiveRequest)$('archive-records').setAttribute('aria-busy','false');}
}
function renderReplay(){
  if(replayLoading||!replay||$('archive-mode').value!=='historical')return;
  const rows=archiveFilter(replay),page=archivePagination(rows);archiveAnalysis(rows);$('archive-chart').parentElement.hidden=!rows.length;
  $('replay-games').replaceChildren(...page.map(row=>card(row,true)));$('archive-chart').replaceChildren(...(page.length?[probabilityChart(page,true)]:[]));
  $('archive-summary').textContent=`${rows.length} evaluated game${rows.length===1?'':'s'} · 2025 retrospective replay. Reconstructed after the season; excluded from the recorded 2027 results.`;
  if(!rows.length)empty($('replay-games'),'No evaluated games match','Choose another date or team within the evaluated season. Postponed, tied or timing-ambiguous games may be excluded.');
}
async function loadReplay(){
  if(replay){renderReplay();setStatus('replay',`${$('replay-track').selectedOptions[0].text} replay loaded.`);return;}
  const request=++replayRequest,track=$('replay-track').value,label=$('replay-track').selectedOptions[0].text;
  replayLoading=true;replay=null;archiveAnalysis([]);$('archive-page').parentElement.hidden=true;$('archive-previous').hidden=$('archive-next').hidden=true;$('archive-page').textContent='';$('archive-chart').parentElement.hidden=true;
  $('replay-games').setAttribute('aria-busy','true');$('replay-date').disabled=true;
  empty($('replay-games'),`Loading ${label} replay…`,'');
  $('archive-chart').replaceChildren();$('archive-summary').textContent=`Loading ${label} replay…`;
  setStatus('replay',`Loading ${label} replay…`);
  try{
    const data=await get(`/api/replay?model=${$('replay-track').value}`);
    if(request!==replayRequest)return;
    if(!evidence)throw new Error('Load valid model evidence before opening its replay.');
    replay=validateReplay(data,track,evidence);replayLoading=false;
    const dates=replay.map(x=>x.official_date).sort();
    $('replay-date').min=dates[0];$('replay-date').max=dates.at(-1);if(!dates.includes($('replay-date').value))$('replay-date').value=dates[0];archiveRange(dates,'historical');renderReplay();
    setStatus('replay',`${label} replay loaded.`);
  }catch(error){
    if(request===replayRequest){replay=null;replayLoading=false;$('archive-summary').textContent='Historical replay unavailable.';empty($('replay-games'),'Replay unavailable',error.message);setStatus('replay',`${label} replay unavailable. ${error.message}`);}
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
    const link=el('a','Download sanitized experimental research evidence');link.href='/api/reset-research.json';const download=el('p');download.append(link);research.append(download);
  }
}
function performanceCharts(preseason){
  const group=el('div',undefined,'chart-grid'),track=evidence.diagnostics?.tracks?.[preseason?'preseason':'daily'];
  if(!track)return group;
  const reliability=chartFrame('Do the probabilities match the results?','2025 held-out reliability. The diagonal represents equal predicted and observed home-win rates. Intervals show independent-binomial Wilson uncertainty; exact values and calendar-block intervals are in the table below.');
  chartAxes(reliability.canvas,'Predicted home win chance','Observed home wins');
  reliability.canvas.append(svg('line',{x1:55,y1:260,x2:530,y2:45,class:'chart-ideal'}));
  for(const value of [0,.25,.5,.75,1])chartText(reliability.canvas,55+value*475,281,`${value*100}%`,{'text-anchor':'middle'});
  for(const bin of track.calibration){
    const x=55+bin.mean_probability*475,y=260-bin.observed_home_win_rate*215;
    reliability.canvas.append(svg('line',{x1:x,x2:x,y1:260-bin.wilson_95[0]*215,y2:260-bin.wilson_95[1]*215,class:'chart-interval'}));
    const point=svg('circle',{cx:x,cy:y,r:6,class:bin.sparse?'chart-point chart-sparse':'chart-point',tabindex:0,'aria-label':`${pct(bin.mean_probability)} predicted, ${pct(bin.observed_home_win_rate)} observed, ${bin.n} games`,'data-mean':bin.mean_probability,'data-observed':bin.observed_home_win_rate,'data-count':bin.n});
    point.append(svg('title',{},`${bin.n} games · Predicted ${pct(bin.mean_probability)}, observed ${pct(bin.observed_home_win_rate)}${bin.sparse?' · sparse band':''}`));reliability.canvas.append(point);
  }
  reliability.figure.append(el('p','Dashed line: ideal agreement. Hollow circles: fewer than 100 games. Whiskers: Wilson 95% intervals; dependence-aware intervals are listed below.','chart-note'));
  group.append(reliability.figure);
  const monthly=chartFrame('How did the model compare each month?','2025 held-out model log loss minus the training-home-frequency baseline. Negative values favor the model; positive values favor the baseline. Months and sample sizes are shown beside each bar.');
  const rows=track.monthly??[],maximum=Math.max(.001,...rows.map(row=>Math.abs(row.log_loss_difference_vs_baseline)));
  monthly.canvas.append(svg('line',{x1:300,x2:300,y1:42,y2:265,class:'chart-zero'}));
  chartText(monthly.canvas,300,23,'Model minus home-team baseline',{'text-anchor':'middle'});
  for(const [index,row] of rows.entries()){
    const y=55+index*29,value=row.log_loss_difference_vs_baseline,width=Math.abs(value)/maximum*100;
    const label=new Intl.DateTimeFormat(undefined,{month:'short',timeZone:'UTC'}).format(new Date(row.month+'-15T12:00:00Z'));
    chartText(monthly.canvas,18,y+12,`${label} · n=${row.n}`);
    const bar=svg('rect',{x:value<0?300-width:300,y,width:Math.max(1,width),height:17,class:value>0?'chart-bar chart-worse':'chart-bar','data-month':row.month,'data-difference':value});bar.append(svg('title',{},`${row.month}: ${value.toFixed(5)} log-loss difference, ${row.n} games`));monthly.canvas.append(bar);
    chartText(monthly.canvas,543,y+12,`${value>0?'+':''}${value.toFixed(4)}`,{'text-anchor':'end'});
  }
  chartText(monthly.canvas,160,285,'Model better',{'text-anchor':'middle'});chartText(monthly.canvas,300,285,'0',{'text-anchor':'middle'});chartText(monthly.canvas,437,285,'Baseline better',{'text-anchor':'middle'});
  const monthlyTable=el('table',undefined,'metrics');monthlyTable.append(el('caption','Monthly probability comparison — exact values'));
  const monthlyHead=el('tr');for(const label of ['Month','Games','Model minus baseline log loss'])monthlyHead.append(el('th',label));monthlyTable.append(monthlyHead);
  for(const row of rows){const line=el('tr');line.append(el('th',row.month),el('td',String(row.n)),el('td',row.log_loss_difference_vs_baseline.toFixed(5)));monthlyTable.append(line);}
  const monthlyDetails=el('details'),monthlyScroll=el('div',undefined,'table-scroll');monthlyScroll.tabIndex=0;monthlyScroll.setAttribute('role','region');monthlyScroll.setAttribute('aria-label','Monthly probability comparison');monthlyScroll.append(monthlyTable);monthlyDetails.append(el('summary','Read monthly chart values'),monthlyScroll);monthly.figure.append(monthlyDetails);
  monthly.figure.append(el('p','Lower log loss means better probability quality. Direction and signed values carry meaning alongside color; historical performance does not guarantee 2027 results.','chart-note'));const more=el('details');more.append(el('summary','Monthly performance'),monthly.figure);group.append(more);return group;
}
function renderEvidence(){
  renderMethod();setStatus('method',`${$('evidence-track').selectedOptions[0].text} · held-out 2025 results.`);
  const root=$('model-results'),preseason=$('evidence-track').value==='preseason',a=preseason?evidence?.preseason_artifact:evidence?.artifact,m=preseason?evidence?.preseason_metrics:evidence?.metrics;
  if(!a||!m){$('freshness').textContent='Model data is not published. Current forecasts remain unavailable.';empty(root,'Model results unavailable','No training results have been published. Refresh data to try again.');return;}
  const baseline=m.baselines?.home_frequency,difference=m.holdout.log_loss-baseline?.log_loss,paired=evidence.diagnostics?.tracks?.[preseason?'preseason':'daily']?.blocks?.['14']?.intervals_95?.log_loss_difference_vs_baseline;
  root.replaceChildren(el('h3',`2025: ${pct(m.holdout.accuracy)} correct across ${m.holdout.n.toLocaleString()} games`));
  root.append(el('p','The baseline gives every home team the same chance, learned from earlier games. Log loss and Brier score measure probability quality; lower is better.'));
  if(baseline)root.append(el('p',`Probability quality was ${difference<0?'better':'worse'} than a constant home-team baseline on this historical test.`));
  if(paired){const interval=el('details');interval.append(el('summary','How certain is the baseline comparison?'),el('p',`Paired 14-day block interval: ${decimal(paired[0])} to ${decimal(paired[1])}. ${paired[0]<=0&&paired[1]>=0?'The interval includes zero, so this comparison does not clearly distinguish the model from the baseline.':paired[1]<0?'This historical interval favors the model.':'This historical interval favors the baseline.'} It does not establish a betting edge or future performance.`));root.append(interval);}
  const explore=el('button','Explore these historical games');explore.addEventListener('click',()=>{$('archive-mode').value='historical';$('replay-track').value=preseason?'preseason':'daily';replay=null;archivePage=0;requestedRange='all';show('replay');});root.append(explore);
  const table=el('table',undefined,'metrics');table.append(el('caption','Probability quality: lower log loss and Brier score are better'));
  const head=el('tr');for(const title of ['Model','Accuracy','Log loss','Brier'])head.append(el('th',title));const thead=el('thead');thead.append(head);table.append(thead);
  const tbody=el('tbody');for(const [name,row] of [['Selected model',m.holdout],...Object.entries(m.baselines??{}).map(([key,value])=>[key==='home_frequency'?'Constant home-team baseline':key==='elo'?'Elo team-rating baseline':key,value])]){const tr=el('tr');tr.append(el('th',name),el('td',pct(row.accuracy)),el('td',decimal(row.log_loss)),el('td',decimal(row.brier)));tbody.append(tr);}table.append(tbody);const scroll=el('div',undefined,'table-scroll');scroll.tabIndex=0;scroll.setAttribute('role','region');scroll.setAttribute('aria-label',table.querySelector('caption')?.textContent??'Research results');scroll.append(table);root.append(scroll,performanceCharts(preseason));
  const provenance=el('details'),dl=el('dl',undefined,'evidence');provenance.append(el('summary','Training dates, model identity and limitations'),dl);
  for(const [label,value] of [['Selected model',m.selected?.name??a.model?.type],['Evaluation fit through',Math.max(...m.split.training)],['Validation seasons',m.split.validation.join(', ')],['Held-out season',m.split.holdout.join(', ')],['Deployment refit through',Math.max(...a.trained_seasons)],[preseason?'2027 preseason input season':'Deployment state cutoff',preseason?a.input_season:a.data_through_date]]){const group=el('div');group.append(el('dt',label),el('dd',String(value??'Unavailable')));dl.append(group);}
  provenance.append(el('p','The held-out results use the saved pre-evaluation fit. The deployment refit includes 2025; these scores are not an independent test of that refit.'));
  if(a.limitations)provenance.append(el('p',a.limitations.join(' ')));root.append(provenance);
  const ci=m.confidence_intervals_95?.accuracy;if(ci)root.append(el('p',`Accuracy 95% interval: ${pct(ci[0])}–${pct(ci[1])}. Date-cluster bootstrap; historical uncertainty, not future certainty.`,'source'));
  renderDiagnostics(root,preseason);
  if(evidence.pitcher_research){
    const research=el('details');research.append(el('summary','New input research: pitchers and bullpen workload'),el('p','Separate chronological development comparisons against the daily model. Actual starters are known retrospectively; 2025 was already inspected. No challenger is promoted. All reported paired intervals include zero.'));
    const table=el('table',undefined,'metrics');table.append(el('caption','Same games within each season; lower log loss is better'));
    const head=el('tr');for(const label of ['Season','Model','Games','Log loss','Difference vs daily','Paired 95% interval'])head.append(el('th',label));table.append(head);
    for(const [year,season] of Object.entries(evidence.pitcher_research.seasons))for(const [name,model] of Object.entries(season.models)){const row=el('tr');row.append(el('td',year),el('th',({daily_baseline:'Daily baseline',starter:'Add starter history',bullpen:'Add relief workload',starter_and_bullpen:'Add both'})[name]),el('td',String(season.evaluated_games)),el('td',decimal(model.scores.log_loss)),el('td',decimal(model.log_loss_difference)),el('td',model.paired_daily_log_loss_95.map(decimal).join(' to ')));table.append(row);}
    const scroll=el('div',undefined,'table-scroll');scroll.tabIndex=0;scroll.setAttribute('role','region');scroll.setAttribute('aria-label',table.querySelector('caption')?.textContent??'Research results');scroll.append(table);research.append(scroll,el('p','Starter history: trailing 365-day strikeouts minus walks per batter faced, shrunk toward a fixed 2015 prior. Workload: relief outs over the prior three calendar dates in retained games. Neither captures injuries, late scratches or actual reliever availability. Run-line and total recommendations remain withheld.'));root.append(research);
  }
}

function renderDiagnostics(parent,preseason){
  const root=el('details');root.append(el('summary','Statistical details and uncertainty'));parent.append(root);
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
  table.append(tbody);const scroll=el('div',undefined,'table-scroll');scroll.tabIndex=0;scroll.setAttribute('role','region');scroll.setAttribute('aria-label',table.querySelector('caption')?.textContent??'Research results');scroll.append(table);root.append(scroll);
  root.append(el('p','Observed-rate intervals use the Wilson independent-binomial approximation. Block gaps are observed minus mean predicted rates, using 14-calendar-day resampling to allow dependence within blocks; resamples with no games in a bin are excluded. Positive gaps mean home-win probabilities were too low. Tables scroll horizontally on small screens.','source'));
  const weaker=(d.monthly??[]).filter(row=>row.log_loss_difference_vs_baseline>0).map(row=>row.month);
  if(weaker.length)root.append(el('p',`The model had worse log loss than the home-frequency baseline in ${weaker.join(', ')}. Aggregate improvement was not consistent in every month.`,'source'));
  for(const days of ['7','14']){
    const b=d.blocks[days],ci=b.intervals_95;
    root.append(el('p',`${days}-day blocks (${b.n_blocks} blocks): model-minus-home-baseline log-loss difference 95% interval ${decimal(ci.log_loss_difference_vs_baseline[0])} to ${decimal(ci.log_loss_difference_vs_baseline[1])}; Brier difference ${decimal(ci.brier_difference_vs_baseline[0])} to ${decimal(ci.brier_difference_vs_baseline[1])}. Negative differences favor the model; this is a descriptive sensitivity check.`, 'source'));
  }
}
async function loadEvidence(){try{evidence=validateEvidence(await get('/api/model'));renderEvidence();renderOperations();try{marketsIndex=validateMarketsIndex(await get('/api/markets.json',evidence.markets_sha256));}catch{marketsIndex=null;}const prior=evidence.preseason_artifact;if(prior?.projection_status==='preseason_prior'&&prior.input_season===2026&&prior.target_season===2027){$('forecast-notice').querySelector('strong').textContent='2027 preseason estimates';$('forecast-notice').querySelector('strong').hidden=true;const summary=evidence.archive_summary??{recorded_dates:[],recorded_games:0,published_forecast_records:0},recordedDates=summary.recorded_dates,recordedGames=summary.recorded_games;$('freshness').textContent=`Recorded coverage: ${recordedGames} games on ${recordedDates.join(', ')||'no captured dates'}. Other eligible future games show unrecorded model previews, excluded from prospective scoring. This archive includes manual selected-date captures; operation status is reported separately. Only records matching the current game, start time and model count as recorded forecasts. ${summary.published_forecast_records} recorded forecast revisions have verified public membership; other records remain pending. Recording time is separate from public publication. Based on 2026 team totals. Not updated for roster changes, starting pitchers, lineups or 2027 game results. Source snapshot retrieved ${prior.source_fetched_at?new Date(prior.source_fetched_at).toLocaleString():'at an unavailable time'}.`;}else{$('forecast-notice').querySelector('strong').hidden=false;$('freshness').textContent=`Daily model data ends ${evidence.artifact?.data_through_date??'at an unknown date'}. Current forecasts are unavailable. Pitchers and roster changes are excluded.`;}const teams=Object.keys(evidence.artifact?.team_state??names).sort((a,b)=>(names[a]??a).localeCompare(names[b]??b));const selectedTeam=$('team').value;$('team').replaceChildren(new Option('All teams','all'),...teams.map(id=>new Option(names[id]??id,id)));if(teams.includes(selectedTeam))$('team').value=selectedTeam;}catch(error){evidence=null;$('operation-status').textContent='Operation status unavailable: model evidence could not be loaded.';$('forecast-notice').querySelector('strong').textContent='Current forecasts unavailable';$('forecast-notice').querySelector('strong').hidden=false;$('freshness').textContent='Model evidence could not be loaded. Refresh data to try again.';$('status').textContent=error.message;empty($('model-results'),'Model evidence unavailable',error.message);}}
function renderReserved(){
  empty($('daily-picks'),'Loading saved selections…','');
  empty($('market-comparison'),'Loading saved prices…','');
}

function marketReason(reason){
  if(reason==='quotes_available')return 'No qualifying selection is available for this market in the saved quotes.';
  if(['local_quota_limit','provider_quota_limit'].includes(reason))return 'The free quote allowance is unavailable. No paid fallback is used.';
  if(['api_key_not_configured','free_plan_not_verified'].includes(reason))return 'Bookmaker quotes have not been configured for collection.';
  if(reason==='snapshot_invalid_or_stale')return 'The saved quotes could not be verified as timely.';
  return 'No matching, timestamped bookmaker snapshot has been saved for this date.';
}
function pickName(pick,game){
  const side=pick.side==='home'?names[game.home_team_id]:pick.side==='away'?names[game.away_team_id]:pick.side==='over'?'Over':'Under';
  return `${side}${pick.line===null||pick.line===undefined?'':` ${pick.line>0&&['home','away'].includes(pick.side)?'+':''}${pick.line}`}`;
}
const comparisonBooks=['DraftKings','FanDuel'];
function americanOdds(price){return price>=2?`+${Math.round((price-1)*100)}`:String(-Math.round(100/(price-1)));}
function signedAmount(value,suffix=''){const rounded=Number(value.toFixed(2));return `${rounded>0?'+':rounded<0?'−':''}${suffix}${Math.abs(rounded).toFixed(2)}`;}
function bookAvailability(comparisons){
  const list=el('ul',undefined,'book-availability');
  for(const book of comparisonBooks){const available=comparisons.some(item=>item.bookmaker===book);list.append(el('li',`${book}: ${available?'saved quotes available':'no verified quote in this snapshot'}`));}
  return list;
}
function renderPicks(data){
  const root=$('daily-picks');root.replaceChildren();
  for(const [key,title] of [['winner','Highest preseason win chance'],...(data.run_model_passed?[['spread','Run-line research pick'],['total','Total-runs research pick']]:[])]){
    const box=el('article',undefined,'market-panel'),pick=key==='winner'||data.run_model_passed?data.picks[key]:null,game=pick?data.games.find(game=>game.game_id===pick.game_id):null;box.append(el('h3',title));
    if(pick&&game){
      if(['home','away'].includes(pick.side))box.append(teamLogo(pick.side==='home'?game.home_team_id:game.away_team_id));
      box.append(el('p',pickName(pick,game),'pick-name'),el('p',`${names[game.away_team_id]} at ${names[game.home_team_id]}`));
      if(key==='winner')box.append(el('p',`${pct(pick.probability)} win chance · preseason model`,'availability'),el('p','Selected by highest model win probability. This is not a price-based value pick.'));
      else box.append(el('p',`${pct(pick.model_win_probability)} win · ${pct(pick.push_probability)} push`,'availability'),el('p',`${pick.bookmaker??game.bookmaker} ${americanOdds(pick.decimal_price)} (decimal ${pick.decimal_price.toFixed(2)}). Model expected net per $100: ${signedAmount(100*pick.expected_return,'$')}. Conditional model–market difference: ${(100*pick.edge).toFixed(1)} percentage points. Experimental selection; no demonstrated betting return.`));
    }else box.append(el('p','No eligible pick','availability'),el('p',key!=='winner'&&!data.run_model_passed?'The run model has not passed its offline checks, so value picks are withheld.':key==='winner'?'No eligible game has a favored team.':marketReason(data.quote_reason)));
    root.append(box);
  }
  if(!data.run_model_passed)root.append(el('p','Run-line and total picks unavailable: model validation has not passed.','source'));
}

function renderPaperStudy(index){
  const root=$('paper-results'),study=index.paper_study;root.replaceChildren(el('h3','Is the model useful against sportsbook prices?'));
  if(!study){root.append(el('p','Prospective paper evidence unavailable in this release.'));return;}
  root.append(el('p',`${study.observed_games} observed games · ${study.selections} paper selections · ${study.passes} passes · ${study.unresolved} unsettled. One virtual unit per first-observed selection; no money wagered.`),el('p','This tracks a fixed research policy, not qualified bets. It does not backfill profitable past selections.'));
  if(study.roi===null)root.append(el('p','Paper return: insufficient settlement evidence. Unresolved games are not losses, wins or refunds.'));
  else root.append(el('p',`Operator-attested paper net: ${signedAmount(study.net_units)} units on ${study.settled_stake_units} settled units; return ${signedAmount(100*study.roi)}%; maximum drawdown ${study.max_drawdown_units.toFixed(2)} units in settlement-review order. ${study.refunds} refunded stakes included in the denominator. This is not independently verified sportsbook return.`));
  root.append(el('p',study.roi_14day_interval_95?`Descriptive paper-return interval: ${signedAmount(100*study.roi_14day_interval_95[0])}% to ${signedAmount(100*study.roi_14day_interval_95[1])}%.`:'Return uncertainty: insufficient calendar coverage for an interval.'));
  for(const key of ['DraftKings','FanDuel','selected']){
    const sample=study.probability_comparisons?.[key],label=key==='selected'?'Selected paper opportunities':key;
    if(!sample){root.append(el('p',`${label}: insufficient matched completed-game evidence for probability scores or calibration.`));continue;}
    const section=el('details');section.append(el('summary',`${label}: ${sample.n} matched completed games`),el('p',`Model minus no-vig sportsbook log loss: ${decimal(sample.scores.log_loss_difference_vs_baseline)}; Brier difference: ${decimal(sample.scores.brier_difference_vs_baseline)}. Negative favors the model. ${key==='selected'?'This selected sample is not an all-games test.':'One home-side probability per game, on the same games for both forecasts.'}`));
    section.append(el('p',sample.paired_log_loss_95?`Paired 14-day interval: ${decimal(sample.paired_log_loss_95[0])} to ${decimal(sample.paired_log_loss_95[1])}.`:'Too few calendar blocks for a paired uncertainty interval.'));
    for(const bin of sample.calibration)section.append(el('p',`${pct(bin.lower)}–${pct(bin.upper)} band: ${bin.n} games; predicted ${pct(bin.mean_probability)}, observed ${pct(bin.observed_home_win_rate)}${bin.sparse?' · sparse':''}. ${bin.block_gap_95?`14-day calibration gap interval: ${(100*bin.block_gap_95[0]).toFixed(1)} to ${(100*bin.block_gap_95[1]).toFixed(1)} percentage points.`:'Insufficient occupied calendar blocks for a calibration-gap interval.'}`));root.append(section);
  }
  const ledger=el('details');ledger.append(el('summary',`Individual paper decisions and passes (${study.decisions?.length??0})`));
  const download=el('a','Download the complete paper report (JSON)');download.href='/api/markets.json';download.download='mlb-paper-report.json';ledger.append(download);
  const list=el('ol');for(const row of (study.decisions??[]).slice(-30).reverse()){
    const item=el('li'),pick=row.selection;item.append(el('p',`${row.official_date}: ${row.away_team_id} at ${row.home_team_id} · ${pick?`${pick.bookmaker} ${pick.side}, decimal ${pick.decimal_price.toFixed(2)}, model ${pct(pick.model_win_probability)}`:'Pass: '+row.reason.replaceAll('_',' ')} · ${row.settlement_status.replaceAll('_',' ')}${row.net_units===null?'':`, ${signedAmount(row.net_units)} units`}.`));
    item.append(el('p',`First recorded ${new Date(row.recorded_at).toLocaleString()}${pick?'; quote updated '+new Date(pick.quote_updated_at).toLocaleString():''}. Decision ID: ${row.selection_id}.`,'source'));list.append(item);
  }
  ledger.append(list,el('p',study.decisions?.length?'Latest 30 decisions shown; download includes all. Snapshot and selection identities are retained. Settlement evidence is operator-attested and privately retained, not independently verified.':'No prospective paper decisions have been recorded.'));root.append(ledger);
  const movement=el('details');movement.append(el('summary','Observed price movement'));
  if(!study.observed_price_movement?.length)movement.append(el('p','No later matched quote observations. We do not label a sampled quote as the closing price.'));
  for(const row of study.observed_price_movement??[])movement.append(el('p',`Game ${row.game_id}, ${row.bookmaker} ${row.side}: decimal ${row.first_decimal.toFixed(2)} at ${new Date(row.first_quote_at).toLocaleString()} → ${row.last_decimal.toFixed(2)} at ${new Date(row.last_quote_at).toLocaleString()}. Observed samples, not verified closing odds.`));root.append(movement);
}
function priceSensitivity(item,game){
  const detail=el('details');detail.append(el('summary','Test price and probability assumptions'));
  const label=`${game.game_id}-${item.bookmaker_key}-${item.side}`,price=el('input'),change=el('input');
  for(const [input,id,title,value,min,max,step] of [[price,'price','Hypothetical decimal odds',item.decimal_price,1.01,1000,.01],[change,'change','Probability adjustment (percentage points)',0,-100,100,.5]]){input.type='number';input.id=`${label}-${id}`;input.value=value;input.min=min;input.max=max;input.step=step;const text=el('label',title);text.htmlFor=input.id;detail.append(text,input);}
  const output=el('p');output.setAttribute('aria-live','polite');detail.append(output);
  const update=()=>{if(!price.checkValidity()||!change.checkValidity()||!price.value||!change.value){output.textContent='Enter valid decimal odds and a probability adjustment.';return;}const p=item.model_win_probability+Number(change.value)/100;if(p<0||p>1){output.textContent='Adjusted probability must remain between 0% and 100%.';return;}output.textContent=`Assumed win chance ${pct(p)}; break-even ${pct(1/Number(price.value))}; expected net per $100 ${signedAmount(100*(p*Number(price.value)-1),'$')}. Break-even decimal price at this assumed chance: ${p>0?(1/p).toFixed(2):'not finite'}. Probability margin above price break-even: ${(100*(p-1/Number(price.value))).toFixed(1)} percentage points. This is a sensitivity scenario, not a calibrated confidence bound or current quote.`;};price.addEventListener('input',update);change.addEventListener('input',update);update();return detail;
}
function renderMarketGames(data,root=$('market-comparison'),contextual=false){
  root.replaceChildren();
  for(const game of data.games){
    const box=el('article',undefined,'game market-game');if(!contextual)box.append(el('h3',`${names[game.away_team_id]} at ${names[game.home_team_id]}`));
    if(!contextual)box.append(teamRow(names[game.away_team_id],'Away · preseason model',pct(1-game.home_win_probability),game.away_team_id,game.home_win_probability<.5),teamRow(names[game.home_team_id],'Home · preseason model',pct(game.home_win_probability),game.home_team_id,game.home_win_probability>.5),probabilityBar(game.home_win_probability));
    const runDetails=el('details');runDetails.append(el('summary','Experimental run projections'),el('p',`Research run projection: ${names[game.away_team_id]} ${game.expected_away_runs.toFixed(2)}, ${names[game.home_team_id]} ${game.expected_home_runs.toFixed(2)}. ${data.run_model_passed?'Experimental model; no demonstrated betting return.':'Offline checks not passed; run-line and total value picks are withheld.'}`,'game-note'));const researchDetails=el('details');researchDetails.append(el('summary','Experimental run-line and total comparisons'),runDetails);
    const comparisons=game.comparisons.map(item=>({...item,bookmaker:item.bookmaker??game.bookmaker,quote_updated_at:item.quote_updated_at??game.quote_updated_at}));
    box.append(bookAvailability(comparisons),el('p','Named bookmakers, not a market consensus. Quotes may have different update times. Best saved price compares only the same side and exact line.','source'));
    for(const [market,title] of [['h2h','Moneyline'],['spreads','Run line · research'],['totals','Total · research']]){
      const items=comparisons.filter(item=>item.market===market).sort((a,b)=>a.side.localeCompare(b.side)||(a.line??0)-(b.line??0)||comparisonBooks.indexOf(a.bookmaker)-comparisonBooks.indexOf(b.bookmaker));
      const missing=comparisonBooks.filter(book=>!items.some(item=>item.bookmaker===book));
      if(missing.length)(market==='h2h'?box:researchDetails).append(el('p',`${title}: no verified quote for ${missing.join(' or ')}.`,'source'));
      if(!items.length)continue;
      const table=el('table',undefined,'metrics comparison-table');table.append(el('caption',title));
      const columns=['Selection','Book / quote updated','American odds','Model win / push','Break-even (no push)','Expected net / $100','Interpretation'],head=el('tr');for(const title of columns){const th=el('th',title);th.scope='col';head.append(th);}const thead=el('thead');thead.append(head);table.append(thead);const body=el('tbody');
      for(const item of items){
        const row=el('tr');row.dataset.bookmaker=item.bookmaker;row.dataset.market=market;row.dataset.side=item.side;row.dataset.line=String(item.line);
        const selection=el('th',pickName(item,game));selection.scope='row';
        const peers=items.filter(other=>other.side===item.side&&other.line===item.line),best=Math.max(...peers.map(other=>other.decimal_price));
        const price=el('td',americanOdds(item.decimal_price));price.append(el('small',`Decimal ${item.decimal_price.toFixed(2)}`));
        if(new Set(peers.map(other=>other.bookmaker)).size>1&&item.decimal_price===best)price.append(el('small',peers.filter(other=>other.decimal_price===best).length>1?'Joint best saved price':'Best saved price','best-price'));
        const book=el('td',item.bookmaker);book.append(el('small',`${new Date(item.quote_updated_at).toLocaleString()} · ${Math.max(0,Math.floor((Date.now()-Date.parse(item.quote_updated_at))/60000))} minutes old. Saved, not a live offer.`));
        const research=market!=='h2h'&&!data.run_model_passed,kind=Math.abs(item.expected_return)<1e-9?'Neutral':item.expected_return>0?'Positive':'Negative';
        const value=el('td','Research only — not a validated betting recommendation','value-research');
        value.append(el('small',`${kind} calculated EV · ${research?'run model checks not passed':'bet-selection policy not validated'}`));if(market==='h2h')value.append(priceSensitivity(item,game));
        const probability=el('td',`${pct(item.model_win_probability)} / ${pct(item.push_probability)}`);probability.append(el('small',`Win if no push: ${pct(item.model_conditional_probability)}`));
        const breakEven=el('td',pct(1/item.decimal_price));breakEven.append(el('small',`Book no-vig: ${pct(item.market_probability)} · model difference: ${item.edge===null?'Unavailable':`${(100*item.edge).toFixed(1)} pp`}`));
        row.append(selection,book,price,probability,breakEven,el('td',signedAmount(100*item.expected_return,'$')),value);for(const [index,cell] of [...row.children].entries())if(index)cell.dataset.label=columns[index];body.append(row);
      }
      table.append(body);const scroll=el('div',undefined,'table-scroll');scroll.tabIndex=0;scroll.setAttribute('role','region');scroll.setAttribute('aria-label',`${title} sportsbook comparison`);scroll.append(table);(market==='h2h'?box:researchDetails).append(scroll);
    }
    box.append(researchDetails);
    if(!comparisons.length)box.append(el('p',marketReason(data.quote_reason),'source'));
    root.append(box);
  }
  if(!data.games.length){empty(root,'No eligible games in this snapshot','Choose another saved date. Missing prices and projections are left unavailable.');root.append(bookAvailability([]));}
}
async function loadMarketView(view){
  const isPicks=view==='picks',input=$(isPicks?'picks-date':'market-date'),root=$(isPicks?'daily-picks':'market-comparison'),source=$(isPicks?'picks-source':'market-source'),request=++marketRequest;
  source.textContent='';root.replaceChildren();root.setAttribute('aria-busy','true');empty(root,'Loading the saved snapshot…','');
  try{
    if(!input.checkValidity())throw new Error('Choose a valid game date in 2027.');
    if(!evidence)throw new Error('Model evidence could not be retrieved. Check your connection and try Refresh.');
    if(!evidence.markets_sha256)throw new Error('Market snapshots are unavailable in this release.');
    const index=marketsIndex??validateMarketsIndex(await get('/api/markets.json',evidence.markets_sha256));
    if(request!==marketRequest)return;marketsIndex=index;renderPaperStudy(index);
    let saved=$(isPicks?'picks-saved-dates':'markets-saved-dates');
    if(!saved){const label=el('label','Available snapshots');saved=el('select');saved.id=isPicks?'picks-saved-dates':'markets-saved-dates';label.htmlFor=saved.id;input.parentElement.append(label,saved);input.hidden=true;input.parentElement.querySelector('label[for="'+input.id+'"]').hidden=true;saved.addEventListener('change',()=>{if(saved.value){input.value=saved.value;input.dispatchEvent(new Event('change',{bubbles:true}));}});}
    saved.replaceChildren(new Option('Choose a saved date',''),...Object.keys(index.days).sort().reverse().map(day=>new Option(day,day)));saved.value=index.days[input.value]?input.value:'';saved.disabled=!Object.keys(index.days).length;input.parentElement.hidden=saved.disabled;
    const entry=index.days[input.value];
    if(!entry){
      const hasDates=Object.keys(index.days).length>0;
      empty(root,hasDates?'No saved snapshot for this date':isPicks?'No saved picks yet':'No saved prices yet',hasDates?'Choose an available snapshot above.':index.reason?marketReason(index.reason):'');
      const action=el('button','Browse games');action.type='button';action.addEventListener('click',()=>show('schedule'));root.append(action);
      source.textContent=index.checked_at?`Last collection check: ${new Date(index.checked_at).toLocaleString()}.`:'No collection check has been recorded.';return true;
    }
    const data=validatePicksDay(await get(`/api/picks-days/${input.value}.json`,entry.sha256));
    if(request!==marketRequest)return;
    if(data.official_date!==input.value)throw new Error('The saved snapshot belongs to another date.');
    const verified=entry.verified_at&&Date.parse(entry.verified_at)>=Date.parse(data.issued_at)&&Date.parse(entry.verified_at)<Date.parse(data.first_start);
    source.textContent=`Saved ${new Date(data.issued_at).toLocaleString()}. ${verified?`Publication before the first game verified ${new Date(entry.verified_at).toLocaleString()}.`:'Pregame publication not yet verified.'} These are archived prices, not current odds. ${Date.now()>=Date.parse(data.first_start)?'The first scheduled start has passed. ':''}Preseason research estimates; no pitcher, lineup or weather adjustment. No demonstrated betting return.`;
    if(isPicks)renderPicks(data);else renderMarketGames(data);return true;
  }catch(error){if(request===marketRequest)empty(root,'Saved snapshot unavailable',error.message);return false;}
  finally{if(request===marketRequest)root.setAttribute('aria-busy','false');}
}
async function show(view,recordHistory=true){
  if(recordHistory)navigationChanged=true;
  for(const id of ['schedule','picks','replay','markets','method','guide']){$(id).hidden=id!==view;$(`tab-${id}`).setAttribute('aria-selected',String(id===view));$(`tab-${id}`).tabIndex=id===view?0:-1;}
  $('mobile-sections').value=view;
  $(`tab-${view}`).scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
  if(recordHistory)saveLocation();
  if(view==='replay')await loadArchive();
  else if(view==='schedule'){if(schedule?.date!==$('schedule-date').value)await loadSchedule();else $('status').textContent=scheduleSummary();}
  else if(['picks','markets'].includes(view)){const loaded=await loadMarketView(view);setStatus(view,loaded?(view==='picks'?'Highest preseason win chance — not a betting recommendation.':'Compare saved bookmaker quotes with model probabilities.'):'Saved market evidence unavailable. Check your connection and try Refresh.');}
  else if(view==='guide')setStatus('guide','How the model works, what it uses and how to read the forecasts.');
  else setStatus('method',`${$('evidence-track').selectedOptions[0].text} · held-out 2025 results.`);
  if(recordHistory)saveLocation(true);
}
$('mobile-sections').addEventListener('change',()=>show($('mobile-sections').value));
$('copy-view-link').addEventListener('click',async()=>{
  try{await navigator.clipboard.writeText(location.href);$('link-status').textContent='Link copied.';}
  catch{$('link-status').textContent='Could not copy. Copy the address from your browser.';}
});
document.addEventListener('visibilitychange',activateSchedule);
window.addEventListener('focus',activateSchedule);
const tabs=[...document.querySelectorAll('[data-view]')];
for(const button of tabs){
  button.addEventListener('click',()=>show(button.dataset.view));
  button.addEventListener('keydown',event=>{
    const visible=tabs.filter(tab=>!tab.hidden),index=visible.indexOf(button);
    const next={ArrowRight:(index+1)%visible.length,ArrowLeft:(index+visible.length-1)%visible.length,Home:0,End:visible.length-1}[event.key];
    if(next===undefined)return;
    event.preventDefault();visible[next].focus();show(visible[next].dataset.view);
  });
}
document.addEventListener('click',event=>{const button=event.target.closest('[data-guide-view]');if(button){show(button.dataset.guideView);$(`tab-${button.dataset.guideView}`).focus({preventScroll:true});}});
$('schedule-date').addEventListener('change',()=>{for(const id of ['picks-date','market-date'])$(id).value=$('schedule-date').value;loadSchedule();});$('team').addEventListener('change',()=>{renderSchedule();setStatus('schedule',scheduleSummary());});
$('replay-date').addEventListener('change',()=>{$('archive-range').value='date';archivePage=0;renderReplay();});
$('archive-date').addEventListener('change',()=>{$('archive-range').value='date';archivePage=0;renderArchive();});
$('archive-mode').addEventListener('change',()=>{rangeMode=null;archivePage=0;++replayRequest;replayLoading=false;loadArchive().then(()=>saveLocation(true));});
for(const [id,view] of [['picks-date','picks'],['market-date','markets']])$(id).addEventListener('change',()=>{for(const target of ['schedule-date','picks-date','market-date'])$(target).value=$(id).value;loadMarketView(view);});
$('archive-clear').addEventListener('click',()=>{$('archive-team').value='all';$('archive-range').value='all';archivePage=0;renderArchive();});
for(const id of ['archive-range','archive-team'])$(id).addEventListener('change',()=>{archivePage=0;renderArchive();});
for(const [id,delta] of [['archive-previous',-1],['archive-next',1]])$(id).addEventListener('click',()=>{archivePage+=delta;renderArchive();const first=$($('archive-mode').value==='historical'?'replay-games':'archive-records').querySelector('.game');first?.focus({preventScroll:true});first?.scrollIntoView({block:'start',behavior:'instant'});});
$('replay-track').addEventListener('change',()=>{replay=null;archivePage=0;loadReplay().then(()=>saveLocation(true));});$('evidence-track').addEventListener('change',renderEvidence);
for(const [id,delta] of [['previous',-1],['next',1]])$(id).addEventListener('click',()=>{if(!$('schedule-date').value||!$('schedule-date').checkValidity()){$('status').textContent='Choose a valid game date in 2027 first.';return;}const date=new Date(`${$('schedule-date').value}T12:00:00Z`);date.setUTCDate(date.getUTCDate()+delta);$('schedule-date').value=date.toISOString().slice(0,10);for(const target of ['picks-date','market-date'])$(target).value=$('schedule-date').value;loadSchedule();});
$('refresh').addEventListener('click',async()=>{
  $('refresh').disabled=true;evidence=null;schedule=null;recordedArchive=null;marketsIndex=null;archiveRows=[];archiveReady=false;++archiveRequest;++marketRequest;
  empty($('games'),'Refreshing data…','Loading model evidence and schedule.');$('games').setAttribute('aria-busy','true');empty($('model-results'),'Refreshing model evidence…','Waiting for the current evidence file.');replay=null;++replayRequest;replayLoading=false;$('replay-date').disabled=true;
  $('archive-chart').replaceChildren();empty($('replay-games'),'Refreshing replay…','Previous model values are cleared during refresh.');empty($('archive-records'),'Refreshing archive…','Checking recorded evidence.');
  for(const [id,source] of [['daily-picks','picks-source'],['market-comparison','market-source']]){empty($(id),'Refreshing saved snapshots…','');$(id).setAttribute('aria-busy','true');$(source).textContent='';}
  await loadEvidence();await loadSchedule();await show(document.querySelector('[data-view][aria-selected="true"]').dataset.view,false);$('refresh').disabled=false;
});
for(const id of ['team','archive-team'])$(id).replaceChildren(new Option('All teams','all'),...Object.keys(names).sort((a,b)=>names[a].localeCompare(names[b])).map(code=>new Option(names[code],code)));
document.addEventListener('change',event=>{if(Object.values(urlControls).includes(event.target.id)||['picks-date','market-date'].includes(event.target.id))saveLocation();});
document.addEventListener('click',event=>{if(['previous','next','archive-previous','archive-next','archive-clear'].includes(event.target.closest('button')?.id))saveLocation();});
window.addEventListener('popstate',async()=>{restoringLocation=true;try{const view=readLocation();renderSchedule();renderEvidence();await show(view,false);}finally{restoringLocation=false;}});
restoringLocation=true;const initialView=readLocation();renderReserved();await loadEvidence();await loadSchedule();await show(navigationChanged?document.querySelector('[data-view][aria-selected="true"]').dataset.view:initialView,false);restoringLocation=false;saveLocation(true);



$('archive-export').addEventListener('click',downloadArchive);

$('archive-top').addEventListener('click',()=>{$('archive-mode').focus({preventScroll:true});$('archive-mode').scrollIntoView({block:'start',behavior:'instant'});});

// Keep the current team filter when changing the order of results.
;(() => {
  const get = (id) => document.getElementById(id);
  const results = get('games');
  const team = get('team');
  if (!results || !team) return;
  document.documentElement.dataset.slate = 'baseball';
  const node = (tag, text, name) => {
    const el = document.createElement(tag);
    if (name) el.className = name;
    if (text) el.textContent = text;
    return el;
  };
  const stamp = node('p', '', 'slate-source');
  stamp.hidden = true;
  get('schedule-heading').after(stamp);
  const actions = document.querySelector('.header-actions');
  const options = node('details', '', 'slate-options');
  options.append(node('summary', 'Options'));
  actions.before(options);
  options.append(actions);
  options.after(get('refresh'));
  const wide = matchMedia('(min-width: 55rem)');
  options.open = wide.matches;
  wide.addEventListener('change', () => {
    options.open = wide.matches;
  });
  const filter = node('button', 'Clear team', 'clear-team');
  filter.type = 'button';
  team.after(filter);
  filter.addEventListener('click', () => {
    team.value = 'all';
    team.focus({ preventScroll: true });
    team.dispatchEvent(new Event('change', { bubbles: true }));
  });
  const mode = node('div', '', 'slate-order');
  const toggle = node('button', 'Widest gaps first');
  toggle.type = 'button';
  toggle.setAttribute('aria-pressed', 'false');
  const note = node('span');
  note.setAttribute('role', 'status');
  const quick = node('button', 'Quick view', 'quick-view');
  quick.type = 'button';
  quick.setAttribute('aria-pressed', 'true');
  quick.setAttribute('aria-controls', 'games');
  const caption = node('span', 'Win chance · Away first');
  mode.append(quick, toggle, note, caption);
  results.before(mode);
  let selected;
  function showQuick(enabled) {
    results.classList.toggle('compact', enabled);
    quick.setAttribute('aria-pressed', String(enabled));
    caption.hidden = !enabled || mode.hidden;
  }
  showQuick(true);
  quick.addEventListener('click', () => {
    const enabled = !results.classList.contains('compact');
    showQuick(enabled);
    if (enabled && selected) {
      const game = [...results.children].find(row => row.dataset.gameId === selected);
      game?.querySelector('.quick-match')?.focus();
      selected = null;
    }
  });
  results.addEventListener('click', event => {
    const game = event.target.closest('.quick-match')?.closest('article');
    if (!game) return;
    selected = game.dataset.gameId;
    showQuick(false);
    game.querySelector('details').open = true;
    game.focus({preventScroll:true});
    game.scrollIntoView({block:'center'});
  });
  const order = new WeakMap();
  let sort = false;
  function probability(row) {
    if (row.dataset.forecastStatus !== 'recorded') return;
    const values = [
      ...row.querySelectorAll(':scope > .forecast-table .probability'),
    ].map((el) => parseFloat(el.textContent));
    if (values.length === 2 && values.every(Number.isFinite))
      return Math.abs(Math.round(values[0] * 10) - Math.round(values[1] * 10));
  }
  function update() {
    observer.disconnect();
    const checked = Date.parse(schedule?.retrieved_at);
    stamp.hidden =
      !Number.isFinite(checked) || !results.querySelector('article');
    if (!stamp.hidden)
      stamp.textContent =
        'Schedule checked · ' +
        new Date(checked).toLocaleString(undefined, {
          month: 'short',
          day: 'numeric',
          hour: 'numeric',
          minute: '2-digit',
          timeZoneName: 'short',
        });
    filter.hidden = !team.value || team.value === 'all';
    const lists = [results];
    let count = 0;
    for (const list of lists) {
      const rows = [...list.querySelectorAll(':scope > article')];
      const items = rows.map((row, i) => {
        if (!order.has(row)) order.set(row, i);
        return { row, gap: probability(row) };
      });
      const gaps = items.filter((g) => Number.isFinite(g.gap));
      if (gaps.length < 2) continue;
      count += gaps.length;
      gaps.sort(
        (a, b) =>
          (sort ? b.gap - a.gap : 0) || order.get(a.row) - order.get(b.row),
      );
      const sorted = sort
        ? [...gaps, ...items.filter((g) => !Number.isFinite(g.gap))]
        : items.sort((a, b) => order.get(a.row) - order.get(b.row));
      if (rows.some((row, i) => row !== sorted[i].row))
        list.append(...sorted.map((g) => g.row));
    }
    mode.hidden = !results.querySelector('article');
    toggle.hidden = count < 2;
    note.hidden = toggle.hidden;
    caption.hidden = mode.hidden || !results.classList.contains('compact');
    note.textContent = sort
      ? 'Saved forecasts by win chance gap · previews last'
      : '';
    toggle.setAttribute('aria-pressed', String(sort));
    observer.observe(results, { childList: true });
  }
  const observer = new MutationObserver(update);
  toggle.addEventListener('click', () => {
    sort = !sort;
    update();
  });
  team.addEventListener('change', () => queueMicrotask(update));
  update();
})();
