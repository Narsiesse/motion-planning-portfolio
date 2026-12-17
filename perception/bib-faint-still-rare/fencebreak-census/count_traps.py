#!/usr/bin/env python3
"""BIB fence-break census A: night x dark-quadruped counts in LILA COCO-Camera-Traps metadata.
Method: parse each dataset's COCO-CT json (images[].datetime, annotations, categories).
Night = recorded datetime hour in window A (19:00-05:59) or window B (21:00-04:59).
Counts are IMAGES (an image with >=1 annotation of a class counts once for that class).
Buckets (his class = size+darkness+behaviour family, Nov 27 reframe):
  core_small_dark_quad : raccoon, skunk, opossum/possum, cat (not bobcat)
  dog_unseparated      : dog (size not separated in source taxonomy)
  mid_quad_sibling     : bobcat, fox, coyote, badger, lynx
  deer                 : any deer class
  small_mammal_extra   : hedgehog, rat, stoat, weasel, mouse (reported, not in headline)
"""
import json, sys, zipfile, io
from collections import defaultdict

BASE = '/home/hatch/workspace/.scratch-fencebreak/'

def load(path):
    if path.endswith('.zip'):
        z = zipfile.ZipFile(path)
        name = [n for n in z.namelist() if n.endswith('.json')][0]
        with z.open(name) as f:
            return json.load(io.TextIOWrapper(f, encoding='utf-8', errors='replace'))
    with open(path, encoding='utf-8', errors='replace') as f:
        return json.load(f)

def bucket(catname):
    n = catname.lower()
    if 'bobcat' in n: return 'mid_quad_sibling'
    if 'raccoon' in n: return 'core_small_dark_quad'
    if 'skunk' in n: return 'core_small_dark_quad'
    if 'possum' in n or 'opossum' in n: return 'core_small_dark_quad'
    if n.strip() == 'cat' or 'domestic cat' in n or n.startswith('cat ') or n.endswith(' cat'): return 'core_small_dark_quad'
    if 'dog' in n: return 'dog_unseparated'
    if 'fox' in n or 'coyote' in n or 'badger' in n or 'lynx' in n: return 'mid_quad_sibling'
    if 'deer' in n: return 'deer'
    if any(k in n for k in ('hedgehog', 'rat', 'stoat', 'weasel', 'mouse')): return 'small_mammal_extra'
    return None

def hour_of(dt):
    if not dt or not isinstance(dt, str): return None
    s = dt.replace('T', ' ')
    for p in s.split(' '):
        if ':' in p and len(p) >= 4:
            try: return int(p.split(':')[0])
            except ValueError: pass
    return None

def night(h, a=True):
    if h is None: return None
    if a: return h >= 19 or h < 6
    return h >= 21 or h < 5

def run(path, label):
    d = load(path)
    cats = {c['id']: c['name'] for c in d.get('categories', [])}
    imgs = {im['id']: im for im in d.get('images', [])}
    hours, n_dt = {}, 0
    for iid, im in imgs.items():
        h = hour_of(im.get('datetime') or im.get('date_captured') or im.get('date_time') or im.get('timestamp'))
        hours[iid] = h
        if h is not None: n_dt += 1
    per_class = defaultdict(lambda: [0, 0, 0])
    per_bucket = defaultdict(lambda: [0, 0, 0])
    img_classes = defaultdict(set)
    for ann in d.get('annotations', []):
        cn = cats.get(ann['category_id'])
        if cn: img_classes[ann['image_id']].add(cn)
    for iid, cset in img_classes.items():
        h = hours.get(iid)
        na, nb = night(h, True), night(h, False)
        seen_b = set()
        for cn in cset:
            per_class[cn][0] += 1
            if na: per_class[cn][1] += 1
            if nb: per_class[cn][2] += 1
            b = bucket(cn)
            if b and b not in seen_b:
                per_bucket[b][0] += 1
                if na: per_bucket[b][1] += 1
                if nb: per_bucket[b][2] += 1
                seen_b.add(b)
    out = {'dataset': label, 'n_images_total': len(imgs), 'n_images_with_datetime': n_dt,
           'n_images_annotated': len(img_classes), 'categories': sorted(cats.values()),
           'per_class_images_[total,nightA,nightB]': {k: v for k, v in sorted(per_class.items())},
           'per_bucket_images_[total,nightA,nightB]': {k: v for k, v in sorted(per_bucket.items())}}
    print(json.dumps(out, indent=1))
    return out

if __name__ == '__main__':
    results = []
    for path, label in [
        (BASE + 'ena24_public.json', 'ENA24 (public)'),
        (BASE + 'cct_v21.json.zip', 'Caltech Camera Traps v2.1'),
        (BASE + 'wellington.json.zip', 'Wellington Camera Traps'),
        (BASE + 'missouri.json.zip', 'Missouri Camera Traps'),
    ]:
        try: results.append(run(path, label))
        except Exception as e: print(f'{label}: FAILED {e}')
    with open(BASE + 'counts_traps.json', 'w') as f:
        json.dump(results, f, indent=1)
