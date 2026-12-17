#!/usr/bin/env python3
"""Automation standard runner for this package: execute the notebook
headlessly end-to-end via jupyter nbconvert --execute, tee all output
to run-output/run_log.txt, and leave the executed notebook beside it.

    python3 run_all.py

Idempotent: re-running overwrites run-output/ artefacts only. The
notebook's own guards decide what a run may do (for this package the
acquisition guard refuses every download while DOWNLOAD_AUTHORIZED is
False, and the run cell stops on the same name -- a logged stop is the
correct outcome until the authorized download day).

Built with AI assistance (Beulah), directed, run, and reviewed by
Narsiesse -- assistance labelled openly, per his standing rule.
"""
import glob
import os
import subprocess
import sys
from datetime import datetime, timezone

PKG = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(PKG, "run-output")


def main():
    os.makedirs(OUT, exist_ok=True)
    nbs = sorted(glob.glob(os.path.join(PKG, "*.ipynb")))
    if len(nbs) != 1:
        print("STOP: EXPECTED_ONE_NOTEBOOK found %d" % len(nbs))
        return 2
    nb = nbs[0]
    stem = os.path.splitext(os.path.basename(nb))[0]
    cmd = ["jupyter", "nbconvert", "--to", "notebook", "--execute",
           "--output-dir", OUT, "--output", stem + "-executed.ipynb", nb]
    stamp = datetime.now(timezone.utc).isoformat()
    lines = ["run_all: %s" % stamp, "cmd: %s" % " ".join(cmd)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=PKG)
        lines += ["--- stdout ---", r.stdout, "--- stderr ---", r.stderr,
                  "returncode: %d" % r.returncode]
        rc = r.returncode
    except FileNotFoundError as e:
        lines += ["STOP: JUPYTER_NOT_FOUND (%s)" % e,
                  "install jupyter/nbconvert at the seat, then re-run"]
        rc = 2
    text = "\n".join(lines) + "\n"
    print(text)
    with open(os.path.join(OUT, "run_log.txt"), "w") as f:
        f.write(text)
    return rc


if __name__ == "__main__":
    sys.exit(main())
