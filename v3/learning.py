import json
from pathlib import Path
def review(report):
    cohorts=report.get("research_audit",{}).get("strategy_cohorts",{})
    return {"research_only":True,"automatic_promotion":False,"cohorts":{k:{h:{"n":v.get("n",0),"mean_net":v.get("mean_net"),"wins":v.get("wins"),"review_ready":False} for h,v in c.items()} for k,c in cohorts.items()},"limitations":["Overlapping observations, missing checkpoints and no slippage; independent validation required."]}
if __name__=="__main__":
    p=Path("docs/observed_outcomes.json")
    Path("v3_learning.json").write_text(json.dumps(review(json.loads(p.read_text())),indent=2))
