import json, math, time
t0=time.time()
def lap(m): print(f"[LAP {time.time()-t0:5.1f}s] {m}",flush=True)
# Obstacles (x,y,r), start/goal
OBS=[(18,12,4),(32,20,5),(46,12,4)]
START=(2.0,16.0); GOAL=(58.0,16.0)
# Jagged grid-style reference around obstacles (Manhattan-ish)
raw=[START,(10,16),(14,16),(14,20),(18,20),(22,20),(22,16),(26,16),(26,12),(30,12),(36,12),(36,16),(40,16),(40,20),(46,20),(50,20),(50,16),GOAL]
def dist_seg(p,a,b):
    vx,vy=b[0]-a[0],b[1]-a[1]; wx,wy=p[0]-a[0],p[1]-a[1]
    L2=vx*vx+vy*vy; t=0 if L2==0 else max(0,min(1,(wx*vx+wy*vy)/L2))
    return math.hypot(wx-t*vx,wy-t*vy)
def clearance(path):
    return min(dist_seg((x,y),a,b)-r for x,y,r in OBS for a,b in zip(path,path[1:]))
def length(path): return sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(path,path[1:]))
def max_turn(path):
    m=0
    for a,b,c in zip(path,path[1:],path[2:]):
        v1=(b[0]-a[0],b[1]-a[1]); v2=(c[0]-b[0],c[1]-b[1])
        n1=math.hypot(*v1); n2=math.hypot(*v2)
        if n1 and n2:
            cos=max(-1,min(1,(v1[0]*v2[0]+v1[1]*v2[1])/(n1*n2)))
            m=max(m,math.degrees(math.acos(cos)))
    return m
def jerk_proxy(path):
    # sum of turn angles per metre - comfort proxy
    s=0
    for a,b,c in zip(path,path[1:],path[2:]):
        v1=(b[0]-a[0],b[1]-a[1]); v2=(c[0]-b[0],c[1]-b[1])
        n1=math.hypot(*v1); n2=math.hypot(*v2)
        if n1 and n2:
            cos=max(-1,min(1,(v1[0]*v2[0]+v1[1]*v2[1])/(n1*n2)))
            s+=math.degrees(math.acos(cos))
    return s/length(path)
# Densify then constrained Laplacian smoothing: accept move only if clearance>=0.8
def densify(path,step=1.0):
    out=[path[0]]
    for a,b in zip(path,path[1:]):
        d=math.hypot(b[0]-a[0],b[1]-a[1]); n=max(1,int(d/step))
        for i in range(1,n+1): out.append((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n))
    return out
dense=densify(raw)
smooth=list(dense)
for it in range(300):
    cand=list(smooth)
    for i in range(1,len(smooth)-1):
        cand[i]=((smooth[i-1][0]+2*smooth[i][0]+smooth[i+1][0])/4,
                 (smooth[i-1][1]+2*smooth[i][1]+smooth[i+1][1])/4)
    if clearance(cand)>=0.8: smooth=cand
    else:
        # per-point accept
        for i in range(1,len(smooth)-1):
            trial=list(smooth); trial[i]=cand[i]
            if clearance(trial)>=0.8: smooth=trial
lap("trajectory-smoothing start - raw grid path vs constrained smoothing")
for name,p in [("raw",dense),("smoothed",smooth)]:
    lap(f"{name}: length={length(p):.2f} max_turn={max_turn(p):.1f}deg jerk_proxy={jerk_proxy(p):.2f} clearance={clearance(p):.2f}")
# Independent checker: recount from rounded exported points
exp=[[round(x,3),round(y,3)] for x,y in smooth]
chk=[tuple(p) for p in exp]
checker_ok=(abs(length(chk)-length(smooth))<0.05 and clearance(chk)>=0.75
            and chk[0]==START and chk[-1]==GOAL)
bars={
 "smoothed_shorter": length(smooth)<length(dense),
 "max_turn_lt_30deg": max_turn(smooth)<30,
 "raw_max_turn_ge_80deg": max_turn(dense)>=80,
 "clearance_ge_0p8m": clearance(smooth)>=0.8,
 "jerk_proxy_halved": jerk_proxy(smooth)<0.5*jerk_proxy(dense),
 "endpoints_fixed": smooth[0]==START and smooth[-1]==GOAL,
 "checker_recount_ok": checker_ok,
}
res={"raw":{"length_m":round(length(dense),3),"max_turn_deg":round(max_turn(dense),2),
            "jerk_proxy_deg_per_m":round(jerk_proxy(dense),3),"clearance_m":round(clearance(dense),3)},
     "smoothed":{"length_m":round(length(smooth),3),"max_turn_deg":round(max_turn(smooth),2),
            "jerk_proxy_deg_per_m":round(jerk_proxy(smooth),3),"clearance_m":round(clearance(smooth),3),
            "points":exp},
     "bars":bars,"prediction_pass":all(bars.values()),"checker_pass":checker_ok,
     "fence":"Synthetic 2-D, chosen obstacles/weights, homemade smoothing; no hardware/standards claim; 36/50 unchanged."}
print("bars:",bars); print("prediction_pass:",res["prediction_pass"],"checker_pass:",checker_ok)
with open("trajectory-smoothing-results-dec21.json","w",encoding="utf-8") as f: json.dump(res,f,indent=1)
print("Wrote trajectory-smoothing-results-dec21.json - send this file back.")
