"""Arm 8 TRANSFER training: LP (Run 2) and LP-FT (Run 4) for the
vendored PointPillars-MultiHead, per the build note section 5/6 specs.

Modes:
  prep   - one frozen forward pass per selected train frame; caches
           the shared-conv output (LP input), the backbone stage
           tensors LP-FT needs (ups0, ups1, b1), and the anchor
           assignment (state / positives / encoded targets) computed
           under the cbgs yaml thresholds.
  train  - LP (heads only, on cached shared features) or LP-FT
           (backbone block 2 + deblock 2 + heads, on cached stage
           tensors, heads initialised from --init). Saves a full
           safetensors state dict (init weights with trained tensors
           replaced) + a training log JSON.

Losses and assignment follow the build note Run 2 spec: sigmoid focal
(alpha 0.25, gamma 2.0; pos/neg weights 1.0/2.0 from the yaml),
smooth-L1 (beta 1/9) x code_weights x loc_weight 0.25, ResidualCoder
target encoding mirroring pp_model.decode_box_residuals exactly.
All BatchNorm stays in eval mode (S7): only conv weights/biases and
output convs train.

Built with AI assistance (Beulah), directed, run, and reviewed by
Narsiesse - assistance labelled openly, per his standing rule.

LANE2 VARIANT (Dec 1, 2026): verbatim copy of Arm 8's
train_transfer.py with ONLY these changes, each marked LANE2 in
place:
  (1) paths: SCRATCH / BASE_WEIGHTS resolve inside this package
      folder; the runner import is run_transfer_lane2;
  (2) prep accepts --pseudo <jsonl>: accepted Lane 2 pseudo-labels
      (detector-convention 7-vectors, class Pedestrian = det 8) are
      merged into the frame GT BEFORE anchor assignment, alongside
      the real labels, unchanged. Nothing else in the loss,
      assignment, or training code is changed.
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pp_model  # noqa: E402
import run_transfer_lane2 as rt  # noqa: E402  (LANE2 (1))

# LANE2 (1): package-relative paths.
_PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRATCH = _PKG
BASE_WEIGHTS = os.path.join(_PKG, "weights", "model.safetensors")
PSEUDO = {}  # LANE2 (2): {(date, drive, frame): [box7, ...]}

# CADC label -> detector class index (build note Run 2 spec)
LABEL2DET = {"Car": 0, "Truck": 1, "Bus": 3, "Bicycle": 7,
             "Pedestrian": 8, "Pedestrian With Object": 8}
# matched / unmatched thresholds from cbgs_pp_multihead.yaml
THRESH = {0: (0.6, 0.45), 1: (0.55, 0.4), 2: (0.5, 0.35),
          3: (0.55, 0.4), 4: (0.5, 0.35), 5: (0.55, 0.4),
          6: (0.5, 0.3), 7: (0.5, 0.35), 8: (0.6, 0.4),
          9: (0.6, 0.4)}
CODE_WEIGHTS = [1, 1, 1, 1, 1, 1, 1, 1, 0.2, 0.2]
LOC_WEIGHT = 0.25
POS_CLS_W, NEG_CLS_W = 1.0, 2.0
POS_CLASS_MULT = {}  # CR-T9: per-class positive-weight multipliers (Run 5)
FOCAL_ALPHA, FOCAL_GAMMA = 0.25, 2.0
PER_CLASS = 32768  # anchors per class (128x128 locations x 2 rotations)
GROUP_ROW_START = {}
_off = 0
for _gi, _grp in enumerate(pp_model.HEAD_CLASS_GROUPS):
    GROUP_ROW_START[_gi] = _off
    _off += PER_CLASS * len(_grp)


def encode_targets(gt_box, anchor):
    """ResidualCoder encoding mirroring decode_box_residuals.
    Layout: [x, y, z, dx, dy, dz, cos_res, sin_res, vx, vy]
    (decode splits index 6 as cost, index 7 as sint)."""
    xa, ya, za, dxa, dya, dza, ra = anchor[:7]
    xg, yg, zg, dxg, dyg, dzg, rg = gt_box[:7]
    diag = math.sqrt(dxa * dxa + dya * dya)
    return np.array([
        (xg - xa) / diag, (yg - ya) / diag, (zg - za) / dza,
        math.log(dxg / dxa), math.log(dyg / dya), math.log(dzg / dza),
        math.cos(rg) - math.cos(ra), math.sin(rg) - math.sin(ra),
        0.0, 0.0], dtype=np.float32)


def assign_frame(gt_boxes, gt_classes, anchors_np):
    """Returns (state uint8 (A,), pos_rows int64, pos_tgt (n,10),
    pos_cls int64, n_gt_covered, n_thresh_pos). state: 0 neg,
    1 pos, 2 ignore. n_thresh_pos counts positives the pure
    thresholds produced before the forced-anchor step."""
    A = len(anchors_np)
    state = np.zeros(A, dtype=np.uint8)
    best_iou = np.zeros(A, dtype=np.float32)
    best_gt = np.full(A, -1, dtype=np.int64)
    for gi, (gb, gc) in enumerate(zip(gt_boxes, gt_classes)):
        rows = np.arange(gc * PER_CLASS, (gc + 1) * PER_CLASS)
        anch = anchors_np[rows]
        diag_a = np.hypot(anch[:, 3], anch[:, 4])
        diag_g = np.hypot(gb[3], gb[4])
        d = np.hypot(anch[:, 0] - gb[0], anch[:, 1] - gb[1])
        cand = rows[d < 0.5 * (diag_a + diag_g) + 1e-6]
        for r in cand:
            v = pp_model.bev_iou(anchors_np[r], gb)
            if v > best_iou[r]:
                best_iou[r] = v
                best_gt[r] = gi
    n_thresh_pos = 0
    for gc in np.unique(gt_classes):
        matched, unmatched = THRESH[int(gc)]
        rows = np.arange(gc * PER_CLASS, (gc + 1) * PER_CLASS)
        ious = best_iou[rows]
        state[rows[ious >= matched]] = 1
        n_thresh_pos += int((ious >= matched).sum())
        mid = rows[(ious >= unmatched) & (ious < matched)]
        state[mid] = np.maximum(state[mid], 2)
    # forced best anchor per GT (declared build decision, Run 2 spec)
    covered = set()
    for gi, (gb, gc) in enumerate(zip(gt_boxes, gt_classes)):
        rows = np.arange(gc * PER_CLASS, (gc + 1) * PER_CLASS)
        ious = best_iou[rows].copy()
        ious[best_gt[rows] != gi] = -1
        j = int(np.argmax(ious))
        if ious[j] > 0:
            r = rows[j]
            state[r] = 1
            best_gt[r] = gi
            covered.add(gi)
    pos_rows = np.nonzero(state == 1)[0]
    if len(pos_rows):
        pos_tgt = np.stack([encode_targets(gt_boxes[best_gt[r]],
                                           anchors_np[r])
                            for r in pos_rows])
        pos_cls = np.array([gt_classes[best_gt[r]] for r in pos_rows],
                           dtype=np.int64)
    else:
        pos_tgt = np.zeros((0, 10), dtype=np.float32)
        pos_cls = np.zeros((0,), dtype=np.int64)
    return state, pos_rows.astype(np.int64), pos_tgt, pos_cls, \
        len(covered), n_thresh_pos


def frame_gt(ann_frame, pseudo_boxes=()):
    boxes, classes = [], []
    for cub in ann_frame["cuboids"]:
        det = LABEL2DET.get(cub["label"])
        if det is None:
            continue
        b = rt.cuboid_box(cub)
        if abs(b[0]) >= 51.2 or abs(b[1]) >= 51.2:
            continue
        boxes.append(b)
        classes.append(det)
    # LANE2 (2): pseudo-labels enter as additional Pedestrian (det 8)
    # positives, same range fence as real GT.
    for b in pseudo_boxes:
        if abs(b[0]) >= 51.2 or abs(b[1]) >= 51.2:
            continue
        boxes.append(np.asarray(b, dtype=np.float64))
        classes.append(8)
    return (np.array(boxes, dtype=np.float64).reshape(-1, 7),
            np.array(classes, dtype=np.int64))


def stage_forward(model, voxels, num_points, indices):
    """Frozen forward in stages; returns the cacheable tensors."""
    import torch
    with torch.no_grad():
        pf = model.vfe(voxels, num_points, indices)
        bev = pp_model.scatter_to_bev(pf, indices)
        b0 = model.backbone.blocks[0](bev)
        ups0 = model.backbone.deblocks[0](b0)
        b1 = model.backbone.blocks[1](b0)
        ups1 = model.backbone.deblocks[1](b1)
        b2 = model.backbone.blocks[2](b1)
        ups2 = model.backbone.deblocks[2](b2)
        feats = torch.cat([ups0, ups1, ups2], dim=1)
        shared = model.head.shared_conv(feats)
    return shared, ups0, ups1, b1


def mode_prep(args):
    import torch
    torch.set_num_threads(4)
    model, rep = pp_model.load_model(BASE_WEIGHTS)
    print("LOAD REPORT:", json.dumps(rep), flush=True)
    anchors = pp_model.generate_anchors().numpy()[:, :7]
    drives = rt.partition_drives("train")
    os.makedirs(args.cache, exist_ok=True)
    census = {"frames": 0, "gt_per_class": {}, "pos_per_class": {},
              "gt_total": 0, "gt_covered": 0, "thresh_pos_total": 0}
    for r in drives:
        date, drive = r["date"], r["drive"]
        tag = f"{date}_{drive}"
        out = os.path.join(args.cache, tag + ".npz")
        if os.path.exists(out):
            print(f"[{tag}] cached, skipping", flush=True)
            continue
        ddir = os.path.join(rt.DATA_ROOT, date, drive)
        ann = json.load(open(os.path.join(ddir, "3d_ann.json")))
        bins = rt.list_bins(date, drive)  # patched Dec 3: zip-aware (extracted tree or labeled.zip), same fix as Lane 1B
        idxs = list(range(0, len(bins), args.stride))
        if args.max_frames:
            idxs = idxs[:args.max_frames]
        store = {}
        t0 = time.perf_counter()
        for k, fi in enumerate(idxs):
            pts = rt.load_points(date, drive, bins[fi])
            inp = rt.make_input(pts, 255.0)
            vox, ind, npts = pp_model.hard_voxelize(inp)
            shared, ups0, ups1, b1 = stage_forward(
                model, torch.from_numpy(vox), torch.from_numpy(npts),
                torch.from_numpy(ind))
            gb, gc = frame_gt(ann[fi],
                              PSEUDO.get((date, drive, fi), ()))
            state, pr, pt, pc, covered, ntp = assign_frame(
                gb, gc, anchors)
            store[f"shared{k}"] = shared.numpy().astype(np.float16)
            store[f"ups0_{k}"] = ups0.numpy().astype(np.float16)
            store[f"ups1_{k}"] = ups1.numpy().astype(np.float16)
            store[f"b1_{k}"] = b1.numpy().astype(np.float16)
            store[f"state{k}"] = state
            store[f"pos{k}"] = pr
            store[f"ptgt{k}"] = pt
            store[f"pcls{k}"] = pc
            census["frames"] += 1
            census["gt_total"] += len(gb)
            census["gt_covered"] += covered
            census["thresh_pos_total"] += ntp
            for c in gc:
                key = pp_model.CLASSES[int(c)]
                census["gt_per_class"][key] = \
                    census["gt_per_class"].get(key, 0) + 1
            for c in pc:
                key = pp_model.CLASSES[int(c)]
                census["pos_per_class"][key] = \
                    census["pos_per_class"].get(key, 0) + 1
        store["frame_idx"] = np.array(idxs)
        np.savez(out, **store)
        print(f"[{tag}] {len(idxs)} frames cached "
              f"{time.perf_counter()-t0:.0f}s", flush=True)
    with open(os.path.join(args.cache, "census.json"), "w") as f:
        json.dump(census, f, indent=1)
    print("CENSUS:", json.dumps(census), flush=True)


class FrameStore:
    """Lazy per-frame access over the per-drive cache npz files."""

    def __init__(self, cache_dir):
        self.refs = []  # (npz path, key index)
        for fn in sorted(os.listdir(cache_dir)):
            if fn.endswith(".npz"):
                z = np.load(os.path.join(cache_dir, fn))
                for k in range(len(z["frame_idx"])):
                    self.refs.append((os.path.join(cache_dir, fn), k))
        self._open = {}

    def __len__(self):
        return len(self.refs)

    def get(self, i, keys):
        path, k = self.refs[i]
        if path not in self._open:
            self._open[path] = np.load(path)
        z = self._open[path]
        # CR-T6: prep stored the LP-FT tensors with an underscore
        # (b1_3, ups0_3, ups1_3); the LP tensors have none (shared3).
        return {key: z[f"{key}_{k}"] if key in ("b1", "ups0", "ups1")
                else z[f"{key}{k}"] for key in keys}


def compute_loss(model, shared_batch, batch):
    """Batched loss (CR-T4): shared_batch is (B, 64, 128, 128);
    batch is a list of dicts with state/pos/ptgt/pcls (numpy).
    Numerically equivalent to the original per-frame implementation
    (verified against a fixed reference batch before adoption).
    Returns (loss tensor, total positives)."""
    import torch
    import torch.nn.functional as F
    B = len(batch)
    total_pos = sum(len(f["pos"]) for f in batch)
    denom = float(max(total_pos, 1))
    cw = torch.tensor(CODE_WEIGHTS, dtype=torch.float32)
    cls_sum = 0.0
    reg_sum = 0.0
    for gi, head in enumerate(model.head.rpn_heads):
        classes = pp_model.HEAD_CLASS_GROUPS[gi]
        rows0 = GROUP_ROW_START[gi]
        rows1 = rows0 + PER_CLASS * len(classes)
        cls_p, box_p = head(shared_batch)  # (B, A_g, C_g), (B, A_g, 10)
        A_g, C_g = cls_p.shape[1], cls_p.shape[2]
        tgt = torch.zeros((B, A_g, C_g))
        wgt = torch.full((B, A_g, C_g), NEG_CLS_W)
        keep = torch.zeros((B, A_g), dtype=torch.bool)
        reg_rows = []
        for bi, f in enumerate(batch):
            gst = f["state"][rows0:rows1]
            keep[bi] = torch.tensor(gst != 2)
            gpos = (f["pos"] >= rows0) & (f["pos"] < rows1)
            for grow, pcls, ptgt in zip(f["pos"][gpos],
                                        f["pcls"][gpos],
                                        f["ptgt"][gpos]):
                lrow = int(grow - rows0)
                cpos = classes.index(int(pcls))
                tgt[bi, lrow, cpos] = 1.0
                wgt[bi, lrow, :] = NEG_CLS_W
                wgt[bi, lrow, cpos] = POS_CLS_W * POS_CLASS_MULT.get(
                    int(pcls), 1.0)
                reg_rows.append((bi, lrow, ptgt))
        bce = F.binary_cross_entropy_with_logits(
            cls_p, tgt, reduction="none")
        p = torch.sigmoid(cls_p)
        p_t = p * tgt + (1 - p) * (1 - tgt)
        alpha_t = FOCAL_ALPHA * tgt + (1 - FOCAL_ALPHA) * (1 - tgt)
        focal = alpha_t * (1 - p_t) ** FOCAL_GAMMA * bce * wgt
        cls_sum = cls_sum + focal.sum(dim=2)[keep].sum()
        if reg_rows:
            bi_idx = torch.tensor([r[0] for r in reg_rows])
            lr_idx = torch.tensor([r[1] for r in reg_rows])
            tg = torch.tensor(np.stack(
                [r[2] for r in reg_rows]).astype(np.float32))
            diff = box_p[bi_idx, lr_idx] - tg
            ad = diff.abs()
            sl1 = torch.where(ad < 1 / 9, 4.5 * diff * diff,
                              ad - 0.5 / 9)
            reg_sum = reg_sum + (sl1 * cw).sum()
    loss = cls_sum / denom + LOC_WEIGHT * reg_sum / denom
    return loss, total_pos


def save_weights(model, init_path, out_path):
    """Full state dict: init weights with the model's current tensors
    substituted; returns the number of tensors that differ."""
    import torch
    from safetensors.torch import load_file, save_file
    sd = load_file(init_path)
    cur = model.state_dict()
    replaced = 0
    for k in sd:
        if k in cur and cur[k].shape == sd[k].shape:
            if not torch.equal(cur[k], sd[k]):
                replaced += 1
            sd[k] = cur[k].detach().clone()
    save_file(sd, out_path, metadata={"format": "pt"})
    return replaced


def mode_train(args):
    import torch
    torch.set_num_threads(args.threads)
    store = FrameStore(args.cache)
    print(f"cache frames: {len(store)}", flush=True)
    n_frames = len(store)
    if args.max_frames:
        n_frames = min(n_frames, args.max_frames)
    init_path = args.init or BASE_WEIGHTS
    model, rep = pp_model.load_model(init_path)
    print("INIT LOAD REPORT:", json.dumps(rep), flush=True)
    model.eval()  # BN frozen everywhere (S7); trainable = conv only

    for p in model.parameters():
        p.requires_grad = False
    targets = list(model.head.rpn_heads)
    if args.train_mode == "lpft":
        targets += [model.backbone.blocks[2],
                    model.backbone.deblocks[2]]
    n_train = 0
    for mod in targets:
        for name, p in mod.named_parameters():
            if "norm" in name:
                continue
            p.requires_grad = True
            n_train += p.numel()
    print(f"trainable params: {n_train}", flush=True)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.Adam(params, lr=args.lr, weight_decay=0.01)
    rng = np.random.default_rng(20261128)
    steps_per_epoch = math.ceil(n_frames / args.batch)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(
        opt, T_max=steps_per_epoch * args.epochs)
    need = ["state", "pos", "ptgt", "pcls"] + (
        ["shared"] if args.train_mode == "lp"
        else ["b1", "ups0", "ups1"])
    if args.balance_rare != 1.0:
        POS_CLASS_MULT.update({c: args.balance_rare
                               for c in (1, 2, 3, 4)})
    log = {"train_mode": args.train_mode, "lr": args.lr,
           "epochs": args.epochs, "frames": n_frames,
           "threads": args.threads,
           "balance_rare": args.balance_rare,
           "init": init_path, "epochs_log": []}
    for ep in range(args.epochs):
        order = rng.permutation(n_frames)
        ep_loss, ep_pos = 0.0, 0
        for s0 in range(0, n_frames, args.batch):
            batch_idx = order[s0:s0 + args.batch]
            batch = [store.get(int(i), need) for i in batch_idx]
            shared_list = []
            for f in batch:
                if args.train_mode == "lp":
                    shared_list.append(torch.tensor(
                        f["shared"].astype(np.float32))[0])
                else:
                    b1 = torch.tensor(f["b1"].astype(np.float32))
                    ups0 = torch.tensor(f["ups0"].astype(np.float32))
                    ups1 = torch.tensor(f["ups1"].astype(np.float32))
                    b2 = model.backbone.blocks[2](b1)
                    ups2 = model.backbone.deblocks[2](b2)
                    feats = torch.cat([ups0, ups1, ups2], dim=1)
                    shared_list.append(model.head.shared_conv(feats)[0])
            shared_batch = torch.stack(shared_list)
            loss, npos = compute_loss(model, shared_batch, batch)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(params, 10)
            opt.step()
            sched.step()
            ep_loss += float(loss) * max(npos, 1)
            ep_pos += npos
        rec = {"epoch": ep + 1,
               "loss_per_pos": round(ep_loss / max(ep_pos, 1), 4),
               "positives": ep_pos}
        log["epochs_log"].append(rec)
        print(f"epoch {ep + 1}/{args.epochs}: {rec}", flush=True)
        ckpt_due = True  # CR-T7: checkpoint every epoch, all runs
        if ckpt_due and (ep + 1) < args.epochs:
            save_weights(model, init_path,
                         args.out + f".ep{ep + 1}")
            print(f"checkpoint saved at epoch {ep + 1}", flush=True)
    from safetensors.torch import load_file
    replaced = save_weights(model, init_path, args.out)
    _m2, rep2 = pp_model.load_model(args.out)
    log["replaced_tensors"] = replaced
    log["out_load_report"] = rep2
    log["out"] = args.out
    with open(args.out + ".trainlog.json", "w") as f:
        json.dump(log, f, indent=1)
    print("SAVED", args.out, "replaced", replaced, "load", rep2,
          flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["prep", "train"])
    ap.add_argument("--cache", default=os.path.join(
        SCRATCH, "cache-train-s10"))
    ap.add_argument("--stride", type=int, default=10)
    ap.add_argument("--max-frames", type=int, default=0)
    ap.add_argument("--init", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--lr", type=float, default=0.001)
    ap.add_argument("--epochs", type=int, default=15)
    ap.add_argument("--batch", type=int, default=4)
    ap.add_argument("--train-mode", default="lp",
                    choices=["lp", "lpft"])
    ap.add_argument("--threads", type=int, default=2,
                    help="torch threads for training (CR-T4: 2 beats "
                         "4 on this 1.5-core cell, measured)")
    ap.add_argument("--pseudo", default=None,
                    help="LANE2 (2): pseudo-label JSONL written by "
                         "the Lane 2 notebook's lift stage")
    ap.add_argument("--balance-rare", type=float, default=1.0,
                    help="CR-T9 (Run 5): positive-weight multiplier for "
                         "the rare big-vehicle classes {1,2,3,4}; "
                         "1.0 = off (bit-identical default path)")
    args = ap.parse_args()
    if getattr(args, "pseudo", None):
        # LANE2 (2): load the accepted pool, keyed per frame.
        with open(args.pseudo) as f:
            for line in f:
                r = json.loads(line)
                PSEUDO.setdefault(
                    (r["date"], r["drive"], int(r["frame"])),
                    []).append(r["box"])
        print(f"pseudo-labels loaded: {sum(len(v) for v in PSEUDO.values())} "
              f"instances over {len(PSEUDO)} frames", flush=True)
    if args.mode == "prep":
        mode_prep(args)
    else:
        mode_train(args)
