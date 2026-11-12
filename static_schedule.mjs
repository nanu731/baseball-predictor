export const TEAM_IDS = {108:'ANA',109:'ARI',110:'BAL',111:'BOS',112:'CHN',113:'CIN',114:'CLE',115:'COL',116:'DET',117:'HOU',118:'KCA',119:'LAN',120:'WAS',121:'NYN',133:'ATH',134:'PIT',135:'SDN',136:'SEA',137:'SFN',138:'SLN',139:'TBA',140:'TEX',141:'TOR',142:'MIN',143:'PHI',144:'ATL',145:'CHA',146:'MIA',147:'NYA',158:'MIL'};

export function validDate(date) {
  return /^\d{4}-\d{2}-\d{2}$/.test(date)&&!Number.isNaN(Date.parse(date))&&new Date(date).toISOString().slice(0,10)===date;
}

function gameState(status) {
  if(!status||typeof status.detailedState!=='string'||!status.detailedState.trim()||!['Preview','Live','Final','Other'].includes(status.abstractGameState)||typeof status.codedGameState!=='string')throw new Error('Invalid game status');
  const code=status.codedGameState;
  if(code==='C')return 'cancelled';
  if(code==='D')return 'postponed';
  if(code==='T'||code==='U')return 'suspended';
  if(status.abstractGameState==='Live')return 'started';
  if(status.abstractGameState==='Final'&&['F','O','Q','R'].includes(code))return 'completed';
  if(status.abstractGameState==='Preview'&&['S','P'].includes(code))return 'upcoming';
  return 'unknown';
}

export function normalizeSchedule(data,date) {
  if(!validDate(date)||!date.startsWith('2027-')||!data||!Array.isArray(data.dates)||!Number.isSafeInteger(data.totalGames)||data.totalGames<0)throw new Error('Invalid schedule response');
  const games=new Map();
  for(const day of data.dates){
    if(!day||day.date!==date||!Array.isArray(day.games))throw new Error('Invalid schedule day');
    if(day.totalGames!==undefined&&(!Number.isSafeInteger(day.totalGames)||day.totalGames<0||day.totalGames!==new Set(day.games.map(game=>game.gamePk)).size))throw new Error('Incomplete schedule day');
    for(const g of day.games){
      if(!g||!Number.isSafeInteger(g.gamePk)||g.gamePk<=0||g.officialDate!==date||String(g.season)!=='2027'||g.gameType!=='R')throw new Error('Invalid game identity');
      const team=side=>{
        if(!side||!Number.isSafeInteger(side.team?.id)||!TEAM_IDS[side.team.id]||typeof side.team.name!=='string'||!side.team.name.trim())throw new Error('Invalid team');
        if(side.probablePitcher?.fullName!==undefined&&typeof side.probablePitcher.fullName!=='string')throw new Error('Invalid pitcher');
        return {id:TEAM_IDS[side.team.id],name:side.team.name,pitcher:side.probablePitcher?.fullName??null};
      };
      const home=team(g.teams?.home),away=team(g.teams?.away);
      if(home.id===away.id)throw new Error('Teams must differ');
      let state=gameState(g.status);
      if(['resumeDate','resumedFrom','resumedFromDate'].some(key=>g[key]))state='suspended';
      if(g.status.startTimeTBD!==undefined&&typeof g.status.startTimeTBD!=='boolean')throw new Error('Invalid start-time indicator');
      if(g.venue?.name!==undefined&&typeof g.venue.name!=='string')throw new Error('Invalid venue');
      if(typeof g.gameDate!=='string'||!/[T].*(?:Z|[+-]\d{2}:\d{2})$/.test(g.gameDate)||!Number.isFinite(Date.parse(g.gameDate))||Math.abs(Date.parse(g.gameDate)-Date.parse(date+'T12:00:00Z'))>36*60*60*1000)throw new Error('Invalid scheduled start');
      const game={id:g.gamePk,date,time:g.status.startTimeTBD?null:g.gameDate,status:g.status.detailedState,state,venue:g.venue?.name??null,home,away};
      if(games.has(game.id)&&JSON.stringify(games.get(game.id))!==JSON.stringify(game))throw new Error('Conflicting duplicate game');
      games.set(game.id,game);
    }
  }
  if(data.totalGames!==games.size)throw new Error('Incomplete schedule response');
  return {date,games:[...games.values()],retrieved_at:new Date().toISOString(),source:'MLB Stats API (direct browser request)'};
}

export async function fetchSchedule(date, fetcher=fetch) {
  if (!validDate(date)||!date.startsWith('2027-')) throw new Error('Choose a valid game date in 2027.');
  try {
    const response=await fetcher(`https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R&date=${date}&hydrate=probablePitcher`,{headers:{Accept:'application/json'},signal:AbortSignal.timeout(20000)});
    if(!response.ok) throw new Error('Schedule request failed');
    const data=await response.json();
    return normalizeSchedule(data,date);
  } catch {throw new Error('The MLB schedule could not be loaded. Try Refresh data again.');}
}
