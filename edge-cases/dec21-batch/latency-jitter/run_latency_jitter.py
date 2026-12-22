import json, random, statistics, hashlib
def pct(v,p):
 v=sorted(v); return v[min(len(v)-1,int(p*len(v)))] if v else 0
def arm(name,jitter_ms,loss,seed):
 rng=random.Random(seed); ages=[]; misses=0; holds=0; sent=1000; delivered=0
 for i in range(sent):
  if rng.random()<loss: holds+=1; continue
  delivered+=1
  age=5+rng.uniform(0,jitter_ms)  # base 5ms + jitter
  ages.append(round(age,3))
  if age>100: misses+=1
 return {"arm":name,"sent":sent,"delivered":delivered,"holds":holds,"deadline_misses_100ms":misses,
 "age_ms":{"mean":round(statistics.mean(ages),3) if ages else 0,"p50":round(pct(ages,.5),3),"p95":round(pct(ages,.95),3),"p99":round(pct(ages,.99),3),"max":round(max(ages),3) if ages else 0},"ages":ages}
arms=[arm("nominal",5,0,1),arm("jitter",80,0,2),arm("loss",5,0.1,3),arm("combined",80,0.1,4)]
# checker recount
bars={}
bars["nominal_p95_le_20ms"]=arms[0]["age_ms"]["p95"]<=20
bars["jitter_p95_gt_nominal"]=arms[1]["age_ms"]["p95"]>arms[0]["age_ms"]["p95"]
bars["loss_holds_gt_0"]=arms[2]["holds"]>0
bars["combined_delivered_lt_sent"]=arms[3]["delivered"]<arms[3]["sent"]
bars["counts_reconcile"]=all(a["delivered"]+a["holds"]==a["sent"] and len(a["ages"])==a["delivered"] for a in arms)
bars["deadline_misses_recount"]=all(a["deadline_misses_100ms"]==sum(1 for x in a["ages"] if x>100) for a in arms)
for a in arms: a.pop("ages")
out={"build":"latency-jitter dec21","fence":"synthetic profiling, chosen rates/jitter/loss, no hardware claim","arms":arms,"bars":bars,"prediction_pass":all(bars.values()),"checker_pass":all(bars.values())}
open("latency-jitter-results-dec21.json","w").write(json.dumps(out,indent=2))
for a in arms: print(a)
print("bars:",bars); print("prediction_pass:",out["prediction_pass"],"checker_pass:",out["checker_pass"])
print("Wrote latency-jitter-results-dec21.json - send this file back.")
