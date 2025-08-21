import streamlit as st
import numpy as np
from fetch_stats import get_team_stats

def implied_prob(odds: float) -> float:
    if odds > 0:
        return 100 / (odds + 100)
    else:
        return abs(odds) / (abs(odds) + 100)

def pct(x: float) -> str:
    return f"{x*100:.2f}%"

def tier(ev: float) -> str:
    if ev > 0.15: return "Elite"
    if ev > 0.08: return "Strong"
    if ev > 0.03: return "Moderate"
    return "Risky"

st.title("⚽ Soccer EV App with Autofetch")

match_date = st.date_input("Pick Match Date")
league = st.text_input("League", "")
home_team = st.text_input("Home Team", "")
away_team = st.text_input("Away Team", "")

if st.button("⚡ Fetch Stats"):
    home_stats = get_team_stats(home_team)
    away_stats = get_team_stats(away_team)
    st.session_state["home"] = home_stats
    st.session_state["away"] = away_stats
    st.success(f"Fetched {home_team} & {away_team} stats!")

o15_odds = st.number_input("Over 1.5 Odds (e.g., -190)", value=-110)
o25_odds = st.number_input("Over 2.5 Odds (e.g., +150)", value=150)
btts_odds = st.number_input("BTTS Odds (e.g., +130)", value=130)

if st.button("Compute"):
    home = st.session_state.get("home", {"xG":1.2,"xGA":1.0})
    away = st.session_state.get("away", {"xG":1.0,"xGA":1.2})

    lam_home = home["xG"]
    lam_away = away["xG"]
    lam_total = lam_home + lam_away

    true_o15 = 1 - np.exp(-lam_total) * (1 + lam_total)
    true_o25 = 1 - np.exp(-lam_total) * (1 + lam_total + (lam_total**2)/2)
    true_btts = (1 - np.exp(-lam_home)) * (1 - np.exp(-lam_away))

    imp_o15 = implied_prob(o15_odds)
    imp_o25 = implied_prob(o25_odds)
    imp_btts = implied_prob(btts_odds)

    ev_o15 = true_o15 - imp_o15
    ev_o25 = true_o25 - imp_o25
    ev_btts = true_btts - imp_btts

    st.subheader(f"Results for {home_team} vs {away_team}")
    st.write(f"Over 1.5: True {pct(true_o15)}, Implied {pct(imp_o15)}, EV {pct(ev_o15)} → Tier: {tier(ev_o15)}")
    st.write(f"Over 2.5: True {pct(true_o25)}, Implied {pct(imp_o25)}, EV {pct(ev_o25)} → Tier: {tier(ev_o25)}")
    st.write(f"BTTS: True {pct(true_btts)}, Implied {pct(imp_btts)}, EV {pct(ev_btts)} → Tier: {tier(ev_btts)}")
