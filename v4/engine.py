"""V4 research signals only; no orders or live recommendations."""
import math
from statistics import median

VERSION = "4.0.0-research"
STRATEGIES = ("early", "momentum", "reversal")

def evaluate(bars, btc, now_ms):
    # Rows: UTC open milliseconds, open, high, low, close, quote volume.
    def valid(rows):
        return (len(rows)>=65 and all(len(r)==6 and all(math.isfinite(x) for x in r)
                and min(r[1:5])>0 and r[2]>=max(r[1],r[4]) and r[3]<=min(r[1],r[4])
                and r[5]>=0 for r in rows)
                and all(b[0]-a[0]==900000 for a,b in zip(rows,rows[1:]))
                and 0<=now_ms-rows[-1][0]-900000<=2400000)
    if not valid(bars) or not valid(btc) or bars[-1][0]!=btc[-1][0]:
        return {"status":"INVALID_OR_STALE","signals":[]}
    b=bars[-65:]
    p=b[-1][4]
    vol=median(r[5] for r in b[-33:-1])
    if vol<=0:
        return {"status":"INSUFFICIENT_VOLUME","signals":[]}
    ratio=b[-1][5]/vol
    ret=p/b[-17][4]-1
    relative=ret-(btc[-1][4]/btc[-17][4]-1)
    ceiling=max(r[2] for r in b[-17:-1])
    recent_range=(max(r[2] for r in b[-9:-1])-min(r[3] for r in b[-9:-1]))/p
    prior_range=(max(r[2] for r in b[-17:-9])-min(r[3] for r in b[-17:-9]))/p
    signals=[]
    if ratio>=1.4 and relative>=.005 and recent_range<prior_range and .98*ceiling<=p<ceiling:
        signals.append("early")
    if ratio>=1.5 and p>ceiling and relative>0:
        signals.append("momentum")
    if b[-5][4]/b[-17][4]-1<=-.04 and p>b[-2][2] and ratio>=1.3:
        signals.append("reversal")
    return {"status":"PAPER_RESEARCH_ONLY","version":VERSION,"signals":signals,
            "observed_candle_close_ms":b[-1][0]+900000,"relative_strength":relative,
            "volume_ratio":ratio,"reference_price":p}
