# Behaviour layer - Yard A - RUN 2
# THE SAME GATE ENCOUNTER AS A FINITE
# STATE MACHINE.
#
#
# The third notation for his decision
# tree, completing the standard trio
# of Ogren's KTH lecture line on
# behaviour trees: decision tree, finite
# state machine, behaviour tree. Same
# problem, same rules, same judge:
# his foundation (no driver wants a
# collision), entry waits until the
# exit rig has PASSED THE GATE (step
# 161), the exit ladder (city horn,
# highway horn, stop and walk over,
# back-out), same stated constants,
# same lines.
#
# What changes is the FORM. The
# decision tree build wrote three
# timeline builders, one per entering-
# driver behaviour. The BT build wrote
# one reactive tree that re-decides
# every tick and needed latches for
# conditions about the past. This
# build writes ONE state machine: a
# named state for every phase of the
# encounter, an explicit transition
# table (state + event -> next state
# + the commands issued), ticked once
# per time unit. The machine is a
# Mealy machine - the commands ride
# on the transitions. State is not
# something this form has to bolt on:
# being IN a state is the memory.
#
# The ENTRY DRIVER is the simulated
# world, exactly as in the BT build:
# his disposition - courteous, stops
# at the city horn, stops only at the
# highway horn - decides whether he
# obeys a hold or a horn stop. The
# world code (their_delta / our_delta)
# is carried over from
# bt-backward-chained.py unchanged, so
# all three deciders face the
# identical world.
#
# GRADING: every run is graded by the
# ORIGINAL build's own evaluate()
# (joint checker + trace discipline +
# the port's checker on our timeline)
# - this build brings no judge of its
# own. Its traces are compared against
# the original build's recorded
# results (RES_A / RES_B / RES_C), the
# same comparison the BT build made.
# --- CELL ---
import contextlib
import importlib.util
import io
import os

import matplotlib.figure

HERE = os.path.dirname(os.path.abspath(__file__))
TREE_DIR = os.path.join(
    HERE, "..", "behaviour-layer-run2-tree")

# Load the original tree build for its
# lines, judges and constants - one
# source of truth. Its picture step is
# stubbed while it loads (the same
# trick that build plays on its own
# children), so no kept file is
# rewritten.
_savefig = matplotlib.figure.Figure.savefig
matplotlib.figure.Figure.savefig = \
    lambda self, *a, **k: None


def _load(name, path):
    spec = importlib.util.spec_from_file_location(
        name, path)
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


TREE = _load("orig_tree", os.path.join(
    TREE_DIR, "behaviour-layer-run2-tree.py"))
matplotlib.figure.Figure.savefig = _savefig

FIN = TREE.FIN            # our last step
LAST = TREE.LAST          # their last step
G_PASS = TREE.G_PASS      # the release: 161
CITY_AT = TREE.CITY_AT    # horn at their 1
HW_GAP = TREE.HW_GAP      # highway +2
S_STOP = TREE.S_STOP      # their stop: 6
TALK = TREE.TALK          # walk-over: 30
SWEEP = TREE.SWEEP

print("Loaded the original tree build's"
      " lines, judges and constants.")
print(f"  release (gate pass) step"
      f" {G_PASS}; ladder constants CITY"
      f" {CITY_AT} / HW +{HW_GAP} / their"
      f" stop {S_STOP} / talk {TALK}")
# --- CELL ---


# THE MACHINE - states, commands,
# events, and the transition table.
# One state per phase of the encounter.
# Read the table top to bottom and you
# read the encounter in his order:
# courtesy first, then the horns, then
# the ladder.
CLEAR = "CLEAR"
APPROACH = "APPROACH"
GATE_HOLD = "GATE_HOLD"
CITY_HORN = "CITY_HORN"
TO_SAFE = "TO_SAFE"
WALKOVER = "WALKOVER"
BACK_OUT = "BACK_OUT"
EXIT_COMPLETES = "EXIT_COMPLETES"
COMPLETING = "COMPLETING"

