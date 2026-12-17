# Shared helpers for the repo test suite.
#
# Golden-output style: every test runs one of the REAL staged
# build scripts (in ../python/) as a subprocess and checks the
# numbers the script itself prints. The tests hold no planner
# logic of their own - if a build's numbers change, the tests
# fail, which is the point: the suite grades the artifacts.
import os
import subprocess
import sys
from pathlib import Path

STAGING_ROOT = Path(__file__).resolve().parents[1]
PYTHON_DIR = STAGING_ROOT / "python"


def run_script(script_name, workdir):
    """Run an included planner script and return its combined output.

    Runs with the same interpreter pytest is using, in a scratch
    working directory, with the headless plotting backend so a
    build's plt.show() can never block waiting for a window.
    """
    script = PYTHON_DIR / script_name
    assert script.exists(), f"staged script missing: {script}"
    env = dict(os.environ, MPLBACKEND="Agg")
    proc = subprocess.run(
        [sys.executable, str(script)],
        capture_output=True,
        text=True,
        cwd=str(workdir),
        env=env,
        timeout=180,
    )
    assert proc.returncode == 0, (
        f"{script_name} exited {proc.returncode}\n"
        f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
    )
    return proc.stdout
