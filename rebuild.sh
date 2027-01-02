#!/usr/bin/env bash
# rebuild.sh — the one-command entry point for this repo.
#
# From a clean clone, on a plain Linux machine, this script:
#   1. checks the pinned Python (3.12 — the version the graded
#      record was produced under; recorded reference: 3.12.3),
#   2. verifies the two pinned Python packages in requirements.txt
#      (installing them from that file if they are missing),
#   3. runs the two graded proof runs from GETTING-STARTED.md —
#      the turn checker and the gate-encounter behaviour layer —
#      and checks their verdicts, not just their exit codes,
#   4. reports the state of the ROS 2 / Gazebo layer in plain
#      words (it detects; it does not install that layer),
#   5. prints a graded summary of what ran, what passed, and what
#      this entry point does not cover.
#
# Every unmet prerequisite stops the script at once, with a nonzero
# exit and a plain-language line naming what failed and what to
# install. Nothing here fails silently — that is the point of the
# script.
#
# Verification grade for this script itself, stated once: the
# Python layer below was run end to end at the desk from a clean
# copy before this file was frozen (grade a). The ROS-layer
# detection was written at the desk and reports honestly, but its
# "present" path has not been exercised on a seat (grade b).

set -u
cd "$(dirname "$0")"

PIN_PY_MAJOR=3
PIN_PY_MINOR=12
PIN_PY_REF="3.12.3"

stop() {
    echo ""
    echo "REBUILD STOPPED — $1"
    echo "  Fix: $2"
    exit 1
}

echo "=================================================="
echo " Rebuild: yard planning and validation repo"
echo "=================================================="

# --- 1. Python ---------------------------------------------------
if ! command -v python3 >/dev/null 2>&1; then
    stop "no python3 found on this machine." \
         "install Python ${PIN_PY_MAJOR}.${PIN_PY_MINOR} (recorded reference: ${PIN_PY_REF}), then re-run ./rebuild.sh"
fi
PY_VER="$(python3 -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])')"
PY_MAJ="$(python3 -c 'import sys; print(sys.version_info[0])')"
PY_MIN="$(python3 -c 'import sys; print(sys.version_info[1])')"
if [ "$PY_MAJ" != "$PIN_PY_MAJOR" ] || [ "$PY_MIN" != "$PIN_PY_MINOR" ]; then
    stop "Python ${PY_VER} found; this repo's graded record was produced under Python ${PIN_PY_MAJOR}.${PIN_PY_MINOR} (reference ${PIN_PY_REF})." \
         "install Python ${PIN_PY_MAJOR}.${PIN_PY_MINOR} and re-run ./rebuild.sh with it"
fi
echo " [ok] Python ${PY_VER} (pinned line: ${PIN_PY_MAJOR}.${PIN_PY_MINOR}, recorded reference ${PIN_PY_REF})"

# --- 2. Pinned packages ------------------------------------------
check_pkgs() {
    python3 - <<'PYEOF'
import importlib.metadata as md
import sys

pins = {"numpy": "1.26.4", "matplotlib": "3.6.3"}
bad = []
for name, pin in pins.items():
    try:
        got = md.version(name)
    except md.PackageNotFoundError:
        bad.append("%s is not installed (pinned: %s)" % (name, pin))
        continue
    if got != pin:
        bad.append("%s is %s (pinned: %s)" % (name, got, pin))
for line in bad:
    print(line)
sys.exit(1 if bad else 0)
PYEOF
}

if ! PKG_REPORT="$(check_pkgs)"; then
    echo " [..] Pinned packages not in place:"
    echo "$PKG_REPORT" | sed 's/^/      /'
    echo " [..] Installing from requirements.txt ..."
    if ! python3 -m pip install -r requirements.txt; then
        stop "pip could not install the pinned packages." \
             "run it by hand and read its error:  python3 -m pip install -r requirements.txt"
    fi
    if ! PKG_REPORT="$(check_pkgs)"; then
        echo "$PKG_REPORT" | sed 's/^/      /'
        stop "the pinned packages still do not match after install." \
             "check the versions by hand:  python3 -m pip list | grep -E 'numpy|matplotlib'  (pinned: numpy 1.26.4, matplotlib 3.6.3)"
    fi
fi
echo " [ok] numpy 1.26.4, matplotlib 3.6.3 (requirements.txt)"

