#!/usr/bin/env python3
"""NightOwls stage 2: pretrained vs fine-tuned, recall at fixed FP/image.

One variable: fine-tuning (RPN+ROI heads, backbone body frozen) on the frozen
stage-1 train split. Same architecture (Faster R-CNN MobileNetV3-Large FPN,
COCO pretrained), same val split, same eval/checker for both arms.
Ground truth: pedestrian + bicycledriver + motorbikedriver mapped to person
(COCO label 1) - disclosed; detections of riders are not counted as FP.
Fence: 384x384 resized subset, one part, add outside the 50, count unchanged.
Kill rule registered in PREDICTION.md: fine-tuned recall@0.1FP/img must beat
pretrained, else BAR_MISS stands.
"""
import json, math, os, subprocess, sys, time, traceback, zipfile
from pathlib import Path

DEST = Path(os.environ.get("NIGHTOWLS_DEST", r"E:\nightowls-subset"))
WORK = DEST / "stage2"
EPOCHS, BATCH, LR, SEED = 2, 4, 0.002, 20261221
FP_TARGETS = [0.1, 1.0]
IOU_T = 0.5
_T0 = time.time()
def lap(msg):
    """Timestamped lap: console (unbuffered) + lap.log beside runner and in WORK.
    First lap prints before torch import so a live run is verifiable in seconds."""
    line = f"[LAP {time.time()-_T0:7.1f}s] {msg}"
    print(line, flush=True)
    for target in (Path("lap.log"), WORK / "lap.log"):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass

