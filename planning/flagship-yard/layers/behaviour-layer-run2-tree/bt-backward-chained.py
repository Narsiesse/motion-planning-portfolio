# Behaviour layer - Yard A - RUN 2
# THE DECISION TREE AS A BEHAVIOUR TREE,
# built by BACKWARD CHAINING.
#
# It re-expresses
# HIS decision tree (the ground truth in
# behaviour-layer-run2-tree.py, his words
# of Nov 13 21:47) in the Behaviour Tree
# form taught by Petter Ogren (KTH) in
# "How to create Behavior Trees using
# Backward Chaining" - it changes the
# FORM of the tree, not its content:
# same foundation (no driver wants a
# collision), same release (passed the
# gate, step 161), same horn ladder,
# same stated constants, same lines.
#
# THE BACKWARD CHAIN, in Ogren's order
# (goal first, then replace each
# condition with the subtree that
# achieves it):
#
# 0. ROOT GOAL CONDITION:
#    "Gate passage with no contact."
#    Achieved by the action "Complete
#    both passages", whose precondition
#    is a subgoal:
# 1. "No contact in the shared gate
#    window" - replaced by a Fallback
#    (?) with one way per driver
#    behaviour, least force first:
#      - no encounter at all (the
#        condition already true);
#      - COURTEOUS: the entry driver
#        pauses at the gate to confirm
#        (wait-driver instalment 1),
#        sees an exit in progress, and
#        holds until the exit rig has
#        PASSED THE GATE;
#      - CITY HORN: he came in anyway;
#        the horn achieves the subgoal
#        "Entry rig stopped" (chained
#        below); we pass his stopped
#        pose and release him at the
#        gate pass;
#      - HIGHWAY LADDER: he did not
#        stop for the city horn, so the
#        highway horn, our drive to the
#        last safe point, and his brake
#        achieve "Both rigs stopped" -
#        the terminal state that cannot
#        collide - then the walk-over,
#        his back-out to the gate hold,
#        our completion, his entry.
# 2. "Entry rig stopped" is itself
#    chained: Fallback(the condition,
#    Sequence(city horn, the condition),
#    Sequence(highway horn, brake)) -
#    in the executable tree this is the
#    escalation from the city branch to
#    the ladder branch when the stop
#    does not happen within HW_GAP
#    steps of the city horn.
#
# HOW IT RUNS: the tree is ticked once
# per time unit (one tick = one line
# step, the discipline of every build
# in this folder). Leaf actions issue
# this tick's commands for both rigs;
# conditions read the blackboard. The
# ENTRY DRIVER is the simulated world:
# his disposition - courteous, stops at
# the city horn, stops only at the
# highway horn - decides whether he
# obeys a hold or a horn stop, exactly
# the assumption each of the original
# build's three variant builders made.
# The Fallback is what chooses the
# branch now: when a branch's
# assumption breaks (he enters despite
# the hold; he rolls on despite the
# horn), the branch FAILS and the next
# way is tried, in the same tick.
#
# GRADING: every run below is graded by
# the ORIGINAL build's own evaluate()
# (joint checker + trace discipline +
# the port's checker on our timeline) -
# this build brings no judge of its own.
# --- CELL ---
import contextlib
import importlib.util
import io
import os

import matplotlib.figure

HERE = os.path.dirname(os.path.abspath(__file__))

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
    HERE, "behaviour-layer-run2-tree.py"))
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


# THE BT ENGINE - small, standard.
# Every node ticks once per time unit
# and returns SUCCESS, FAILURE or
# RUNNING, plus this tick's commands
# (one for our rig, one for theirs).
# Sequence and Fallback are reactive:
# children are re-ticked from the first
# child every tick, and a child that
# succeeds hands over to the next child
# within the same tick - the blackboard
# carries the state (horns fired, times
# recorded, the searched stop).
SUCCESS = "SUCCESS"
FAILURE = "FAILURE"
RUNNING = "RUNNING"

# Commands. Ours: ADVANCE / HOLD.
# Theirs: ADVANCE / HOLD / BACK, and
# the protocol commands the world (the
# other driver) may or may not obey:
ADV = "ADVANCE"
HOLD = "HOLD"
BACK = "BACK"
ABSENT = "ABSENT"        # not arrived yet
HOLD_GATE = "HOLD_GATE"  # wait at the gate
STOP_HORN = "STOP_HORN"  # stop, city horn
BRAKE = "BRAKE"          # brake to a stop


class Node:
    def __init__(self, name):
        self.name = name

    def tick(self, bb):
        raise NotImplementedError


