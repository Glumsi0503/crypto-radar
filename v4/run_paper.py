"""Independent public Kraken EUR spot research runner; no credentials or orders."""
import json, time, urllib.request
from pathlib import Path
from engine import evaluate
from paper import load, save, queue, advance, STRATEGIES

ROOT=Path("v4/state")
def api(method, query=""):
    url="https://api.kraken.com/0/public/"+method+"?"+query
    with urllib.request.urlopen(url,timeout=20) as response:
        data=json.load(response)
    if data["error"]:
        raise ValueError(str(data["error"]))
    return data["result"]

def candles(pair, now):
    result=api("OHLC","pair="+pair+"&interval=15")
    rows=next(v for k,v in result.items() if k!="last")
    return [[int(r[0])*1000,float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[6])*float(r[5])]
            for r in rows if int(r[0])*1000+900000<=now]

def main():
    now=int(time.time()*1000)
    state=load(ROOT/"portfolio.json")
    report={"timestamp_ms":now,"paper_only":True,"candidates":[],"errors":[],"markets":0}
    btc=candles("XBTEUR",now)
    pairs=api("AssetPairs")
    universe=sorted({v["altname"] for v in pairs.values() if v.get("wsname","").endswith("/EUR") and v.get("status")=="online"})
    tracked={s for a in state.values() for s in a["open"]}|{e["symbol"] for a in state.values() for e in a["pending"].values()}
    # Rotate coverage, always revisit held and pending positions.
    offset=(now//3600000*40)%max(1,len(universe))
    selected=sorted(tracked|set((universe+universe)[offset:offset+40]))
    for symbol in selected:
        try:
            bars=candles(symbol,now)
            if not bars or now-bars[-1][0]-900000>2400000:
                raise ValueError("stale or empty candles")
            quote={"symbol":symbol,"source":"Kraken EUR OHLC","timestamp_ms":bars[-1][0]+900000,"price_eur":bars[-1][4]}
            for a in state.values():
                advance(a,quote)
            result=evaluate(bars,btc,now)
            report["markets"]+=1
            for strategy in result.get("signals",[]):
                event=dict(quote,id=f"{strategy}:{symbol}:{quote['timestamp_ms']}",status="PAPER_RESEARCH_CANDIDATE",strategy=strategy)
                if queue(state[strategy],event):
                    report["candidates"].append(event)
        except Exception as exc:
            report["errors"].append({"symbol":symbol,"error":str(exc)})
        time.sleep(1)
    save(ROOT/"portfolio.json",state)
    save(ROOT/"latest.json",report)
    print(json.dumps(report))
    if not report["markets"]:
        raise RuntimeError("No usable market data")

if __name__=="__main__":
    main()
