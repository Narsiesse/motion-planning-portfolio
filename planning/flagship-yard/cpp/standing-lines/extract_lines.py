#!/usr/bin/env python3
"""
extract_lines.py - provenance for the C++ standing-lines
grader: rebuilds FROBI Run 2's two standing exit lines
with the Python builds themselves, exactly as recorded,
and bakes the resulting point lists as data
(lines_data.h + CSVs), together with the Python judges'
own numbers (python_judge.txt) for the match check.

Lines:
- F7-6, the standard exit line: run2-exit-post-fixed-
  nov13.py, trial F7-6 cfg (WIN with settle (14, 4.6)).
- The wide (encounter) line: behaviour-layer-run2-coop,
  flat bottom leg 27.0, east leg 129.5, fillet R 12,
  F7-6's endgame tail appended unchanged.

Run from anywhere; paths are resolved from this file.
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAYERS = os.path.normpath(os.path.join(
    HERE, "..", "..", "frobi-layers"))


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(LAYERS, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


FX = _load("fx", "run2-exit-post-fixed-nov13.py")
P = FX.P
E = FX.E
M = FX.M
T = FX.T

F76_CFG = dict(amp=3.0, radius=8.0, pass_off=5.78,
               tgt_off=4.4, settles=((14.0, 4.6),),
               early_along=84.0, pass_shift=2.0,
               swerve_frac=0.5)

# --- F7-6, the standard line -------------------------
kw = {k: v for k, v in F76_CFG.items()
      if k not in ("amp", "radius")}
pts76, pp76, tp76 = FX.build(F76_CFG["amp"],
                             F76_CFG["radius"], **kw)

# --- the wide line ------------------------------------
sp_full, PASS_PT, TARGET_PT = FX.spine_of(
    **{k: v for k, v in F76_CFG.items()
       if k != "radius"})
ENDGAME = sp_full[len(P.base_spine()):]
wide_spine = [(63.5, 1.5), (63.5, 13.0), (70.0, 27.0),
              (129.5, 27.0), (129.5, 45.0),
              (120.5, 56.5)] + list(ENDGAME)
merged, _ = E.merge_spine(wide_spine)
ptsW, _ = E.fillet_path(merged, 12.0)


def seam_worst(pts):
    """Max true offset of any rig corner west of the
    gate foot (P.seam_scan collects only those past
    7.0; this tracks the worst overall)."""
    heads = M.headings_of(pts)
    t_pts, t_heads = M.trailer_follow(pts, heads)
    worst = -1e9

    def sc(cx, cy, hd, ln, wd):
        nonlocal worst
        for c in M.rect_corners(cx, cy, hd, ln, wd):
            if T.line_along(c) < FX.GATE_ALONG:
                worst = max(worst, T.line_offset(c))

    for i, (p, h) in enumerate(zip(pts, heads)):
        sc(p[0], p[1], h, M.TRACTOR_LEN, M.TRACTOR_WID)
    for i, (p, h) in enumerate(zip(t_pts, t_heads)):
        if p is None:
            continue
        sc(p[0], p[1], h, M.TRAILER_LEN, M.TRAILER_WID)
    return worst


def judge_block(tag, pts, pp):
    j, seam = FX.full_judge(pts, pp)
    s = j["scan"]
    strict, worst_over, nseam = FX.verdict(pts, j, seam)
    lines = [
        f"[{tag}]",
        f"points {len(pts)}",
        f"steps {j['steps']}",
        f"length {j['length']!r}",
        f"cost {j['cost']}",
        f"checker {j['checker']} turn {j['turn']}"
        f" fold {j['fold']}",
        f"combo_peak {j['combo'][2]!r} at step"
        f" {j['combo'][3]}",
        f"combo_grass {j['combo'][9]} combo_curb"
        f" {j['combo'][10]}",
        f"scan jog_tractor {s['jog_tractor'][0]!r} at"
        f" {s['jog_tractor'][1]}",
        f"scan jog_trailer {s['jog_trailer'][0]!r} at"
        f" {s['jog_trailer'][1]}",
        f"scan patch_cells {s['patch_cells']} patch_pen"
        f" {s['patch_pen']!r}",
        f"scan grass {s['grass']} hard {s['hard']}"
        f" outside {s['outside']} curb {s['curb']}",
        f"scan grass_past_jog {s['grass_past_jog']}"
        f" raster {len(s['raster'])} artefact"
        f" {len(s['artefact'])}",
        f"scan west_min {s['west_min']!r}",
        f"post tractor {j['post']['tractor'][0]!r} at"
        f" {j['post']['tractor'][1]}",
        f"post trailer {j['post']['trailer'][0]!r} at"
        f" {j['post']['trailer'][1]}",
        f"west min_off {j['west']['min_off'][0]!r}"
        f" crossed {j['west']['crossed']}",
        f"seam_count {len(seam)}",
        f"seam_worst_offset {seam_worst(pts)!r}",
        f"strict_clean {strict} (verdict worst_over"
        f" {worst_over!r})",
        f"cont_clean {E.cont_clean(j, pts)}",
        "",
    ]
    return "\n".join(lines)


out = []
out.append(judge_block("F7-6 standard line", pts76, pp76))
out.append(judge_block("wide encounter line", ptsW,
                       PASS_PT))

with open(os.path.join(HERE, "python_judge.txt"),
          "w") as f:
    f.write("\n".join(out))
print("\n".join(out))

for name, pts in (("f76", pts76), ("wide", ptsW)):
    with open(os.path.join(HERE, f"{name}_points.csv"),
              "w") as f:
        f.write("x,y\n")
        for x, y in pts:
            f.write(f"{x!r},{y!r}\n")

with open(os.path.join(HERE, "lines_data.h"), "w") as f:
    f.write("// lines_data.h - the two standing exit"
            " lines, baked as data.\n")
    f.write("// Generated by extract_lines.py from the"
            " Python builds\n// (run2-exit-post-fixed-"
            "nov13.py F7-6;\n// behaviour-layer-run2-"
            "coop wide line). Full double\n// precision"
            " (repr round-trip), points in order,\n"
            "// ~1 m steps along each line.\n")
    f.write("#pragma once\n\n")
    for name, pts in (("F76", pts76), ("WIDE", ptsW)):
        f.write(f"static const double {name}_PTS[][2]"
                " = {\n")
        for x, y in pts:
            f.write(f"    {{{x!r}, {y!r}}},\n")
        f.write("};\n")
        f.write(f"static const int {name}_N ="
                f" {len(pts)};\n\n")
print("wrote lines_data.h, f76_points.csv,"
      " wide_points.csv, python_judge.txt")
