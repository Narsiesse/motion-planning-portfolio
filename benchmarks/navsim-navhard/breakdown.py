#!/usr/bin/env python3
"""
breakdown.py -- per-scene NAVSIM / NavHard score breakdown.

Standalone pandas script. It does NOT run NAVSIM and does NOT reproduce
any NAVSIM score. It takes a per-scene scores CSV emitted by the NAVSIM
evaluator (one row per scene) and produces:

  1. The aggregate (overall mean) for the main score and every subscore.
  2. A breakdown table: mean scores grouped by a manoeuvre / scene-type
     column, if such a column is present (or named with --group-col).
  3. The worst-decile scene list: the lowest-scoring 10% of scenes.

This is the ownable piece of the showpiece: leaderboards publish only
the aggregate. This script is where the per-manoeuvre taxonomy of a
score collapse (for example 89.1 on navtest vs 51.3 on navhard) would
be built -- from the real per-scene CSV, in a later, data-backed run.

Expected input columns (names as emitted may vary -- TO-VERIFY against
the actual evaluator CSV in the run session):
  - a scene / token identifier column, e.g. scene, token, scene_token
  - a main score column: PDMS, EPDMS, or score
  - subscore columns, any of: NC, DAC, TTC, Comfort, EP, EC
    (other numeric columns are also averaged)
  - optionally a grouping column, e.g. manoeuvre, maneuver,
    scene_type, scenario_type, intersection_type

Usage:
  python3 breakdown.py --input per_scene_scores.csv
  python3 breakdown.py --input per_scene_scores.csv --group-col manoeuvre
  python3 breakdown.py --input per_scene_scores.csv --output-dir out/

Outputs (printed, and written as CSV if --output-dir is given):
  aggregate.csv, breakdown_by_<group>.csv, worst_decile.csv
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

ID_CANDIDATES = ["scene_token", "token", "scene", "scene_id", "id"]
SCORE_CANDIDATES = ["PDMS", "pdms", "EPDMS", "epdms", "score", "final_score"]
GROUP_CANDIDATES = [
    "manoeuvre",
    "maneuver",
    "scene_type",
    "scenario_type",
    "scenario",
    "intersection_type",
    "group",
]


def pick_column(df, candidates, label):
    for name in candidates:
        if name in df.columns:
            return name
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Per-scene scores CSV")
    parser.add_argument("--group-col", default=None,
                        help="Column to group by (default: auto-detect)")
    parser.add_argument("--score-col", default=None,
                        help="Main score column (default: auto-detect)")
    parser.add_argument("--output-dir", default=None,
                        help="If given, write aggregate/breakdown/worst-decile CSVs here")
    args = parser.parse_args(argv)

    in_path = Path(args.input)
    if not in_path.exists():
        print(f"ERROR: input CSV not found: {in_path}", file=sys.stderr)
        return 2

    df = pd.read_csv(in_path)
    if df.empty:
        print("ERROR: input CSV has no rows", file=sys.stderr)
        return 2

    id_col = pick_column(df, ID_CANDIDATES, "id")
    score_col = args.score_col or pick_column(df, SCORE_CANDIDATES, "score")
    if score_col is None or score_col not in df.columns:
        print(
            "ERROR: no main score column found. Looked for: "
            + ", ".join(SCORE_CANDIDATES)
            + ". Pass one explicitly with --score-col.",
            file=sys.stderr,
        )
        return 2

    group_col = args.group_col or pick_column(df, GROUP_CANDIDATES, "group")
    if group_col is not None and group_col not in df.columns:
        print(f"ERROR: group column not in CSV: {group_col}", file=sys.stderr)
        return 2

    # Numeric score columns: the main score plus every other numeric column
    # except the identifier / grouping columns.
    numeric_cols = [
        c for c in df.select_dtypes(include="number").columns
        if c not in (id_col, group_col)
    ]
    if score_col not in numeric_cols:
        df[score_col] = pd.to_numeric(df[score_col], errors="coerce")
        numeric_cols = [score_col] + [c for c in numeric_cols if c != score_col]

    # 1. Aggregate
    aggregate = df[numeric_cols].mean(numeric_only=True).to_frame("mean").T
    aggregate.insert(0, "n_scenes", len(df))
    print("=== AGGREGATE (all scenes) ===")
    print(aggregate.to_string(index=False))
    print()

    # 2. Breakdown by group
    breakdown = None
    if group_col is not None:
        breakdown = (
            df.groupby(group_col)[numeric_cols]
            .agg(["mean", "count"])
        )
        # Flatten to mean-only table plus a count column for readability.
        means = df.groupby(group_col)[numeric_cols].mean(numeric_only=True)
        counts = df.groupby(group_col).size().rename("n_scenes")
        breakdown_table = means.join(counts).reset_index()
        print(f"=== BREAKDOWN BY {group_col} ===")
        print(breakdown_table.to_string(index=False))
        print()
    else:
        breakdown_table = None
        print("=== BREAKDOWN ===")
        print("No grouping column found (looked for: "
              + ", ".join(GROUP_CANDIDATES)
              + "). Aggregate and worst-decile only. "
              "Pass --group-col to group by another column.")
        print()

    # 3. Worst decile (lowest 10% by main score; at least 1 scene)
    n_worst = max(1, int(round(len(df) * 0.10)))
    worst = df.nsmallest(n_worst, score_col)
    keep_cols = [c for c in [id_col, group_col, score_col] if c is not None]
    keep_cols += [c for c in numeric_cols if c not in keep_cols]
    worst_table = worst[keep_cols].reset_index(drop=True)
    print(f"=== WORST DECILE ({n_worst} of {len(df)} scenes, by {score_col}) ===")
    print(worst_table.to_string(index=False))
    print()

    if args.output_dir:
        out_dir = Path(args.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        aggregate.to_csv(out_dir / "aggregate.csv", index=False)
        if breakdown_table is not None:
            breakdown_table.to_csv(
                out_dir / f"breakdown_by_{group_col}.csv", index=False
            )
        worst_table.to_csv(out_dir / "worst_decile.csv", index=False)
        print(f"Wrote CSV outputs to {out_dir}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
