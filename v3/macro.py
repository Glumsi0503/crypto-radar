"""Experimental daily macro context. No trading gate or calibrated score."""
import csv, io, json, math, statistics, urllib.request, datetime as dt
from pathlib import Path
SERIES={"oil_wti":"DCOILWTICO","oil_brent":"DCOILBRENTEU","usd":"DTWEXBGS","nasdaq":"NASDAQ100","vix":"VIXCLS","yield10":"DGS10","btc":"CBBTCUSD"}
def fetch_fred(series):
    url="https://fred.stlouisfed.org/graph/fredgraph.csv?id="+series
    with urllib.request.urlopen(url,timeout=30) as r:
        rows=csv.reader(io.StringIO(r.read().decode()))
        next(rows)
        return {d:float(v) for d,v in rows if v not in ("",".") and math.isfinite(float(v))}
def fetch_gold():
    with urllib.request.urlopen("https://stooq.com/q/d/l/?s=xauusd&i=d",timeout=30) as r:
        rows=csv.DictReader(io.StringIO(r.read().decode()))
        return {x["Date"]:float(x["Close"]) for x in rows if float(x["Close"])>0}
def changes(data, rate=False):
    dates=sorted(data)
    return {b:(data[b]-data[a] if rate else math.log(data[b]/data[a])) for a,b in zip(dates,dates[1:]) if (dt.date.fromisoformat(b)-dt.date.fromisoformat(a)).days==1 and (rate or min(data[a],data[b])>0)}
def correlations(a,b):
    result={}
    for lag in (0,1,2,3):
        pairs=[(v,b[t]) for d,v in a.items() if (t:=(dt.date.fromisoformat(d)+dt.timedelta(days=lag)).isoformat()) in b]
        for window in (7,30,90):
            p=pairs[-window:]
            try: value=statistics.correlation(*zip(*p)) if len(p)>=max(5,window//2) else None
            except statistics.StatisticsError:value=None
            result[f"lag{lag}_last{window}_pairs"]={"n":len(p),"correlation":value}
    return result
def main():
    data={}; errors={}
    for k,s in SERIES.items():
        try:data[k]=fetch_fred(s)
        except Exception as e:errors[k]=str(e)
    try:data["gold"]=fetch_gold()
    except Exception as e:errors["gold"]=str(e)
    returns={k:changes(v,k=="yield10") for k,v in data.items()}
    report={"generated_at_utc":dt.datetime.now(dt.timezone.utc).isoformat(),"research_only":True,"score":None,"frequency":"daily","limitations":"Observation dates are not publication timestamps. No intraday or executable signals. Weekend gaps excluded. Correlations descriptive only.","errors":errors,"latest":{k:{"date":max(v),"value":v[max(v)]} for k,v in data.items() if v},"correlations":{k:correlations(v,returns["btc"]) for k,v in returns.items() if k!="btc" and "btc" in returns}}
    Path("macro_research.json").write_text(json.dumps(report,indent=2,allow_nan=False))
if __name__=="__main__":main()
