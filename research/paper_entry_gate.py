"""Pure forward-only paper entry proposal. No orders or journal writes."""
from datetime import datetime
from math import isfinite

def stamp(s):
    t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("timezone required")
    return t

def proposal(candidate, quote, now, equity, cash, open_count, seen):
    """Quote must be independently validated upstream, EUR spot only in v1."""
    try:
        if quote["validated"] is not True or quote["currency"] != "EUR":
            return None
        if quote["asset_id"] != candidate["asset_id"]:
            return None
        if quote["venue"] not in candidate["venues"]:
            return None
        trigger = stamp(candidate["detected_at_utc"])
        observed = stamp(quote["observed_at_utc"])
        if not trigger < observed <= now or (now-trigger).total_seconds()>2400 or (now-observed).total_seconds()>60:
            return None
        bid, ask = quote["bid"], quote["ask"]
        if not all(isfinite(x) and x>0 for x in (bid,ask,equity,cash)):
            return None
        if bid>ask or (ask-bid)/((ask+bid)/2)>.006 or not 0<=open_count<3:
            return None
        key = candidate["id"]+":"+candidate["variant"]
        if candidate["variant"] not in ("E","F") or key in seen:
            return None
        entry = ask*1.001
        stop = entry*.97
        # Reserve 0.5% fees and 0.2% slippage roundtrip conservatively.
        nominal = min(equity*.005/.037,cash/1.0035)
        return {"id":key,"status":"PROPOSAL_ONLY","venue":quote["venue"],
                "asset_id":quote["asset_id"],"entry_eur":entry,
                "quantity":nominal/entry,"stop_eur":stop,
                "nominal_eur":nominal,"quote_at":observed.isoformat(),
                "risk_budget_eur":equity*.005}
    except (KeyError,ValueError,TypeError,OverflowError):
        return None