# Commands. Ours: ADVANCE / HOLD.
# Theirs: ADVANCE / HOLD / BACK, and
# the protocol commands the world (the
# other driver) may or may not obey -
# the same command set as the BT build.
ADV = "ADVANCE"
HOLD = "HOLD"
BACK = "BACK"
ABSENT = "ABSENT"        # not arrived yet
HOLD_GATE = "HOLD_GATE"  # wait at the gate
STOP_HORN = "STOP_HORN"  # stop, city horn
BRAKE = "BRAKE"          # brake to a stop

# (state, event) -> (next state, our
# command, their command). This table
# IS the decider; everything else is
# the world and the judge.
TRANSITIONS = {
    # No encounter: the entering rig is
    # already inside, ahead of us (the
    # sweep's offset -90). Both drive.
    (CLEAR, "DRIVE"):
        (CLEAR, ADV, ADV),
    # Our exit is running; the entering
    # rig has not arrived yet.
    (APPROACH, "NO_ARRIVAL"):
        (APPROACH, ADV, ABSENT),
    # It arrives while our exit is
    # still short of the gate pass:
    # the gate hold begins.
    (APPROACH, "ARRIVED_CONFLICT"):
        (GATE_HOLD, ADV, HOLD_GATE),
    # It arrives at or after the gate
    # pass - nothing left to wait for:
    # released on arrival.
    (APPROACH, "ARRIVED_CLEAR"):
        (COMPLETING, ADV, ADV),
    # Holding at the gate, exit not yet
    # past: keep holding.
    (GATE_HOLD, "HELD"):
        (GATE_HOLD, ADV, HOLD_GATE),
    # Holding, and our combo has PASSED
    # THE GATE: release him.
    (GATE_HOLD, "RELEASE"):
        (COMPLETING, ADV, ADV),
    # He entered anyway, exit not yet
    # past: SIGHT + CITY HORN (the tick
    # records t_h, the horn time).
    (GATE_HOLD, "ENTERED"):
        (CITY_HORN, ADV, STOP_HORN),
    # He entered, but our combo has
    # already passed the gate - the
    # release was already due; the
    # encounter is over.
    (GATE_HOLD, "ENTERED_LATE"):
        (COMPLETING, ADV, ADV),
    # He stopped at the city horn; we
    # proceed past his stopped pose.
    (CITY_HORN, "STOPPED_AT_HORN"):
        (CITY_HORN, ADV, STOP_HORN),
    # We passed the gate while he sat
    # at the horn: release him.
    (CITY_HORN, "PASS_US"):
        (COMPLETING, ADV, ADV),
    # He is still rolling HW_GAP steps
    # after the city horn: HIGHWAY HORN
    # (recorded on the transition), we
    # drive to our last safe point -
    # searched by the original build's
    # own search on this transition -
    # and he brakes.
    (CITY_HORN, "ROLLS_ON"):
        (TO_SAFE, ADV, BRAKE),
    # En route to the safe point.
    (TO_SAFE, "EN_ROUTE_ADV"):
        (TO_SAFE, ADV, BRAKE),
    # We are at the safe point; he is
    # still braking to his stop.
    (TO_SAFE, "EN_ROUTE_HOLD"):
        (TO_SAFE, HOLD, BRAKE),
    # The search found no safe point -
    # never fired in these sweeps (the
    # search answered at every ladder
    # timing in both prior builds); if
    # it ever fires, both rigs hold and
    # the run guard names it.
    (TO_SAFE, "NO_SAFE_STOP"):
        (TO_SAFE, HOLD, BRAKE),
    # Both rigs stopped - the state
    # that cannot collide (the tick
    # records t_both).
    (TO_SAFE, "BOTH_STOPPED"):
        (WALKOVER, HOLD, HOLD),
    # The walk-over: our driver is out,
    # calmly communicating. TALK ticks.
    (WALKOVER, "TALKING"):
        (WALKOVER, HOLD, HOLD),
    # Talk done: he backs out along his
    # own line to the gate hold. The
    # exiting rig never reverses.
    (WALKOVER, "TALK_DONE"):
        (BACK_OUT, HOLD, BACK),
    (BACK_OUT, "BACKING"):
        (BACK_OUT, HOLD, BACK),
    # He is back at the gate hold; our
    # exit completes from the safe
    # point. He waits at the hold.
    (BACK_OUT, "AT_HOLD"):
        (EXIT_COMPLETES, ADV, HOLD),
    (EXIT_COMPLETES, "FINISHING"):
        (EXIT_COMPLETES, ADV, HOLD),
    # Our exit is finished: he proceeds
    # in from the hold.
    (EXIT_COMPLETES, "EXIT_DONE"):
        (COMPLETING, ADV, ADV),
    # Both rigs drive their lines home.
    (COMPLETING, "DRIVE"):
        (COMPLETING, ADV, ADV),
}


