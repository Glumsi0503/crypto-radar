"""Predeclared research variants; no live orders or automatic winner promotion."""
from itertools import product
VARIANTS = tuple(dict(hold_hours=h,stop=s,target=t) for h,s,t in product(
    (4,24,48,72,120),(.03,.05,.08,.10),(.05,.10,.15,.20)))
COST_PER_SIDE=.0035

def replay(bars, signal_index, variant, delay_bars=1):
    """15m contiguous OHLCV rows, signal on close, entry at subsequent open.
    Returns None for incomplete windows. Stop wins ambiguous intrabar collisions.
    """
    if delay_bars<1 or signal_index<0:
        raise ValueError("invalid signal or delay")
    start=signal_index+delay_bars
    end=start+variant["hold_hours"]*4
    if end>len(bars):
        return None
    window=bars[signal_index:end]
    if any(b[0]-a[0]!=900000 for a,b in zip(window,window[1:])):
        return None
    entry=bars[start][1]
    if entry<=0:
        return None
    stop=entry*(1-variant["stop"])
    target=entry*(1+variant["target"])
    exit_price=bars[end-1][4]
    reason="timeout"
    for row in bars[start:end]:
        if row[1]<=stop or row[3]<=stop:
            exit_price=min(row[1],stop)
            reason="stop"
            break
        if row[2]>=target:
            exit_price=target
            reason="target"
            break
    return {"net_return":exit_price*(1-COST_PER_SIDE)/(entry*(1+COST_PER_SIDE))-1,
            "reason":reason,"entry":entry,"exit":exit_price}

POLICY={"paper_only":True,"delays_bars":[1,4,8],"macro_comparison":["coin_only","point_in_time_macro"],
        "selection":"chronological training and validation only; untouched holdout; compare matched controls",
        "metrics":["net_return","drawdown","profit_factor","trade_count","lead_time","missed_opportunities"]}
