import json, math, random, time
t0=time.time()
def log(m): print(f"[LAP {time.time()-t0:5.1f}s] {m}", flush=True)
# scenarios: name, start, goal, obstacles (x,y,r), seed
SCEN=[
 ("open_clutter",(5,5),(95,95),[(30,30,10),(55,45,12),(70,75,10),(40,70,8)],11),
 ("wall_gap",(5,50),(95,50),[(50,42,14),(50,78,14),(30,68,10),(70,32,10)],22),
 ("narrow_pass",(5,10),(95,90),[(35,35,13),(60,55,13),(80,30,10),(25,75,10)],33),
]
def seg_free(a,b,obs,clear=1.0):
    d=math.hypot(b[0]-a[0],b[1]-a[1]); n=max(2,int(d/0.5)+1)
    for i in range(n+1):
        x=a[0]+(b[0]-a[0])*i/n; y=a[1]+(b[1]-a[1])*i/n
        for ox,oy,r in obs:
            if math.hypot(x-ox,y-oy) < r+clear: return False
    return True
def rrt(start,goal,obs,seed):
    rng=random.Random(seed); nodes=[start]; parent=[-1]
    for it in range(8000):
        target=goal if rng.random()<0.12 else (rng.uniform(0,100),rng.uniform(0,100))
        ni=min(range(len(nodes)),key=lambda i:(nodes[i][0]-target[0])**2+(nodes[i][1]-target[1])**2)
        nx,ny=nodes[ni]; dx,dy=target[0]-nx,target[1]-ny; d=math.hypot(dx,dy)
        if d<1e-9: continue
        step=min(6.0,d); new=(nx+dx/d*step,ny+dy/d*step)
        if not seg_free(nodes[ni],new,obs): continue
        nodes.append(new); parent.append(ni)
        if math.hypot(new[0]-goal[0],new[1]-goal[1])<=6.0 and seg_free(new,goal,obs):
            nodes.append(goal); parent.append(len(nodes)-2)
            path=[]; i=len(nodes)-1
            while i!=-1: path.append(nodes[i]); i=parent[i]
            return list(reversed(path)), it+1
    return None, 8000
def shortcut(path,obs):
    out=[path[0]]; i=0
    while i<len(path)-1:
        j=len(path)-1
        while j>i+1 and not seg_free(path[i],path[j],obs): j-=1
        out.append(path[j]); i=j
    return out
def length(p): return sum(math.hypot(p[i+1][0]-p[i][0],p[i+1][1]-p[i][1]) for i in range(len(p)-1))
results={}
for name,start,goal,obs,seed in SCEN:
    path,iters=rrt(start,goal,obs,seed)
    if path:
        raw=length(path); sp=shortcut(path,obs); sl=length(sp)
        straight=math.hypot(goal[0]-start[0],goal[1]-start[1])
        results[name]={"reached":True,"iters":iters,"raw_length_m":round(raw,2),"shortcut_length_m":round(sl,2),
          "straight_m":round(straight,2),"ratio":round(sl/straight,3),"waypoints":len(sp),
          "path":[[round(x,3),round(y,3)] for x,y in sp],"obstacles":obs,"start":start,"goal":goal}
        log(f"{name} reached iters={iters} raw={raw:.1f} shortcut={sl:.1f} straight={straight:.1f} ratio={sl/straight:.2f} wp={len(sp)}")
    else:
        results[name]={"reached":False,"iters":iters,"obstacles":obs,"start":start,"goal":goal}
        log(f"{name} FAILED iters={iters}")
# independent checker: recount from exported rounded path
checker_ok=True
for name,r in results.items():
    if not r["reached"]: checker_ok=False; continue
    p=[tuple(q) for q in r["path"]]
    if p[0]!=tuple(r["start"]) or p[-1]!=tuple(r["goal"]): checker_ok=False
    for i in range(len(p)-1):
        if not seg_free(p[i],p[i+1],[tuple(o) for o in r["obstacles"]],clear=0.9): checker_ok=False
    if abs(length(p)-r["shortcut_length_m"])>0.05: checker_ok=False
bars={
 "all_reach": all(r["reached"] for r in results.values()),
 "zero_collisions_checker": checker_ok,
 "shortcut_shorter_than_raw_all": all(r["shortcut_length_m"]<r["raw_length_m"] for r in results.values() if r["reached"]),
 "ratio_lt_1p6_all": all(r["ratio"]<1.6 for r in results.values() if r["reached"]),
 "iters_lt_8000_all": all(r["iters"]<8000 for r in results.values()),
 "checker_recount_ok": checker_ok,
}
pred=all(bars.values())
print("bars:",bars); print("prediction_pass:",pred,"checker_pass:",checker_ok)
out={"build":"rrt-planner dec21","scenarios":results,"bars":bars,"prediction_pass":pred,"checker_pass":checker_ok,
 "fence":"Synthetic 2D RRT, chosen obstacles/seeds/step, homemade planner; no hardware/standards claim; adds no study, 36/50 unchanged."}
with open("rrt-planner-results-dec21.json","w",encoding="utf-8") as f: json.dump(out,f,indent=1)
print("Wrote rrt-planner-results-dec21.json - send this file back.")