class Sequence(Node):
    """-> : succeed when every child has
    succeeded; fail at the first failure;
    run at the first running child."""

    def __init__(self, name, children):
        super().__init__(name)
        self.children = children

    def tick(self, bb):
        oc, tc = HOLD, HOLD
        for ch in self.children:
            st, oc, tc = ch.tick(bb)
            if st != SUCCESS:
                return st, oc, tc
        return SUCCESS, oc, tc


class Fallback(Node):
    """? : try each way in order; the
    first that runs or succeeds is the
    answer; fail only if every way
    fails. Two latches on the blackboard
    keep the ways honest, because they
    are mutually exclusive readings of
    the other driver - courtesy, horn
    obedience, the ladder - not retries:
    a way that has FAILED stays failed
    (without this, the courteous way's
    release - our gate pass, step 161 -
    comes true mid-ladder and steals the
    encounter back; the first run of
    this build showed exactly that, at
    0.07 m), and a way that has
    SUCCEEDED is done (without this,
    the city way, re-ticked after its
    release, misreads the released rig's
    resumed drive as disobedience and
    fails backwards into the ladder -
    a hang, caught in the second run).
    The release is final; the failure
    is final; the encounter has one
    story."""

    def __init__(self, name, children):
        super().__init__(name)
        self.children = children

    def tick(self, bb):
        if bb.done_branch is not None:
            return SUCCESS, ADV, ADV
        oc, tc = HOLD, HOLD
        for ch in self.children:
            if id(ch) in bb.failed:
                continue
            st, oc, tc = ch.tick(bb)
            if st == FAILURE:
                bb.failed.add(id(ch))
                continue
            if st == SUCCESS:
                bb.done_branch = id(ch)
            return st, oc, tc
        return FAILURE, oc, tc


class Condition(Node):
    """A yellow oval: true or false,
    issues no commands."""

    def __init__(self, name, fn):
        super().__init__(name)
        self.fn = fn

    def tick(self, bb):
        return (SUCCESS if self.fn(bb)
                else FAILURE), HOLD, HOLD


class Action(Node):
    """A green rectangle: does the work,
    issues this tick's commands."""

    def __init__(self, name, fn):
        super().__init__(name)
        self.fn = fn

    def tick(self, bb):
        return self.fn(bb)


class BB:
    """The blackboard: the encounter's
    state, shared by every node."""
    pass
# --- CELL ---


# THE LEAVES - one per oval and
# rectangle of the chained tree.

def act_free(bb):
    """No encounter: the passage is
    already clear; drive on."""
    return SUCCESS, ADV, \
        (ADV if bb.their is not None
         else ABSENT)


def act_gate_pause(bb):
    """Instalment 1, the chain's front:
    the entry driver pauses at the gate
    to confirm whether an exit is in
    progress. In this model the pause
    adds no ticks of its own - the rig
    is at the gate (step 0) while the
    check is made; the pause IS the
    hold's first beat. What it adds is
    the check itself, and the check is
    what routes the tree."""
    if bb.their is None:
        return RUNNING, ADV, ABSENT
    return SUCCESS, ADV, HOLD_GATE


def cond_not_disobeyed(bb):
    """The courteous branch's assumption:
    he has not entered before we passed
    the gate. (Entering AFTER the gate
    pass is no disobedience - the
    release is already due.)"""
    return not (bb.their is not None
                and bb.their > 0
                and bb.our < G_PASS)


def act_hold_release(bb):
    """Hold at the gate until our combo
    has PASSED THE GATE, then release."""
    if bb.our >= G_PASS:
        return SUCCESS, ADV, HOLD_GATE
    return RUNNING, ADV, HOLD_GATE


def act_sound_city(bb):
    """SIGHT + CITY HORN, the moment he
    starts in off the gate."""
    if bb.t_h is not None:
        return SUCCESS, ADV, ADV
    if bb.their is not None \
            and bb.their >= CITY_AT:
        bb.t_h = bb.t
        return SUCCESS, ADV, ADV
    return RUNNING, ADV, ADV


def act_pass_stopped(bb):
    """He stopped at the horn: we proceed
    past his stopped pose; he resumes at
    the gate pass. FAILS if he is still
    rolling HW_GAP steps after the horn
    - he did not stop, and the ladder
    takes over."""
    if bb.t_h is not None \
            and bb.t >= bb.t_h + HW_GAP \
            and bb.their is not None \
            and bb.their > CITY_AT:
        return FAILURE, ADV, STOP_HORN
    if bb.our >= G_PASS:
        return SUCCESS, ADV, STOP_HORN
    return RUNNING, ADV, STOP_HORN


