import math, json, time
t0=time.time()
def refs_for(kind):
    pts=[]
    for i in range(241):
        s=i*0.5
        if kind=="straight": pts.append((s,0.0))
        elif kind=="sine": pts.append((s,3*math.sin(s/15)))
        else:
            R=25.0; a=s/R; pts.append((R*math.sin(a),R*(1-math.cos(a))))
    return pts
def nearest(refs,x,y):
    return min(range(len(refs)),key=lambda i:(refs[i][0]-x)**2+(refs[i][1]-y)**2)
def simulate(kind,ctrl):
    refs=refs_for(kind); L=2.7; v=4.0; dt=0.05
    x,y,th=refs[0][0],refs[0][1]+2.0,0.0
    trace=[]; settled=[]
    for step in range(2000):
        b=nearest(refs,x,y); rx,ry=refs[b]; dist=math.hypot(x-rx,y-ry)
        trace.append([round(x,3),round(y,3),round(dist,3)])
        if step>=150: settled.append(dist)
        if b>=len(refs)-2: break
        if ctrl=="stanley":
            fx,fy=x+L*math.cos(th),y+L*math.sin(th); bf=nearest(refs,fx,fy)
            frx,fry=refs[bf]; i2=min(bf+1,len(refs)-1)
            tx,ty=refs[i2][0]-frx,refs[i2][1]-fry; tl=math.hypot(tx,ty) or 1; tx/=tl; ty/=tl
            fct=(fx-frx)*(-ty)+(fy-fry)*tx
            herr=(math.atan2(ty,tx)-th+math.pi)%(2*math.pi)-math.pi
            steer=herr+math.atan2(-2.0*fct,v)
        else:
            Ld=10.0; acc=0; target=refs[-1]
            for i in range(b,len(refs)-1):
                acc+=math.hypot(refs[i+1][0]-refs[i][0],refs[i+1][1]-refs[i][1])
                if acc>=Ld: target=refs[i+1]; break
            alpha=(math.atan2(target[1]-y,target[0]-x)-th+math.pi)%(2*math.pi)-math.pi
            steer=math.atan2(2*L*math.sin(alpha),Ld)
        steer=max(-0.5,min(0.5,steer))
        x+=v*math.cos(th)*dt; y+=v*math.sin(th)*dt; th+=v/L*math.tan(steer)*dt
    rms=math.sqrt(sum(d*d for d in settled)/len(settled))
    return {"rms_settled_m":round(rms,3),"max_settled_m":round(max(settled),3),
            "endpoint_m":round(math.hypot(x-refs[-1][0],y-refs[-1][1]),3),
            "steps":len(trace),"trace":trace}
results={}
for kind in ["straight","sine","curve"]:
    for ctrl in ["stanley","pure_pursuit"]:
        r=simulate(kind,ctrl); results[f"{kind}_{ctrl}"]=r
        print(f"[LAP {time.time()-t0:.1f}s] {kind} {ctrl} rms_settled={r['rms_settled_m']} max_settled={r['max_settled_m']} endpoint={r['endpoint_m']}",flush=True)
# independent checker: recount settled RMS/max from exported rounded trace
checker_ok=True
for k,r in results.items():
    settled=[p[2] for p in r["trace"][150:]]
    rms=round(math.sqrt(sum(d*d for d in settled)/len(settled)),3)
    if abs(rms-r["rms_settled_m"])>0.002 or abs(round(max(settled),3)-r["max_settled_m"])>0.002:
        checker_ok=False
bars={
 "both_endpoint_lt_1m_all":all(r["endpoint_m"]<1.0 for r in results.values()),
 "both_rms_settled_lt_0p6m_all":all(r["rms_settled_m"]<0.6 for r in results.values()),
 "stanley_rms_lt_pure_straight":results["straight_stanley"]["rms_settled_m"]<results["straight_pure_pursuit"]["rms_settled_m"],
 "stanley_rms_lt_pure_sine":results["sine_stanley"]["rms_settled_m"]<results["sine_pure_pursuit"]["rms_settled_m"],
 "pure_rms_lt_stanley_curve":results["curve_pure_pursuit"]["rms_settled_m"]<results["curve_stanley"]["rms_settled_m"],
 "checker_recount_ok":checker_ok}
print("bars:",bars)
pp=all(bars.values()); print("prediction_pass:",pp,"checker_pass:",checker_ok)
out={"results":{k:{kk:vv for kk,vv in v.items() if kk!="trace"} for k,v in results.items()},
     "bars":bars,"prediction_pass":pp,"checker_pass":checker_ok,
     "fence":"Synthetic kinematic bicycle, chosen gains/lookahead/speed/offset; homemade controllers; no hardware/standards claim; adds no study, 36/50 unchanged."}
with open("stanley-purepursuit-results-dec21.json","w",encoding="utf-8") as f: json.dump(out,f,indent=1)
print("Wrote stanley-purepursuit-results-dec21.json - send this file back.")
