const TEAM_IDS = {108:'ANA',109:'ARI',110:'BAL',111:'BOS',112:'CHN',113:'CIN',114:'CLE',115:'COL',116:'DET',117:'HOU',118:'KCA',119:'LAN',120:'WAS',121:'NYN',133:'ATH',134:'PIT',135:'SDN',136:'SEA',137:'SFN',138:'SLN',139:'TBA',140:'TEX',141:'TOR',142:'MIN',143:'PHI',144:'ATL',145:'CHA',146:'MIA',147:'NYA',158:'MIL'};

export async function fetchSchedule(date, fetcher=fetch) {
  if (!/^2027-\d{2}-\d{2}$/.test(date) || Number.isNaN(Date.parse(date)) || new Date(date).toISOString().slice(0,10)!==date) throw new Error('Choose a valid game date in 2027.');
  try {
    const response=await fetcher(`https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R&date=${date}&hydrate=probablePitcher`,{headers:{Accept:'application/json'},signal:AbortSignal.timeout(20000)});
    if(!response.ok) throw new Error('Schedule request failed');
    const data=await response.json();
    if(!Array.isArray(data.dates)) throw new Error('Invalid schedule response');
    const team=(side,label)=>({id:TEAM_IDS[side?.team?.id]??null,name:side?.team?.name??`Unknown ${label} team`,pitcher:side?.probablePitcher?.fullName??null});
    const games=data.dates.flatMap(day=>(day.games??[]).map(g=>({id:g.gamePk,date,time:g.status?.startTimeTBD?null:g.gameDate,status:g.status?.detailedState??'Unknown',venue:g.venue?.name??null,home:team(g.teams?.home,'home'),away:team(g.teams?.away,'away')})));
    return {date,games,retrieved_at:new Date().toISOString(),source:'MLB Stats API (direct browser request)'};
  } catch {throw new Error('The MLB schedule could not be loaded. Try Refresh data again.');}
}
