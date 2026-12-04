import concurrent.futures as cf
import datetime as dt
import json, time, urllib.request, urllib.parse
from pathlib import Path
from early_warning import precursor
from engine import evaluate
BASE="https://api.binance.com/api/v3/"
def get(path,**params):
    with urllib.request.urlopen(BASE+path+"?"+urllib.parse.urlencode(params),timeout=15) as r:
        return json.load(r)
def bars(symbol):
    now=int(time.time()*1000)
    raw=get("klines",symbol=symbol,interval="15m",limit=100)
    b=[[int(x[0]),*map(float,x[1:5]),float(x[7])] for x in raw if int(x[6])<now]
    if len(b)<65 or now-b[-1][0]-900000>2400000 or any(y[0]-x[0]!=900000 for x,y in zip(b,b[1:])):raise ValueError("missing or stale candles")
    return b
def main():
    report={"generated_at_utc":dt.datetime.now(dt.timezone.utc).isoformat(),"research_only":True,"venue":"Binance","candidates":[],"errors":{}}
    info=get("exchangeInfo")
    allowed={x["symbol"] for x in info["symbols"] if x["status"]=="TRADING" and x["quoteAsset"]=="USDT" and x.get("isSpotTradingAllowed") and not x["baseAsset"].endswith(("UP","DOWN","BULL","BEAR"))}
    universe=sorted((x for x in get("ticker/24hr") if x["symbol"] in allowed and float(x["quoteVolume"])>=1000000),key=lambda x:float(x["quoteVolume"]),reverse=True)[:300]
    btc=bars("BTCUSDT"); benchmark=btc[-1][4]/btc[-17][4]-1
    def scan(x):
        symbol=x["symbol"]
        b=bars(symbol)
        if b[-1][0]!=btc[-1][0]:raise ValueError("unaligned benchmark")
        f=precursor(b); e=evaluate(b,benchmark)
        if f and (f["early_warning"] or any(e[k] for k in ("early","trend","reversal","relative_strength"))):
            return {"symbol":symbol,"candle_open_ms":b[-1][0],"price":b[-1][4],"precursor":f,"strategies":e,"status":"UNCONFIRMED_RESEARCH"}
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        futures={pool.submit(scan,x):x["symbol"] for x in universe}
        for f in cf.as_completed(futures):
            try:
                v=f.result()
                if v:report["candidates"].append(v)
            except Exception as e:report["errors"][futures[f]]=str(e)
    report["universe_size"]=len(universe)
    report["successful_scans"]=len(universe)-len(report["errors"])
    report["candidates"].sort(key=lambda x:x["precursor"]["score"],reverse=True)
    Path("v3_scan.json").write_text(json.dumps(report,indent=2))
    if not report["successful_scans"]:raise RuntimeError("no successful scans")
if __name__=="__main__":main()
