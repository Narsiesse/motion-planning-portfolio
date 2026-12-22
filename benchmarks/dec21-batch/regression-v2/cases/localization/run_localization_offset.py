"""Build 3 - Localization offset injection. Seat: Mac/VM.
Prediction registered Dec 18 2026 BEFORE seat run: PREDICTION.md.
Planner plans gate->B7 on true map. Execution is shifted by a
constant localization offset (dx,dy) metres: truck drives the
planned cells offset. Checker (true map): shifted points in
blocked cells, endpoint error. Offsets include his measured
localization numbers: mean 0.30 m, worst 1.42 m (from letter/CV
record) plus a sweep. Pure stdlib. Writes offset-results.json."""
import json, math
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path, YARD_WIDTH, YARD_HEIGHT
path,cost,_=astar(BLOCKED,START,B7)
ok,reasons,_=check_path(BLOCKED,path,START,B7); assert ok,reasons
OFFSETS=[(0,0),(0.30,0),(0,0.30),(-0.30,0),(0,-0.30),
         (1.0,0),(0,1.0),(-1.0,0),(0,-1.0),
         (1.42,0),(0,1.42),(-1.42,0),(0,-1.42),
         (2.0,0),(0,2.0),(-2.0,0),(0,-2.0),
         (1.0,1.0),(-1.0,-1.0)]
def point_blocked(x,y):
    cx,cy=int(math.floor(x)),int(math.floor(y))
    if not(0<=cx<YARD_WIDTH and 0<=cy<YARD_HEIGHT): return True
    return (cx,cy) in BLOCKED
rows=[]
for dx,dy in OFFSETS:
    shifted=[(x+0.5+dx,y+0.5+dy) for x,y in path]  # cell centres
    # sample the driven segment, not just centres (audit fix Dec 18)
    hits=0
    for (x0,y0),(x1,y1) in zip(shifted,shifted[1:]+shifted[-1:]):
        steps=max(1,int(math.hypot(x1-x0,y1-y0)/0.05))
        if any(point_blocked(x0+(x1-x0)*i/steps,y0+(y1-y0)*i/steps) for i in range(steps+1)):
            hits+=1
    end_err=round(math.hypot(dx,dy),3)
    rows.append({"dx":dx,"dy":dy,"offset_m":end_err,
                 "blocked_hits":hits,"path_cells":len(path),
                 "endpoint_error_m":end_err,
                 "checker_pass":hits==0})
    print(rows[-1])
res={"target_seat":"mac-vm","route":"gate->B7","path_cells":len(path),
     "cost":cost,"rows":rows}
with open(Path(__file__).resolve().parent/"offset-results.json","w") as f: json.dump(res,f,indent=2)
print("Wrote offset-results.json - send this file back.")
