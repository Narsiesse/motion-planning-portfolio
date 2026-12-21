"""C++ A* port vs Python twin, gate -> B7, Dec 20, 2026. Runner v2.

Iteration reason (Dec 20 seat): LLVM and VS Build Tools install
without putting clang++/cl on PATH, and clang++ alone lacked MSVC
headers. v2 census also checks the standard install locations and
builds cl through vcvars64 so headers/libs are set. Bars, astar.cpp,
yard, checker, timing unchanged from v1.

Compiler census first (g++, clang++, cl). No compiler ->
BLOCKED_NO_COMPILER with census + install options, no fake numbers.
With compiler: build -O2 C++17, run, independent checker grades the
C++ path, cost/path/expanded compared to Python twin, latency
first-query + steady median/p95/max over 100 both sides.
Writes cpp-astar-results.json - send this file back."""
import glob, json, os, platform, shutil, statistics, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from yard_core import BLOCKED, START, B7, astar, check_path

HERE = Path(__file__).parent

KNOWN = {
    "clang++": [r"C:\Program Files\LLVM\bin\clang++.exe",
                r"C:\Program Files (x86)\LLVM\bin\clang++.exe"],
    "g++": [r"C:\msys64\ucrt64\bin\g++.exe",
            r"C:\msys64\mingw64\bin\g++.exe"],
    "cl": [r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\*\bin\Hostx64\x64\cl.exe",
           r"C:\Program Files\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\*\bin\Hostx64\x64\cl.exe",
           r"C:\Program Files\Microsoft Visual Studio\2022\*\VC\Tools\MSVC\*\bin\Hostx64\x64\cl.exe",
           r"C:\Program Files (x86)\Microsoft Visual Studio\2022\*\VC\Tools\MSVC\*\bin\Hostx64\x64\cl.exe"],
}

def find_compiler(name):
    p = shutil.which(name)
    if p:
        return p, "PATH"
    if platform.system() == "Windows":
        for pat in KNOWN[name]:
            hits = sorted(glob.glob(pat))
            if hits:
                return hits[-1], "known install location"
    return None, None

def vcvars_for(cl_path):
    # ...\VC\Tools\MSVC\<ver>\bin\Hostx64\x64\cl.exe
    # -> ...\VC\Auxiliary\Build\vcvars64.bat
    parts = Path(cl_path).parts
    try:
        i = [x.lower() for x in parts].index("vc")
    except ValueError:
        return None
    cand = Path(*parts[:i+1]) / "Auxiliary" / "Build" / "vcvars64.bat"
    return str(cand) if cand.exists() else None

def census():
    found = {}
    for name in ("g++", "clang++", "cl"):
        p, how = find_compiler(name)
        ver = None
        if p and name != "cl":
            try:
                out = subprocess.run([p, "--version"], capture_output=True,
                                     text=True, timeout=20)
                lines = (out.stdout + out.stderr).strip().splitlines()
                ver = lines[0] if lines else "present"
            except Exception as e:
                ver = f"present, version probe failed: {e}"
        elif p:
            ver = "present (version read at build; cl needs vcvars env)"
        found[name] = {"path": p, "found_via": how, "version": ver}
    return found

def build(name, path):
    exe = HERE / ("astar_cpp.exe" if platform.system() == "Windows" else "astar_cpp")
    src = str(HERE / "astar.cpp")
    if name == "cl":
        args = f'"{path}" /O2 /std:c++17 /EHsc "{src}" /Fe:"{exe}"'
        vc = vcvars_for(path)
        line = f'call "{vc}" >nul && {args}' if vc else args
        cmd = ["cmd", "/c", line]
    else:
        cmd = [path, "-O2", "-std=c++17", "-o", str(exe), src]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300,
                       cwd=HERE)
    return exe, cmd, r

def py_timing():
    t0 = time.perf_counter()
    path, cost, expanded = astar(BLOCKED, START, B7)
    first_ms = (time.perf_counter() - t0) * 1000
    times = []
    for _ in range(100):
        a = time.perf_counter(); astar(BLOCKED, START, B7)
        times.append((time.perf_counter() - a) * 1000)
    times.sort()
    return path, cost, expanded, first_ms, times

