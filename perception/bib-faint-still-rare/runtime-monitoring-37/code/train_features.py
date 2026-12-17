"""BIB #37 - train-partition feature table generator + strict-mode
consumer for the runtime-monitoring notebook.

WHY THIS FILE EXISTS (repo-completeness-dec3 #64 / build note):
strict mode needs a per-frame TRAIN-partition feature table with the
same columns as Arm 1's test table (edge-case-gap-per-frame.csv:
date, drive, frame, points, kept_total, clusters, cluster_fp -
plus the producer's infer_s / pillars_dropped, which strict mode
ignores). That table is NOT among the verified existing outputs.

INPUT GATE, stated plainly (Dec 3, 2026, checked at this desk):
  * the only per-frame table on disk is Arm 1's TEST table
    (1,353 frames, test drives only);
  * Arm 1's producer (files/edge-case-gap/edge-case-gap.py) is
    test-hardwired - its main loop selects partition == "test" -
    and needs onnxruntime + the CADC tree, neither of which exists
    at this desk (no onnxruntime on this VM, no CADC tree);
  * no per-drive train per-frame CSVs exist anywhere in the goal
    workspace (searched files/ and hidden_files/).
So this generator does NOT fabricate the table. It provides:

  1. THE CONTRACT + VALIDATOR (validate_table): a candidate table
     is accepted only if every row's (date, drive) is a TRAIN drive
     in the freeze manifest (47 drives / 4,323 frames), the columns
     match Arm 1's table, and each drive's row count equals the
     manifest's frame count for that drive. Any val/test row ->
     STOP: PARTITION_FENCE. Wrong/missing columns ->
     STOP: FEATURE_TABLE_SCHEMA. Short drive -> STOP:
     FEATURE_TABLE_INCOMPLETE.
  2. THE ASSEMBLER (--from-per-frame-dir DIR): concatenates
     per-drive CSVs named <date>_<drive>.csv (the producer's
     per-drive output form), validates the assembly, and writes
     train_features.csv beside the notebook. Missing dir ->
     STOP: TRAIN_PER_FRAME_SOURCE_NOT_FOUND.
  3. THE STRICT CONSUMER (strict_drift): KS + MMD2 of each test
     date against the TRAIN reference (not the proxy leave-one-out
     reference), the registered alarm rule, RM37 verdicts labelled
     strict. Used by the notebook when the table is present and by
     --strict-run here.
  4. THE GATE (default, no arguments): prints
     STOP: TRAIN_FEATURES_NOT_FOUND with the producer spec below -
     the honest desk outcome until the producer runs at a seat
     with onnxruntime + the CADC tree.

PRODUCER SPEC (what makes the real input, at the PC/pod seat):
  a train-partition variant of Arm 1's main loop - same voxelize /
  decode / NMS / ground_heights / blind_clusters machinery, same
  per-frame row writer - with the partition selection changed to
  "train" and the output written per drive. That variant is a new
  run of Arm 1 machinery on train drives, NOT a re-slice of the
  test table (re-slicing test rows and calling them train would be
  fabrication; the validator's fence exists to refuse exactly
  that - feeding it the existing test table stops PARTITION_FENCE,
  verified in --smoke).

Modes:
  (default)            the gate above (exit 2)
  --from-per-frame-dir assemble + validate + write the table
  --validate CSV       validate an existing candidate table
  --strict-run         validate train_features.csv, then run the
                       strict drift measurement against Arm 1's
                       test table and write rm37_strict_summary.json
  --smoke              labelled synthetic fixture end-to-end

Built with AI assistance (Beulah), directed, run, and reviewed by
Narsiesse - assistance labelled openly, per his standing rule.
"""
import argparse
import csv
import json
import os
import sys
import tempfile
from collections import Counter, defaultdict

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATURES = ["points", "clusters", "kept_total", "cluster_fp"]
REQUIRED_COLS = ["date", "drive", "frame"] + [
    "points", "kept_total", "clusters", "cluster_fp"]
MANIFEST = os.path.join(PKG, "edge-case-freeze-manifest-nov27.csv")


def stop(name):
    raise RuntimeError("STOP: " + name)


def train_drives(manifest=MANIFEST):
    rows = list(csv.DictReader(open(manifest)))
    return {(r["date"], r["drive"]): int(r["frames"])
            for r in rows if r["partition"] == "train"}


