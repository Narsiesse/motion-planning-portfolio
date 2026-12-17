#!/usr/bin/env python3
"""Wiser Run 5 - run_all.py (AUTOMATION STANDARD).
One command, headless, captures subprocess output into
run-output/run_log.txt, resumable via markers, ends with a summary
artefact. Pure python3 + numpy (via the wiser-footprint package);
no seat-gated stage in this package.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "run-output")
LOG = os.path.join(OUT, "run_log.txt")
PY = sys.executable
STAGES = [('wiser-run5', ['code/wiser_run5.py'], 'must')]
SUMMARY_NAME = 'run_all_summary.json'


def main():
    os.makedirs(OUT, exist_ok=True)
    summary = {"package": 'wiser-run5', "stages": {}, "end_state": None}
    with open(LOG, "a") as log:
        def emit(s=""):
            print(s, flush=True)
            log.write(str(s) + "\n")
            log.flush()
        emit("=" * 70)
        emit("run_all started " + time.strftime("%Y-%m-%dT%H:%M:%S%z"))
        for name, argv, kind in STAGES:
            marker = os.path.join(OUT, ".stage-%s.done" % name)
            if os.path.exists(marker):
                emit("SKIP (marker exists): " + name)
                summary["stages"][name] = "skipped (already done)"
                continue
            emit("-" * 60)
            emit("STAGE " + name + ": " + " ".join(argv))
            r = subprocess.run([PY] + argv, cwd=HERE,
                               capture_output=True, text=True)
            emit(r.stdout.rstrip())
            if r.stderr.strip():
                emit("[stderr] " + r.stderr.rstrip()[-800:])
            stop_line = next((ln for ln in r.stdout.splitlines()
                              if "STOP:" in ln), None)
            if kind == "gate" and stop_line:
                emit("SEAT-GATED STOP recorded: " + stop_line)
                summary["stages"][name] = "gate-stop: " + stop_line
                summary["end_state"] = ("stopped at gated stage " + name
                                        + ": " + stop_line)
                break
            if r.returncode != 0 or "SMOKE PASS" not in r.stdout:
                emit("STAGE FAILED: " + name)
                summary["stages"][name] = "FAILED"
                summary["end_state"] = "failed at stage " + name
                break
            open(marker, "w").write(time.strftime("%Y-%m-%dT%H:%M:%S%z"))
            summary["stages"][name] = "done"
        else:
            summary["end_state"] = "all stages done or gate-stopped"
        emit("END STATE: " + str(summary["end_state"]))
        json.dump(summary, open(os.path.join(OUT, SUMMARY_NAME), "w"),
                  indent=1)
        emit("summary written: run-output/" + SUMMARY_NAME)
    print("run_all end state:", summary["end_state"])


if __name__ == "__main__":
    main()