def main():
    comp = census()
    result = {"target_seat": "3050", "route": "gate->B7",
              "one_variable": "language port Python->C++; yard/planner/"
                              "checker/timing protocol fixed",
              "python": platform.python_version(),
              "platform": platform.platform(),
              "compiler_census": comp}
    order = ("cl", "clang++", "g++") if platform.system() == "Windows" \
        else ("g++", "clang++", "cl")
    candidates = [n for n in order if comp[n]["path"]]
    chosen = candidates[0] if candidates else None
    if not chosen:
        result["status"] = "BLOCKED_NO_COMPILER"
        result["install_options"] = [
            "winget install LLVM.LLVM  (clang++, smallest)",
            "winget install MSYS2.MSYS2 then pacman -S mingw-w64-ucrt-x86_64-gcc",
            "Visual Studio Build Tools (cl) - heaviest",
        ]
        result["note"] = "No compiler on PATH; no numbers faked. " \
                         "Install one, reopen terminal, rerun RUN.cmd."
        result["prediction_pass"] = False
        result["checker_pass"] = False
        (HERE / "cpp-astar-results.json").write_text(json.dumps(result, indent=2))
        print(json.dumps(result, indent=2))
        print("BLOCKED_NO_COMPILER - send cpp-astar-results.json back.")
        return
    attempts = []
    exe = cmd = r = None
    for name in candidates:
        exe, cmd, r = build(name, comp[name]["path"])
        attempts.append({"compiler": name, "returncode": r.returncode,
                         "stderr_tail": r.stderr[-500:]})
        if r.returncode == 0:
            chosen = name
            break
    result["build_attempts"] = attempts
    result["compiler_used"] = chosen
    result["build_cmd"] = " ".join(cmd)
    if r.returncode != 0:
        result["status"] = "BUILD_FAILED"
        result["build_stdout"] = r.stdout[-2000:]
        result["build_stderr"] = r.stderr[-2000:]
        result["prediction_pass"] = False
        result["checker_pass"] = False
        (HERE / "cpp-astar-results.json").write_text(json.dumps(result, indent=2))
        print(json.dumps(result, indent=2))
        print("BUILD_FAILED - send cpp-astar-results.json back.")
        return
    run = subprocess.run([str(exe)], capture_output=True, text=True, timeout=120)
    cpp = json.loads(run.stdout.strip().splitlines()[-1])
    cpp_path = [tuple(c) for c in cpp.pop("path")]
    ok, reasons, chk_cost = check_path(BLOCKED, cpp_path, START, B7)
    py_path, py_cost, py_exp, py_first, py_times = py_timing()
    py = {"path_cells": len(py_path), "cost": py_cost, "expanded": py_exp,
          "first_query_ms": round(py_first, 3),
          "steady_median_ms": round(statistics.median(py_times), 3),
          "steady_p95_ms": round(py_times[94], 3),
          "steady_max_ms": round(py_times[99], 3)}
    cpp_r = {k: (round(v, 3) if isinstance(v, float) else v)
             for k, v in cpp.items()}
    ratio = round(py["steady_median_ms"] / cpp_r["steady_median_ms"], 2) \
        if cpp_r["steady_median_ms"] else None
    result.update({
        "status": "OK", "cpp": cpp_r, "python_twin": py,
        "steady_median_speedup_x": ratio,
        "checker": {"cpp_path_ok": ok, "reasons": reasons,
                    "recomputed_cost": chk_cost},
        "bars": {
            "cpp_reaches_b7_checker_pass": ok,
            "cost_matches_python_672": cpp_r["cost"] == py_cost == 672,
            "path_cells_match_python_55": cpp_r["path_cells"] == len(py_path) == 55,
            "expanded_matches_python": cpp_r["expanded"] == py_exp,
            "cpp_steady_median_lt_python": cpp_r["steady_median_ms"] < py["steady_median_ms"],
            "cpp_steady_median_lt_1ms": cpp_r["steady_median_ms"] < 1.0,
            "independent_checker_pass": ok and chk_cost == cpp_r["cost"],
        },
    })
    result["prediction_pass"] = all(result["bars"].values())
    result["checker_pass"] = result["bars"]["independent_checker_pass"]
    (HERE / "cpp-astar-results.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))
    print("Wrote cpp-astar-results.json - send this file back.")

if __name__ == "__main__":
    main()
