"""Build 1 - Planner latency. Seat: 3050 Windows.
Prediction registered Dec 18 2026 BEFORE seat run: see PREDICTION.md.
Times grid A* (yard_core, from checker-on-turn) on 3 fixed queries,
100 timed runs each after 5 warmup. Checker grades every path.
Writes latency-results.json + prints summary. Pure stdlib."""
import json, platform, statistics, time
from pathlib import Path
from yard_core import BLOCKED, START, STOP, B7, astar, check_path
QUERIES=[("gate_to_stop",START,STOP),("gate_to_b7",START,B7),
         ("gate_to_east_lane",START,(200,35))]
RUNS=100; WARMUP=5
def pct(xs,p):
    xs=sorted(xs); k=min(len(xs)-1,int(round(p/100*(len(xs)-1)))); return xs[k]
results={"target_seat":"3050","python":platform.python_version(),
         "platform":platform.platform(),"runs":RUNS,"queries":{}}
all_ok=True
for name,start,goal in QUERIES:
    for _ in range(WARMUP): astar(BLOCKED,start,goal)
    times=[]; path=cost=expanded=None
    for _ in range(RUNS):
        t0=time.perf_counter(); path,cost,expanded=astar(BLOCKED,start,goal)
        times.append((time.perf_counter()-t0)*1000.0)
    ok,reasons,checked_cost=check_path(BLOCKED,path,start,goal)
    ok = ok and checked_cost==cost; all_ok = all_ok and ok
    q={"start":start,"goal":goal,"path_cells":len(path),"cost":cost,
       "expanded":expanded,"checker_ok":ok,"checker_reasons":reasons,
       "ms_median":round(statistics.median(times),3),
       "ms_mean":round(statistics.mean(times),3),
       "ms_p95":round(pct(times,95),3),"ms_max":round(max(times),3),
       "ms_min":round(min(times),3)}
    results["queries"][name]=q
    print(name,q)
results["checker_all_ok"]=all_ok
with open(Path(__file__).resolve().parent/"latency-results.json","w") as f: json.dump(results,f,indent=2)
print("CHECKER ALL OK:",all_ok)
print("Wrote latency-results.json - send this file back.")
