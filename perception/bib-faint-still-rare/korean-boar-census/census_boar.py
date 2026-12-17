import os, json, random, math
from collections import Counter, defaultdict
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(BASE, "downloads")
IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp"}
random.seed(20261201)
R = {}

def yolo_parse(path):
    """returns (boxes, bad_lines) boxes=[(cls,x,y,w,h)]"""
    boxes, bad = [], 0
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            try:
                cls = int(float(parts[0])); vals = [float(v) for v in parts[1:5]]
                if len(parts) != 5: raise ValueError("fieldcount")
                boxes.append((cls, *vals))
            except Exception:
                bad += 1
    return boxes, bad

def in_range(b):
    cls, x, y, w, h = b
    return all(-1e-6 <= v <= 1 + 1e-6 for v in (x, y, w, h)) and w > 0 and h > 0

def pil_sample_check(paths, n=40):
    sample = random.sample(paths, min(n, len(paths)))
    ok, fail = 0, []
    for p in sample:
        try:
            with Image.open(p) as im:
                im.verify()
            with Image.open(p) as im:
                im.load()
            ok += 1
        except Exception as e:
            fail.append((os.path.basename(p), str(e)[:80]))
    return {"sampled": len(sample), "ok": ok, "failures": fail}

def dims_all(paths):
    dist = Counter(); bad = []
    for p in paths:
        try:
            with Image.open(p) as im:
                dist[im.size] += 1
        except Exception as e:
            bad.append((os.path.basename(p), str(e)[:80]))
    return dist, bad

# ============ SET 1: korean_wild_dataset_test ============
root1 = os.path.join(DL, "im-wali__korean_wild_dataset_test")
S = {}
all_files1 = [os.path.join(dp, f) for dp, _, fs in os.walk(root1) for f in fs]
S["total_files_on_disk"] = len(all_files1)
S["total_bytes_on_disk"] = sum(os.path.getsize(p) for p in all_files1)
imgs1, txts1, jsons1 = {}, {}, {}
for split in ["train", "validation"]:
    im = sorted(os.path.join(root1, split, "images", f) for f in os.listdir(os.path.join(root1, split, "images")) if os.path.splitext(f)[1].lower() in IMG_EXT)
    tx = sorted(os.path.join(root1, split, "labels", f) for f in os.listdir(os.path.join(root1, split, "labels")) if f.endswith(".txt"))
    js = sorted(os.path.join(root1, split, "json", f) for f in os.listdir(os.path.join(root1, split, "json")) if f.endswith(".json"))
    imgs1[split], txts1[split], jsons1[split] = im, tx, js
S["per_split"] = {s: {"images": len(imgs1[s]), "label_txts": len(txts1[s]), "jsons": len(jsons1[s])} for s in imgs1}
all_imgs1 = imgs1["train"] + imgs1["validation"]
# stem pairing
pair = {}
for split in imgs1:
    istems = {os.path.splitext(os.path.basename(p))[0] for p in imgs1[split]}
    tsts = {os.path.splitext(os.path.basename(p))[0] for p in txts1[split]}
    jsts = {os.path.splitext(os.path.basename(p))[0] for p in jsons1[split]}
    pair[split] = {"img_no_txt": len(istems - tsts), "txt_no_img": len(tsts - istems),
                   "img_no_json": len(istems - jsts), "json_no_img": len(jsts - istems)}
S["pairing"] = pair
# YOLO txt integrity
cls_counter, n_boxes, bad_lines, oor, empty_txt = Counter(), 0, 0, 0, 0
boar_areas = []
for split in txts1:
    for p in txts1[split]:
        boxes, bad = yolo_parse(p)
        bad_lines += bad
        if not boxes and bad == 0: empty_txt += 1
        for b in boxes:
            n_boxes += 1; cls_counter[b[0]] += 1
            if not in_range(b): oor += 1
            boar_areas.append(b[3] * b[4])
S["yolo"] = {"boxes": n_boxes, "class_counts": dict(cls_counter), "bad_lines": bad_lines,
             "out_of_range_boxes": oor, "empty_label_files": empty_txt}