class Machine:
    """The encounter's state, carried
    between ticks: the current state,
    the clock, the horn time, the
    searched safe point, the
    both-stopped time. In the BT build
    this memory lived on a blackboard
    and needed latches; here it is just
    where the machine is."""
    pass


# INSTANTANEOUS transitions: a state
# whose only job is to wait for a
# condition may be ENTERED with that
# condition already true - then the
# machine passes through it in the
# same tick, and the commands of the
# transition it lands on are the
# tick's commands. (EXIT_COMPLETES is
# the one such state here: it is
# entered when the entering rig
# reaches the gate hold, and the safe
# point the search answers is the
# target itself - the exit is already
# finished at the moment of entry.
# Without the pass-through, the first
# run of this build spent one extra
# tick in EXIT_COMPLETES at every
# ladder timing: variant C's traces
# ran one tick long in the completion
# phase - home at offset 151 was
# t=301 against the original's 300 -
# with every verdict and closest
# separation unchanged. The pass-
# through is the standard FSM reading
# of an instantaneous transition, and
# it is the same fall-through the BT
# build's Sequence performs when a
# child succeeds into the next child
# within one tick.)
INSTANT = {(EXIT_COMPLETES, "EXIT_DONE")}


def event(m):
    """What is true at this tick, in
    the current state's own terms. The
    checks inside CITY_HORN run in the
    table's order: escalation (he rolls
    on) is tested before the release
    (we passed the gate) - the same
    order the BT's Fallback tried its
    ways."""
    s = m.state
    if s == APPROACH:
        if m.their is None:
            return "NO_ARRIVAL"
        return ("ARRIVED_CLEAR"
                if m.our >= G_PASS
                else "ARRIVED_CONFLICT")
    if s == GATE_HOLD:
        if m.their > 0:
            return ("ENTERED_LATE"
                    if m.our >= G_PASS
                    else "ENTERED")
        return ("RELEASE"
                if m.our >= G_PASS
                else "HELD")
    if s == CITY_HORN:
        if m.t - m.t_h >= HW_GAP \
                and m.their > CITY_AT:
            return "ROLLS_ON"
        if m.our >= G_PASS:
            return "PASS_US"
        return "STOPPED_AT_HORN"
    if s == TO_SAFE:
        if m.j_stop is None:
            return "NO_SAFE_STOP"
        if m.our == m.j_stop \
                and m.their == S_STOP:
            return "BOTH_STOPPED"
        return ("EN_ROUTE_ADV"
                if m.our < m.j_stop
                else "EN_ROUTE_HOLD")
    if s == WALKOVER:
        return ("TALK_DONE"
                if m.t - m.t_both >= TALK
                else "TALKING")
    if s == BACK_OUT:
        return ("AT_HOLD" if m.their == 0
                else "BACKING")
    if s == EXIT_COMPLETES:
        return ("EXIT_DONE" if m.our == FIN
                else "FINISHING")
    return "DRIVE"    # CLEAR / COMPLETING
