"""Capstone common code: per-partition validation, exact pooled
aggregation, and arm summaries for the AutoE2E capstone.

Written for the capstone notebook (autoe2e-capstone.ipynb),
which embeds this file's source verbatim in its common-code
cell; the desk machinery check tests this file and verifies
the embedding byte-for-byte, so the shipped code is the
tested code.

Pooling rule (from the vendor evaluator's own arithmetic at
the pinned revision: it accumulates raw sums and divides at
the end): every pooled figure below is sum(value_i * count_i)
over sum(count_i), with the counts the vendor metrics carry.
The one exception is the route IoU family, whose raw cell
counts the metrics file does not carry; those are pooled as
corridor-valid-sample-weighted means and labelled as such.
"""

import hashlib
import json
from pathlib import Path

HORIZONS = ("1s", "2s", "3s", "5s", "6p4s")
EXPECTED_PARTITIONS = 117
EXPECTED_SAMPLES = 11035


def _pool_mean(pairs):
    """Pooled mean from (value, count) pairs. A pair with a
    None value or a zero count contributes nothing. Returns
    (mean_or_None, total_count)."""
    num = 0.0
    den = 0
    for value, count in pairs:
        if value is None or not count:
            continue
        num += float(value) * int(count)
        den += int(count)
    return (num / den if den > 0 else None), den


def validate_partition(results_dir, ckpt_label, partition,
                       expected_samples, expected_ckpt_sha256):
    """A finished unit is: both files present and parseable,
    the metrics' sample count and the fragment's sample count
    both equal to the census count, the metrics' sample-UID
    digest equal to the fragment's inventory digest, and the
    fragment's checkpoint identity equal to the arm's
    expected checkpoint SHA-256. Returns (done, reason)."""
    arm_dir = Path(results_dir) / ckpt_label
    mpath = arm_dir / f"metrics_{partition}.json"
    ipath = arm_dir / f"inventory_{partition}.json"
    if not mpath.exists():
        return False, "metrics file missing"
    if not ipath.exists():
        return False, "inventory fragment missing"
    try:
        metrics = json.loads(mpath.read_text())
        fragment = json.loads(ipath.read_text())
    except Exception as error:
        return False, f"unparseable output file: {error}"
    if metrics.get("sample_count") != expected_samples:
        return False, (f"metrics sample_count "
                       f"{metrics.get('sample_count')} != census "
                       f"{expected_samples}")
    if fragment.get("sample_count") != expected_samples:
        return False, (f"fragment sample_count "
                       f"{fragment.get('sample_count')} != census "
                       f"{expected_samples}")
    if metrics.get("sample_uid_sha256") != fragment.get("sample_uid_digest"):
        return False, "metrics UID digest != inventory digest"
    if fragment.get("checkpoint_sha256") != expected_ckpt_sha256:
        return False, "fragment checkpoint identity mismatch"
    return True, "verified"


