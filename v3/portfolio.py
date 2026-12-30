"""Paper only. Caller must supply verified, timestamped quotes; no live orders."""
import json, math
from pathlib import Path
STRATEGIES=("early","trend","reversal","relative_strength","catalyst")
COST=.0035
def initial():
    return {k:{"cash_eur":1000.0,"positions":{},"closed":[],"seen":[]} for k in STRATEGIES}
def enter(p,event,quote):
    if event.get("status")!="VERIFIED_ENTRY" or event["id"] in p["seen"]:return False
    if quote["timestamp"]<=event["timestamp"] or quote["timestamp"]-event["timestamp"]>3600:return False
    symbol=event["symbol"]
    if symbol in p["positions"] or len(p["positions"])>=3:return False
    price=float(quote["ask_eur"]); stop=float(event["stop_eur"]); target=float(event["target_eur"])
    if not all(math.isfinite(x) for x in (price,stop,target)) or not 0<stop<price<target:return False
    budget=min(p["cash_eur"],250,10/(1-stop/price+COST*2))
    if budget<=0:return False
    p["cash_eur"]-=budget
    p["positions"][symbol]={"qty":budget/(price*(1+COST)),"cost":budget,"entry":price,"stop":stop,"target":target,"timestamp":quote["timestamp"]}
    p["seen"].append(event["id"])
    return True
def mark(p,symbol,quote):
    x=p["positions"].get(symbol)
    if not x or quote["timestamp"]<=x["timestamp"]:return False
    price=float(quote["bid_eur"])
    if not math.isfinite(price) or price<=0:return False
    if price>x["stop"] and price<x["target"] and quote["timestamp"]-x["timestamp"]<72*3600:return False
    proceeds=x["qty"]*price*(1-COST)
    p["cash_eur"]+=proceeds
    p["closed"].append({**x,"symbol":symbol,"exit":price,"exit_timestamp":quote["timestamp"],"net_eur":proceeds-x["cost"]})
    del p["positions"][symbol]
    return True
if __name__=="__main__":
    path=Path("v3_portfolios.json")
    if not path.exists():path.write_text(json.dumps(initial(),indent=2))
