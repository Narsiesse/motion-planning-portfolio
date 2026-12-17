"""BIB #3 - post-hoc OOD scores: the indexed extractor.

Run 0's saved outputs are decoded detections only - (N, 9) rows of
[box7, label, score] per frame. No logits, no features were saved,
so the energy and Mahalanobis scores of recipes Sec. R14 #3 cannot
be computed from those files (the census's "desk arithmetic on
files that exist" premise fails on inspection - recorded in the
build note). This extractor re-runs the Run 0 model's forward pass
with two taps added, changing nothing about the model or the
decode:

  tap 1 - the raw class logits of each kept detection's own head
          group, at its anchor (energy score input);
  tap 2 - the shared-conv feature vector (64-d) at the detection's
          anchor location (Mahalanobis input) - the penultimate
          representation every head reads.

The decode is replicated with anchor indices carried through
pp_model.postprocess's exact procedure (same thresholds, same
per-class NMS, re-implemented only to keep the flat anchor index
of every kept row). Two guards are enforced in code:

  K-OOD-1   the extractor's detections must reproduce Run 0's
            saved detections on the smoke drive (boxes / labels /
            scores within 1e-3) or the build stops;
  K-OOD-1b  sigmoid(max tapped logits) must equal each kept
            detection's score within 1e-4, or the tap mapping is
            wrong and the build stops.

Modes:
  smoke    one val drive, first N frames, guards only
  extract  a manifest partition -> per-drive .npz with, per kept
           detection: det (M, 9) in Run 0's saved format, logits
           (M, 10) NaN-padded, feats (M, 64)

Built with AI assistance (Beulah), directed, run, and reviewed by
Narsiesse - assistance labelled openly, per his standing rule.
"""
import argparse
import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pp_model  # noqa: E402  (byte-identical copy, SHA in build note)

GOAL = os.path.expanduser(
    "~/workspace/goals/motion-planning-learning-portfolio")
# AUDIT PATCH (Dec 3): env overrides, defaults unchanged (desk tree).
# On his PC set CADC_ROOT=C:\content\cadc, OOD_WEIGHTS to the Lane 1B
# package's weights\model.safetensors, OOD_MANIFEST / OOD_SAVED_RUN0
# to wherever those live there - the desk defaults do not exist on
# the PC. Mirrors Lane 1B's CADC_ROOT convention.
WEIGHTS = os.environ.get(
    "OOD_WEIGHTS",
    os.path.join(GOAL, "hidden_files/edge-case-transfer-scratch",
                 "weights/model.safetensors"))
MANIFEST = os.environ.get(
    "OOD_MANIFEST",
    os.path.join(GOAL, "hidden_files",
                 "edge-case-freeze-manifest-nov27.csv"))
DATA_ROOT = os.environ.get("CADC_ROOT", os.path.join(GOAL, "data/cadc"))
SAVED_RUN0 = os.environ.get(
    "OOD_SAVED_RUN0",
    os.path.join(GOAL, "hidden_files/edge-case-transfer-scratch",
                 "runs"))
MAX_LOGITS = 10


# --- carried verbatim from Arm 8's run_transfer.py ----------------
def load_points(date, drive, bname):
    path = os.path.join(DATA_ROOT, date, drive, "labeled",
                        "lidar_points", "data", bname)
    if os.path.isfile(path):
        return np.fromfile(path, dtype=np.float32).reshape(-1, 4)
    # AUDIT PATCH (Dec 3): fall back to the per-drive labeled.zip
    # (his PC tree form - drives there are NOT extracted). Lane 1B's
    # verified fallback, carried verbatim in logic.
    import zipfile
    zpath = os.path.join(DATA_ROOT, date, drive, "labeled.zip")
    with zipfile.ZipFile(zpath) as z:
        raw = z.read("labeled/lidar_points/data/" + bname)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 4)


def list_bins(date, drive):
    """Lidar bin filenames for a drive, from the extracted tree if
    present, else from labeled.zip (AUDIT PATCH, Dec 3 - Lane 1B's
    list_bins logic)."""
    bdir = os.path.join(DATA_ROOT, date, drive, "labeled",
                        "lidar_points", "data")
    if os.path.isdir(bdir):
        return sorted(os.listdir(bdir))
    import zipfile
    zpath = os.path.join(DATA_ROOT, date, drive, "labeled.zip")
    with zipfile.ZipFile(zpath) as z:
        return sorted(os.path.basename(n) for n in z.namelist()
                      if n.startswith("labeled/lidar_points/data/")
                      and n.endswith(".bin"))


