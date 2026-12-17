#!/usr/bin/env python3
"""Repair the published AutoE2E nuplan-epoch-5 checkpoint (Fix A).

THE FINDING (Nov 17-18, 2026): TIER IV / Autoware Foundation's
published `models/nuplan-epoch-5/checkpoint.pt` was saved in an older
format that carries config and model-state identity digests but no
metrics digest. Their evaluation inspector
(`inspect_reactive_checkpoint_identity`) therefore rejects it --
"Reactive checkpoint metrics_sha256 does not match its payload" --
while their training loader accepts the same file through a legacy
path (`pinned_checkpoint_sha256_v1`). Full record:
nuplan-hash-extraction-nov18.md in this staging folder.

THE REPAIR: the missing digest is a pure function of data already in
the file -- the payload's own `metrics` mapping, hashed by their
canonical-JSON method (`reactive_metrics_sha256`). This script
computes it and inserts it as a top-level `metrics_sha256` key, in
exactly the position a healthy payload carries it (verified against
the kitscenes-epoch-5 payload: immediately after `config_sha256`,
before `model_state_sha256`). Nothing else is changed: no tensor,
config value, or metrics value is touched, and the script proves
that before and after by recomputing the config and model-state
digests and comparing them against the values stored in the file.

SAFETY PROPERTIES:
- The input is anchored: the script refuses to run on any file
  whose whole-file SHA-256 is not the pinned published artifact
  (ca8b43d7...f29b, the constant their own code pins for this file).
- The original is never overwritten: output goes to a NEW path
  (default: `checkpoint-repaired.pt` beside the input); the script
  refuses if the output path exists or equals the input path, and
  re-hashes the original at the end to prove it is untouched.
- If the input already carries a metrics_sha256, the script does
  not repair: it verifies it. Equal -> "already healthy", no file
  written. Different -> hard error (a recorded digest that disagrees
  with its payload is a tamper case, not a repair case).
- Before inserting anything, the payload must be in exactly the
  documented state: recomputed config and model-state digests must
  equal the stored ones.

EXPECTED VALUES for the published artifact (from the Nov 18
extraction, reproduced in the Fix B harness):
- input file SHA-256:  ca8b43d7a777d6fd9195bb253d1452f3cd645f7aab3bd0e36b1f74ffb31df29b
- stored config_sha256:  e06fb3943e32bdab7c8b53f597ec216d5636591a73a7206045a465ffa49d1ea0
- stored model_state_sha256:  30ad1af5ab1ddfa14699f95751358608f929fb8c006f8f7e1347008179c90d9e
- computed metrics_sha256 (to insert):  ac270ade61c3d280900bad866652ad83e6186d64338684764af1586942ad6d4f
The repaired file's whole-file SHA-256 WILL differ from the pinned
hash -- necessarily, since a field was added. The repaired file's
identity is anchored by its three embedded digests (all verified
below) plus this script's printed record, not by the old pin.

USAGE (Colab, after downloading the checkpoint):
    python3 repair_nuplan_checkpoint.py /path/to/checkpoint.pt
    python3 repair_nuplan_checkpoint.py /path/to/checkpoint.pt --output /path/to/repaired.pt

Requires torch (the checkpoint load/save round-trip). The digest
mathematics and the insertion placement were validated without
torch in the Nov 18 desk work (see repair-prep-nov18.md); the
load/save round-trip itself is exercised when this runs in a
session.
"""

import argparse
import hashlib
import json
import sys
from collections import OrderedDict
from pathlib import Path
from typing import Any, Mapping

import torch

PINNED_INPUT_SHA256 = (
    "ca8b43d7a777d6fd9195bb253d1452f3cd645f7aab3bd0e36b1f74ffb31df29b"
)

# Key order of a healthy three-digest payload, read off the
# published kitscenes-epoch-5 checkpoint (Nov 18) and matching the
# payload construction in their save path
# (Model/training/reactive_stage_runner.py, ~line 2365).
HEALTHY_KEY_ORDER = [
    "model_state_dict",
    "config",
    "config_sha256",
    "metrics_sha256",
    "model_state_sha256",
    "epoch",
    "metrics",
    "training_state",
    "optimizer_state_dict",
    "scheduler_state_dict",
]


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --- Their canonical digest method, copied from
# --- Model/training/reactive_stage_runner.py (pinned revision
# --- 40a75cf8a26b60f6b094125e3924fe0bdb427b02, lines 253-306).

