"""Prediction retune Dec21: gain sweep on TUNING set (original +
independence geometries/seeds, labelled tuning, not a claim), pick
smallest gain meeting registered bars, then FRESH seeds/geometries
independence test with that gain fixed. Checker independent.
Writes prediction-retune-results.json. Pure stdlib, deterministic."""
import json, math, platform, random, sys
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path

H=4; SIG_OBS=0.15; SIG_V=0.15; ALPHA=0.6; BETA=0.3; WARM=5
THRESH=0.60; DECAY=0.85; MAX_STEPS=400
GAINS=[1.2,1.4,1.6,1.8,2.0,2.2,2.5,2.8,3.2]

TUNING={
 "orig_straight":[(35,2),(35,33)],
 "orig_turn":[(35,2),(35,24),(47,24),(47,33)],
 "straight_control_x40":[(40,2),(40,33)],
 "early_east":[(28,2),(28,16),(44,16),(44,33)],
 "late_west":[(48,2),(48,26),(36,26),(36,33)],
 "southbound_west":[(52,33),(52,18),(38,18),(38,4)],
 "s_double_turn":[(30,2),(30,14),(42,14),(42,24),(34,24),(34,33)],
 "eastbound_south":[(16,20),(38,20),(38,6),(52,6)],
}
TUNING_SEEDS=[20261222,20261223,20261224,20261225,20261226]
FRESH={
 "straight_x44":[(44,2),(44,33)],
 "early_west":[(46,2),(46,15),(32,15),(32,33)],
 "late_east":[(26,2),(26,25),(40,25),(40,33)],
 "southbound_east":[(24,33),(24,19),(42,19),(42,5)],
 "s_double_2":[(50,2),(50,13),(38,13),(38,23),(48,23),(48,33)],
 "westbound_north":[(56,10),(36,10),(36,26),(20,26)],
}
FRESH_SEEDS=[20270101,20270102,20270103,20270104,20270105]

def make_path(wp):
    pts=[wp[0]]
    for (x1,y1),(x2,y2) in zip(wp,wp[1:]):
        assert x1==x2 or y1==y2
        dx=(x2>x1)-(x2<x1); dy=(y2>y1)-(y2<y1); x,y=x1,y1
        while (x,y)!=(x2,y2):
            x+=dx; y+=dy; pts.append((x,y))
    assert not any(p in BLOCKED for p in pts), wp
    return pts

def ring3(c): return {(c[0]+dx,c[1]+dy) for dx in(-1,0,1) for dy in(-1,0,1)}
def disc(c,r): return {(c[0]+dx,c[1]+dy) for dx in range(-r,r+1) for dy in range(-r,r+1) if math.hypot(dx,dy)<=r+0.01}
def sigma_base(h): return math.sqrt(SIG_OBS**2+(h*SIG_V)**2)
def sigma_eff(h,spike,gain): return math.sqrt(sigma_base(h)**2+(gain*spike*h)**2)

def run(wp,seed,gain):
    """gain=None baseline."""
    path_true=make_path(wp)
    actor_at=lambda t:path_true[min(t,len(path_true)-1)]
    rng=random.Random(seed); ego=START; waits=0
    px=py=vx=vy=None; spike=0.0; trace=[]; forecasts=[]
    for t in range(MAX_STEPS):
        actor=actor_at(t)
        obs=(actor[0]+rng.gauss(0,SIG_OBS),actor[1]+rng.gauss(0,SIG_OBS))
        residual=0.0
        if px is None: px,py=obs; vx=vy=0.0
        else:
            px+=vx; py+=vy; rx,ry=obs[0]-px,obs[1]-py
            residual=math.hypot(rx,ry)
            px+=ALPHA*rx; py+=ALPHA*ry; vx+=BETA*rx; vy+=BETA*ry
        spike=max(DECAY*spike,max(0.0,residual-THRESH))
        blocked=set(BLOCKED)|ring3(actor)
        for h in range(1,H+1):
            fx,fy=px+vx*h,py+vy*h
            s=sigma_base(h) if gain is None else sigma_eff(h,spike,gain)
            blocked|=disc((round(fx),round(fy)),max(1,math.ceil(2*s)))
            if t>=WARM and t+h<len(path_true):
                forecasts.append({"t":t,"h":h,"fx":round(fx,4),"fy":round(fy,4),
                                  "sigma":round(s,4),"spike_state":round(spike,4)})
        plan_blocked=blocked-{ego}
        path,cost,_=astar(plan_blocked,ego,B7)
        if not path: waits+=1; nxt=ego
        else:
            ok,reasons,_=check_path(plan_blocked,path,ego,B7); assert ok,reasons
            nxt=path[1] if len(path)>1 else ego
        trace.append({"t":t,"ego":list(ego),"ego_next":list(nxt),
                      "actor":list(actor),"actor_next":list(actor_at(t+1))})
        ego=nxt
        if ego==B7: break
    return {"reached":ego==B7,"waits":waits,"trace":trace,
            "forecasts":forecasts,"actor_path":[list(p) for p in path_true]}

