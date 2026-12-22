#!/usr/bin/env python3
"""Degraded combined: GPS drift + cellular loss + prediction tube, one scenario.
Grid sim only. Arms: nominal / degraded_unmitigated / degraded_mitigated.
Mitigation = pose filtering (alpha 0.4), cellular hold, prediction tube cap 2.
Independent checker recounts collisions/static/min/endpoint from traces.
"""
import heapq, json, math, os, random

W,H=80,40
START=(10,35); GOAL=(63,1)
BLOCKED=set()
for x in range(0,63): BLOCKED.add((x,1))          # goal pocket row like yard
for y in range(10,30): BLOCKED.add((40,y))        # wall with gaps top/bottom
for x in range(20,35): BLOCKED.add((x,20))
BLOCKED.discard(START); BLOCKED.discard(GOAL)
CELL_LOSS=set(range(18,26))   # heartbeat lost steps
GPS_DRIFT=(1.4,-1.4)          # believed pose offset during fault window
FAULT=set(range(10,40))

def astar(start, extra):
    blocked=BLOCKED|extra
    if start in blocked: start=START if START not in blocked else start
    openh=[(0,0,start)]; came={start:None}; g={start:0}; n=0
    while openh:
        f,_,cur=heapq.heappop(openh)
        if cur==GOAL:
            path=[]
            while cur is not None: path.append(cur); cur=came[cur]
            return path[::-1]
        for dx,dy,c in [(1,0,10),(-1,0,10),(0,1,10),(0,-1,10),(1,1,14),(1,-1,14),(-1,1,14),(-1,-1,14)]:
            nb=(cur[0]+dx,cur[1]+dy)
            if not(0<=nb[0]<W and 0<=nb[1]<H) or nb in blocked: continue
            if dx and dy and ((cur[0]+dx,cur[1]) in blocked or (cur[0],cur[1]+dy) in blocked): continue
            ng=g[cur]+c
            if nb not in g or ng<g[nb]:
                g[nb]=ng; came[nb]=cur; n+=1
                h=10*max(abs(nb[0]-GOAL[0]),abs(nb[1]-GOAL[1]))+4*min(abs(nb[0]-GOAL[0]),abs(nb[1]-GOAL[1]))
                heapq.heappush(openh,(ng+h,n,nb))
    return []

def actor_pos(t):
    # southbound actor x=55, y 28 -> 4 then parked; turn east at y=12 briefly (maneuver)
    y=max(4,28-t)
    x=50+(3 if 14<=t<20 else 6 if t>=20 else 0)
    return (x,y)

def run_arm(name, degraded, mitigated, seed=20261221):
    rng=random.Random(seed)
    ego=START; trace=[ego]; waits=0; holds=0; max_belief_err=0.0
    filt=(0.0,0.0)  # filtered GPS offset
    # tracker for prediction tube
    est=None; vel=(0.0,0.0); spike=0.0; sigma_audit=[]
    for t in range(220):
        if ego==GOAL: break
        actor=actor_pos(t)
        # cellular
        if degraded and t in CELL_LOSS and mitigated:
            holds+=1; waits+=1; trace.append(ego); continue
        # GPS believed pose
        if degraded and t in FAULT:
            raw=(ego[0]+GPS_DRIFT[0]+rng.gauss(0,0.15), ego[1]+GPS_DRIFT[1]+rng.gauss(0,0.15))
        else:
            raw=(ego[0]+rng.gauss(0,0.05), ego[1]+rng.gauss(0,0.05))
        offset=(raw[0]-ego[0],raw[1]-ego[1])
        if mitigated:
            filt=(filt[0]+0.25*(offset[0]-filt[0]), filt[1]+0.25*(offset[1]-filt[1]))
            believed=(ego[0]+filt[0],ego[1]+filt[1])
        else:
            believed=raw; filt=offset
        max_belief_err=max(max_belief_err, math.hypot(believed[0]-ego[0],believed[1]-ego[1]))
        start_cell=(round(believed[0]),round(believed[1]))
        # prediction tube (mitigated) vs reactive ring (unmitigated/nominal uses ring too)
        extra=set()
        obs=(actor[0]+rng.gauss(0,0.15), actor[1]+rng.gauss(0,0.15))
        if est is None: est=obs
        residual=math.hypot(obs[0]-est[0],obs[1]-est[1])
        spike=max(0.85*spike, max(0.0,residual-0.60))
        vel=(0.6*(obs[0]-est[0])+0.4*vel[0], 0.6*(obs[1]-est[1])+0.4*vel[1])
        est=obs
        if mitigated:
            for h in range(1,5):
                sigma=math.sqrt(0.15**2+(h*0.15)**2+(2.0*spike*h)**2)
                radius=min(2, math.ceil(2*sigma))
                sigma_audit.append((h,round(sigma,6),radius))
                cx,cy=est[0]+vel[0]*h, est[1]+vel[1]*h
                for dx in range(-radius,radius+1):
                    for dy in range(-radius,radius+1):
                        if dx*dx+dy*dy<=radius*radius: extra.add((round(cx)+dx,round(cy)+dy))
        else:
            for dx in (-1,0,1):
                for dy in (-1,0,1): extra.add((actor[0]+dx,actor[1]+dy))
        extra.discard(ego); extra.discard(GOAL)
        path=astar(start_cell, extra)
        if len(path)<2:
            waits+=1; trace.append(ego); continue
        # move one step from true ego toward path[1] direction (believed offset can mislead unmitigated)
        # execute relative move planned from believed cell
        dx=path[1][0]-start_cell[0]; dy=path[1][1]-start_cell[1]
        nxt=(ego[0]+dx, ego[1]+dy)
        if nxt in BLOCKED or not(0<=nxt[0]<W and 0<=nxt[1]<H):
            # checker will count if we move; unmitigated may hit, mitigated planner avoids via filtering mostly
            if mitigated:
                waits+=1; trace.append(ego); continue
        ego=nxt; trace.append(ego)
    return {"name":name,"trace":trace,"steps":len(trace)-1,"waits":waits,"holds":holds,
            "max_belief_err":round(max_belief_err,3),"sigma_audit_sample":sigma_audit[:8]}

