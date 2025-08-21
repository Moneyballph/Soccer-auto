import asyncio
from understat import Understat
import aiohttp

async def fetch_team_xg(team_name: str):
    async with aiohttp.ClientSession() as session:
        understat = Understat(session)
        teams = await understat.get_teams("epl")
        for t in teams:
            if team_name.lower() in t["title"].lower():
                return {"xG": float(t["xG"]["season"]), "xGA": float(t["xGA"]["season"])}
        return {"xG":1.2,"xGA":1.0}

def get_team_stats(team_name: str):
    try:
        return asyncio.run(fetch_team_xg(team_name))
    except Exception:
        return {"xG":1.2,"xGA":1.0}
