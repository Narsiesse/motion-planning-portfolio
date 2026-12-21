"""Build 2 - Dynamic moving actor. Seat: 3060 Windows.
Prediction registered Dec 18 2026 BEFORE seat run: PREDICTION.md.
Ego drives gate->B7 one cell/step, replanning A* every step.
Actor (forklift proxy, 1 cell) crosses the apron northbound at
x=35, y=2..33, 1 cell/step, then parks. Actor cell + 1-cell ring
are blocked for planning. Checker: no ego/actor same cell, ego
never in static blocked, goal reached, min ego-actor distance.
Deterministic, pure stdlib. Writes dynamic-results.json."""
import json, math
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path
ACTOR_X=35; ACTOR_Y0=2; ACTOR_Y1=33; MAX_STEPS=400
def actor_at(t): return (ACTOR_X, min(ACTOR_Y0+t, ACTOR_Y1))
def ring(c):
    return {(c[0]+dx,c[1]+dy) for dx in(-1,0,1) for dy in(-1,0,1)}
ego=START; trace=[]; replans=0; waits=0; min_dist=1e9; collisions=0
static_hits=0
for t in range(MAX_STEPS):
    actor=actor_at(t)
    blocked=BLOCKED|ring(actor)
    if ego in ring(actor) and ego!=actor:
        # actor ring reached ego: hold position this step (wait)
        waits+=1; nxt=ego
    else:
        path,cost,_=astar(blocked,ego,B7); replans+=1
        if not path: break
        ok,reasons,_=check_path(blocked,path,ego,B7)
        assert ok,reasons
        nxt=path[1] if len(path)>1 else ego
    prev=ego; ego=nxt
    actor_next=actor_at(t+1)
    d=min(math.hypot(ego[0]-actor[0],ego[1]-actor[1]),
          math.hypot(ego[0]-actor_next[0],ego[1]-actor_next[1]))
    min_dist=min(min_dist,d)
    if ego==actor or ego==actor_next or (prev==actor_next and ego==actor):
        collisions+=1  # same-cell, step-into, and swap-crossing all count
    if ego in BLOCKED: static_hits+=1
    trace.append({"t":t,"ego":ego,"actor":actor,"dist":round(d,2)})
    if ego==B7: break
res={"target_seat":"3060","goal":B7,"reached":ego==B7,"steps":len(trace),
     "replans":replans,"waits":waits,"collisions":collisions,
     "static_blocked_hits":static_hits,"min_ego_actor_m":round(min_dist,2),
     "actor":"x=35 northbound y2->33 1cell/step then parked",
     "trace":trace}
with open(Path(__file__).resolve().parent/"dynamic-results.json","w") as f: json.dump(res,f,indent=2)
print({k:v for k,v in res.items() if k!="trace"})
print("Wrote dynamic-results.json - send this file back.")