def make_input(points, intensity_scale):
    out = np.zeros((len(points), 5), dtype=np.float32)
    out[:, :3] = points[:, :3]
    out[:, 3] = points[:, 3] * intensity_scale
    out[:, 4] = 0.0
    return out


def partition_drives(partition):
    rows = list(csv.DictReader(open(MANIFEST)))
    return [r for r in rows if r["partition"] == partition]
# ------------------------------------------------------------------


def postprocess_indexed(boxes, scores, labels, score_thresh=0.10,
                        nms_iou=0.2, pre_max=1000, post_max=83):
    """pp_model.postprocess, verbatim procedure, also returning the
    flat anchor index of every kept row."""
    keep_rows, keep_idx = [], []
    boxes_np = boxes.numpy()
    scores_np = scores.numpy()
    labels_np = labels.numpy()
    for cls in range(len(pp_model.CLASSES)):
        idx = np.nonzero((labels_np == cls)
                         & (scores_np >= score_thresh))[0]
        if len(idx) == 0:
            continue
        order = idx[np.argsort(-scores_np[idx], kind="stable")][:pre_max]
        kept = []
        reach = 0.5 * np.hypot(boxes_np[:, 3], boxes_np[:, 4])
        for i in order:
            ok = True
            for j in kept:
                if (abs(boxes_np[i, 0] - boxes_np[j, 0])
                        + abs(boxes_np[i, 1] - boxes_np[j, 1])
                        < reach[i] + reach[j]
                        and pp_model.bev_iou(boxes_np[i], boxes_np[j])
                        > nms_iou):
                    ok = False
                    break
            if ok:
                kept.append(i)
                if len(kept) >= post_max:
                    break
        for i in kept:
            keep_rows.append(np.concatenate(
                [boxes_np[i], [float(cls), float(scores_np[i])]]))
            keep_idx.append(int(i))
    if not keep_rows:
        return (np.zeros((0, 9), dtype=np.float32),
                np.zeros((0,), dtype=np.int64))
    out = np.stack(keep_rows).astype(np.float32)
    keep_idx = np.asarray(keep_idx, dtype=np.int64)
    order = np.argsort(-out[:, 8], kind="stable")
    return out[order], keep_idx[order]


class TappedModel:
    """Forward pass with the shared-conv feature map captured and
    an indexed decode over the model's own outputs."""

    def __init__(self, weights):
        import torch
        self.torch = torch
        torch.set_num_threads(4)
        self.model, self.rep = pp_model.load_model(weights)
        self.shared = None
        self.model.head.shared_conv.register_forward_hook(
            lambda mod, inp, out: setattr(self, "shared", out.detach()))

    def run_frame(self, points):
        torch = self.torch
        inp = make_input(points, 255.0)
        voxels, indices, num_points = pp_model.hard_voxelize(inp)
        with torch.no_grad():
            out = self.model(torch.from_numpy(voxels),
                             torch.from_numpy(num_points),
                             torch.from_numpy(indices))
        boxes_all = out["batch_box"][0, :, :7]
        scores, labels, group_of, anchor_of = [], [], [], []
        offset = 0
        for g, (cls_preds, mapping) in enumerate(
                zip(out["cls"], out["multihead_label_mapping"])):
            s, c = cls_preds[0].sigmoid().max(dim=-1)
            scores.append(s)
            labels.append(mapping[c] - 1)
            a_g = cls_preds.shape[1]
            group_of.append(np.full(a_g, g, dtype=np.int64))
            anchor_of.append(np.arange(a_g, dtype=np.int64) + 0)
            offset += a_g
        scores = torch.cat(scores)
        labels = torch.cat(labels)
        group_of = np.concatenate(group_of)
        anchor_of = np.concatenate(anchor_of)
        det, keep = postprocess_indexed(boxes_all, scores, labels)
        # taps for the kept rows
        shared = self.shared[0]              # (64, H, W)
        _, h, w = shared.shape
        logits = np.full((len(det), MAX_LOGITS), np.nan,
                         dtype=np.float32)
        feats = np.zeros((len(det), shared.shape[0]), dtype=np.float32)
        for row, flat in enumerate(keep):
            g = int(group_of[flat])
            a = int(anchor_of[flat])
            lg = out["cls"][g][0, a].numpy().astype(np.float32)
            logits[row, :len(lg)] = lg
            hw = h * w
            y = (a % hw) // w
            x = a % w
            feats[row] = shared[:, y, x].numpy()
            # K-OOD-1b: the tap must reproduce the detection's score
            sig = 1.0 / (1.0 + np.exp(-float(np.max(lg))))
            assert abs(sig - float(det[row, 8])) <= 1e-4, (
                f"K-OOD-1b TAP MISMATCH row {row}: sigmoid(max logit) "
                f"{sig:.6f} vs score {float(det[row, 8]):.6f}")
        return det, logits, feats


