"""Paper research only; no order endpoints."""
import math

def validate_quote(q, trigger_ms, now_ms, symbol, max_age_ms=30000):
    if q.get("symbol") != symbol or q.get("currency") != "EUR" or not q.get("venue"):
        return False
    try:
        t, bid, ask = q["timestamp_ms"], float(q["bid"]), float(q["ask"])
        return (trigger_ms < t <= now_ms and now_ms-t <= max_age_ms
                and math.isfinite(bid) and math.isfinite(ask) and 0 < bid <= ask
                and q.get("kind") == "observed_bid_ask")
    except (KeyError, TypeError, ValueError):
        return False

def budget(equity, cash, stop=.03, costs=.007, risk=.005):
    if not all(math.isfinite(x) for x in (equity,cash,stop,costs,risk)):
        raise ValueError("nonfinite input")
    if min(equity,cash,stop,costs,risk)<0 or stop+costs<=0 or risk>.005:
        raise ValueError("invalid risk inputs")
    return min(cash, equity*risk/(stop+costs))