# --- CELL ---


# THE WORLD - the other driver, carried
# over from bt-backward-chained.py
# unchanged. His disposition decides
# whether he obeys: a hold at the gate
# (courteous only), a stop at the city
# horn (courteous and city), a brake
# after the highway horn (all three -
# the foundation). After the walk-over
# he cooperates: the back-out and the
# final entry are obeyed by every
# disposition (the world code below
# has no disposition check on ADV /
# BACK - as in the BT build, the
# cooperation is in what the decider
# asks for, and when).
def their_delta(cmd, m):
    s = m.their
    if cmd == ADV:
        return 1 if s < LAST else 0
    if cmd == BACK:
        return -1 if s > 0 else 0
    if cmd == HOLD_GATE:
        if m.disposition == "courteous":
            return 0
        return 1 if s < LAST else 0
    if cmd == STOP_HORN:
        if m.disposition == "highway":
            return 1 if s < LAST else 0
        return 0
    if cmd == BRAKE:
        if m.disposition == "highway":
            return 1 if s < S_STOP else 0
        return 0
    return 0    # HOLD / ABSENT


def our_delta(cmd, m):
    if cmd == ADV:
        return 1 if m.our < FIN else 0
    return 0


def run_encounter(disposition, off):
    """One encounter, driven by the
    state machine. Produces the two
    index traces in the original
    build's format."""
    m = Machine()
    m.disposition = disposition
    m.off = off
    m.our = 0
    m.t = 0
    m.t_h = None
    m.horn_hw = False
    m.j_stop = None
    m.t_both = None
    if off < 0:
        m.their = min(-off, LAST)
        m.state = CLEAR
    elif off == 0:
        m.their = 0
        m.state = APPROACH
    else:
        m.their = None
        m.state = APPROACH
    oi, ii = [m.our], [m.their]
    while not (m.our == FIN
               and m.their == LAST):
        ev = event(m)
        # Fire the tick's transition,
        # then follow any instantaneous
        # transition it lands on (see
        # INSTANT above); the commands
        # of the last transition fired
        # are the tick's commands.
        while True:
            nxt, oc, tc = \
                TRANSITIONS[(m.state, ev)]
            # Actions on transitions: the
            # horn time, the highway horn
            # and the safe-point search,
            # the both-stopped time.
            if (m.state, ev) == \
                    (GATE_HOLD, "ENTERED"):
                m.t_h = m.t
            if (m.state, ev) == \
                    (CITY_HORN, "ROLLS_ON"):
                m.horn_hw = True
                j, _r = TREE.search_stop(off)
                m.j_stop = j
            if (m.state, ev) == \
                    (TO_SAFE, "BOTH_STOPPED"):
                m.t_both = m.t
            m.state = nxt
            ev = event(m)
            if (m.state, ev) not in INSTANT:
                break
        m.our += our_delta(oc, m)
        if m.their is None:
            m.their = 0 if m.t + 1 == off \
                else None
        else:
            m.their += their_delta(tc, m)
        m.t += 1
        oi.append(m.our)
        ii.append(m.their)
        if m.t > 3000:
            raise RuntimeError(
                f"no termination: {disposition}"
                f" at offset {off} (state"
                f" {m.state})")
    return oi, ii, m
# --- CELL ---


# THE SWEEPS - the three dispositions
# through the state machine, graded by
# the original build's evaluate(),
# compared against the original build's
# recorded results (RES_A / RES_B /
# RES_C) - the same table the BT build
# printed.
VARIANTS = [("A", "courteous", TREE.RES_A),
            ("B", "city", TREE.RES_B),
            ("C", "highway", TREE.RES_C)]
