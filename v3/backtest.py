"""Download public Binance monthly archives and replay separate calendar cohorts."""
import csv, io, zipfile, urllib.request, json, datetime as dt
from pathlib import Path
from engine import replay
def load(symbol,year):
    bars=[]
    for month in range(1,13):
        if (year,month)>=(dt.date.today().year,dt.date.today().month):break
        name=f"{symbol}-15m-{year}-{month:02}"
        url=f"https://data.binance.vision/data/spot/monthly/klines/{symbol}/15m/{name}.zip"
        try:
            with urllib.request.urlopen(url,timeout=30) as response:
                z=zipfile.ZipFile(io.BytesIO(response.read()))
                for row in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
                    if not row[0].isdigit():continue
                    t=int(row[0]); t=t//1000 if t>10**14 else t
                    bars.append([t,*map(float,row[1:5]),float(row[7])])
        except Exception as e:
            print(symbol,year,month,type(e).__name__,flush=True)
    return sorted({b[0]:b for b in bars}.values())
def segments(b):
    out=[]
    for x in b:
        if not out or x[0]-out[-1][-1][0]!=900000:out.append([])
        out[-1].append(x)
    return out
def main():
    report={"research_only":True,"fee_slippage_roundtrip":.007,"requested_start":"2017-01-01","end_policy":"Completed monthly archives only; missing months and pre-listing periods are not simulated","results":[]}
    for year in range(2017,dt.date.today().year+1):
        btc=load("BTCUSDT",year)
        br={btc[i][0]:btc[i][4]/btc[i-16][4]-1 for i in range(16,len(btc)) if btc[i][0]-btc[i-16][0]==14400000}
        for s in ("BTCUSDT","ETHUSDT","SOLUSDT","LINKUSDT","AVAXUSDT","UNIUSDT","NEARUSDT","SUIUSDT"):
            b=btc if s=="BTCUSDT" else load(s,year)
            report["results"].append({"symbol":s,"year":year,"bars":len(b),"first_bar_utc":dt.datetime.fromtimestamp(b[0][0]/1000,dt.timezone.utc).isoformat() if b else None,"last_bar_utc":dt.datetime.fromtimestamp(b[-1][0]/1000,dt.timezone.utc).isoformat() if b else None,"segments":[replay(x,br) for x in segments(b) if len(x)>51]})
    Path("v3_backtest.json").write_text(json.dumps(report,indent=2))
if __name__=="__main__":main()