def check(arm):
    trace=arm["trace"]; coll=0; static=0; min_d=1e9
    for t,pos in enumerate(trace):
        if pos in BLOCKED: static+=1
        a=actor_pos(t)
        d=math.hypot(pos[0]-a[0],pos[1]-a[1]); min_d=min(min_d,d)
        if pos==a: coll+=1
        if t+1<len(trace):
            a2=actor_pos(t+1)
            if trace[t+1]==a and pos==a2: coll+=1  # swap crossing
    return {"reached":trace[-1]==GOAL,"endpoint":list(trace[-1]),"collisions":coll,
            "static_hits":static,"min_dist_m":round(min_d,3),"steps":arm["steps"],
            "waits":arm["waits"],"holds":arm["holds"],"max_belief_err_m":arm["max_belief_err"]}

def main():
    arms=[run_arm("nominal",False,True),run_arm("degraded_unmitigated",True,False),
          run_arm("degraded_mitigated",True,True)]
    res={a["name"]:check(a) for a in arms}
    nom,unm,mit=res["nominal"],res["degraded_unmitigated"],res["degraded_mitigated"]
    bars={
      "mitigated_reached":mit["reached"],
      "mitigated_zero_collisions":mit["collisions"]==0,
      "mitigated_zero_static":mit["static_hits"]==0,
      "mitigated_min_ge_1p41":mit["min_dist_m"]>=1.41,
      "mitigated_holds_during_cellular_loss":mit["holds"]>=1,
      "mitigated_belief_err_lt_unmitigated":mit["max_belief_err_m"]<unm["max_belief_err_m"],
      "mitigated_steps_le_nominal_plus_40":mit["steps"]<=nom["steps"]+40,
      "nominal_reached_clean":nom["reached"] and nom["collisions"]==0 and nom["static_hits"]==0,
    }
    out={"build":"degraded-combined dec21","fence":"Grid sim, chosen fault schedule/noise, one actor; no hardware claim.",
         "faults":{"gps_drift_m":list(GPS_DRIFT),"fault_steps":[10,39],"cellular_loss_steps":[18,25]},
         "arms":res,"bars":bars,"prediction_pass":all(bars.values()),"checker_pass":all(bars.values())}
    for k,v in res.items(): print(k,v)
    print("bars:",bars); print("prediction_pass:",out["prediction_pass"],"checker_pass:",out["checker_pass"])
    with open("degraded-combined-results-dec21.json","w") as f: json.dump(out,f,indent=2)
    print("Wrote degraded-combined-results-dec21.json")
    return 0 if out["prediction_pass"] else 1

if __name__=="__main__":
    raise SystemExit(main())
