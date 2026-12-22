"""Download public Binance monthly archives and replay separate calendar cohorts."""
import csv, io, zipfile, urllib.request, json, datetime as dt
from pathlib import Path
from engine import replay
from early_warning import precursor, forward_labels

def precursor_audit(b):
    # Fixed hourly sampling; forward labels are outcomes, never signal inputs.
    result={k:{str(h):{'n':0,'hits_5':0,'hits_10':0,'hits_20':0,'sum_close_net':0.0} for h in (1,4,12,24,72)} for k in ('warning','control')}
    for i in range(64,len(b)-288,4):
        f=precursor(b[i-64:i+1])
        if f is None:continue
        cohort='warning' if f['early_warning'] else 'control'
        for h,x in forward_labels(b,i).items():
            a=result[cohort][h]; a['n']+=1; a['sum_close_net']+=x['close_net']
            for t in (5,10,20):a['hits_'+str(t)]+=int(x['peak']>=t/100)
    return result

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
    report={"research_only":True,"fee_slippage_roundtrip":.007,"requested_start":"2017-01-01","end_policy":"Completed monthly archives only; missing months and pre-listing periods are not simulated","precursor_limitations":"Hourly overlapping observations; fixed thresholds; control is non-warning observations, not matched; no executable fills or portfolio return; separate annual cohorts.","results":[]}
    for year in range(2017,dt.date.today().year+1):
        btc=load("BTCUSDT",year)
        br={btc[i][0]:btc[i][4]/btc[i-16][4]-1 for i in range(16,len(btc)) if btc[i][0]-btc[i-16][0]==14400000}
        for s in ("BTCUSDT","ETHUSDT","SOLUSDT","LINKUSDT","AVAXUSDT","UNIUSDT","NEARUSDT","SUIUSDT"):
            b=btc if s=="BTCUSDT" else load(s,year)
            report["results"].append({"symbol":s,"year":year,"bars":len(b),"first_bar_utc":dt.datetime.fromtimestamp(b[0][0]/1000,dt.timezone.utc).isoformat() if b else None,"last_bar_utc":dt.datetime.fromtimestamp(b[-1][0]/1000,dt.timezone.utc).isoformat() if b else None,"segments":[replay(x,br) for x in segments(b) if len(x)>51],"precursor_audit":[precursor_audit(x) for x in segments(b) if len(x)>352]})
    Path("v3_backtest.json").write_text(json.dumps(report,indent=2))
if __name__=="__main__":main()