def validate_table(path, manifest=MANIFEST):
    """Returns (n_rows, n_drives) or stops by name."""
    if not os.path.isfile(path):
        stop("TRAIN_FEATURES_NOT_FOUND (" + path + ")")
    with open(path, newline="") as f:
        rdr = csv.DictReader(f)
        cols = rdr.fieldnames or []
        missing = [c for c in REQUIRED_COLS if c not in cols]
        if missing:
            stop("FEATURE_TABLE_SCHEMA (missing columns %s)" % missing)
        rows = list(rdr)
    want = train_drives(manifest)
    counts = Counter()
    for r in rows:
        key = (r["date"], r["drive"].zfill(4))
        if key not in want:
            stop("PARTITION_FENCE (row %s/%s is not a train drive)"
                 % key)
        counts[key] += 1
        for f in FEATURES:
            float(r[f])  # numeric or ValueError - loud, not silent
    for key, n in want.items():
        if counts.get(key, 0) != n:
            stop("FEATURE_TABLE_INCOMPLETE (drive %s/%s has %d rows, "
                 "manifest says %d)" % (key[0], key[1],
                                        counts.get(key, 0), n))
    return len(rows), len(counts)


def assemble(src_dir, out_path, manifest=MANIFEST):
    if not os.path.isdir(src_dir):
        stop("TRAIN_PER_FRAME_SOURCE_NOT_FOUND (" + src_dir + ")")
    want = train_drives(manifest)
    rows = []
    for (date, drive) in sorted(want):
        p = os.path.join(src_dir, "%s_%s.csv" % (date, drive))
        if not os.path.isfile(p):
            stop("TRAIN_PER_FRAME_SOURCE_NOT_FOUND (" + p + ")")
        rows.extend(csv.DictReader(open(p, newline="")))
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=REQUIRED_COLS,
                           extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: r[c] for c in REQUIRED_COLS})
    n, d = validate_table(out_path, manifest)
    print("ASSEMBLED + VALIDATED", out_path, n, "rows /", d, "drives")
    return n, d


# --- strict consumer: same statistics + alarm rule as the notebook --
def ks_stat(a, b):
    a = np.sort(a)
    b = np.sort(b)
    vals = np.sort(np.concatenate([a, b]))
    ca = np.searchsorted(a, vals, side="right") / len(a)
    cb = np.searchsorted(b, vals, side="right") / len(b)
    return float(np.max(np.abs(ca - cb)))


def mmd2(a, b):
    X = np.vstack([a, b])
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    A, B = (a - mu) / sd, (b - mu) / sd

    def K(P, Q):
        return np.exp(-0.5 * ((P[:, None, :] - Q[None, :, :]) ** 2
                              ).sum(-1))
    return float(K(A, A).mean() + K(B, B).mean() - 2 * K(A, B).mean())


def alarm(t):
    ks_hot = sum(1 for v in t["ks"].values() if v > 0.30)
    if t["mmd2_vs_train"] > 0.15 and ks_hot >= 2:
        return "ALARM"
    if t["mmd2_vs_train"] > 0.15 or any(
            v > 0.50 for v in t["ks"].values()):
        return "WARN"
    return "OK"


def strict_drift(train_csv, test_csv):
    def load(path):
        by = defaultdict(list)
        for r in csv.DictReader(open(path)):
            by[r["date"]].append([float(r[f]) for f in FEATURES])
        return by
    train_by = load(train_csv)
    ref = np.array([v for d in sorted(train_by) for v in train_by[d]])
    test_by = load(test_csv)
    table = {}
    for d in sorted(test_by):
        a = np.array(test_by[d])
        ks = {f: round(ks_stat(ref[:, i], a[:, i]), 4)
              for i, f in enumerate(FEATURES)}
        table[d] = {"n_frames": len(a),
                    "mmd2_vs_train": round(mmd2(ref, a), 4), "ks": ks}
    backtest = {d: alarm(t) for d, t in table.items()}
    return {"mode": "train-reference-strict",
            "train_frames": int(len(ref)), "table": table,
            "backtest": backtest}


def find_test_table():
    # PKG is <goal>/files/showpiece-staging/map-builds/bib-runtime-...-37
    # and Arm 1's table lives at <goal>/files/edge-case-gap/desk-run-b/
    cand = os.path.normpath(os.path.join(
        PKG, "..", "..", "..", "edge-case-gap", "desk-run-b",
        "edge-case-gap-per-frame.csv"))
    return cand if os.path.isfile(cand) else None