S["box_area_frac"] = {"n": len(boar_areas),
                      "lt1pct": sum(1 for a in boar_areas if a < 0.01), "lt5pct": sum(1 for a in boar_areas if a < 0.05),
                      "median": sorted(boar_areas)[len(boar_areas)//2] if boar_areas else None,
                      "min": min(boar_areas) if boar_areas else None, "max": max(boar_areas) if boar_areas else None}
# per-image JSONs
jparse_fail, day_c, type_c, cat_c, lic_c = 0, Counter(), Counter(), Counter(), Counter()
json_dims = Counter(); bbox_bad = 0; ann_total = 0
for split in jsons1:
    for p in jsons1[split]:
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            jparse_fail += 1; continue
        im0 = d["images"][0]
        day_c[im0.get("day")] += 1; type_c[im0.get("type")] += 1
        json_dims[(im0.get("width"), im0.get("height"))] += 1
        for lic in d.get("license", []): lic_c[lic.get("name")] += 1
        W, H = im0.get("width") or 0, im0.get("height") or 0
        for a in d.get("annotations", []):
            ann_total += 1; cat_c[a.get("category_name")] += 1
            bb = a.get("bbox") or []
            if len(bb) == 2:
                (x1, y1), (x2, y2) = bb
                if not (0 <= x1 < x2 <= W and 0 <= y1 < y2 <= H): bbox_bad += 1
S["jsons"] = {"parse_failures": jparse_fail, "day_counts": dict(day_c), "type_counts": dict(type_c),
              "category_counts": dict(cat_c), "annotations": ann_total, "bbox_out_of_bounds": bbox_bad,
              "licence_field_counts": dict(lic_c), "dims_from_json": {str(k): v for k, v in json_dims.items()}}
# metadata.jsonl
meta_path = os.path.join(root1, "metadata.jsonl")
raw_lines = open(meta_path, encoding="utf-8").read().splitlines()
meta_recs, meta_fail = [], 0
for ln in raw_lines:
    if not ln.strip(): continue
    try: meta_recs.append(json.loads(ln))
    except Exception: meta_fail += 1
meta_cls = Counter(); meta_boxes = 0
for r in meta_recs:
    for bl in str(r.get("label", "")).split("\n"):
        bl = bl.strip()
        if bl:
            meta_boxes += 1; meta_cls[bl.split()[0]] += 1
disk_rel = set()
for split, disp in [("train", "train"), ("validation", "val")]:
    for p in imgs1[split]:
        disk_rel.add(f"{disp}/images/{os.path.basename(p)}")
meta_names = [r.get("file_name", "") for r in meta_recs]
literal_join = sum(1 for n in meta_names if n in disk_rel)
base_join = sum(1 for n in meta_names if os.path.basename(n) in {os.path.basename(p) for p in all_imgs1})
dupe_names = len(meta_names) - len(set(meta_names))
S["metadata"] = {"raw_lines": len(raw_lines), "records": len(meta_recs), "parse_failures": meta_fail,
                 "boxes": meta_boxes, "class_counts": dict(meta_cls),
                 "literal_path_join": literal_join, "basename_join": base_join, "duplicate_filenames": dupe_names}
# dims + PIL
dist1, bad1 = dims_all(all_imgs1)
S["dims_pil"] = {str(k): v for k, v in dist1.items()}; S["dims_pil_failures"] = bad1
S["pil_sample"] = pil_sample_check(all_imgs1)
R["korean_wild_dataset_test"] = S

# ============ SET 2: mesdwaeji-1 ============
root2 = os.path.join(DL, "milorenus__mesdwaeji-1")
T = {}
all_files2 = [os.path.join(dp, f) for dp, _, fs in os.walk(root2) for f in fs]
T["total_files_on_disk"] = len(all_files2)
T["total_bytes_on_disk"] = sum(os.path.getsize(p) for p in all_files2)
T["licence_files_present"] = [os.path.basename(p) for p in all_files2 if "licen" in os.path.basename(p).lower()]
imgs2, txts2 = {}, {}
for split in ["train", "val", "test"]:
    im = sorted(os.path.join(root2, split, "images", f) for f in os.listdir(os.path.join(root2, split, "images")) if os.path.splitext(f)[1].lower() in IMG_EXT)
    tx = sorted(os.path.join(root2, split, "labels", f) for f in os.listdir(os.path.join(root2, split, "labels")) if f.endswith(".txt"))
    imgs2[split], txts2[split] = im, tx
T["per_split"] = {s: {"images": len(imgs2[s]), "label_txts": len(txts2[s])} for s in imgs2}
pair2 = {}
for split in imgs2:
    istems = {os.path.splitext(os.path.basename(p))[0] for p in imgs2[split]}
    tsts = {os.path.splitext(os.path.basename(p))[0] for p in txts2[split]}
    pair2[split] = {"img_no_txt": len(istems - tsts), "txt_no_img": len(tsts - istems)}
T["pairing"] = pair2
all_imgs2 = imgs2["train"] + imgs2["val"] + imgs2["test"]
cls2, bad2, oor2, empty2 = Counter(), 0, 0, 0
boar_areas2, animal_areas2 = [], []
boxes_per_img = []
dup_pairs, imgs_with_boar, imgs_with_animal = 0, 0, 0
for split in txts2:
    for p in txts2[split]:
        boxes, bad = yolo_parse(p)
        bad2 += bad
        if not boxes and bad == 0: empty2 += 1
        boxes_per_img.append(len(boxes))
        b0 = [b for b in boxes if b[0] == 0]; b1 = [b for b in boxes if b[0] == 1]
        if b0: imgs_with_boar += 1
        if b1: imgs_with_animal += 1
        for b in boxes:
            cls2[b[0]] += 1
            if not in_range(b): oor2 += 1
            (boar_areas2 if b[0] == 0 else animal_areas2).append(b[3] * b[4])
        def iou(a, b):
            ax1, ay1, ax2, ay2 = a[1]-a[3]/2, a[2]-a[4]/2, a[1]+a[3]/2, a[2]+a[4]/2
            bx1, by1, bx2, by2 = b[1]-b[3]/2, b[2]-b[4]/2, b[1]+b[3]/2, b[2]+b[4]/2
            ix, iy = max(0, min(ax2, bx2)-max(ax1, bx1)), max(0, min(ay2, by2)-max(ay1, by1))
            inter = ix*iy; union = a[3]*a[4] + b[3]*b[4] - inter
            return inter/union if union > 0 else 0
        for a in b0:
            if any(iou(a, b) >= 0.9 for b in b1): dup_pairs += 1
T["yolo"] = {"boxes": sum(cls2.values()), "class_counts": dict(cls2), "bad_lines": bad2,
             "out_of_range_boxes": oor2, "empty_label_files": empty2,
             "images_with_wild_boar": imgs_with_boar, "images_with_Animal": imgs_with_animal,
             "boar_boxes_with_same_image_Animal_twin_IoU>=0.9": dup_pairs,
             "boxes_per_image_median": sorted(boxes_per_img)[len(boxes_per_img)//2] if boxes_per_img else None}
for nm, arr in [("boar_box_area_frac", boar_areas2), ("animal_box_area_frac", animal_areas2)]:
    T[nm] = {"n": len(arr), "lt1pct": sum(1 for a in arr if a < 0.01), "lt5pct": sum(1 for a in arr if a < 0.05),
             "median": sorted(arr)[len(arr)//2] if arr else None, "min": min(arr) if arr else None, "max": max(arr) if arr else None}
dist2, badims2 = dims_all(all_imgs2)
T["dims_pil"] = {str(k): v for k, v in dist2.items()}; T["dims_pil_failures"] = badims2
T["pil_sample"] = pil_sample_check(all_imgs2)
# night/IR proxy: saturation sample
import colorsys
sample2 = random.sample(all_imgs2, min(120, len(all_imgs2)))
sat_means, bright = [], []
for p in sample2:
    with Image.open(p) as im:
        im = im.convert("RGB"); im.thumbnail((160, 160))
        px = list(im.getdata())
    ss = []
    for r, g, b in px[::7]:
        mx, mn = max(r, g, b), min(r, g, b)
        ss.append(0 if mx == 0 else (mx - mn) / mx)
    sat_means.append(sum(ss) / len(ss))
    bright.append(sum(r + g + b for r, g, b in px[::7]) / (3 * len(px[::7])))
grey = sum(1 for s in sat_means if s < 0.05)
T["night_ir_proxy"] = {"method": "sample of %d images (seed 20261201), mean HSV saturation per image; mean saturation < 0.05 counted as grayscale-consistent (IR/night-style capture). PROXY ONLY - no day/night field exists in this set." % len(sample2),
                       "sampled": len(sample2), "grayscale_consistent": grey,
                       "median_mean_saturation": sorted(sat_means)[len(sat_means)//2],
                       "median_mean_brightness_0_255": sorted(bright)[len(bright)//2]}
R["mesdwaeji-1"] = T

json.dump(R, open(os.path.join(BASE, "census_results.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(R, indent=1, ensure_ascii=False))
