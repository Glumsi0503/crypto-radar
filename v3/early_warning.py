"""Experimental pre-breakout features and forward labels, separate from live inputs."""
import statistics as s
def precursor(b):
    if len(b)<65:return None
    if any(y[0]-x[0]!=900000 for x,y in zip(b,b[1:])):return None
    c=[float(x[4]) for x in b]; v=[float(x[5]) for x in b]
    ranges=[(float(x[2])-float(x[3]))/float(x[1]) for x in b]
    base=s.median(ranges[-65:-9])
    if base<=0 or s.median(v[-65:-9])<=0:return None
    compression=s.mean(ranges[-8:])/base
    volume=s.mean(v[-4:])/s.median(v[-65:-9])
    move=c[-1]/c[-9]-1
    trigger=max(float(x[2]) for x in b[-16:])
    invalidation=min(float(x[3]) for x in b[-16:])
    score=30*(compression<.8)+30*(volume>=1.3)+20*(abs(move)<2*base)+20*(c[-1]>=s.mean(c[-8:]))
    return {"score":score,"early_warning":score>=80 and c[-1]<trigger,"trigger":trigger,"invalidation":invalidation,"compression":compression,"volume_ratio":volume,"prior_2h_return":move,"experimental":True}
def forward_labels(b,i):
    """Research only: never use these labels for live scoring."""
    entry=float(b[i+1][1]) if i+1<len(b) else None
    out={}
    for hours in (1,4,12,24,72):
        future=b[i+1:i+1+hours*4]
        if entry is None or len(future)!=hours*4 or any(y[0]-x[0]!=900000 for x,y in zip(b[i:i+1+hours*4],future)):continue
        peak=max(float(x[2]) for x in future)/entry-1
        trough=min(float(x[3]) for x in future)/entry-1
        out[str(hours)]={"peak":peak,"trough":trough,"close_net":float(future[-1][4])/entry-1-.007,"first_hit_minutes":{str(t):next((15*(j+1) for j,x in enumerate(future) if float(x[2])/entry-1>=t),None) for t in (.05,.10,.20)}}
    return out