def smoke():
    print("SMOKE MODE - labelled synthetic fixture; no real data")
    rng = np.random.default_rng(37)
    with tempfile.TemporaryDirectory() as d:
        # fixture manifest: 2 train drives x 5 frames, 1 test drive
        man = os.path.join(d, "manifest.csv")
        with open(man, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", "drive", "partition", "frames"])
            w.writerow(["2020_01_01", "0001", "train", 5])
            w.writerow(["2020_01_01", "0002", "train", 5])
            w.writerow(["2020_01_02", "0009", "test", 5])
        src = os.path.join(d, "perdrive")
        os.makedirs(src)
        for drive, shift in (("0001", 0.0), ("0002", 0.0)):
            with open(os.path.join(
                    src, "2020_01_01_%s.csv" % drive), "w",
                    newline="") as f:
                w = csv.DictWriter(f, fieldnames=REQUIRED_COLS)
                w.writeheader()
                for i in range(5):
                    v = rng.normal(0, 1, 4) + shift
                    w.writerow({"date": "2020_01_01", "drive": drive,
                                "frame": i, "points": 100 + v[0],
                                "kept_total": 10 + v[1],
                                "clusters": 50 + v[2],
                                "cluster_fp": 5 + v[3]})
        out = os.path.join(d, "train_features.csv")
        n, nd = assemble(src, out, man)
        assert (n, nd) == (10, 2)
        print("fixture assemble ok:", n, "rows /", nd, "drives")
        # fence: a test-drive row in the source is refused by name
        with open(os.path.join(src, "2020_01_01_0001.csv"), "a",
                  newline="") as f:
            csv.writer(f).writerow(
                ["2020_01_02", "0009", 0, 1, 1, 1, 1])
        # rebuild a poisoned single-drive table directly
        bad = os.path.join(d, "bad.csv")
        rows = list(csv.DictReader(open(out)))
        rows.append({"date": "2020_01_02", "drive": "0009",
                     "frame": 0, "points": 1, "kept_total": 1,
                     "clusters": 1, "cluster_fp": 1})
        with open(bad, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=REQUIRED_COLS)
            w.writeheader()
            w.writerows(rows)
        try:
            validate_table(bad, man)
            raise AssertionError("fence did not fire")
        except RuntimeError as e:
            assert "PARTITION_FENCE" in str(e)
            print("guard ok:", e)
        # the REAL test table must also be refused as a train table
        real_test = find_test_table()
        if real_test:
            try:
                validate_table(real_test)
                raise AssertionError("real test table passed as train!")
            except RuntimeError as e:
                assert "PARTITION_FENCE" in str(e)
                print("guard ok: real Arm 1 test table refused as "
                      "train ->", e)
        # strict consumer on fixture: planted +3 shift date alarms
        test_csv = os.path.join(d, "test.csv")
        with open(test_csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=REQUIRED_COLS)
            w.writeheader()
            for date, shift in (("2020_01_02", 0.0),
                                ("2020_01_03", 3.0)):
                for i in range(30):
                    v = rng.normal(0, 1, 4) + shift
                    w.writerow({"date": date, "drive": "0009",
                                "frame": i, "points": 100 + v[0],
                                "kept_total": 10 + v[1],
                                "clusters": 50 + v[2],
                                "cluster_fp": 5 + v[3]})
        res = strict_drift(out, test_csv)
        print("strict fixture:", json.dumps(res["backtest"]),
              "mmd2:", {k: v["mmd2_vs_train"]
                        for k, v in res["table"].items()})
        assert res["backtest"]["2020_01_03"] == "ALARM"
        assert res["backtest"]["2020_01_02"] != "ALARM"
        # missing-source gate
        try:
            assemble(os.path.join(d, "nope"), out, man)
            raise AssertionError("source gate did not fire")
        except RuntimeError as e:
            assert "TRAIN_PER_FRAME_SOURCE_NOT_FOUND" in str(e)
            print("guard ok:", e)
    print("SMOKE PASS")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--from-per-frame-dir", default="")
    ap.add_argument("--validate", default="")
    ap.add_argument("--strict-run", action="store_true")
    ap.add_argument("--out", default=os.path.join(
        PKG, "train_features.csv"))
    ap.add_argument("--test-table", default="")
    args = ap.parse_args()
    try:
        if args.smoke:
            return smoke()
        if args.from_per_frame_dir:
            assemble(args.from_per_frame_dir, args.out)
            return 0
        if args.validate:
            n, d = validate_table(args.validate)
            print("VALIDATED", args.validate, n, "rows /", d, "drives")
            return 0
        if args.strict_run:
            n, d = validate_table(args.out)
            print("train table ok:", n, "rows /", d, "drives")
            test_csv = args.test_table or find_test_table()
            if not test_csv:
                stop("PER_FRAME_NOT_FOUND (Arm 1 test per-frame "
                     "table not reachable from this package)")
            res = strict_drift(args.out, test_csv)
            outp = os.path.join(PKG, "rm37_strict_summary.json")
            json.dump(res, open(outp, "w"), indent=1)
            print("strict backtest:", json.dumps(res["backtest"]))
            print("WROTE", outp)
            return 0
        # default: the honest gate
        stop("TRAIN_FEATURES_NOT_FOUND (no train-partition per-frame "
             "feature table exists among the verified outputs; the "
             "producer is a train-partition variant of Arm 1's main "
             "loop at a seat with onnxruntime + the CADC tree - see "
             "this file's docstring. Nothing was fabricated.)")
    except RuntimeError as e:
        print(str(e))
        return 2


if __name__ == "__main__":
    sys.exit(main())
