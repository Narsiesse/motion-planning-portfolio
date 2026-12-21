import json, pathlib, subprocess, sys
ROOT=pathlib.Path(__file__).parent
CASES=[("latency","run_latency.py"),("dynamic-actor","run_dynamic_actor.py"),("localization","run_localization_offset.py"),("safety-buffer","run_safety_buffer.py"),("gps-loss","run_gps_loss.py"),("gps-ekf","run_gps_ekf.py"),("cellular-sensor","run_cellular_sensor.py"),("traction-load-trailer","run_traction_load_trailer.py"),("weather-light-snow-edge","run_weather_light_snow_edge.py"),("stale-map","run_stale_map.py")]
rows=[]
for name,script in CASES:
    cwd=ROOT/"edge-cases"/name
    p=subprocess.run([sys.executable,script],cwd=cwd,capture_output=True,text=True,timeout=120)
    ok=p.returncode==0
    detail="exit "+str(p.returncode)
    cands=[x for x in cwd.glob("*-results.json") if not x.name.startswith("seat-")]
    if cands:
        d=json.loads(max(cands,key=lambda x:x.stat().st_mtime).read_text())
        checks=[d.get(k) for k in ("prediction_pass","checker_pass","checker_all_ok") if k in d]
        if checks: ok=ok and all(checks)
        if name=="dynamic-actor": ok=ok and d.get("reached") and d.get("collisions")==0
        if name=="localization": ok=ok and bool(d.get("rows"))
        detail=str(checks or "structural")
    rows.append({"case":name,"pass":bool(ok),"detail":detail})
    print(name,"PASS" if ok else "FAIL",detail)
out={"target_seat":"3050","cases":rows,"passed":sum(r["pass"] for r in rows),"total":len(rows),"checker_pass":all(r["pass"] for r in rows)}
(ROOT/"regression-results.json").write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
raise SystemExit(0 if out["checker_pass"] else 1)
