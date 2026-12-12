"""Experimental ranking, not a validated entry rule."""
import math

WEIGHTS = {"volume":20, "relative_strength":20, "accumulation":15,
           "reversal":15, "sector_rotation":10, "macro":10, "catalyst":10}
VERSION = "4.1-score-research"

def rank(features):
    # Inputs are normalized evidence strengths in [0,1], not raw returns.
    contributions = {}
    missing = []
    for key, weight in WEIGHTS.items():
        value = features.get(key)
        if isinstance(value, bool) or not isinstance(value, (float,int)) or not math.isfinite(value) or not 0<=value<=1:
            missing.append(key)
            continue
        contributions[key] = weight*value
    score = sum(contributions.values())
    coverage = sum(WEIGHTS[k] for k in contributions)
    core = all(k in contributions for k in ("volume","relative_strength","accumulation"))
    return {"version":VERSION, "score":score, "coverage":coverage,
            "missing":missing, "contributions":contributions,
            "status":"PAPER_RESEARCH_CANDIDATE" if core and score>=50 else "WATCH_ONLY",
            "live_entry":False}

def watcher_feed(records):
    return {"research_only":True,"live_entry":False,
            "candidates":sorted(records,key=lambda r:r["score"],reverse=True)}
