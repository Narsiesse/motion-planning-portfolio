#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Calibration ECE gate (3050). Pure stdlib. UTF-8 everywhere.

Reads the census-found row file and recomputes ECE under exactly the
pre-registered variants in PREDICTION.md. No bootstrap in this pack.
No fake rows: if the row file is missing, verdict is BLOCKED_ROWS_MISSING.
"""
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict

START = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
RESULT_NAME = "calibration-ece-gate-results-dec21.json"
SEAT_PATH = r"C:\content\bib-calibration\calib_scores.jsonl"
LOCAL_NAME = "calib_scores.jsonl"

EXPECTED_ROWS = 25115
EXPECTED_ECE_BEFORE = 0.1022
EXPECTED_ECE_AFTER = 0.0535
TOLERANCE = 0.0005
TEMPERATURE = 0.75
CLIP_LO = 1e-6
CLIP_HI = 1.0 - 1e-6


def lap(msg):
    print("[LAP %6.1fs] %s" % (time.time() - START, msg), flush=True)


def clip(p):
    return min(CLIP_HI, max(CLIP_LO, p))


def temperature_scale(p, temperature=TEMPERATURE):
    """p' = sigmoid(logit(p) / T), p clipped to [1e-6, 1-1e-6] first."""
    p = clip(p)
    logit = math.log(p / (1.0 - p))
    z = logit / temperature
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)


def ece_equal_width(scores, correct, n_bins):
    """ECE = sum_b (n_b/N) * |mean_correct_b - mean_score_b|.
    Bins [i/n, (i+1)/n); score == 1.0 lands in the last bin. Empty bins: 0."""
    n = len(scores)
    if n == 0:
        return None, []
    counts = [0] * n_bins
    score_sums = [0.0] * n_bins
    correct_sums = [0.0] * n_bins
    for s, c in zip(scores, correct):
        b = int(s * n_bins)
        if b >= n_bins:
            b = n_bins - 1
        if b < 0:
            b = 0
        counts[b] += 1
        score_sums[b] += s
        correct_sums[b] += c
    ece = 0.0
    bins = []
    for b in range(n_bins):
        if counts[b]:
            mean_score = score_sums[b] / counts[b]
            mean_correct = correct_sums[b] / counts[b]
            gap = abs(mean_correct - mean_score)
            ece += (counts[b] / n) * gap
        else:
            mean_score = None
            mean_correct = None
            gap = None
        bins.append({
            "bin": b,
            "lo": b / n_bins,
            "hi": (b + 1) / n_bins,
            "count": counts[b],
            "mean_score": mean_score,
            "mean_correct": mean_correct,
            "abs_gap": gap,
        })
    return ece, bins


def ece_equal_mass(scores, correct, n_bins):
    """Sort by score, split into n_bins contiguous groups as equal as
    possible: group b holds sorted indices [floor(b*N/n), floor((b+1)*N/n)).
    Ties are split by sorted position (stable sort), disclosed in README."""
    n = len(scores)
    if n == 0:
        return None, []
    order = sorted(range(n), key=lambda i: scores[i])
    ece = 0.0
    bins = []
    for b in range(n_bins):
        lo_i = (b * n) // n_bins
        hi_i = ((b + 1) * n) // n_bins
        idx = order[lo_i:hi_i]
        if idx:
            mean_score = sum(scores[i] for i in idx) / len(idx)
            mean_correct = sum(correct[i] for i in idx) / len(idx)
            gap = abs(mean_correct - mean_score)
            ece += (len(idx) / n) * gap
            score_lo = min(scores[i] for i in idx)
            score_hi = max(scores[i] for i in idx)
        else:
            mean_score = mean_correct = gap = score_lo = score_hi = None
        bins.append({
            "bin": b,
            "count": len(idx),
            "score_min": score_lo,
            "score_max": score_hi,
            "mean_score": mean_score,
            "mean_correct": mean_correct,
            "abs_gap": gap,
        })
    return ece, bins


# ---- Independent checker: separate implementations, re-reads the file ----

def checker_ece_equal_width(scores, correct, n_bins):
    n = len(scores)
    total = 0.0
    for b in range(n_bins):
        lo = b / n_bins
        hi = (b + 1) / n_bins
        members = [(s, c) for s, c in zip(scores, correct)
                   if (lo <= s < hi) or (b == n_bins - 1 and s == 1.0)]
        if members:
            ms = sum(s for s, _ in members) / len(members)
            mc = sum(c for _, c in members) / len(members)
            total += (len(members) / n) * abs(mc - ms)
    return total