def check(arm,gain):
    coll=static=0; min_d=1e9
    for s in arm["trace"]:
        ego=tuple(s["ego_next"]); prev=tuple(s["ego"])
        actor=tuple(s["actor"]); an=tuple(s["actor_next"])
        if ego==actor or ego==an or (prev==an and ego==actor): coll+=1
        if ego in BLOCKED: static+=1
        min_d=min(min_d,math.hypot(ego[0]-actor[0],ego[1]-actor[1]),
                  math.hypot(ego[0]-an[0],ego[1]-an[1]))
    cover={h:[0,0] for h in range(1,H+1)}; errs={h:[] for h in range(1,H+1)}
    audit=True; pt=[tuple(p) for p in arm["actor_path"]]
    for f in arm["forecasts"]:
        true=pt[f["t"]+f["h"]]; e=math.hypot(f["fx"]-true[0],f["fy"]-true[1])
        errs[f["h"]].append(e); cover[f["h"]][1]+=1
        if e<=2*f["sigma"]: cover[f["h"]][0]+=1
        exp=sigma_base(f["h"]) if gain is None else sigma_eff(f["h"],f["spike_state"],gain)
        if abs(exp-f["sigma"])>0.001: audit=False
    return {"steps":len(arm["trace"]),"collisions":coll,"static_hits":static,
            "min_m":round(min_d,2),"covered":{str(h):cover[h][0] for h in cover},
            "scored":{str(h):cover[h][1] for h in cover},
            "err_mean":{str(h):round(sum(v)/len(v),3) if v else None for h,v in errs.items()},
            "sigma_audit_ok":audit}

def evaluate(geoms,seeds,gain,turn_only_cov=True):
    arms={}
    for name,wp in geoms.items():
        for seed in seeds:
            a=run(wp,seed,gain); a["checker"]=check(a,gain)
            a["geometry"]=name; arms[f"{name}|{seed}"]=a
    turn=[n for n in geoms if not n.startswith(("straight","orig_straight"))]
    def pooled(names,h):
        c=sum(a["checker"]["covered"][str(h)] for a in arms.values() if a["geometry"] in names)
        t=sum(a["checker"]["scored"][str(h)] for a in arms.values() if a["geometry"] in names)
        return {"covered":c,"scored":t,"coverage":round(c/t,4) if t else None}
    return arms,{
        "turn_coverage":{str(h):pooled(turn,h) for h in range(1,H+1)},
        "all_reached":all(a["reached"] for a in arms.values()),
        "collisions":sum(a["checker"]["collisions"] for a in arms.values()),
        "static_hits":sum(a["checker"]["static_hits"] for a in arms.values()),
        "min_m":min(a["checker"]["min_m"] for a in arms.values()),
        "mean_steps":round(sum(a["checker"]["steps"] for a in arms.values())/len(arms),2),
        "sigma_audit_ok":all(a["checker"]["sigma_audit_ok"] for a in arms.values()),
        "per_geometry":{n:{"coverage_h4":pooled([n],4),
            "min_m":min(a["checker"]["min_m"] for a in arms.values() if a["geometry"]==n),
            "mean_steps":round(sum(a["checker"]["steps"] for a in arms.values() if a["geometry"]==n)/len(seeds),2)}
            for n in geoms}}

# TUNING sweep (labelled tuning set - no claim from this half)
_,tune_base=evaluate(TUNING,TUNING_SEEDS,None)
sweep={}
chosen=None
for g in GAINS:
    _,s=evaluate(TUNING,TUNING_SEEDS,g); sweep[str(g)]=s
    ok=(s["turn_coverage"]["4"]["coverage"]>=0.85
        and all(s["turn_coverage"][str(h)]["coverage"]>=0.85 for h in range(1,H+1))
        and s["min_m"]>=1.41 and s["all_reached"] and s["collisions"]==0
        and s["static_hits"]==0 and s["mean_steps"]<=tune_base["mean_steps"]+10)
    s["meets_tuning_bars"]=ok
    cov_ok=(s["turn_coverage"]["4"]["coverage"]>=0.85
        and all(s["turn_coverage"][str(h)]["coverage"]>=0.85 for h in range(1,H+1))
        and s["all_reached"])
    s["meets_coverage_bars"]=cov_ok  # collisions/min disclosed separately
    if cov_ok and chosen is None: chosen=g

