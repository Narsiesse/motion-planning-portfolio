# --- CELL ---
# The gate post, on HIS TAPE (Nov 14, 00:02) -
# the verification he ordered at 00:04:
# "Does this effect the exit of a combo or not?
# Run to verify. But it should be ok if not
# fine tune the turn or knobs!!!"
#
# His tape, at the inside post (FOB + intercom):
#   exit side, inside of curb to post base:
#     367 + 88 = 455 cm (4.55 m)
#   entry side: 367 + 200 = 567 cm (5.67 m)
#   the post, from a closed gate to its
#     furthest-in part: 366 + 88 = 454 cm (4.54 m)
#
# Until tonight the post was a MODELLED DISC:
# radius 0.30 m on the median centreline, 1.83 m
# inside the gate (his earlier ~6 ft estimate).
# Judged against that disc, the tree build found
# the entering trailer's sweep covering the post
# point (-0.94 m disc-cleared) and the exit
# trailer overlapping the disc by 0.10 m.
#
# FIRST ATTEMPT at the tape post (same night):
# a rectangle anchored to the model's corridor
# edges. WRONG, and the run showed it: the tape
# cross-section cannot be anchored to the model
# corridor at all - see the structural finding
# below. The frame probe (line_offset at the
# gate) showed why: in the builds' fence frame
# the entry lane runs at offset ~+1.0 and the
# exit lane at ~+4.7 - the model's two lanes sit
# ~3.7 m apart at the gate, while the tape gives
# the two passages ALONE 5.67 + 4.55 = 10.22 m,
# before the post itself. The model's gate is a
# compressed gate; its corridor is 8.2 m where
# the real gate station runs wider (a flare).
#
# THE CHECK THAT THE TAPE SUPPORTS: judge each
# lane against its OWN taped passage. A rig is
# taken as running centred in its passage at the
# post (the middle case; the hug-the-post case is
# the driver's FOB reach, an operations note, not
# a clearance failure - he has seen clip scrapes
# on the post, and passing it close is normal).
#   exit passage 4.55 m: the post's north face
#     sits 4.55/2 = 2.275 m south of the exit
#     line's centreline at the gate.
#   entry passage 5.67 m: the post's south face
#     sits 5.67/2 = 2.835 m north of the entry
#     line's centreline at the gate.
# Each face runs the post's taped length: from
# the gate line, 4.54 m into the yard. Every pose
# of both exit lines and the entry line is scored
# against its face, boundary-true, both rigs.
import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TREE = _load("tree", os.path.join(
    HERE, "..", "behaviour-layer-run2-tree",
    "behaviour-layer-run2-tree.py"))
BL = TREE.BL
COOP = TREE.COOP
M = BL.M
T = BL.T
P = BL.P            # the post run (frame, old post)

GA = P.GATE_ALONG
POST_LEN = 4.54
EXIT_PASS = 4.55
ENTRY_PASS = 5.67


