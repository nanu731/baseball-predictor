export const TEAM_IDS = {108:'ANA',109:'ARI',110:'BAL',111:'BOS',112:'CHN',113:'CIN',114:'CLE',115:'COL',116:'DET',117:'HOU',118:'KCA',119:'LAN',120:'WAS',121:'NYN',133:'ATH',134:'PIT',135:'SDN',136:'SEA',137:'SFN',138:'SLN',139:'TBA',140:'TEX',141:'TOR',142:'MIN',143:'PHI',144:'ATL',145:'CHA',146:'MIA',147:'NYA',158:'MIL'};
const headers = {'X-Content-Type-Options':'nosniff','Referrer-Policy':'strict-origin-when-cross-origin','Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",'Permissions-Policy':'camera=(), microphone=(), geolocation=()'};
export function validDate(date) {
  return /^\d{4}-\d{2}-\d{2}$/.test(date) && !Number.isNaN(Date.parse(date)) && new Date(date).toISOString().slice(0,10) === date;
}
export function createHandler({assets,artifact=null,metrics=null,replay=[],preseasonArtifact=null,preseasonMetrics=null,preseasonReplay=[],fetcher=fetch,now=()=>new Date()}) {
  const json=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{...headers,'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'}});
  return async function handle(request) {
    const url=new URL(request.url);
    if(!['GET','HEAD'].includes(request.method)) return json({error:'Use GET to read this site.'},405);
    if(url.pathname==='/api/model') return json({artifact,metrics,preseason_artifact:preseasonArtifact,preseason_metrics:preseasonMetrics});
    if(url.pathname==='/api/replay') return json(url.searchParams.get('model')==='preseason'?preseasonReplay:replay);
    if(url.pathname==='/api/health') return json({status:artifact&&metrics&&replay.length?'research-ready':'awaiting-model',current_forecasts_available:false,data_through_date:artifact?.data_through_date??null});
    if(url.pathname==='/api/schedule') {
      const date=url.searchParams.get('date')??'2027-04-01';
      if(!validDate(date)||!date.startsWith('2027-')) return json({error:'Choose a valid date in 2027.'},400);
      try {
        const upstream=await fetcher(`https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R&date=${date}&hydrate=probablePitcher`,{headers:{Accept:'application/json'},signal:AbortSignal.timeout(10000),cf:{cacheTtl:900,cacheEverything:true}});
        if(!upstream.ok) throw new Error('MLB schedule unavailable');
        const data=await upstream.json();
        if(!Array.isArray(data.dates)) throw new Error('Invalid schedule response');
        const games=data.dates.flatMap(day=>(day.games??[]).map(g=>({id:g.gamePk,date,time:g.status?.startTimeTBD?null:g.gameDate,status:g.status?.detailedState??'Unknown',venue:g.venue?.name??null,home:{id:TEAM_IDS[g.teams?.home?.team?.id]??null,name:g.teams?.home?.team?.name??'Unknown home team',pitcher:g.teams?.home?.probablePitcher?.fullName??null},away:{id:TEAM_IDS[g.teams?.away?.team?.id]??null,name:g.teams?.away?.team?.name??'Unknown away team',pitcher:g.teams?.away?.probablePitcher?.fullName??null},prediction:null,prediction_reason:'Current forecasts unavailable: team state is not current for the 2027 season.'})));
        return json({date,games,retrieved_at:now().toISOString(),source:'MLB Stats API',cache_max_age_seconds:900,current_forecasts_available:false});
      } catch {return json({error:'The MLB schedule could not be loaded. Try Refresh data again.',date,games:null},503);}
    }
    if(url.pathname.startsWith('/api/')) return json({error:'Endpoint not found.'},404);
    const asset=assets[url.pathname];
    if(!asset) return new Response('Page not found',{status:404,headers});
    return new Response(request.method==='HEAD'?null:asset.body,{headers:{...headers,'Content-Type':asset.type,'Cache-Control':'public, max-age=300'}});
  };
}