SUMMARY = {}
for tag, disp, orig in VARIANTS:
    print(f"VARIANT {tag} - disposition:"
          f" {disp} (FSM decider)")
    print("  off  verdict  closest (m) @t  "
          " original      traces")
    npass = 0
    worst = None
    nmatch = 0
    for off in SWEEP:
        oi, ii, m = run_encounter(disp, off)
        r = TREE.evaluate(oi, ii)
        o = orig[off]
        same = (oi == o.get("oi")
                and ii == o.get("ii"))
        if same:
            nmatch += 1
        if r["ok"]:
            npass += 1
        if worst is None \
                or r["min_sep"] < worst:
            worst = r["min_sep"]
        flag = "" if (r["ok"] == o["ok"] and
                      round(r["min_sep"], 2)
                      == round(o["min_sep"], 2)) \
            else "   <-- DIFFERS"
        print(f"  {off:4d}  "
              f"{'PASS' if r['ok'] else 'FAIL'}"
              f"    {r['min_sep']:.2f}"
              f" @{r['min_t']}   "
              f"{'PASS' if o['ok'] else 'FAIL'}"
              f" {o['min_sep']:.2f}   "
              f"{'identical' if same else 'different'}"
              f"{flag}")
    ow = min(orig[o]["min_sep"] for o in SWEEP)
    SUMMARY[tag] = (npass, worst, nmatch)
    print(f"  {tag}: FSM {npass} of"
          f" {len(SWEEP)} PASS, worst"
          f" {worst:.2f} m | original"
          f" {sum(1 for o in SWEEP if orig[o]['ok'])}"
          f" of {len(SWEEP)} PASS, worst"
          f" {ow:.2f} m | traces identical"
          f" at {nmatch} of {len(SWEEP)}"
          f" offsets")
# --- CELL ---


# THE HEADLINE SYNC IN FULL - offset
# 151, the full ladder through the
# state machine: the event times read
# off the traces and the machine's own
# records.
_oi, _ii, _m = run_encounter("highway", 151)
_t_h = _m.t_h
_t_hw = _t_h + HW_GAP
_t_stop = next(t for t, i in enumerate(_ii)
               if i == S_STOP)
_t_back_end = next(
    t for t in range(_m.t_both + TALK,
                     len(_ii))
    if _ii[t] == 0)
print("Offset 151, the ladder through"
      " the state machine:")
print(f"  city horn t={_t_h} (they roll"
      f" on); highway horn t={_t_hw}; they"
      f" brake to their step {S_STOP} at"
      f" t={_t_stop}; our last safe point"
      f" is step {_m.j_stop}; both"
      f" stopped from t={_m.t_both}; the"
      f" walk-over runs {TALK}; their"
      f" back-out reaches the gate hold"
      f" at t={_t_back_end}; home at"
      f" t={len(_oi) - 1}.")
_r151 = TREE.evaluate(_oi, _ii)
print(f"  graded by the original judge:"
      f" {'PASS' if _r151['ok'] else 'FAIL'}"
      f", closest {_r151['min_sep']:.2f} m"
      f" at t={_r151['min_t']} (original:"
      f" PASS, 0.61 m at t=156).")

# THE KNOWN FORK - offset 161, variant
# C, where the BT build's trace parted
# from the original's (BT record: PASS,
# 0.67 m at t=163, total 252; original:
# PASS, 0.67 m at t=207, total 300).
# At 161 the enterer arrives in the
# very step our combo completes the
# gate pass. The state machine reads
# it the same way the BT did: the
# arrival event is ARRIVED_CLEAR -
# nothing left to wait for, no horn
# fires, both drive home. Printed
# here so the fork is on this build's
# record too, not tuned away.
_oi161, _ii161, _m161 = run_encounter(
    "highway", 161)
_r161 = TREE.evaluate(_oi161, _ii161)
_o161 = TREE.RES_C[161]
print("Offset 161, variant C, through"
      " the state machine:")
print(f"  FSM: {'PASS' if _r161['ok'] else 'FAIL'}"
      f", closest {_r161['min_sep']:.2f} m"
      f" at t={_r161['min_t']}, total"
      f" {len(_oi161) - 1} (BT record:"
      f" PASS, 0.67 m at t=163, total"
      f" 252; original: PASS,"
      f" {_o161['min_sep']:.2f} m at"
      f" t={_o161['min_t']}, total"
      f" {len(_o161['oi']) - 1}).")
