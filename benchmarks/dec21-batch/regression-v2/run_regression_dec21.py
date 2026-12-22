"""Regression suite Dec 21: 14 Dec-20 edge cases + 12 Dec-21 cases.
Each case runs its own runner in its own folder; observed
prediction/checker status must match the registered expectation.
Three prediction cases are registered expected-miss (miss stands);
suite PASS means no case changed status in either direction.
Pure stdlib. Lap print per case."""
import json, os, pathlib, subprocess, sys, time
ROOT = pathlib.Path(__file__).parent
CASES = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
rows = []
for i, c in enumerate(CASES, 1):
    name, script, expected = c["case"], c["script"], c["expected_pass"]
    cwd = ROOT / "cases" / name
    for f in cwd.glob("*results*.json"):
        f.unlink()
    t = time.time()
    try:
        p = subprocess.run([sys.executable, script], cwd=cwd,
                           capture_output=True, text=True, encoding='utf-8', errors='replace',
                           env={**os.environ, 'PYTHONUTF8': '1'}, timeout=300)
        rc, tail = p.returncode, (p.stdout + p.stderr)[-600:]
    except Exception as e:
        rc, tail = -1, repr(e)
    observed, detail = None, "exit " + str(rc)
    cands = [x for x in cwd.glob("*results*.json")
             if not x.name.startswith(("seat-", "desk-"))]
    if cands:
        f = max(cands, key=lambda x: x.stat().st_mtime)
        try:
            d = json.loads(f.read_text(encoding='utf-8'))
            checks = {k: d[k] for k in ("prediction_pass", "checker_pass",
                      "checker_all_ok") if k in d}
            if checks:
                observed = all(checks.values())
            if name == "dynamic-actor":
                observed = bool(d.get("reached")) and d.get("collisions") == 0
            if name == "localization":
                observed = bool(d.get("rows"))
            if name == "cpp-astar":
                observed = bool(observed) and d.get("status") == "OK" \
                    and d.get("cpp", {}).get("cost") == 672 \
                    and d.get("cpp", {}).get("path_cells") == 55
            detail = str(checks or "structural") + " file=" + f.name
        except Exception as e:
            detail = "bad json " + repr(e)
    else:
        detail += " no result json"
    ok = observed is not None and observed == expected
    rows.append({"case": name, "expected_pass": expected,
                 "observed_pass": observed, "match": bool(ok),
                 "detail": detail, "seconds": round(time.time() - t, 3),
                 "tail": "" if ok else tail})
    print(f"[LAP {i}/{len(CASES)}] {name} "
          f"{'MATCH' if ok else 'CHANGED'} expected={expected} "
          f"observed={observed} {detail}", flush=True)

# Independent checker: recount matches from rows + re-read case JSONs.
recount = 0
for r in rows:
    cwd = ROOT / "cases" / r["case"]
    cands = [x for x in cwd.glob("*results*.json")
             if not x.name.startswith(("seat-", "desk-"))]
    if not cands:
        continue
    d = json.loads(max(cands, key=lambda x: x.stat().st_mtime).read_text(encoding='utf-8'))
    checks = {k: d[k] for k in ("prediction_pass", "checker_pass",
              "checker_all_ok") if k in d}
    obs = all(checks.values()) if checks else None
    if r["case"] == "dynamic-actor":
        obs = bool(d.get("reached")) and d.get("collisions") == 0
    if r["case"] == "localization":
        obs = bool(d.get("rows"))
    if r["case"] == "cpp-astar":
        obs = bool(obs) and d.get("status") == "OK" \
            and d.get("cpp", {}).get("cost") == 672 \
            and d.get("cpp", {}).get("path_cells") == 55
    if obs == r["expected_pass"] == r["observed_pass"]:
        recount += 1
matched = sum(r["match"] for r in rows)
out = {"target_seat": "3050", "suite": "regression-dec21-v2",
       "cases": rows, "matched": matched, "total": len(rows),
       "expected_miss_standing": [r["case"] for r in rows
                                  if not r["expected_pass"]],
       "checker_recount_matched": recount,
       "prediction_pass": matched == len(rows) == 26,
       "checker_pass": matched == len(rows) == 26 and recount == 26}
(ROOT / "regression-dec21-v2-results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps({k: out[k] for k in ("matched", "total",
      "expected_miss_standing", "prediction_pass", "checker_pass")}, indent=2))
print("RUN FINISHED - send regression-dec21-v2-results.json back")
raise SystemExit(0 if out["checker_pass"] else 1)