def checker_ece_equal_mass(scores, correct, n_bins):
    pairs = sorted(zip(scores, correct), key=lambda t: t[0])
    n = len(pairs)
    total = 0.0
    for b in range(n_bins):
        chunk = pairs[(b * n) // n_bins: ((b + 1) * n) // n_bins]
        if chunk:
            ms = sum(s for s, _ in chunk) / len(chunk)
            mc = sum(c for _, c in chunk) / len(chunk)
            total += (len(chunk) / n) * abs(mc - ms)
    return total


def checker_temperature(p):
    p = min(1.0 - 1e-6, max(1e-6, p))
    odds = (p / (1.0 - p)) ** (1.0 / 0.75)
    return odds / (1.0 + odds)


def find_rows_file():
    # Local copy beside the script wins only when present (desk smoke /
    # deliberate copy); otherwise the census-found seat path.
    local = os.path.join(HERE, LOCAL_NAME)
    if os.path.isfile(local):
        return local, "local_beside_script"
    if os.path.isfile(SEAT_PATH):
        return SEAT_PATH, "seat_census_path"
    return None, None


def load_rows(path):
    rows = []
    invalid = []
    blank = 0
    with open(path, "r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            if not line.strip():
                blank += 1
                continue
            try:
                obj = json.loads(line)
                score = float(obj["score"])
                correct_raw = obj["correct"]
                if isinstance(correct_raw, bool):
                    correct = 1.0 if correct_raw else 0.0
                else:
                    correct = float(correct_raw)
                if not (0.0 <= score <= 1.0):
                    raise ValueError("score out of [0,1]: %r" % score)
                if correct not in (0.0, 1.0):
                    raise ValueError("correct not 0/1: %r" % correct_raw)
                rows.append({
                    "drive": obj.get("drive"),
                    "group": obj.get("group"),
                    "score": score,
                    "correct": correct,
                })
            except Exception as exc:  # counted, never silently dropped
                if len(invalid) < 20:
                    invalid.append({"line": lineno, "error": str(exc)})
                else:
                    invalid.append(None)
    invalid_count = len(invalid)
    invalid_sample = [x for x in invalid if x is not None][:20]
    return rows, invalid_count, invalid_sample, blank


def variant_block(scores, correct, scaled):
    out = {}
    ece10, bins10 = ece_equal_width(scores, correct, 10)
    ece10s, bins10s = ece_equal_width(scaled, correct, 10)
    out["ece_10_equal_width_primary"] = {
        "before": ece10, "after_T0.75": ece10s,
        "bins_before": bins10, "bins_after": bins10s,
    }
    ece15, bins15 = ece_equal_width(scores, correct, 15)
    ece15s, bins15s = ece_equal_width(scaled, correct, 15)
    out["ece_15_equal_width"] = {
        "before": ece15, "after_T0.75": ece15s,
        "bins_before": bins15, "bins_after": bins15s,
    }
    ecem, binsm = ece_equal_mass(scores, correct, 10)
    ecems, binsms = ece_equal_mass(scaled, correct, 10)
    out["ece_10_equal_mass"] = {
        "before": ecem, "after_T0.75": ecems,
        "bins_before": binsm, "bins_after": binsms,
    }
    return out


def matches(block):
    return (abs(block["before"] - EXPECTED_ECE_BEFORE) <= TOLERANCE
            and abs(block["after_T0.75"] - EXPECTED_ECE_AFTER) <= TOLERANCE)


def decide_verdict(row_count, variants):
    """Exact gate from PREDICTION.md. Returns (verdict, gate_passed, reasons)."""
    primary = variants["ece_10_equal_width_primary"]
    primary_match = matches(primary)
    rows_ok = (row_count == EXPECTED_ROWS)
    other_match = [name for name, blk in variants.items()
                   if name != "ece_10_equal_width_primary" and matches(blk)]
    reasons = []
    if primary_match and rows_ok:
        return "PASS", True, ["primary 10 equal-width ECE matches "
                               "0.1022 -> 0.0535 within 0.0005 and rows=25115"]
    if not primary_match and other_match:
        reasons.append("primary variant does not match; matching variant(s): "
                       + ", ".join(other_match))
        reasons.append("gate NOT passed until the ECE definition behind "
                       "0.1022 -> 0.0535 is confirmed")
        if not rows_ok:
            reasons.append("row count %d != 25115" % row_count)
        return "VARIANT_MATCH", False, reasons
    if primary_match and not rows_ok:
        reasons.append("primary ECE matches but row count %d != 25115"
                       % row_count)
    else:
        reasons.append("no pre-registered variant matches "
                       "0.1022 -> 0.0535 within 0.0005")
        if not rows_ok:
            reasons.append("row count %d != 25115" % row_count)
    reasons.append("BAR_MISS stands; calibration bootstrap stays BLOCKED")
    return "BAR_MISS", False, reasons


def main():
    lap("calibration ECE gate start - pure stdlib, no installs, no bootstrap")
    result = {
        "pack": "calibration-ece-gate-dec21",
        "seat_target": "3050",
        "expected": {
            "rows": EXPECTED_ROWS,
            "ece_before": EXPECTED_ECE_BEFORE,
            "ece_after_T0.75": EXPECTED_ECE_AFTER,
            "tolerance_each": TOLERANCE,
            "temperature": TEMPERATURE,
            "clip": [CLIP_LO, CLIP_HI],
            "conformal_0.9691": "record only, not recomputed in this pack "
                                "(no split/conformal columns in census rows)",
        },
        "fences": [
            "36/50 unchanged; this gate adds no study",
            "no bootstrap in this pack; bootstrap only after PASS",
            "no fake rows; missing file = BLOCKED_ROWS_MISSING",
            "exactly three pre-registered variants; no fishing beyond them",
        ],
    }
    path, source = find_rows_file()
    if path is None:
        lap("BLOCKED_ROWS_MISSING - neither %s nor local %s found"
            % (SEAT_PATH, LOCAL_NAME))
        result.update({
            "verdict": "BLOCKED_ROWS_MISSING",
            "gate_passed": False,
            "bootstrap": "BLOCKED",
            "rows_file": None,
            "looked_for": [SEAT_PATH, os.path.join(HERE, LOCAL_NAME)],
            "reasons": ["row file not found; nothing generated, "
                        "totals never turned into rows"],
        })
        write_result(result)
        return 2

    lap("rows file: %s (%s), %d bytes" % (path, source, os.path.getsize(path)))
    rows, invalid_count, invalid_sample, blank = load_rows(path)
    lap("loaded %d valid rows, %d invalid, %d blank lines"
        % (len(rows), invalid_count, blank))
    result["rows_file"] = path
    result["rows_file_source"] = source
    result["rows_file_bytes"] = os.path.getsize(path)
    result["row_count"] = len(rows)
    result["invalid_row_count"] = invalid_count
    result["invalid_sample"] = invalid_sample
    result["blank_lines"] = blank
    if invalid_count or not rows:
        result.update({
            "verdict": "BLOCKED_INVALID_ROWS",
            "gate_passed": False,
            "bootstrap": "BLOCKED",
            "reasons": ["%d invalid row(s); gate not graded on partial data"
                        % invalid_count] if invalid_count else
                       ["zero valid rows; gate not graded"],
        })
        lap("BLOCKED_INVALID_ROWS - see JSON")
        write_result(result)
        return 2

    scores = [r["score"] for r in rows]
    correct = [r["correct"] for r in rows]
    scaled = [temperature_scale(s) for s in scores]
    lap("temperature scaling applied: p' = sigmoid(logit(p)/0.75), "
        "clip [1e-6, 1-1e-6]")

    variants = variant_block(scores, correct, scaled)
    for name, blk in variants.items():
        lap("%s: ECE %.6f -> %.6f (T=0.75)%s"
            % (name, blk["before"], blk["after_T0.75"],
               "  PRIMARY" if name.endswith("primary") else ""))
    result["variants"] = variants
    result["variant_matches"] = {name: matches(blk)
                                 for name, blk in variants.items()}

    # Overall + per-group (primary 10 equal-width definition)
    result["overall"] = {
        "rows": len(rows),
        "score_mean": sum(scores) / len(scores),
        "correct_mean": sum(correct) / len(correct),
        "scaled_score_mean": sum(scaled) / len(scaled),
        "score_min": min(scores),
        "score_max": max(scores),
    }
    groups = defaultdict(list)
    for r, sc in zip(rows, scaled):
        groups[str(r["group"])].append((r["score"], r["correct"], sc))
    per_group = {}
    for g in sorted(groups):
        items = groups[g]
        gs = [x[0] for x in items]
        gc = [x[1] for x in items]
        gsc = [x[2] for x in items]
        ece_g, _ = ece_equal_width(gs, gc, 10)
        ece_gs, _ = ece_equal_width(gsc, gc, 10)
        per_group[g] = {
            "rows": len(items),
            "score_mean": sum(gs) / len(gs),
            "correct_mean": sum(gc) / len(gc),
            "ece_10_equal_width_before": ece_g,
            "ece_10_equal_width_after_T0.75": ece_gs,
        }
        lap("group %s: n=%d score_mean=%.6f correct_mean=%.6f ECE %.6f -> %.6f"
            % (g, len(items), per_group[g]["score_mean"],
               per_group[g]["correct_mean"], ece_g, ece_gs))
    result["per_group"] = per_group
    result["drive_count"] = len(set(str(r["drive"]) for r in rows))

    # Duplicate check: exact (drive, group, score, correct) tuples
    keys = [(str(r["drive"]), str(r["group"]), r["score"], r["correct"])
            for r in rows]
    counter = Counter(keys)
    dup_extra = sum(v - 1 for v in counter.values() if v > 1)
    dup_keys = sum(1 for v in counter.values() if v > 1)
    result["duplicates"] = {
        "exact_tuple": "drive+group+score+correct",
        "unique_rows": len(counter),
        "duplicate_keys": dup_keys,
        "extra_duplicate_rows": dup_extra,
        "note": "reported only; duplicates alone do not pass or fail the gate",
    }
    lap("duplicates: %d unique, %d duplicate keys, %d extra rows"
        % (len(counter), dup_keys, dup_extra))

    # Independent checker: re-read file, recompute separately
    lap("independent checker recount (re-read + separate binning)...")
    rows2, invalid2, _, _ = load_rows(path)
    s2 = [r["score"] for r in rows2]
    c2 = [r["correct"] for r in rows2]
    scaled2 = [checker_temperature(s) for s in s2]
    checker = {
        "row_count_recount": len(rows2),
        "invalid_recount": invalid2,
        "ece_10_equal_width_before": checker_ece_equal_width(s2, c2, 10),
        "ece_10_equal_width_after": checker_ece_equal_width(scaled2, c2, 10),
        "ece_15_equal_width_before": checker_ece_equal_width(s2, c2, 15),
        "ece_15_equal_width_after": checker_ece_equal_width(scaled2, c2, 15),
        "ece_10_equal_mass_before": checker_ece_equal_mass(s2, c2, 10),
        "ece_10_equal_mass_after": checker_ece_equal_mass(scaled2, c2, 10),
    }
    pairs = [
        ("ece_10_equal_width_primary", "before",
         checker["ece_10_equal_width_before"]),
        ("ece_10_equal_width_primary", "after_T0.75",
         checker["ece_10_equal_width_after"]),
        ("ece_15_equal_width", "before", checker["ece_15_equal_width_before"]),
        ("ece_15_equal_width", "after_T0.75",
         checker["ece_15_equal_width_after"]),
        ("ece_10_equal_mass", "before", checker["ece_10_equal_mass_before"]),
        ("ece_10_equal_mass", "after_T0.75",
         checker["ece_10_equal_mass_after"]),
    ]
    max_diff = max(abs(variants[name][key] - val) for name, key, val in pairs)
    checker["max_abs_diff_vs_runner"] = max_diff
    checker["agree"] = bool(max_diff <= 1e-9
                            and checker["row_count_recount"] == len(rows)
                            and invalid2 == invalid_count)
    result["checker"] = checker
    lap("checker agree=%s max_diff=%.3g recount=%d"
        % (checker["agree"], max_diff, checker["row_count_recount"]))

    verdict, gate_passed, reasons = decide_verdict(len(rows), variants)
    if not checker["agree"]:
        verdict = "BAR_MISS"
        gate_passed = False
        reasons = ["independent checker disagrees with runner; "
                   "gate not passed, miss stands"] + reasons
    result["verdict"] = verdict
    result["gate_passed"] = gate_passed
    result["reasons"] = reasons
    result["bootstrap"] = ("UNBLOCKED_FOR_NEXT_PACK_ONLY" if gate_passed
                           else "BLOCKED")
    lap("VERDICT %s gate_passed=%s bootstrap=%s"
        % (verdict, gate_passed, result["bootstrap"]))
    for reason in reasons:
        lap("reason: " + reason)
    write_result(result)
    lap("wrote %s - send that JSON back" % RESULT_NAME)
    return 0 if gate_passed else 1


def write_result(result):
    out = os.path.join(HERE, RESULT_NAME)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("RESULT_JSON %s" % out, flush=True)


if __name__ == "__main__":
    sys.exit(main())
