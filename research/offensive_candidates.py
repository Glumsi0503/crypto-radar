#!/usr/bin/env python3
"""Isolated E/F candidate discovery. No fills, orders or production mutations."""
import datetime as dt
import json
from pathlib import Path
from statistics import median
from math import isfinite
UTC=dt.timezone.utc

def read(name):
    return json.loads(Path("docs",name+".json").read_text())

def age(stamp,now):
    return (now-dt.datetime.fromisoformat(stamp.replace("Z","+00:00"))).total_seconds()

def fresh_derivative(row,now):
    try:
        return all(0<=age(row[k],now)<=1800 for k in ("funding_timestamp_utc","oi_timestamp_utc"))
    except (KeyError,ValueError,TypeError):
        return False

def scan(report,derivatives,now):
    if not 0<=age(report["generated_at_utc"],now)<=2400:
        return [],"stale_source"
    groups={}
    for row in report.get("sources",[]):
        d=row.get("data",{})
        if row.get("status")!="ok" or not d.get("valid"):continue
        try:
            if not 900<=age(d["candle_start_utc"],now)<=3300:continue
            if not all(isfinite(d[k]) for k in ("change_percent","volume_multiplier","spot_quote_volume_usdt","spot_close_usdt")):continue
            groups.setdefault((row["symbol"],d["candle_start_utc"]),{})[row["venue"]]=d
        except (KeyError,ValueError,TypeError):continue
    result=[]
    ds={}
    if derivatives and 0<=age(derivatives["generated_at_utc"],now)<=1800:
        ds={r["coin"]:r for r in derivatives.get("records",[]) if r.get("status")=="ok"}
    for (sym,t),venues in groups.items():
        valid={v:d for v,d in venues.items() if .3<=d["change_percent"]<=8 and d["volume_multiplier"]>=1.3 and d["spot_quote_volume_usdt"]>=50000 and d["spot_close_usdt"]>0}
        if len(valid)<2:continue
        prices=[d["spot_close_usdt"] for d in valid.values()]
        if max(prices)/min(prices)>1.01:continue
        btc=groups.get(("BTCUSDT",t),{})
        rel=median(d["change_percent"] for d in valid.values())-median(d["change_percent"] for d in btc.values()) if len(btc)>=2 else None
        row={"id":sym+":"+t,"symbol":sym,"candle_start_utc":t,"detected_at_utc":now.isoformat(),"venues":sorted(valid),"reference_usdt":median(prices),"relative_strength_15m_pp":rel,"variants":["E"],"bitvavo_de_verified":False,"status":"WATCHLIST_NO_FILL"}
        der=ds.get(sym[:-4],{})
        if rel is not None and rel>0 and fresh_derivative(der,now) and (der.get("oi_change_4h_percent") or 0)>0 and (der.get("funding_rate_percent") or 0)<0:
            row["variants"].append("F")
            row["derivatives"]=der
        result.append(row)
    return result,"ok"

if __name__=="__main__":
    now=dt.datetime.now(UTC)
    try: derivatives=read("derivatives")
    except (OSError,ValueError): derivatives=None
    rows,status=scan(read("latest"),derivatives,now)
    Path("docs/experimental_candidates.json").write_text(json.dumps({"generated_at_utc":now.isoformat(),"status":status,"research_only":True,"candidates":rows,"no_fills":True},indent=2)+"\n")