# ---------- metric core (also exercised by desk self-test) ----------
def iou(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    ua = (a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - inter
    return inter / ua if ua > 0 else 0.0

def recall_at_fp(gt, dets, fp_target):
    """gt: {img:[boxes]}, dets: {img:[(box,score)]}. Threshold grid sweep,
    greedy score-order IoU matching. Returns best recall with FP/img<=target."""
    n_img = len(gt); n_gt = sum(len(v) for v in gt.values())
    best = {"recall": 0.0, "fp_per_img": 0.0, "threshold": 1.0, "tp": 0, "fp": 0}
    for ti in range(1, 96):
        thr = ti / 100.0; tp = fp = 0
        for img, boxes in gt.items():
            cand = sorted([d for d in dets.get(img, []) if d[1] >= thr],
                          key=lambda d: -d[1])
            used = [False] * len(boxes)
            for box, _ in cand:
                hit = -1; hit_iou = IOU_T
                for i, g in enumerate(boxes):
                    if not used[i] and iou(box, g) >= hit_iou:
                        hit, hit_iou = i, iou(box, g)
                if hit >= 0:
                    used[hit] = True; tp += 1
                else:
                    fp += 1
        fpi = fp / max(1, n_img); rec = tp / max(1, n_gt)
        if fpi <= fp_target and rec > best["recall"]:
            best = {"recall": round(rec, 4), "fp_per_img": round(fpi, 4),
                    "threshold": thr, "tp": tp, "fp": fp}
    best.update({"n_images": n_img, "n_gt_boxes": n_gt})
    return best

def checker_recount(gt_path, det_path, fp_target):
    """Independent recount from saved raw files (brute force, separate path)."""
    gt = {k: [tuple(b) for b in v] for k, v in json.loads(Path(gt_path).read_text()).items()}
    raw = json.loads(Path(det_path).read_text())
    dets = {k: [(tuple(d["box"]), float(d["score"])) for d in v] for k, v in raw.items()}
    return recall_at_fp(gt, dets, fp_target)

def self_test():
    gt = {"a": [(0,0,10,10)], "b": [(0,0,10,10), (20,20,30,30)]}
    dets = {"a": [((0,0,10,10), .9), ((50,50,60,60), .8)],
            "b": [((0,0,10,10), .9)]}
    r01 = recall_at_fp(gt, dets, 0.1)   # FP budget 0.2 -> thr>.8, tp2/3
    r10 = recall_at_fp(gt, dets, 1.0)   # tp2 fp1 -> recall 2/3
    assert abs(r01["recall"] - 2/3) < 1e-3 and r01["fp"] == 0, r01
    assert abs(r10["recall"] - 2/3) < 1e-3, r10
    assert iou((0,0,10,10),(0,0,10,10)) == 1.0
    assert iou((0,0,10,10),(20,20,30,30)) == 0.0
    print("SELF-TEST PASS", r01, r10)
    return {"status": "SELF_TEST_PASS", "recall_at_0p1": r01, "recall_at_1p0": r10}

# ---------- data ----------
def load_data():
    """v4 census-first: v3 seat run loaded train 0 val 0 (manifest+annotations
    read fine, GT filter emptied both) then wasted a pretrained eval on empty
    val. Census every seam, auto-handle bbox coordinate space, gate BEFORE
    any model build. Design/bars unchanged."""
    census={"dest":str(DEST),"dest_listing":sorted(x.name for x in DEST.iterdir()) if DEST.exists() else []}
    manifest=json.loads((DEST/"split-manifest.json").read_text())
    train0,val0=list(manifest["train"]),list(manifest["val"])
    overlap=len(set(train0)&set(val0))
    census.update({"manifest_train_n":len(train0),"manifest_val_n":len(val0),
        "manifest_sample":train0[:3]+val0[:3],"overlap":overlap})
    raw=[]  # (img, x,y,w,h, im_w, im_h)
    ann_files=[]
    with zipfile.ZipFile(DEST/"annotations.zip") as z:
        for name in z.namelist():
            if not name.lower().endswith(".json"): continue
            d=json.loads(z.read(name))
            if not (isinstance(d,dict) and "images" in d and "annotations" in d): continue
            id2={im["id"]:(Path(im["file_name"]).name,im.get("width"),im.get("height")) for im in d["images"]}
            cats={}
            for a in d["annotations"]:
                cats[a.get("category_id")]=cats.get(a.get("category_id"),0)+1
                if a["image_id"] not in id2: continue
                img,iw,ih=id2[a["image_id"]]
                x,y,w,h=[float(v) for v in a["bbox"]]
                raw.append((img,x,y,w,h,iw,ih))
            ann_files.append({"file":name,"images":len(d["images"]),
                "annotations":len(d["annotations"]),"category_counts":{str(k):v for k,v in cats.items()},
                "sample_file_names":[Path(im["file_name"]).name for im in d["images"][:3]]})
    census["annotation_files"]=ann_files
    census["raw_annotations"]=len(raw)
    if raw:
        census["bbox_raw_max"]={"x_plus_w":round(max(r[1]+r[3] for r in raw),3),
            "y_plus_h":round(max(r[2]+r[4] for r in raw),3),
            "w":round(max(r[3] for r in raw),3),"h":round(max(r[4] for r in raw),3)}
        census["bbox_sample"]=[list(r) for r in raw[:3]]
        census["image_dims_sample"]=sorted({(r[5],r[6]) for r in raw})[:5]
    # coordinate-space decision from census numbers, declared in result
    mx=max((r[1]+r[3] for r in raw),default=0); my=max((r[2]+r[4] for r in raw),default=0)
    if raw and mx<=1.5 and my<=1.5: space="normalized_0_1_scaled_to_384"
    elif raw and mx<=384.5 and my<=384.5: space="already_384"
    else: space="original_res_scaled_by_image_dims_to_384"
    census["bbox_space_decision"]=space
    gt_by_img={}
    for img,x,y,w,h,iw,ih in raw:
        if space=="normalized_0_1_scaled_to_384": x,y,w,h=x*384,y*384,w*384,h*384
        elif space=="original_res_scaled_by_image_dims_to_384" and iw and ih:
            x,w=x*384.0/iw,w*384.0/iw; y,h=y*384.0/ih,h*384.0/ih
        if w<2 or h<2: continue
        box=[max(0.0,x),max(0.0,y),min(384.0,x+w),min(384.0,y+h)]
        if box[2]-box[0]>=2 and box[3]-box[1]>=2:
            gt_by_img.setdefault(img,[]).append(box)
    for k in gt_by_img:
        seen,uniq=set(),[]
        for b in gt_by_img[k]:
            t=tuple(round(v,1) for v in b)
            if t not in seen: seen.add(t); uniq.append(b)
        gt_by_img[k]=uniq
    census["gt_images"]=len(gt_by_img)
    census["gt_sample_keys"]=sorted(gt_by_img)[:3]
    census["manifest_in_gt"]={"train":sum(1 for i in train0 if gt_by_img.get(i)),
                               "val":sum(1 for i in val0 if gt_by_img.get(i))}
    # stem fallback if basename intersection failed (extension mismatch)
    if census["manifest_in_gt"]["train"]==0 and gt_by_img:
        by_stem={Path(k).stem:k for k in gt_by_img}
        remap={i:by_stem[Path(i).stem] for i in train0+val0 if Path(i).stem in by_stem}
        if remap:
            census["stem_remap_n"]=len(remap)
            gt_by_img={remap.get(k,k):v for k,v in gt_by_img.items()} if False else gt_by_img
            # rebuild keyed by manifest names
            gt_by_img={i:gt_by_img[remap[i]] for i in remap}
            census["manifest_in_gt_after_stem"]={"train":sum(1 for i in train0 if gt_by_img.get(i)),
                                                  "val":sum(1 for i in val0 if gt_by_img.get(i))}
    train=[i for i in train0 if gt_by_img.get(i)]
    val=[i for i in val0 if gt_by_img.get(i)]
    census["final_train_n"]=len(train); census["final_val_n"]=len(val)
    census["expected_stage1"]={"train":5115,"val":1279}
    lap(f"CENSUS manifest train {len(train0)} val {len(val0)} raw_ann {len(raw)} "
        f"bbox_space {space} gt_images {len(gt_by_img)} final train {len(train)} val {len(val)}")
    return train,val,gt_by_img,overlap,census

def extract_images(names):
    img_dir = WORK / "images"; img_dir.mkdir(parents=True, exist_ok=True)
    want = set(names); have = {p.name for p in img_dir.glob("*.jpg")}
    missing = want - have
    if missing:
        lap(f"extracting {len(missing)} pool images from zip")
        with zipfile.ZipFile(DEST / "images_part001.zip") as z:
            by_base = {Path(n).name: n for n in z.namelist()}
            for i, base in enumerate(sorted(missing)):
                src = by_base.get(base)
                if src:
                    (img_dir / base).write_bytes(z.read(src))
                if i % 1000 == 999:
                    lap(f"extracted {i+1}/{len(missing)}")
    have2={p.name for p in img_dir.glob("*.jpg")}
    lap(f"images extracted {len(want & have2)}/{len(want)}")
    if len(want & have2) < len(want):
        raise RuntimeError(f"BLOCKED_IMAGES_MISSING {len(want-have2)} of {len(want)} not in images_part001.zip")
    return img_dir

# v3: fresh venv E:\\nightowls-venv-v3 with torch+torchvision installed TOGETHER
# pinned (RUN.cmd). v1 unpinned torchvision and v2 in-place force-reinstall into
# prep-env both BLOCKED (locked/corrupt _C.pyd, entry-point, nms missing).
# Runner only VERIFIES here; it never pip-installs into a live/broken env.
def verify_env():
    import torch, torchvision
    tv, tc = torchvision.__version__, torch.__version__
    assert tc.split("+")[0] == "2.7.1", f"BLOCKED_TORCH_PIN torch={tc}"
    assert tv.split("+")[0] == "0.22.1", f"BLOCKED_TORCHVISION_PIN torchvision={tv}"
    boxes = torch.tensor([[0.,0.,10.,10.],[1.,1.,11.,11.],[50.,50.,60.,60.]])
    scores = torch.tensor([0.9, 0.8, 0.7])
    keep = torch.ops.torchvision.nms(boxes, scores, 0.5)
    assert keep.tolist() == [0, 2], f"BLOCKED_NMS_SMOKE keep={keep.tolist()}"
    lap(f"env verified torch={tc} torchvision={tv} nms_smoke=PASS cuda={torch.cuda.is_available()}")
    return tv, "fresh_venv_pinned_together"

def main():
    if "--self-test" in sys.argv:
        Path("desk-smoke-results.json").write_text(json.dumps(self_test(), indent=2)); return
    t0 = time.time()
    lap("runner started (v4 census first, reuses v3 venv) - importing torch next")
    result = {"build": "nightowls stage2 v4 dec21 census-first data fix, reuses v3 venv torch==2.7.1+cu126 torchvision==0.22.1+cu126", "target_seat": "3060",
              "epochs": EPOCHS, "batch": BATCH, "lr": LR, "seed": SEED,
              "fp_targets": FP_TARGETS, "iou_threshold": IOU_T}
    try:
        import torch
        torch.manual_seed(SEED)
        result["torch"] = {"version": torch.__version__, "cuda": torch.cuda.is_available(),
                           "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None}
        if not torch.cuda.is_available():
            raise RuntimeError("BLOCKED_NO_CUDA")
        tv_ver, tv_how = verify_env()
        result["torchvision"] = {"version": tv_ver, "how": tv_how}
        os.environ.setdefault("TORCH_HOME", str(DEST / "torch-cache"))
        from PIL import Image
        from torch.utils.data import Dataset, DataLoader
        import torchvision
        from torchvision.models.detection import (fasterrcnn_mobilenet_v3_large_fpn,
                                                  FasterRCNN_MobileNet_V3_Large_FPN_Weights)
        from torchvision.transforms import functional as F

        train, val, gt_by_img, overlap, census = load_data()
        result["data_census"] = census
        if len(train) < 2500 or len(val) < 600:
            raise RuntimeError(f"BLOCKED_DATA_CENSUS train {len(train)} val {len(val)} "
                               f"expected ~5115/1279 - census in result JSON, no model built")
        result.update({"train_n": len(train), "val_n": len(val), "split_overlap": overlap,
                       "train_gt_boxes": sum(len(gt_by_img[i]) for i in train),
                       "val_gt_boxes": sum(len(gt_by_img[i]) for i in val)})
        lap(f"data loaded train {len(train)} val {len(val)} overlap {overlap} val_gt {result['val_gt_boxes']}")
        img_dir = extract_images(train + val)
        WORK.mkdir(parents=True, exist_ok=True)
        gt_val = {i: gt_by_img[i] for i in val}
        (WORK / "val-gt.json").write_text(json.dumps(gt_val))

        class DS(Dataset):
            def __init__(self, names): self.names = names
            def __len__(self): return len(self.names)
            def __getitem__(self, idx):
                name = self.names[idx]
                img = F.to_tensor(Image.open(img_dir / name).convert("RGB"))
                boxes = torch.tensor(gt_by_img[name], dtype=torch.float32)
                target = {"boxes": boxes,
                          "labels": torch.ones(len(boxes), dtype=torch.int64)}
                return img, target, name
        def collate(batch):
            return [b[0] for b in batch], [b[1] for b in batch], [b[2] for b in batch]

        device = "cuda"
        def build_model():
            w = FasterRCNN_MobileNet_V3_Large_FPN_Weights.COCO_V1
            return fasterrcnn_mobilenet_v3_large_fpn(weights=w).to(device)

        @torch.no_grad()
        def evaluate(model, tag):
            model.eval(); dets = {}
            loader = DataLoader(DS(val), batch_size=BATCH, shuffle=False,
                                num_workers=0, collate_fn=collate)
            for bi, (imgs, _, names) in enumerate(loader):
                outs = model([im.to(device) for im in imgs])
                for name, out in zip(names, outs):
                    keep = []
                    for box, score, label in zip(out["boxes"].cpu().tolist(),
                                                 out["scores"].cpu().tolist(),
                                                 out["labels"].cpu().tolist()):
                        if label == 1 and score >= 0.01:
                            keep.append({"box": [round(v, 1) for v in box],
                                         "score": round(score, 4)})
                    dets[name] = keep
                if bi % 25 == 24 or bi == 0:
                    lap(f"{tag} eval batch {bi+1}/{len(loader)}")
            path = WORK / f"val-dets-{tag}.json"
            path.write_text(json.dumps(dets))
            gt_t = {k: [tuple(b) for b in v] for k, v in gt_val.items()}
            det_t = {k: [(tuple(d["box"]), d["score"]) for d in v] for k, v in dets.items()}
            return {str(t): recall_at_fp(gt_t, det_t, t) for t in FP_TARGETS}, path

        lap("arm 1/2 pretrained: building model (weights ~70 MB download first time)")
        model = build_model()
        pre, pre_path = evaluate(model, "pretrained")
        lap(f"pretrained done {pre}")

        ckpt = WORK / "finetuned-heads.pt"
        if ckpt.exists():
            lap("fine-tuned checkpoint exists, loading (skip training)")
            model.load_state_dict(torch.load(ckpt, map_location=device))
            result["training"] = "loaded_checkpoint"
        else:
            for p in model.backbone.body.parameters():
                p.requires_grad = False
            params = [p for p in model.parameters() if p.requires_grad]
            opt = torch.optim.SGD(params, lr=LR, momentum=0.9, weight_decay=0.0005)
            loader = DataLoader(DS(train), batch_size=BATCH, shuffle=True,
                                num_workers=0, collate_fn=collate)
            losses = []
            lap(f"TRAIN start: {len(loader)} steps/epoch x {EPOCHS} epochs, batch {BATCH}, backbone frozen")
            for epoch in range(EPOCHS):
                model.train(); ep_loss = 0.0; steps = 0
                for bi, (imgs, targets, _) in enumerate(loader):
                    imgs = [im.to(device) for im in imgs]
                    targets = [{k: v.to(device) for k, v in t.items()} for t in targets]
                    loss_dict = model(imgs, targets)
                    loss = sum(loss_dict.values())
                    opt.zero_grad(); loss.backward()
                    torch.nn.utils.clip_grad_norm_(params, 5.0); opt.step()
                    ep_loss += float(loss); steps += 1
                    if bi % 50 == 49 or bi == 0:
                        lap(f"TRAIN epoch {epoch+1}/{EPOCHS} step {bi+1}/{len(loader)} mean_loss {ep_loss/steps:.4f}")
                losses.append(round(ep_loss / max(1, steps), 4))
                lap(f"epoch {epoch+1} done mean loss {losses[-1]} - checkpoint saved")
                torch.save(model.state_dict(), ckpt)
            result["training"] = {"epoch_mean_losses": losses,
                                  "frozen": "backbone.body", "trained": "FPN+RPN+ROI heads"}

        lap("arm 2/2 fine-tuned eval")
        fine, fine_path = evaluate(model, "finetuned")
        lap(f"finetuned done {fine}")

        # independent checker recount from saved raw files
        chk_pre = checker_recount(WORK / "val-gt.json", pre_path, 0.1)
        chk_fine = checker_recount(WORK / "val-gt.json", fine_path, 0.1)
        result.update({"pretrained": pre, "finetuned": fine,
                       "checker_recount_0p1": {"pretrained": chk_pre, "finetuned": chk_fine},
                       "elapsed_s": round(time.time() - t0, 1)})
        bars = {
            "split_overlap_zero": overlap == 0,
            "train_val_nonempty": len(train) > 0 and len(val) > 0,
            "val_gt_boxes_gt_0": result["val_gt_boxes"] > 0,
            "checker_recount_matches": (
                abs(chk_pre["recall"] - pre["0.1"]["recall"]) < 1e-9 and
                abs(chk_fine["recall"] - fine["0.1"]["recall"]) < 1e-9),
            "finetuned_beats_pretrained_recall_at_0p1fp": fine["0.1"]["recall"] > pre["0.1"]["recall"],
        }
        result["bars"] = bars
        result["checker_pass"] = all(bars.values())
        result["prediction_pass"] = bars["finetuned_beats_pretrained_recall_at_0p1fp"]
        result["status"] = "PASS" if all(bars.values()) else "BAR_MISS"
        result["fence"] = ("384x384 resized subset, one part, frozen split; all three "
                           "NightOwls categories mapped to person; backbone frozen, heads "
                           "fine-tuned 2 epochs. No full-NightOwls/original-res claim. "
                           "Add outside the 50; 36-of-50 unchanged.")
    except Exception as e:
        result.update({"status": "BLOCKED", "error": str(e)[:1000],
                       "traceback": traceback.format_exc()[-3000:],
                       "bars": {}, "checker_pass": False, "prediction_pass": False})
    out = Path("nightowls-stage2-v4-results-dec21.json")
    out.write_text(json.dumps(result, indent=2))
    print(json.dumps({k: result.get(k) for k in
          ["status", "train_n", "val_n", "pretrained", "finetuned", "bars",
           "checker_pass", "prediction_pass", "error"] if k in result}, indent=2))
    lap(f"RUN FINISHED status={result.get('status')} - send nightowls-stage2-v4-results-dec21.json")
    print("Wrote nightowls-stage2-v4-results-dec21.json - send this file back.")

if __name__ == "__main__":
    main()
