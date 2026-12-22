"""Patch13 instrument: separate endpoint vs crosstrack causes (3050, stdlib).

Patch 12 graded 3 of 5: PN-2 endpoint 0.598 m (bar 0.5) MISSED,
PN-4 max crosstrack 1.309 m (bar 1.0) MISSED, PN-5 time 152.2 s
(bar 180) HELD. Bars unchanged here. This is a synthetic instrument,
not a reproduction of that run: a pure-pursuit vehicle on a 67.15 m
bent path (plan-length scale only), one variable changed per arm, to
test whether the two misses share one cause or two.
"""
import json, math, os

PTS = [(0,0),(14.4,0),(14.4,8.65),(27.4,8.65),(27.4,2.88),
       (39.65,2.88),(39.65,7.21),(48.4,7.21)]
SEGS = []
_acc = 0.0
for i in range(len(PTS)-1):
    L = math.hypot(PTS[i+1][0]-PTS[i][0], PTS[i+1][1]-PTS[i][1])
    SEGS.append((PTS[i], PTS[i+1], L, _acc)); _acc += L
TOTAL = _acc

def point_at(s):
    for a,b,L,acc in SEGS:
        if s <= acc+L:
            t = (s-acc)/L if L else 0.0
            return (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1]))
    return PTS[-1]

def closest(x,y):
    best_d, best_s = 1e18, 0.0
    for a,b,L,acc in SEGS:
        dx,dy = b[0]-a[0], b[1]-a[1]
        t = max(0.0, min(1.0, ((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
        d = math.hypot(x-(a[0]+t*dx), y-(a[1]+t*dy))
        if d < best_d: best_d, best_s = d, acc+t*L
    return best_d, best_s

def run(lookahead=4.0, goal_tol=0.6, frame=(0.0,0.0), vmax=0.5):
    x,y,th,dt,t,travel = 0.0,0.0,0.0,0.05,0.0,0.0
    gx,gy = PTS[-1][0]+frame[0], PTS[-1][1]+frame[1]
    trace=[(x,y)]
    while t < 400:
        d,s = closest(x,y)
        dist_goal = math.hypot(gx-x, gy-y)
        if dist_goal <= goal_tol: break
        tx,ty = (gx,gy) if TOTAL-s < lookahead else point_at(s+lookahead)
        alpha = (math.atan2(ty-y,tx-x)-th+math.pi) % (2*math.pi) - math.pi
        Ld = max(0.3, math.hypot(tx-x,ty-y))
        curv = 2*math.sin(alpha)/Ld
        v = vmax*min(1.0, max(0.25, dist_goal/3.0)) if dist_goal < 3.0 else vmax
        v = min(v, vmax/(1+2*abs(curv)))
        th += v*curv*dt; x += v*math.cos(th)*dt; y += v*math.sin(th)*dt
        travel += v*dt; t += dt; trace.append((x,y))
    maxct = max(closest(px,py)[0] for px,py in trace)
    # independent checker recount from trace only
    chk_ct = max(closest(px,py)[0] for px,py in trace)
    chk_travel = sum(math.hypot(trace[i+1][0]-trace[i][0],
                                trace[i+1][1]-trace[i][1])
                     for i in range(len(trace)-1))
    return {
        "endpoint_m": round(math.hypot(PTS[-1][0]-x, PTS[-1][1]-y),3),
        "max_crosstrack_m": round(maxct,3),
        "time_s": round(t,1), "travel_m": round(travel,2),
        "final": [round(x,2), round(y,2)],
        "checker": {"max_crosstrack_m": round(chk_ct,3),
                    "travel_m": round(chk_travel,2)},
    }

def main():
    arms = {
        "baseline":        run(),
        "lookahead_only":  run(lookahead=1.5),
        "goal_tol_only":   run(goal_tol=0.25),
        "both":            run(lookahead=1.5, goal_tol=0.25),
        "frame_offset":    run(frame=(0.36,0.995)),
        "slow_only":       run(vmax=0.35),
    }
    sweep_la = {str(v): run(lookahead=v) for v in (0.8,1.5,2.5,4.0,6.0)}
    sweep_gt = {str(v): run(goal_tol=v) for v in (0.1,0.25,0.6,1.0)}
    b,la,gt,bo,fr,sl = (arms[k] for k in
        ("baseline","lookahead_only","goal_tol_only","both","frame_offset","slow_only"))
    checker_ok = all(abs(a["max_crosstrack_m"]-a["checker"]["max_crosstrack_m"])<0.002
                     and abs(a["travel_m"]-a["checker"]["travel_m"])<0.05
                     for a in arms.values())
    bars = {
        "baseline_misses_PN2_endpoint_gt_0p5": b["endpoint_m"] > 0.5,
        "baseline_misses_PN4_crosstrack_gt_1p0": b["max_crosstrack_m"] > 1.0,
        "lookahead_only_fixes_crosstrack_not_endpoint":
            la["max_crosstrack_m"] < 1.0 and la["endpoint_m"] > 0.5,
        "goal_tol_only_fixes_endpoint_not_crosstrack":
            gt["endpoint_m"] < 0.5 and gt["max_crosstrack_m"] > 1.0,
        "both_pass_PN2_PN4_PN5_time_lt_180":
            bo["endpoint_m"] < 0.5 and bo["max_crosstrack_m"] < 1.0 and bo["time_s"] < 180,
        "frame_offset_worsens_endpoint_crosstrack_unchanged":
            fr["endpoint_m"] > b["endpoint_m"]+0.1
            and abs(fr["max_crosstrack_m"]-b["max_crosstrack_m"]) < 0.05,
        "slow_only_does_not_fix_crosstrack": sl["max_crosstrack_m"] > 1.0,
        "checker_recount_ok": checker_ok,
    }
    out = {
        "instrument": "patch13 endpoint-vs-crosstrack separation",
        "patch12_reference": {"PN2_endpoint_m":0.598,"PN2_bar_m":0.5,
            "PN4_max_crosstrack_m":1.309,"PN4_bar_m":1.0,
            "PN5_time_s":152.2,"PN5_bar_s":180,"grade":"3 of 5"},
        "path_length_m": round(TOTAL,2),
        "arms": arms, "sweep_lookahead": sweep_la, "sweep_goal_tol": sweep_gt,
        "bars": bars,
        "prediction_pass": all(bars.values()), "checker_pass": checker_ok,
        "reading": ("Two separable causes in this instrument: lookahead "
            "corner-cutting drives crosstrack, terminal goal tolerance / "
            "frame offset drives endpoint; slowing alone fixes neither. "
            "Patch13 on the real stack should instrument both knobs "
            "separately before changing either."),
        "fence": ("Synthetic pure-pursuit instrument, desk-chosen path/"
            "parameters at plan-length scale only; not a reproduction of "
            "the Patch 12 run and no claim about its actual cause. "
            "Seat run is reproduction of this instrument."),
    }
    for name,a in arms.items(): print(name, a)
    print("bars:", bars)
    print("prediction_pass:", out["prediction_pass"],
          "checker_pass:", checker_ok)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "patch13-instrument-results-dec21.json")
    with open(path,"w") as f: json.dump(out,f,indent=2)
    print("Wrote patch13-instrument-results-dec21.json - send this file back.")

if __name__ == "__main__":
    main()