def act_hw_horn(bb):
    """HIGHWAY HORN, HW_GAP steps after
    the city horn - the original build's
    timing, kept."""
    if bb.t_h is None:
        return FAILURE, ADV, ADV
    if bb.t >= bb.t_h + HW_GAP:
        bb.horn_hw = True
        return SUCCESS, ADV, ADV
    return RUNNING, ADV, ADV


def act_to_safe_point(bb):
    """Our rig drives to its LAST SAFE
    POINT - searched by the original
    build's own search (statically clear
    of their full path, contact-free
    through the whole ladder) - while he
    brakes to his stop. Succeeds when
    both rigs are stopped - and stays
    succeeded: both-stopped is a fact of
    history once reached (the back-out
    later un-stops him on purpose)."""
    if bb.t_both is not None:
        return SUCCESS, HOLD, HOLD
    if bb.j_stop is None:
        j, _r = TREE.search_stop(bb.off)
        bb.j_stop = j
        if j is None:
            return FAILURE, HOLD, BRAKE
    if bb.our == bb.j_stop \
            and bb.their == S_STOP:
        if bb.t_both is None:
            bb.t_both = bb.t
        return SUCCESS, HOLD, HOLD
    oc = ADV if bb.our < bb.j_stop else HOLD
    return RUNNING, oc, BRAKE


def act_walk_over(bb):
    """Both rigs stopped: our driver gets
    out and calmly communicates. TALK
    time units, both stationary."""
    if bb.walked:
        return SUCCESS, HOLD, HOLD
    if bb.t >= bb.t_both + TALK:
        bb.walked = True
        return SUCCESS, HOLD, HOLD
    return RUNNING, HOLD, HOLD


def act_back_out(bb):
    """The entering rig backs out along
    its own line to the gate hold - his
    correction of his own mistake. The
    exiting rig never reverses."""
    if bb.backed:
        return SUCCESS, HOLD, BACK
    if bb.their == 0:
        bb.backed = True
        return SUCCESS, HOLD, BACK
    return RUNNING, HOLD, BACK


def act_exit_completes(bb):
    """Our exit finishes (from the safe
    point; at the target it is already
    finished). He waits at the hold."""
    if bb.our == FIN:
        return SUCCESS, ADV, HOLD
    return RUNNING, ADV, HOLD


def act_drive_home(bb):
    """After the protocol: both rigs
    drive their lines home."""
    if bb.our == FIN and bb.their == LAST:
        return SUCCESS, HOLD, HOLD
    oc = ADV if bb.our < FIN else HOLD
    tc = ADV if bb.their is not None \
        else ABSENT
    return RUNNING, oc, tc


def build_tree():
    """The backward-chained tree. Read it
    against the derivation in the header:
    root goal at the top, every condition
    replaced by the subtree that
    achieves it."""
    return Sequence("root: gate passage", [
        Fallback("achieve: no contact in"
                 " the shared window", [
            Sequence("already clear", [
                Condition("no encounter",
                          lambda bb:
                          bb.no_encounter),
                Action("free passage",
                       act_free),
            ]),
            Sequence("courteous", [
                Action("pause at gate to"
                       " confirm",
                       act_gate_pause),
                Condition("he has not"
                          " entered early",
                          cond_not_disobeyed),
                Action("hold at gate until"
                       " exit passed",
                       act_hold_release),
            ]),
            Sequence("city horn", [
                Action("sound city horn",
                       act_sound_city),
                Action("we pass his stopped"
                       " pose; release at"
                       " the gate pass",
                       act_pass_stopped),
            ]),
            Sequence("highway ladder", [
                Action("sound highway horn",
                       act_hw_horn),
                Action("exit to last safe"
                       " point; he brakes",
                       act_to_safe_point),
                Action("walk over and talk",
                       act_walk_over),
                Action("he backs out to the"
                       " gate hold",
                       act_back_out),
                Action("exit completes",
                       act_exit_completes),
            ]),
        ]),
        Action("complete both passages",
               act_drive_home),
    ])
# --- CELL ---


