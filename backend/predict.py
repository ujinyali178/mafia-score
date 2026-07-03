#!/usr/bin/env python3
import sys
import json
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mafia_engine import ultimate_xg, deep_mc, fixing_red_flags, DARK

def predict_match(home, away):
    xg = ultimate_xg(home, away, neutral=True)
    flags = fixing_red_flags(xg['home_xg'], xg['away_xg'], home, away)
    mc = deep_mc(xg['home_xg'], xg['away_xg'], home, away, 50000)

    if mc['home_win'] > mc['away_win'] and mc['home_win'] > mc['draw']:
        verdict = f"1 ({home})"
    elif mc['away_win'] > mc['home_win'] and mc['away_win'] > mc['draw']:
        verdict = f"2 ({away})"
    else:
        verdict = "X (Draw)"

    return {
        "home": home,
        "away": away,
        "home_xg": xg['home_xg'],
        "away_xg": xg['away_xg'],
        "total_xg": xg['total_xg'],
        "home_win_pct": mc['home_win'],
        "draw_pct": mc['draw'],
        "away_win_pct": mc['away_win'],
        "fair_odds_1": round(100.0 / mc['home_win'], 2) if mc['home_win'] > 0 else 999,
        "fair_odds_x": round(100.0 / mc['draw'], 2) if mc['draw'] > 0 else 999,
        "fair_odds_2": round(100.0 / mc['away_win'], 2) if mc['away_win'] > 0 else 999,
        "over_25_pct": mc['over_25'],
        "under_25_pct": round(100 - mc['over_25'], 2),
        "btts_yes_pct": mc['btts'],
        "btts_no_pct": round(100 - mc['btts'], 2),
        "over_35_pct": mc['over_35'],
        "avg_total_goals": mc['avg_total'],
        "top_scores": mc['top_cs'][:8],
        "verdict": verdict,
        "top_score": mc['top_cs'][0]['score'],
        "red_flags": flags,
    }

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(json.dumps({"error": "Usage: predict.py <home> <away>"}))
        sys.exit(1)
    
    home = sys.argv[1]
    away = sys.argv[2]
    
    if home not in DARK or away not in DARK:
        missing = []
        if home not in DARK: missing.append(home)
        if away not in DARK: missing.append(away)
        print(json.dumps({"error": f"Team(s) not found: {', '.join(missing)}"}))
        sys.exit(1)
    
    result = predict_match(home, away)
    print(json.dumps(result))
