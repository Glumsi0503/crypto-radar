"""Paper only. Quotes must be independently sourced by caller; no orders."""
import json, math, os
from pathlib import Path
STRATEGIES=("early","momentum","reversal")
FEE=.0035

def load(path):
    p=Path(path)
    if p.exists():
        return json.loads(p.read_text())
    return {s:{"cash":1000.0,"pending":{},"open":{},"closed":[],"seen":[]} for s in STRATEGIES}

def save(path, state):
    p=Path(path)
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(".tmp")
    tmp.write_text(json.dumps(state,indent=2,allow_nan=False))
    os.replace(tmp,p)

def queue(account,event):
    key=event["id"]
    if key in account["seen"] or event["status"]!="PAPER_RESEARCH_CANDIDATE":
        return False
    if not event.get("source") or not event.get("symbol"):
        return False
    account["pending"][key]=event
    account["seen"].append(key)
    return True

def advance(account,quote):
    if not quote.get("source") or not quote.get("symbol"):
        return
    t=quote["timestamp_ms"]
    price=float(quote["price_eur"])
    if not math.isfinite(price) or price<=0:
        return
    symbol=quote["symbol"]
    pos=account["open"].get(symbol)
    if pos and t>pos["timestamp_ms"]:
        if price<=pos["entry"]*.95 or price>=pos["entry"]*1.10 or t-pos["timestamp_ms"]>=72*3600000:
            proceeds=pos["qty"]*price*(1-FEE)
            account["cash"]+=proceeds
            account["closed"].append(dict(pos,exit=price,exit_ms=t,net=proceeds-pos["cost"],exit_source=quote["source"]))
            del account["open"][symbol]
    for key,event in list(account["pending"].items()):
        if event["symbol"]!=symbol:
            continue
        delay=t-event["timestamp_ms"]
        if delay>3600000:
            account.setdefault("expired",[]).append(dict(event, expiry_observed_ms=t, expiry_reason="NO_VERIFIED_QUOTE_WITHIN_60M"))
            del account["pending"][key]
            continue
        if delay<900000 or symbol in account["open"]:
            continue
        budget=100.0
        if account["cash"]<budget or len(account["open"])>=5:
            continue
        account["cash"]-=budget
        account["open"][symbol]={"id":key,"symbol":symbol,"entry":price,"cost":budget,
            "qty":budget/(price*(1+FEE)),"timestamp_ms":t,"source":quote["source"]}
        del account["pending"][key]