# --- CELL ---


# THE DIAGRAM - the machine drawn:
# states as rounded boxes, transitions
# as labelled arrows. Self-loops are
# the stay-put transitions of the
# table; every other arrow is named
# for the event that fires it.
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (
    FancyArrowPatch, FancyBboxPatch)


def _box(ax, x, y, w, h, title, sub):
    ax.add_patch(FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.06,"
                 "rounding_size=0.18",
        linewidth=1.2, edgecolor="#333333",
        facecolor="#fdf6d8"))
    ax.text(x, y + 0.22, title,
            ha="center", va="center",
            fontsize=9, fontweight="bold")
    ax.text(x, y - 0.38, sub,
            ha="center", va="center",
            fontsize=7.5, color="#444444")


def _arrow(ax, p0, p1, label, rad=0.0,
           lx=0.0, ly=0.0, fs=7.5,
           at=None):
    ax.add_patch(FancyArrowPatch(
        p0, p1, arrowstyle="-|>",
        mutation_scale=13, linewidth=1.1,
        color="#333333",
        connectionstyle=f"arc3,rad={rad}"))
    if at is not None:
        mx, my = at
    else:
        mx = (p0[0] + p1[0]) / 2 + lx
        my = (p0[1] + p1[1]) / 2 + ly
    ax.text(mx, my, label, ha="center",
            va="center", fontsize=fs,
            color="#333333",
            bbox=dict(boxstyle="round,"
                      "pad=0.18",
                      facecolor="white",
                      edgecolor="none",
                      alpha=0.85))


def _loop(ax, x, y, label):
    ax.add_patch(FancyArrowPatch(
        (x - 0.35, y + 0.62),
        (x + 0.35, y + 0.62),
        arrowstyle="-|>", mutation_scale=11,
        linewidth=1.0, color="#333333",
        connectionstyle="arc3,rad=0.55"))
    ax.text(x, y + 1.18, label,
            ha="center", va="center",
            fontsize=7.5, color="#333333")


