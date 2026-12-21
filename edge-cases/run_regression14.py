import json, pathlib, subprocess, sys, time
ROOT=pathlib.Path(__file__).parent
CASES=[('latency', 'run_latency.py'), ('dynamic-actor', 'run_dynamic_actor.py'), ('localization', 'run_localization_offset.py'), ('safety-buffer', 'run_safety_buffer.py'), ('gps-loss', 'run_gps_loss.py'), ('gps-ekf', 'run_gps_ekf.py'), ('cellular-sensor', 'run_cellular_sensor.py'), ('traction-load-trailer', 'run_traction_load_trailer.py'), ('weather-light-snow-edge', 'run_weather_light_snow_edge.py'), ('stale-map', 'run_stale_map.py'), ('cpp-astar', 'run_cpp_astar.py'), ('prediction-module', 'run_prediction.py'), ('onboard-crawl', 'run_onboard_crawl.py'), ('mixed-hazard', 'run_mixed_hazard.py')]
rows=[]
for name,script in CASES:
    cwd=ROOT/"edge-cases"/name
    before={x.name:x.stat().st_mtime for x in cwd.glob("*-results.json")}
    t=time.time()
    try:
        p=subprocess.run([sys.executable,script],cwd=cwd,capture_output=True,text=True,timeout=180)
        rc=p.returncode; tail=(p.stdout+p.stderr)[-500:]
    except Exception as e:
        rc=-1; tail=repr(e)
    ok=rc==0; detail="exit "+str(rc); checks={}
    cands=[x for x in cwd.glob("*-results.json") if not x.name.startswith(("seat-","desk-"))]
    if cands:
        f=max(cands,key=lambda x:x.stat().st_mtime)
        try:
            d=json.loads(f.read_text())
            for k in ("prediction_pass","checker_pass","checker_all_ok"):
                if k in d: checks[k]=d[k]
            if checks: ok=ok and all(checks.values())
            if name=="dynamic-actor": ok=ok and bool(d.get("reached")) and d.get("collisions")==0
            if name=="localization": ok=ok and bool(d.get("rows"))
            if name=="cpp-astar": ok=ok and d.get("status")=="OK" and d.get("cpp",{}).get("cost")==672 and d.get("cpp",{}).get("path_cells")==55
            detail=str(checks or "structural")+" file="+f.name
        except Exception as e:
            ok=False; detail="bad json "+repr(e)
    else:
        ok=False; detail+=" no result json"
    rows.append({"case":name,"pass":bool(ok),"detail":detail,"seconds":round(time.time()-t,3),"tail":tail if not ok else ""})
    print(name,"PASS" if ok else "FAIL",detail,flush=True)
out={"target_seat":"3050","suite":"regression14","cases":rows,"passed":sum(r["pass"] for r in rows),"total":len(rows),"prediction_pass":all(r["pass"] for r in rows) and len(rows)==14,"checker_pass":all(r["pass"] for r in rows) and len(rows)==14}
(ROOT/"regression14-results.json").write_text(json.dumps(out,indent=2))
print(json.dumps({k:out[k] for k in ("passed","total","prediction_pass","checker_pass")},indent=2))
print("REGRESSION14 FINISHED - send regression14-results.json back")
raise SystemExit(0 if out["checker_pass"] else 1)
