"""BIB #37 runtime monitoring - single-command headless run
(automation standard).

    python run_all.py            (proxy mode, or strict if a
                                  validated train_features.csv sits
                                  beside the notebook)
    python run_all.py --smoke    (generator fixture smoke only)

Stages, all output tee'd to run-output/run_log.txt:
  1. Strict-input gate (informational, never fatal in proxy mode):
     if train_features.csv is absent, the gate is logged by name -
     STOP: TRAIN_FEATURES_NOT_FOUND is the strict mode's designed
     stop (code/train_features.py carries the producer spec); the
     notebook then runs in its labelled proxy mode, exactly as its
     build note registers. If the table IS present it is validated
     first (fence + frame counts) and any validation stop is fatal.
  2. Execute bib-runtime-monitoring.ipynb headlessly (jupyter
     nbconvert --execute); the executed copy lands in run-output/.
     On this desk VM there is no jupyter/nbconvert, so the stage
     stops by name (STOP: NOTEBOOK_EXECUTION_FAILED) - a desk-seat
     fact, not a package defect; the same cells were executed
     directly at build time and reproduced rm37_summary.json
     exactly.
  3. Summary: rm37_summary.json (and rm37_strict_summary.json in
     strict mode) copied into run-output/ and logged.

Re-running is safe: outputs are overwritten in place; the notebook
is deterministic on its existing input files.

Built with AI assistance (Beulah), directed, run, and reviewed by
Narsiesse - assistance labelled openly, per his standing rule.
"""
import json
import os
import shutil
import subprocess
import sys

PKG = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(PKG, "run-output")
LOG = os.path.join(OUT_DIR, "run_log.txt")
_logf = None


def log(*a):
    print(*a, flush=True)
    if _logf:
        print(*a, file=_logf, flush=True)


def run_printed(cmd, env=None):
    log("running:", " ".join(str(c) for c in cmd))
    r = subprocess.run([str(c) for c in cmd], capture_output=True,
                       text=True, env=env, cwd=PKG)
    if r.stdout:
        log(r.stdout.rstrip())
    if r.stderr:
        log(r.stderr.rstrip())
    log("--- exit code", r.returncode)
    return r.returncode


def main():
    global _logf
    os.makedirs(OUT_DIR, exist_ok=True)
    _logf = open(LOG, "a", encoding="utf-8")
    log("=" * 60)
    log("run_all: bib-runtime-monitoring-37")
    gen = os.path.join(PKG, "code", "train_features.py")
    if "--smoke" in sys.argv:
        rc = run_printed([sys.executable, gen, "--smoke"])
        log("run_all smoke complete" if rc == 0 else
            "run_all smoke FAILED")
        return rc
    table = os.path.join(PKG, "train_features.csv")
    if os.path.isfile(table):
        log("train_features.csv present - validating before strict "
            "mode")
        if run_printed([sys.executable, gen, "--validate",
                        table]) != 0:
            log("STOP: TRAIN_TABLE_INVALID - see validator stop "
                "above; strict mode does not run on an unvalidated "
                "table")
            return 2
        log("MODE strict (train-reference)")
    else:
        log("GATE: STOP: TRAIN_FEATURES_NOT_FOUND - no train table "
            "at this seat; strict mode stays gated by name and the "
            "notebook runs in labelled proxy mode (its registered "
            "desk mode). Producer spec: code/train_features.py.")
        log("MODE proxy (leave-one-date-out, labelled)")
    executed = os.path.join(OUT_DIR,
                            "bib-runtime-monitoring.executed.ipynb")
    rc = run_printed([sys.executable, "-m", "jupyter", "nbconvert",
                      "--to", "notebook", "--execute",
                      "--output", executed,
                      os.path.join(PKG,
                                   "bib-runtime-monitoring.ipynb")])
    if rc != 0:
        log("STOP: NOTEBOOK_EXECUTION_FAILED - see output above "
            "(on this desk VM jupyter/nbconvert is absent; the "
            "notebook route is the prep-env seat route)")
        return rc
    for name in ("rm37_summary.json", "rm37_strict_summary.json"):
        p = os.path.join(PKG, name)
        if os.path.isfile(p):
            shutil.copyfile(p, os.path.join(OUT_DIR, name))
            log("summary artefact:", name)
    s = json.load(open(os.path.join(PKG, "rm37_summary.json")))
    log("verdicts:", json.dumps(s["verdicts"]))
    log("run_all complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
