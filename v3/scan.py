import concurrent.futures as cf
import datetime as dt
import json,time,urllib.request,urllib.parse
from pathlib import Path
from early_warning import precursor
from engine import evaluate
BASE="https://api.gateio.ws/api/v4/spot/"
def get(path,**params):
    req=urllib.request.Request(BASE+path+"?"+urllib.parse.urlencode(params),headers={"Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=20) as r:return json.load(r)
def bars(symbol):
    now=int(time.time()*1000)
    raw=get("candlesticks",currency_pair=symbol,interval="15m",limit=100)
    b=sorted([[int(x[0])*1000,float(x[5]),float(x[3]),float(x[4]),float(x[2]),float(x[1])] for x in raw if int(x[0])*1000+900000<=now and (len(x)<8 or str(x[7]).lower()=="true")])
    if len(b)<65 or now-b[-1][0]-900000>2400000 or any(y[0]-x[0]!=900000 for x,y in zip(b,b[1:])):raise ValueError("missing or stale candles")
    return b
def main():
    report={"generated_at_utc":dt.datetime.now(dt.timezone.utc).isoformat(),"research_only":True,"venue":"Gate","candidates":[],"errors":{}}
    try:
        allowed={x["id"] for x in get("currency_pairs") if x["trade_status"]=="tradable" and x["quote"]=="USDT"}
        universe=sorted((x for x in get("tickers") if x["currency_pair"] in allowed and float(x["quote_volume"])>=1000000),key=lambda x:float(x["quote_volume"]),reverse=True)[:300]
        btc=bars("BTC_USDT"); benchmark=btc[-1][4]/btc[-17][4]-1
        def scan(x):
            symbol=x["currency_pair"]; b=bars(symbol)
            if b[-1][0]!=btc[-1][0]:raise ValueError("unaligned benchmark")
            f=precursor(b); e=evaluate(b,benchmark)
            if f and (f["early_warning"] or any(e[k] for k in ("early","trend","reversal","relative_strength"))):
                return {"symbol":symbol.replace("_",""),"candle_open_ms":b[-1][0],"price":b[-1][4],"precursor":f,"strategies":e,"status":"UNCONFIRMED_RESEARCH"}
        with cf.ThreadPoolExecutor(max_workers=4) as pool:
            futures={pool.submit(scan,x):x["currency_pair"] for x in universe}
            for f in cf.as_completed(futures):
                try:
                    v=f.result()
                    if v:report["candidates"].append(v)
                except Exception as e:report["errors"][futures[f]]=str(e)
        report["universe_size"]=len(universe)
        report["successful_scans"]=len(universe)-len(report["errors"])
        report["candidates"].sort(key=lambda x:x["precursor"]["score"],reverse=True)
        if not report["successful_scans"]:raise RuntimeError("no successful scans")
    except Exception as e:
        report["errors"]["fatal"]=str(e)
        raise
    finally:Path("v3_scan.json").write_text(json.dumps(report,indent=2))
if __name__=="__main__":main()