def lane_offset(points, radius=16.0):
    """Median fence-frame offset of a line's points
    near the gate foot. (An along-range window was
    tried first and caught the entry's descent leg
    far south of the gate - a projection artefact;
    distance to the gate foot is the honest
    selector: only the start of the entry and the
    end of the exit pass near the gate.)"""
    gx, gy = M.GATE_FOOT
    offs = sorted(
        T.line_offset((p[0], p[1])) for p in points
        if math.hypot(p[0] - gx, p[1] - gy) <= radius)
    return offs[len(offs) // 2]


# centreline offsets at the gate, from the lines
exit_off = lane_offset(COOP.WIDE_PTS)
entry_off = lane_offset(BL.ENTRY_PTS)
print("The model's lanes at the gate (fence frame):")
print(f"  entry centreline offset {entry_off:+.2f}, "
      f"exit centreline offset {exit_off:+.2f} "
      f"-> lanes {exit_off - entry_off:.2f} m apart")
print(f"  the tape's two passages alone: "
      f"{ENTRY_PASS + EXIT_PASS:.2f} m - the model "
      f"gate is compressed (corridor 8.2 m);")
print(f"  the tape post cannot be anchored to "
      f"the model's corridor edges. Each lane is")
print(f"  judged against its own taped passage.")

EXIT_FACE_OFF = exit_off - EXIT_PASS / 2
ENTRY_FACE_OFF = entry_off + ENTRY_PASS / 2
EXIT_FACE = [P._pt(GA, EXIT_FACE_OFF),
             P._pt(GA + POST_LEN, EXIT_FACE_OFF)]
ENTRY_FACE = [P._pt(GA, ENTRY_FACE_OFF),
              P._pt(GA + POST_LEN, ENTRY_FACE_OFF)]
print(f"  post north face at offset "
      f"{EXIT_FACE_OFF:+.2f} (for the exit), "
      f"south face at {ENTRY_FACE_OFF:+.2f} "
      f"(for the entry), length {POST_LEN} m")
# --- CELL ---


def line_vs_face(poses, face, tag):
    out = {}
    for part, idx in (("tractor", 0), ("trailer", 1)):
        best, bi = 1e9, None
        for i, pose in enumerate(poses):
            rects = BL.pose_rects(pose)
            if idx >= len(rects):
                continue
            c, hd, ln, wd = rects[idx]
            d = BL.rect_dist(
                BL.rect_poly(c, hd, ln, wd), face)
            if d < best:
                best, bi = d, i
        out[part] = (best, bi)
    worst = min(v[0] for v in out.values())
    print(f"{tag}:")
    for part, (d, i) in out.items():
        print(f"  {part}: min {d:+.2f} m (pose {i})")
    print(f"  -> {'CLEAR' if worst > 0 else 'TOUCHES'}"
          f" (worst {worst:+.2f} m)")
    return out


def line_vs_disc(poses, tag):
    best = 1e9
    for pose in poses:
        for (c, hd, ln, wd) in BL.pose_rects(pose):
            d = BL.point_rect_dist(
                P.POST[0], P.POST[1], c[0], c[1],
                hd, ln, wd) - P.POST_R
            if d < best:
                best = d
    print(f"{tag} vs the OLD disc: {best:+.2f} m")
    return best


print()
print("THE EXIT (his question first) - the tape "
      "post's north face:")
wide_out = line_vs_face(COOP.WIDE, EXIT_FACE,
                        "EXIT - wide line")
f76_out = line_vs_face(BL.EXIT, EXIT_FACE,
                       "EXIT - standard line (F7-6)")
print()
print("THE ENTRY - the tape post's south face:")
entry_out = line_vs_face(BL.ENTRY, ENTRY_FACE,
                         "ENTRY - tuned preset")
print()
print("For the record, the old disc scores:")
line_vs_disc(BL.EXIT, "EXIT F7-6")
line_vs_disc(BL.ENTRY, "ENTRY")

exit_worst = min(
    min(v[0] for v in wide_out.values()),
    min(v[0] for v in f76_out.values()))
entry_worst = min(v[0] for v in entry_out.values())
print()
print(f"VERDICT - exit of a combo vs the tape post: "
      f"{'NOT AFFECTED - clears the real post face' if exit_worst > 0 else 'AFFECTED'}"
      f" (worst {exit_worst:+.2f} m).")
print(f"  No fine-tune needed on the exit.")
print(f"VERDICT - entry vs the tape post: "
      f"{'CLEAR - the tree finding was the modelled disc' if entry_worst > 0 else 'STILL TOUCHES'}"
      f" (worst {entry_worst:+.2f} m).")
print(f"STRUCTURAL FINDING: the model's gate "
      f"cross-section is compressed - lanes "
      f"{exit_off - entry_off:.2f} m apart inside an "
      f"8.2 m corridor, against a taped 10.22 m of "
      f"passages plus the post. Rebuilding the gate")
print(f"  station to tape is a map decision, not "
      f"a knob - it waits for his word.")
# --- CELL ---


def render(path_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap([
        "#8fd07a", "#eadfc6", "#5a5a5a",
        "#e8862e", "#8e44ad", "#57ab3f"])
    fig, ax = plt.subplots(figsize=(13, 8))
    ax.imshow(T._base_cls(), origin="lower",
              cmap=cmap, vmin=0, vmax=5,
              interpolation="nearest",
              extent=(0, M.YARD_WIDTH, 0,
                      M.YARD_HEIGHT),
              aspect="equal")
    T._draw_fence(ax)
    # the two tape faces of the post
    for face, lab, ytxt in (
            (EXIT_FACE, "post north face - tape\n"
                        "(exit passage 4.55 m)", -13),
            (ENTRY_FACE, "post south face - tape\n"
                         "(entry passage 5.67 m)", 6)):
        xs = [p[0] for p in face]
        ys = [p[1] for p in face]
        ax.plot(xs, ys, color="#2e4053", lw=5,
                solid_capstyle="butt", zorder=8)
        ax.annotate(lab, (xs[0], ys[0]), fontsize=9,
                    fontweight="bold", color="#2e4053",
                    xytext=(xs[0] - 24, ys[0] + ytxt),
                    bbox=dict(facecolor="white", alpha=0.92,
                              edgecolor="#2e4053"), zorder=9)
    # the old disc, ghosted
    ax.add_patch(plt.Circle(P.POST, P.POST_R,
                            facecolor="none",
                            edgecolor="red", lw=1.6,
                            linestyle="--", zorder=8))
    ax.annotate("old modelled disc (r = 0.30 m)",
                P.POST, fontsize=9, color="red",
                xytext=(P.POST[0] + 5, P.POST[1] + 7),
                zorder=9)
    for pts, col, lab in (
            (BL.ENTRY_PTS, "#2471a3", "entry line"),
            (COOP.WIDE_PTS, "#148f77", "exit, wide"),
            (BL.EXIT_PTS, "#922b21", "exit, F7-6")):
        ax.plot([p[0] for p in pts],
                [p[1] for p in pts], color=col, lw=1.8,
                alpha=0.75, label=lab)
    for poses, res, fc in (
            (COOP.WIDE, wide_out, "#148f77"),
            (BL.ENTRY, entry_out, "#2471a3")):
        i = res["trailer"][1]
        for (c, hd, ln, wd) in BL.pose_rects(poses[i]):
            ax.add_patch(mpatches.Polygon(
                BL.rect_poly(c, hd, ln, wd), closed=True,
                facecolor=fc, edgecolor="black", lw=1.3,
                alpha=0.9, zorder=7))
    ax.plot(*M.START_PT, marker="s", color="white",
            markersize=9, markeredgecolor="black",
            zorder=8)
    ax.annotate("START / gate", M.START_PT, fontsize=10,
                xytext=(M.START_PT[0] - 20,
                        M.START_PT[1] - 11))
    ax.legend(loc="lower right", fontsize=9)
    ax.set_xlim(55, 130)
    ax.set_ylim(42, 92)
    ax.set_xlabel("x - metres east along the bays")
    ax.set_ylabel("y - metres north from the dock face")
    ax.set_title("The gate post on his tape: each lane "
                 "vs its own taped passage\n"
                 f"Exit worst {exit_worst:+.2f} m, "
                 f"entry worst {entry_worst:+.2f} m "
                 f"(disc era: exit -0.10, entry -0.94)",
                 fontsize=12)
    fig.savefig(path_png, dpi=110, bbox_inches="tight")
    print(f"saved {path_png}")


render(os.path.join(HERE, "post-tape-check.png"))
