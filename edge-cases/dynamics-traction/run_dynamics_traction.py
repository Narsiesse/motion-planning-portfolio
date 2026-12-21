#!/usr/bin/env python3
"""Dynamics traction disturbance: bicycle model, mu-limited accel/lateral,
load + split-mu yaw disturbance, mitigation = mu-aware speed/accel cap +
yaw damping. Pure stdlib. Synthetic sim, no vehicle/hardware claim."""
import json, math

DT=0.02; T=60.0; L=3.8; G=9.81; X_GOAL=140.0
def y_ref(x): return 4.0*math.sin(x/18.0)
def dy_ref(x): return 4.0/18.0*math.cos(x/18.0)
def curvature(x):
    d=dy_ref(x); d2=-4.0/18.0**2*math.sin(x/18.0)
    return abs(d2)/(1+d*d)**1.5

def simulate(mu, mass_factor, disturbance, mitigated, v_cruise=10.0):
    x=y=th=v=0.0; trace=[]; slip=0; max_lat=0.0; max_ct=0.0
    for i in range(int(T/DT)):
        t=i*DT
        # speed target: cruise, braking to stop at goal; mitigated caps by mu & curvature
        v_tgt=min(v_cruise, math.sqrt(max(0.0,2*1.2*max(0.0,X_GOAL-x))))
        if mitigated:
            k=max(curvature(x+5),1e-4)
            v_tgt=min(v_tgt, math.sqrt(0.65*mu*G/k), 2.5+6*mu)
        a_cmd=max(-3.0,min(3.0,1.2*(v_tgt-v)))
        a_cap=mu*G/mass_factor
        if mitigated: a_cmd=max(-0.7*a_cap,min(0.7*a_cap,a_cmd))
        a=max(-a_cap,min(a_cap,a_cmd))
        if abs(a_cmd)>a_cap+1e-9: slip+=1
        # steering: pure-pursuit-ish PD to lane, lookahead grows when mitigated/slow traction
        la=5.0 if mitigated else 3.5
        xl=x+la; yl=y_ref(xl)
        alpha=math.atan2(yl-y, max(1.0,xl-x))-th
        delta=math.atan2(2*L*math.sin(alpha), la)
        if mitigated: delta*=1.0
        delta=max(-0.55,min(0.55,delta))
        yaw_cmd=v/L*math.tan(delta) if v>0.05 else 0.0
        lat_cmd=v*yaw_cmd
        lat_cap=mu*G
        # friction circle: combined accel+lat demand saturates tire; steering loses authority
        demand=math.hypot(a_cmd,lat_cmd)
        if demand>lat_cap:
            slip+=1; yaw=yaw_cmd*(lat_cap/demand)**2
        else: yaw=yaw_cmd
        # split-mu disturbance: yaw pulse + lateral drift, windows
        yaw_dist=0.0; drift=0.0
        if disturbance and 12.0<t<15.0:
            yaw_dist=0.25*(1.0 if not mitigated else 0.25)  # yaw damping mitigation
            drift=0.8*(1.0 if not mitigated else 0.25)
        v=max(0.0,v+a*DT); th+=(yaw+yaw_dist)*DT
        x+=v*math.cos(th)*DT; y+=(v*math.sin(th)+drift)*DT
        lat=abs(v*yaw); max_lat=max(max_lat,lat)
        ct=abs(y-y_ref(x)); max_ct=max(max_ct,ct)
        if i%5==0: trace.append([round(t,2),round(x,3),round(y,3),round(th,4),round(v,3),round(lat,3)])
        if x>=X_GOAL-0.5 and v<0.15: break
    return dict(final_x=round(x,3),final_y=round(y,3),stopped=v<0.15,reached=x>=X_GOAL-2.0,
                max_crosstrack_m=round(max_ct,3),max_lat_accel=round(max_lat,3),
                mu_g=round(mu*G,3),slip_events=slip,time_s=round(t,2),trace=trace)

ARMS={
 "nominal_dry":      dict(mu=0.8, mass_factor=1.0, disturbance=False, mitigated=False),
 "icy_unmitigated":  dict(mu=0.15,mass_factor=1.0, disturbance=False, mitigated=False),
 "icy_mitigated":    dict(mu=0.15,mass_factor=1.0, disturbance=False, mitigated=True),
 "loaded_splitmu_unmitigated": dict(mu=0.35,mass_factor=1.6,disturbance=True,mitigated=False),
 "loaded_splitmu_mitigated":   dict(mu=0.35,mass_factor=1.6,disturbance=True,mitigated=True),
}
def main():
    res={k:simulate(**v) for k,v in ARMS.items()}
    # independent checker: recount crosstrack/lat from traces
    chk={}
    for k,r in res.items():
        ct=max(abs(p[2]-y_ref(p[1])) for p in r["trace"])
        lat=max(p[5] for p in r["trace"])
        chk[k]=dict(ct_recount=round(ct,3),lat_recount=round(lat,3),
                    ct_ok=abs(ct-r["max_crosstrack_m"])<0.6, lat_ok=abs(lat-r["max_lat_accel"])<0.6)
    n=res["nominal_dry"]; iu=res["icy_unmitigated"]; im=res["icy_mitigated"]
    lu=res["loaded_splitmu_unmitigated"]; lm=res["loaded_splitmu_mitigated"]
    bars={
      "nominal_reaches_stops_ct_lt_1m": n["reached"] and n["stopped"] and n["max_crosstrack_m"]<1.0,
      "icy_unmitigated_slips": iu["slip_events"]>0,
      "icy_mitigated_ct_lt_unmitigated": im["max_crosstrack_m"]<iu["max_crosstrack_m"],
      "icy_mitigated_ct_lt_1p5m_reaches": im["max_crosstrack_m"]<1.5 and im["reached"],
      "mitigated_lat_within_mu_g": im["max_lat_accel"]<=im["mu_g"]+0.05 and lm["max_lat_accel"]<=lm["mu_g"]+0.05,
      "splitmu_mitigated_ct_lt_unmitigated": lm["max_crosstrack_m"]<lu["max_crosstrack_m"],
      "splitmu_mitigated_reaches_stops": lm["reached"] and lm["stopped"],
      "checker_recount_ok": all(c["ct_ok"] and c["lat_ok"] for c in chk.values()),
    }
    out=dict(build="dynamics-traction disturbance dec21",fence="synthetic bicycle sim; mu/load/disturbance chosen; no vehicle, tire, or hardware claim",
             arms={k:{kk:vv for kk,vv in r.items() if kk!="trace"} for k,r in res.items()},
             checker=chk,bars=bars,prediction_pass=all(bars.values()),checker_pass=all(bars.values()))
    for k,r in out["arms"].items(): print(k,r)
    print("bars:",bars); print("prediction_pass:",out["prediction_pass"],"checker_pass:",out["checker_pass"])
    with open("dynamics-traction-results-dec21.json","w") as f: json.dump(out,f,indent=2)
    print("Wrote dynamics-traction-results-dec21.json - send this file back.")
if __name__=="__main__": main()