def drive_frames(date, drive):
    ddir = os.path.join(DATA_ROOT, date, drive)
    ann = json.load(open(os.path.join(ddir, "3d_ann.json")))
    # AUDIT PATCH (Dec 3): zip-aware listing (was: os.listdir on the
    # extracted tree only - FileNotFound on his PC's labeled.zip tree).
    bins = list_bins(date, drive)
    assert len(bins) == len(ann), f"{date}/{drive}: bins != frames"
    return bins


def mode_smoke(args):
    tm = TappedModel(WEIGHTS)
    print("LOAD REPORT:", json.dumps(tm.rep), flush=True)
    r = partition_drives("val")[0]
    date, drive = r["date"], r["drive"]
    tag = f"{date}_{drive}"
    saved = np.load(os.path.join(SAVED_RUN0, "val0", "detections",
                                 tag + ".npz"))
    bins = drive_frames(date, drive)[:args.frames]
    worst = 0.0
    for i, b in enumerate(bins):
        det, logits, feats = tm.run_frame(load_points(date, drive, b))
        ref = saved[f"f{i}"].astype(np.float32)
        assert det.shape == ref.shape, (
            f"K-OOD-1 COUNT MISMATCH frame {i}: {det.shape} vs "
            f"{ref.shape}")
        if len(det):
            worst = max(worst, float(np.abs(det - ref).max()))
    assert worst <= 1e-3, f"K-OOD-1 REPRODUCTION FAIL: {worst}"
    print(f"SMOKE OK {tag}: {len(bins)} frames, guards K-OOD-1 / "
          f"K-OOD-1b passed, worst |det - saved| = {worst:.2e}",
          flush=True)


def mode_extract(args):
    tm = TappedModel(WEIGHTS)
    print("LOAD REPORT:", json.dumps(tm.rep), flush=True)
    os.makedirs(args.out_dir, exist_ok=True)
    for r in partition_drives(args.partition):
        date, drive = r["date"], r["drive"]
        tag = f"{date}_{drive}"
        done = os.path.join(args.out_dir, tag + ".done")
        if os.path.exists(done):
            print(f"[{tag}] already done, skipping", flush=True)
            continue
        bins = drive_frames(date, drive)
        dets, lgs, fts = [], [], []
        for b in bins:
            det, logits, feats = tm.run_frame(
                load_points(date, drive, b))
            dets.append(det)
            lgs.append(logits)
            fts.append(feats)
        np.savez_compressed(
            os.path.join(args.out_dir, tag + ".npz"),
            **{f"d{i}": d for i, d in enumerate(dets)},
            **{f"l{i}": x for i, x in enumerate(lgs)},
            **{f"e{i}": x for i, x in enumerate(fts)})
        with open(done, "w") as f:
            f.write(f"frames={len(dets)}\n")
        print(f"[{tag}] DONE {len(dets)} frames", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["smoke", "extract"])
    ap.add_argument("--partition", default="val")
    ap.add_argument("--frames", type=int, default=10)
    ap.add_argument("--out-dir", default="extract")
    a = ap.parse_args()
    if a.mode == "smoke":
        mode_smoke(a)
    else:
        mode_extract(a)