# THE WORLD - the other driver. His
# disposition decides whether he obeys:
# a hold at the gate (courteous only),
# a stop at the city horn (courteous
# and city), a brake after the highway
# horn (all three - the foundation).
# After the walk-over he cooperates:
# the back-out and the final entry are
# obeyed by every disposition.
def their_delta(cmd, bb):
    s = bb.their
    if cmd == ADV:
        return 1 if s < LAST else 0
    if cmd == BACK:
        return -1 if s > 0 else 0
    if cmd == HOLD_GATE:
        if bb.disposition == "courteous":
            return 0
        return 1 if s < LAST else 0
    if cmd == STOP_HORN:
        if bb.disposition == "highway":
            return 1 if s < LAST else 0
        return 0
    if cmd == BRAKE:
        if bb.disposition == "highway":
            return 1 if s < S_STOP else 0
        return 0
    return 0    # HOLD / ABSENT


def our_delta(cmd, bb):
    if cmd == ADV:
        return 1 if bb.our < FIN else 0
    return 0


def run_encounter(disposition, off):
    """One encounter, driven by the BT.
    Produces the two index traces in the
    original build's format."""
    bb = BB()
    bb.disposition = disposition
    bb.off = off
    bb.our = 0
    if off < 0:
        bb.their = min(-off, LAST)
    elif off == 0:
        bb.their = 0
    else:
        bb.their = None
    bb.no_encounter = off < 0 or off >= FIN
    bb.t = 0
    bb.t_h = None
    bb.horn_hw = False
    bb.j_stop = None
    bb.t_both = None
    bb.failed = set()
    bb.done_branch = None
    bb.walked = False
    bb.backed = False
    root = build_tree()
    oi, ii = [bb.our], [bb.their]
    while not (bb.our == FIN
               and bb.their == LAST):
        _st, oc, tc = root.tick(bb)
        bb.our += our_delta(oc, bb)
        if bb.their is None:
            bb.their = 0 if bb.t + 1 == off \
                else None
        else:
            bb.their += their_delta(tc, bb)
        bb.t += 1
        oi.append(bb.our)
        ii.append(bb.their)
        if bb.t > 3000:
            raise RuntimeError(
                f"no termination: {disposition}"
                f" at offset {off}")
    return oi, ii, bb
# --- CELL ---


# THE SWEEPS - the three dispositions
# through the BT decider, graded by the
# original build's evaluate(), compared
# against the original build's recorded
# results (RES_A / RES_B / RES_C).
VARIANTS = [("A", "courteous", TREE.RES_A),
            ("B", "city", TREE.RES_B),
            ("C", "highway", TREE.RES_C)]
SUMMARY = {}
for tag, disp, orig in VARIANTS:
    print(f"VARIANT {tag} - disposition:"
          f" {disp} (BT decider)")
    print("  off  verdict  closest (m) @t  "
          " original      traces")
    npass = 0
    worst = None
    nmatch = 0
    for off in SWEEP:
        oi, ii, bb = run_encounter(disp, off)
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
    print(f"  {tag}: BT {npass} of"
          f" {len(SWEEP)} PASS, worst"
          f" {worst:.2f} m | original"
          f" {sum(1 for o in SWEEP if orig[o]['ok'])}"
          f" of {len(SWEEP)} PASS, worst"
          f" {ow:.2f} m | traces identical"
          f" at {nmatch} of {len(SWEEP)}"
          f" offsets")
# --- CELL ---


# THE HEADLINE SYNC IN FULL - offset
# 151, the full ladder through the BT:
# the event times read off the traces.
_oi, _ii, _bb = run_encounter("highway", 151)
_t_h = _bb.t_h
_t_hw = _t_h + HW_GAP
_t_stop = next(t for t, i in enumerate(_ii)
               if i == S_STOP)
_t_back_end = next(
    t for t in range(_bb.t_both + TALK,
                     len(_ii))
    if _ii[t] == 0)
print("Offset 151, the ladder through"
      " the BT:")
print(f"  city horn t={_t_h} (they roll"
      f" on); highway horn t={_t_hw}; they"
      f" brake to their step {S_STOP} at"
      f" t={_t_stop}; our last safe point"
      f" is step {_bb.j_stop}; both"
      f" stopped from t={_bb.t_both}; the"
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
# --- CELL ---


# The summary.
print("=" * 60)
print("SUMMARY - his decision tree as a"
      " backward-chained Behaviour Tree")
print("  One tree, ticked once per time"
      " unit. The Fallback tries the ways"
      " in his order - courtesy, city"
      " horn, highway ladder - and a way"
      " fails only when its assumption"
      " about the other driver breaks.")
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
# Done. This draft closes when the tree
# can be explained in his own words:
# the goal he chains from, why the
# courteous way fails for the driver
# who comes in anyway, and why both
# stopped is the ladder's proof.