# --- 3. The proof-run files are actually there --------------------
TURN_CHECKER="benchmarks/fields2cover/turn_checker.py"
ENCOUNTER="planning/flagship-yard/layers/behaviour-layer-run2-tree/behaviour-layer-run2-tree.py"
for f in "$TURN_CHECKER" "$ENCOUNTER"; do
    if [ ! -f "$f" ]; then
        stop "expected file missing from this clone: $f" \
             "re-clone the repo in full; a partial copy cannot run the graded proof"
    fi
done
echo " [ok] proof-run files present"

# --- 4. Proof run 1: the turn checker ------------------------------
echo ""
echo " --- Proof 1 of 2: the turn checker (Fields2Cover benchmark)"
LOG1="$(mktemp)"
if python3 "$TURN_CHECKER" >"$LOG1" 2>&1 && grep -q "SELF-TEST: PASS" "$LOG1"; then
    grep -E "gentle arc|tight arc|straight line|SELF-TEST" "$LOG1" | sed 's/^/  /'
    echo " [ok] turn checker: PASS (gentle arc PASS, tight arc FAIL at 2.00 m, straight PASS)"
else
    cat "$LOG1"
    stop "the turn checker did not return its recorded verdicts." \
         "read its output above; the recorded verdicts are in GETTING-STARTED.md"
fi
rm -f "$LOG1"

# --- 5. Proof run 2: the gate encounter -----------------------------
echo ""
echo " --- Proof 2 of 2: the gate-encounter behaviour layer"
LOG2="$(mktemp)"
if MPLBACKEND=Agg python3 "$ENCOUNTER" >"$LOG2" 2>&1 \
   && grep -q "A: 25 of 25 PASS" "$LOG2" \
   && grep -q "B: 25 of 25 PASS" "$LOG2" \
   && grep -q "C: 25 of 25 PASS" "$LOG2"; then
    grep -E "^  [ABC]: 25 of 25 PASS" "$LOG2" | sed 's/^/  /'
    echo " [ok] gate encounter: 75 of 75 PASS (25 timings x 3 behaviours)"
else
    tail -40 "$LOG2"
    stop "the gate-encounter run did not return its recorded verdict (75 of 75)." \
         "read its output above; the recorded verdict and its stated boundary are in GETTING-STARTED.md"
fi
rm -f "$LOG2"

# --- 6. The ROS 2 / Gazebo layer: detect and report ------------------
echo ""
echo " --- The simulation layer (ROS 2 / Gazebo): state of this machine"
ROS_FOUND=""
if [ -d /opt/ros ]; then
    ROS_FOUND="$(ls /opt/ros 2>/dev/null | tr '\n' ' ')"
fi
if [ -n "$ROS_FOUND" ]; then
    echo "  ROS found under /opt/ros: ${ROS_FOUND}"
    if command -v gz >/dev/null 2>&1; then
        echo "  Gazebo: $(gz sim --version 2>/dev/null | head -1)"
    else
        echo "  Gazebo: the gz tool is not on this shell's path (source the ROS setup file first: source /opt/ros/<distro>/setup.bash)"
    fi
    echo "  This script reports the layer; it does not install or grade it."
else
    echo "  Not present on this machine — and this script does not install it."
    echo "  The full-loop simulation work runs under a pinned stack:"
    echo "    Ubuntu 24.04 - ROS 2 Jazzy - Nav2 1.3.14 - Gazebo Sim 8.16.x"
    echo "  That layer is reproduced from the project's frozen run packs"
    echo "  (one pack per graded run: pinned versions, hash manifests, a"
    echo "  single RUN.sh), not from this repo clone. The full-loop record"
    echo "  itself is in full-loop/README.md."
fi

# --- 7. Graded summary ------------------------------------------------
echo ""
echo "=================================================="
echo " Summary"
echo "  Ran:     Python ${PY_VER}; pinned packages verified;"
echo "           turn checker; gate-encounter behaviour layer."
echo "  Passed:  turn checker SELF-TEST: PASS;"
echo "           gate encounter 75 of 75 (25 timings x 3 behaviours)."
echo "  Not covered by this entry point:"
echo "    - the ROS 2 / Gazebo full loop (pinned stack above;"
echo "      reproduced from the frozen run packs, not this clone);"
echo "    - the perception research code (its own heavier"
echo "      deep-learning environment, deliberately not pinned here);"
echo "    - the C++ ports (verified against their Python twins in"
echo "      their own records; they need a C++ toolchain)."
echo "=================================================="