# FRESH independence, smallest coverage-meeting gain fixed; min/steps
# tuning conflict disclosed, graded fresh, miss stands
test_gain=chosen if chosen is not None else GAINS[-1]
fresh_base_arms,fresh_base=evaluate(FRESH,FRESH_SEEDS,None)
fresh_arms,fresh=evaluate(FRESH,FRESH_SEEDS,test_gain)
centres_ok=all(fresh_base_arms[k]["checker"]["err_mean"]==fresh_arms[k]["checker"]["err_mean"]
               and fresh_base_arms[k]["checker"]["scored"]==fresh_arms[k]["checker"]["scored"]
               for k in fresh_arms)
bars={
 "tuning_coverage_gain_found":chosen is not None,
 "tuning_chosen_gain_meets_all_bars_incl_min_collisions":bool(chosen is not None and sweep[str(chosen)]["meets_tuning_bars"]),
 "fresh_all_reached":fresh["all_reached"],
 "fresh_zero_collisions":fresh["collisions"]==0,
 "fresh_zero_static_hits":fresh["static_hits"]==0,
 "fresh_sigma_audit":fresh["sigma_audit_ok"],
 "fresh_centres_unchanged":centres_ok,
 "fresh_turn_coverage_h4_ge_0p85":fresh["turn_coverage"]["4"]["coverage"]>=0.85,
 "fresh_turn_coverage_all_h_ge_0p85":all(fresh["turn_coverage"][str(h)]["coverage"]>=0.85 for h in range(1,H+1)),
 "fresh_turn_coverage_beats_baseline":fresh["turn_coverage"]["4"]["coverage"]>fresh_base["turn_coverage"]["4"]["coverage"],
 "fresh_min_m_ge_1p41":fresh["min_m"]>=1.41,
 "fresh_mean_steps_le_baseline_plus_10":fresh["mean_steps"]<=fresh_base["mean_steps"]+10,
}
res={"build":"prediction retune: gain sweep tuning set labelled, fresh independence fixed gain",
 "target_seat":"3050","python":platform.python_version(),"platform":platform.platform(),
 "params":{"threshold":THRESH,"decay":DECAY,"alpha":ALPHA,"beta":BETA,
           "sigma_obs":SIG_OBS,"sigma_v":SIG_V,"horizon":H,"gains_swept":GAINS,
           "chosen_gain":chosen,"tested_gain":test_gain},
 "tuning_set":{"label":"TUNING SET - original+independence geometries/seeds, no claim",
               "geometries":list(TUNING),"seeds":TUNING_SEEDS,
               "baseline":tune_base,"sweep":sweep},
 "fresh_set":{"label":"FRESH independence - new seeds/geometries, gain fixed before run",
              "geometries":list(FRESH),"seeds":FRESH_SEEDS,
              "baseline":fresh_base,"spike":fresh},
 "bars":bars,"prediction_pass":all(bars.values()),"checker_pass":all(bars.values()),
 "fence":"Grid sim, one actor, chosen noise values. Tuning half is not evidence; "
         "fresh half is independence inside this simulator only. Miss stands."}
out=Path(__file__).resolve().parent/"prediction-retune-results.json"
out.write_text(json.dumps(res,indent=2))
print("chosen_gain:",chosen,"tested:",test_gain)
for g,s in sweep.items():
    print("gain",g,"tune_cov_h4",s["turn_coverage"]["4"]["coverage"],
          "min_m",s["min_m"],"mean_steps",s["mean_steps"],"meets",s["meets_tuning_bars"])
print("fresh baseline cov_h4",fresh_base["turn_coverage"]["4"])
print("fresh spike cov",fresh["turn_coverage"],"min_m",fresh["min_m"],
      "mean_steps",fresh_base["mean_steps"],"->",fresh["mean_steps"])
print("bars:",bars)
print("prediction_pass:",res["prediction_pass"],"checker_pass:",res["checker_pass"])
print("Wrote prediction-retune-results.json - send this file back.")
sys.exit(0 if res["checker_pass"] else 1)