def reactive_config_sha256(config: Mapping[str, Any]) -> str:
    payload = json.dumps(
        dict(config),
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("ascii")
    return hashlib.sha256(payload).hexdigest()


def reactive_metrics_sha256(metrics: Mapping[str, Any]) -> str:
    payload = json.dumps(
        dict(metrics),
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("ascii")
    return hashlib.sha256(payload).hexdigest()


def reactive_model_state_sha256(state_dict: Mapping[str, Any]) -> str:
    """Hash tensor identity and bytes independently of torch serialization."""
    digest = hashlib.sha256()
    for name, value in sorted(state_dict.items()):
        if not torch.is_tensor(value):
            raise ValueError(f"model state value {name!r} is not a tensor")
        tensor = value.detach().cpu().contiguous()
        metadata = json.dumps(
            {
                "dtype": str(tensor.dtype),
                "name": name,
                "shape": list(tensor.shape),
            },
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("ascii")
        digest.update(len(metadata).to_bytes(8, "little"))
        digest.update(metadata)
        raw = (
            tensor.reshape(tensor.numel())
            .view(torch.uint8)
            .numpy()
            .tobytes(order="C")
        )
        digest.update(len(raw).to_bytes(8, "little"))
        digest.update(raw)
    return digest.hexdigest()


# --- Repair proper.

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", type=Path, help="the published nuplan-epoch-5 checkpoint.pt")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="where to write the repaired checkpoint "
        "(default: checkpoint-repaired.pt beside the input)",
    )
    args = parser.parse_args()

    input_path: Path = args.input
    output_path: Path = args.output or input_path.with_name("checkpoint-repaired.pt")

    if not input_path.is_file():
        print(f"ERROR: input not found: {input_path}", file=sys.stderr)
        return 2
    if output_path.resolve() == input_path.resolve():
        print("ERROR: output path equals the input path; the original "
              "is never overwritten.", file=sys.stderr)
        return 2
    if output_path.exists():
        print(f"ERROR: output already exists: {output_path} "
              "(refusing to overwrite)", file=sys.stderr)
        return 2

    input_hash_before = file_sha256(input_path)
    print(f"input:            {input_path}")
    print(f"input SHA-256:    {input_hash_before}")
    if input_hash_before != PINNED_INPUT_SHA256:
        print("ERROR: this is not the pinned published artifact "
              f"(expected {PINNED_INPUT_SHA256}). The repair is "
              "anchored to that exact file and refuses all others.",
              file=sys.stderr)
        return 2
    print("pinned artifact:  CONFIRMED (matches the hash their own code pins)")

    payload = torch.load(input_path, map_location="cpu", weights_only=False)
    config = payload.get("config")
    metrics = payload.get("metrics")
    state_dict = payload.get("model_state_dict")
    if not (
        isinstance(config, Mapping)
        and isinstance(metrics, Mapping)
        and isinstance(state_dict, Mapping)
    ):
        print("ERROR: payload identity fields are missing", file=sys.stderr)
        return 2

    computed_config = reactive_config_sha256(config)
    computed_metrics = reactive_metrics_sha256(metrics)
    computed_state = reactive_model_state_sha256(state_dict)
    print(f"config digest:    computed {computed_config}")
    print(f"                  stored   {payload.get('config_sha256')}")
    print(f"metrics digest:   computed {computed_metrics}")
    print(f"                  stored   {payload.get('metrics_sha256')}")
    print(f"state digest:     computed {computed_state}")
    print(f"                  stored   {payload.get('model_state_sha256')}")

    # Gate 1: the payload must be in exactly the documented state.
    if computed_config != payload.get("config_sha256"):
        print("ERROR: config digest does not match its payload; "
              "this file is not in the documented state. Not repairing.",
              file=sys.stderr)
        return 1
    if computed_state != payload.get("model_state_sha256"):
        print("ERROR: model-state digest does not match its payload; "
              "this file is not in the documented state. Not repairing.",
              file=sys.stderr)
        return 1
    print("pre-repair gates: config and model-state digests both match "
          "their payload (the weights are exactly the published ones)")

    # Gate 2: an existing metrics digest is verified, never repaired over.
    if "metrics_sha256" in payload:
        if payload["metrics_sha256"] == computed_metrics:
            print("ALREADY HEALTHY: this checkpoint already carries the "
                  "correct metrics_sha256. Nothing written.")
            return 0
        print("ERROR: this checkpoint carries a metrics_sha256 that "
              "DISAGREES with its payload. That is a tamper case, not "
              "a repair case. Nothing written.", file=sys.stderr)
        return 1

    # Insert the computed digest at the healthy position: a new
    # mapping in HEALTHY_KEY_ORDER, with the digest placed
    # immediately after config_sha256; any extra keys keep their
    # original relative order afterwards.
    repaired = OrderedDict()
    for key in HEALTHY_KEY_ORDER:
        if key == "metrics_sha256":
            repaired[key] = computed_metrics
        elif key in payload:
            repaired[key] = payload[key]
    for key, value in payload.items():
        if key not in repaired:
            repaired[key] = value

    torch.save(repaired, output_path)
    print(f"repaired file:    {output_path}")

    # Verify the round-trip: reload and recompute all three digests.
    check = torch.load(output_path, map_location="cpu", weights_only=False)
    rt_config = reactive_config_sha256(check["config"])
    rt_metrics = reactive_metrics_sha256(check["metrics"])
    rt_state = reactive_model_state_sha256(check["model_state_dict"])
    print(f"round-trip:       config  {rt_config} "
          f"({'MATCH' if rt_config == computed_config else 'MISMATCH'})")
    print(f"round-trip:       metrics {rt_metrics} "
          f"({'MATCH' if rt_metrics == computed_metrics else 'MISMATCH'})")
    print(f"round-trip:       state   {rt_state} "
          f"({'MATCH' if rt_state == computed_state else 'MISMATCH'})")
    if not (rt_config == computed_config and rt_metrics == computed_metrics
            and rt_state == computed_state):
        print("ERROR: round-trip verification failed; the repaired "
              "file does not carry the expected digests.", file=sys.stderr)
        return 1
    print("weights proof:    the model-state digest of the repaired "
          "file equals the stored digest of the original -- no tensor "
          "was altered by the repair")

    print(f"repaired SHA-256: {file_sha256(output_path)} "
          "(differs from the pin, as it must: one field was added)")
    input_hash_after = file_sha256(input_path)
    print(f"original SHA-256: {input_hash_after} "
          f"({'UNTOUCHED' if input_hash_after == input_hash_before else 'CHANGED!'})")
    if input_hash_after != input_hash_before:
        return 1
    print("REPAIR COMPLETE: their unmodified inspector's three "
          "comparisons now all have matching values in this file.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