def render(path_png):
    fig, ax = plt.subplots(figsize=(13, 10))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 11)
    ax.axis("off")
    W, H = 2.5, 1.15
    pos = {
        APPROACH: (2.0, 9.3),
        GATE_HOLD: (5.6, 9.3),
        CITY_HORN: (9.4, 9.3),
        TO_SAFE: (9.4, 6.2),
        WALKOVER: (5.6, 6.2),
        BACK_OUT: (2.0, 6.2),
        EXIT_COMPLETES: (2.0, 3.1),
        COMPLETING: (5.6, 3.1),
        CLEAR: (9.4, 3.1),
    }
    _box(ax, *pos[APPROACH], W, H,
         "APPROACH", "exit running;\n"
         "entry not arrived")
    _box(ax, *pos[GATE_HOLD], W, H,
         "HOLD AT GATE", "entry waits\n"
         "at the gate")
    _box(ax, *pos[CITY_HORN], W, H,
         "CITY HORN", "entry stopped\n"
         "at the horn")
    _box(ax, *pos[TO_SAFE], W, H,
         "TO SAFE POINT", "exit drives to\n"
         "its stop; entry brakes")
    _box(ax, *pos[WALKOVER], W, H,
         "WALK-OVER", "both stopped;\n"
         "drivers talk (30)")
    _box(ax, *pos[BACK_OUT], W, H,
         "BACK-OUT", "entry reverses\n"
         "to the gate hold")
    _box(ax, *pos[EXIT_COMPLETES], W, H,
         "EXIT COMPLETES", "exit finishes;\n"
         "entry waits at hold")
    _box(ax, *pos[COMPLETING], W, H,
         "COMPLETING", "both rigs\n"
         "drive home")
    _box(ax, *pos[CLEAR], W, H,
         "CLEAR", "no encounter:\n"
         "entry already inside")
    # start markers
    for st, lab in ((APPROACH,
                     "start: entry\non its way"),
                    (CLEAR,
                     "start: entry\nalready inside")):
        x, y = pos[st]
        ax.plot([x - W / 2 - 0.55],
                [y], marker="o", ms=6,
                color="#333333")
        _arrow(ax, (x - W / 2 - 0.5, y),
               (x - W / 2 - 0.03, y), "")
        ax.text(x - W / 2 - 0.62, y + 0.55,
                lab, ha="right", va="center",
                fontsize=7.5, color="#333333")
    _arrow(ax, (3.28, 9.3), (4.32, 9.3),
           "entry arrives", ly=0.35)
    _arrow(ax, (2.6, 8.72), (4.6, 3.75),
           "arrives after\nthe gate pass",
           rad=0.18, at=(1.8, 7.88))
    _loop(ax, *pos[GATE_HOLD],
          "exit not past yet")
    _arrow(ax, (6.4, 8.72), (6.15, 3.75),
           "exit passed the gate:\nrelease",
           rad=0.12, at=(5.4, 4.55))
    _arrow(ax, (6.85, 9.3), (8.12, 9.3),
           "enters anyway:\ncity horn",
           ly=0.42)
    _loop(ax, *pos[CITY_HORN],
          "stopped; we pass")
    _arrow(ax, (9.4, 8.68), (9.4, 6.85),
           "still rolling +2:\nhighway horn",
           lx=1.15)
    _arrow(ax, (8.6, 8.72), (6.4, 3.75),
           "exit passed the gate:\nrelease",
           rad=-0.15, at=(7.62, 5.0))
    _loop(ax, *pos[TO_SAFE], "en route")
    _arrow(ax, (8.12, 6.2), (6.88, 6.2),
           "both stopped", at=(7.5, 6.62))
    _loop(ax, *pos[WALKOVER], "talking")
    _arrow(ax, (4.32, 6.2), (3.28, 6.2),
           "talk done", ly=0.35)
    _loop(ax, *pos[BACK_OUT], "backing")
    _arrow(ax, (2.0, 5.55), (2.0, 3.75),
           "back at the\ngate hold",
           at=(2.0, 5.02))
    _loop(ax, *pos[EXIT_COMPLETES],
          "exit finishing")
    _arrow(ax, (3.28, 3.1), (4.32, 3.1),
           "exit finished", ly=0.35)
    ax.set_title(
        "The FROBI gate encounter as a"
        " finite state machine\n"
        "one state per phase; every arrow"
        " is an event in the transition"
        " table",
        fontsize=11)
    fig.tight_layout()
    fig.savefig(path_png, dpi=110)
    plt.close(fig)


render(os.path.join(HERE, "fsm-diagram.png"))
print("Diagram drawn: fsm-diagram.png")
# --- CELL ---


# The summary.
print("=" * 60)
print("SUMMARY - his decision tree as a"
      " finite state machine")
print("  One machine, ticked once per"
      " time unit. The state is the"
      " memory: no branch is re-decided,"
      " so there is nothing to latch -"
      " and nothing to re-ask. The"
      " encounter moves only when an"
      " event fires a transition.")
for tag, disp, _o in VARIANTS:
    n, w, m = SUMMARY[tag]
    print(f"  {tag} ({disp}): {n} of"
          f" {len(SWEEP)} PASS, worst"
          f" {w:.2f} m; traces identical"
          f" to the original build at {m}"
          f" of {len(SWEEP)} offsets.")
print("  Every run graded by the"
      " original build's own evaluate()"
      " - joint checker, trace"
      " discipline, and the port's"
      " checker on our timeline.")
# Done. This draft closes when the
# machine can be explained in his own
# words: the states in his order, why
# state is memory (the BT needed
# latches; the machine is simply
# somewhere), and what a new case
# costs this form (a new state, or a
# new transition on every state it
# touches).