def pool_metrics(metrics_list):
    """Pool a list of vendor metrics dicts (one per partition)
    into one metrics dict of the same shape. Exact for every
    field whose underlying sums the metrics carry; the route
    IoU family is a labelled weighted mean (see module
    docstring)."""
    if not metrics_list:
        return None
    sample_count = sum(int(m["sample_count"]) for m in metrics_list)

    traj_in = [m["trajectory"] for m in metrics_list]
    valid = sum(int(t["valid_timestep_count"]) for t in traj_in)
    total = sum(int(t["total_timestep_count"]) for t in traj_in)
    nonfinite = sum(int(t["nonfinite_prediction_count"]) for t in traj_in)
    traj = {
        "valid_timestep_count": valid,
        "total_timestep_count": total,
        "valid_horizon_coverage": (valid / total) if total else None,
        "mean_abs_longitudinal_error_m": _pool_mean(
            [(t["mean_abs_longitudinal_error_m"],
              t["valid_timestep_count"]) for t in traj_in])[0],
        "mean_abs_lateral_error_m": _pool_mean(
            [(t["mean_abs_lateral_error_m"],
              t["valid_timestep_count"]) for t in traj_in])[0],
        "nonfinite_prediction_count": nonfinite,
        "nonfinite_prediction_rate": (nonfinite / sample_count)
        if sample_count else None,
    }
    for name in HORIZONS:
        ade, ade_n = _pool_mean(
            [(t[f"ade_{name}_m"], t[f"ade_{name}_sample_count"])
             for t in traj_in])
        fde, fde_n = _pool_mean(
            [(t[f"fde_{name}_m"], t[f"fde_{name}_sample_count"])
             for t in traj_in])
        traj[f"ade_{name}_m"] = ade
        traj[f"fde_{name}_m"] = fde
        traj[f"ade_{name}_sample_count"] = ade_n
        traj[f"fde_{name}_sample_count"] = fde_n

    route_in = [m.get("route") or {} for m in metrics_list]
    corridor_weights = [int(r.get("corridor_valid_sample_count") or 0)
                        for r in route_in]
    route = {
        "corridor_valid_sample_count": sum(corridor_weights),
        "destination_valid_sample_count": sum(
            int(r.get("destination_valid_sample_count") or 0)
            for r in route_in),
        "channel_valid_sample_count": [
            sum(int(r["channel_valid_sample_count"][i])
                for r in route_in
                if r.get("channel_valid_sample_count"))
            for i in range(2)
        ],
    }
    route["destination_localization_error_m"] = _pool_mean(
        [(r.get("destination_localization_error_m"),
          r.get("destination_valid_sample_count")) for r in route_in])[0]
    route["route_zero_trajectory_delta_m"] = _pool_mean(
        [(r.get("route_zero_trajectory_delta_m"),
          r.get("route_zero_sample_count")) for r in route_in])[0]
    route["route_zero_sample_count"] = sum(
        int(r.get("route_zero_sample_count") or 0) for r in route_in)
    route["route_swap_trajectory_delta_m"] = _pool_mean(
        [(r.get("route_swap_trajectory_delta_m"),
          r.get("route_swap_sample_count")) for r in route_in])[0]
    route["route_swap_sample_count"] = sum(
        int(r.get("route_swap_sample_count") or 0) for r in route_in)
    route["route_swap_directional_correctness"] = _pool_mean(
        [(r.get("route_swap_directional_correctness"),
          r.get("route_swap_directional_sample_count"))
         for r in route_in])[0]
    route["route_swap_directional_sample_count"] = sum(
        int(r.get("route_swap_directional_sample_count") or 0)
        for r in route_in)
    # The labelled exception: the vendor pools raw corridor
    # cell counts for these four; the metrics file does not
    # carry them. Weighted means of the per-partition values,
    # with the per-partition range beside them.
    route_family = {}
    for field in ("iou", "dice", "precision", "recall"):
        value = _pool_mean(
            [(r.get(field), w)
             for r, w in zip(route_in, corridor_weights)])[0]
        present = [r[field] for r in route_in if r.get(field) is not None]
        route_family[field] = {
            "weighted_mean": value,
            "per_partition_min": min(present) if present else None,
            "per_partition_max": max(present) if present else None,
            "pooling": "corridor-valid-sample-weighted mean of "
                       "per-partition values (labelled "
                       "approximation - the vendor pools raw "
                       "corridor cell counts, which the metrics "
                       "file does not carry)",
        }
    route["iou_family_weighted"] = route_family
    gates = {r.get("fusion_gate_mean_abs") for r in route_in}
    route["fusion_gate_mean_abs"] = (
        gates.pop() if len(gates) == 1 else None)
    grads = {r.get("route_input_gradient_mean_abs") for r in route_in}
    route["route_input_gradient_mean_abs"] = (
        grads.pop() if len(grads) == 1 else None)

    bev_in = [m.get("bev_segmentation") or {} for m in metrics_list]
    if any(b.get("available") for b in bev_in):
        raise ValueError(
            "a partition reports BEV segmentation available, "
            "which this protocol never produced in the scoped "
            "runs - refusing to pool; treat as a finding")
    bev = {"available": False,
           "note": "unavailable in every partition, as in the "
                   "scoped runs under this protocol"}

    precisions = {json.dumps(m.get("inference_precision"),
                             sort_keys=True, default=str)
                  for m in metrics_list}
    if len(precisions) != 1:
        raise ValueError("partitions disagree on inference "
                         "precision - refusing to pool")

    return {
        "schema_version": "reactive_multitask_evaluation_v1",
        "sample_count": sample_count,
        "inference_precision": metrics_list[0].get("inference_precision"),
        "trajectory": traj,
        "bev_segmentation": bev,
        "route": route,
    }


def aggregate_arm(results_dir, ckpt_label, census_partitions,
                  expected_ckpt_sha256):
    """Aggregate one checkpoint arm over its finished units.
    census_partitions: the census list of partition dicts.
    Returns a summary dict; pooled figures over a partial set
    are labelled PARTIAL and are not the capstone result."""
    results_dir = Path(results_dir)
    finished = []
    pending = []
    reasons = {}
    for entry in census_partitions:
        partition = entry["partition"]
        done, reason = validate_partition(
            results_dir, ckpt_label, partition, entry["samples"],
            expected_ckpt_sha256)
        if done:
            finished.append(partition)
        else:
            pending.append(partition)
            reasons[partition] = reason

    metrics_list = []
    all_uids = []
    for partition in finished:
        arm_dir = results_dir / ckpt_label
        metrics_list.append(json.loads(
            (arm_dir / f"metrics_{partition}.json").read_text()))
        fragment = json.loads(
            (arm_dir / f"inventory_{partition}.json").read_text())
        uids = fragment["sample_uids"]
        recomputed = hashlib.sha256(
            "\n".join(sorted(uids)).encode("utf-8")).hexdigest()
        if recomputed != fragment["sample_uid_digest"]:
            raise ValueError(
                f"{partition}: fragment UID list does not hash "
                f"to its recorded digest - refusing to aggregate")
        all_uids.extend(uids)
    if len(all_uids) != len(set(all_uids)):
        raise ValueError("sample UIDs are not unique across "
                         "partitions - refusing to aggregate")

    pooled = pool_metrics(metrics_list) if metrics_list else None
    if pooled is not None:
        pooled["sample_uid_sha256"] = hashlib.sha256(
            "\n".join(sorted(all_uids)).encode("utf-8")).hexdigest()

    finished_samples = sum(
        e["samples"] for e in census_partitions
        if e["partition"] in set(finished))
    complete = (len(finished) == EXPECTED_PARTITIONS
                and finished_samples == EXPECTED_SAMPLES)
    return {
        "checkpoint": ckpt_label,
        "status": "COMPLETE" if complete else "PARTIAL",
        "partitions_finished": len(finished),
        "partitions_total": EXPECTED_PARTITIONS,
        "samples_finished": finished_samples,
        "samples_total": EXPECTED_SAMPLES,
        "pending_partitions": pending,
        "pending_reasons": reasons,
        "pooled_metrics": pooled,
        "result_role": (
            "the capstone result for this checkpoint"
            if complete else
            "INTERIM ONLY - pooled over the finished partitions; "
            "not the capstone result"),
    }
