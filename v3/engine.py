"""V3 experimental research engine; no orders."""
import json, statistics, datetime as dt
from pathlib import Path
UTC=dt.timezone.utc
def evaluate(b, btc=0):
    if len(b)<50:return {}
    c=[float(x[4]) for x in b]; v=[float(x[5]) for x in b]
    r=c[-1]/c[-2]-1
    atr=statistics.mean((float(x[2])-float(x[3]))/float(x[1]) for x in b[-21:-1])
    rv=v[-1]/max(statistics.median(v[-21:-1]),1)
    trend=statistics.mean(c[-20:])>statistics.mean(c[-50:])
    high=max(float(x[2]) for x in b[-21:-1])
    low=min(float(x[3]) for x in b[-21:-1])
    rel=c[-1]/c[-17]-1-btc
    return {"early":rv>=1.3 and r>atr*.5 and c[-1]>high,
            "trend":trend and c[-2]<statistics.mean(c[-7:-1]) and r>0 and rv>=1.2,
            "reversal":c[-2]<=low*1.01 and r>atr*.5 and rv>=1.3,
            "relative_strength":rel>max(.01,atr*2) and trend and r>0,
            "catalyst":None,"atr":atr,"relative_volume":rv}
def replay(b, btc_returns=None):
    results={k:[] for k in ("early","trend","reversal","relative_strength")}
    active={}
    for i in range(50,len(b)-1):
        for k,(entry,stop,target,j) in list(active.items()):
            o,h,l,c=map(float,b[i][1:5])
            exit_price=min(o,stop) if l<=stop else target if h>=target else c if i-j>=96 else None
            if exit_price is not None:
                results[k].append(exit_price/entry-1-.007)
                del active[k]
        f=evaluate(b[i-49:i+1],(btc_returns or {}).get(b[i][0],0))
        for k in results:
            if k not in active and f[k] and (k!="relative_strength" or b[i][0] in (btc_returns or {})):
                entry=float(b[i+1][1]); risk=max(.012,min(.05,2*f["atr"]))
                active[k]=(entry,entry*(1-risk),entry*(1+2*risk),i+1)
    return {k:{"n":len(v),"mean_net":statistics.mean(v) if v else None,"wins":sum(x>0 for x in v)} for k,v in results.items()}
