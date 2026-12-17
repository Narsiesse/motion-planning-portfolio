#!/usr/bin/env python3
"""BIB fence-break census C: Snapshot Serengeti v2.1 (LILA) night x small-dark-quadruped counts.
Annotations are per CAPTURE EVENT (capture_id, capture_time_local, question__species);
images.csv maps capture_id -> number of images. An image counts once per species present
in its capture (same convention as the COCO-CT counters). Species names lowercased to merge
case-variant duplicates present in the source (e.g. gazelleThomsons/gazellethomsons).
Night windows: A = hour>=19 or hour<6 ; B = hour>=21 or hour<5 (local time as recorded)."""
import csv, json
from collections import defaultdict

BASE = '/home/hatch/workspace/.scratch-fencebreak/'
SS_SMALL_DARK = {'serval', 'caracal', 'wildcat', 'civet', 'genet', 'zorilla', 'aardwolf',
                 'honeybadger', 'mongoose', 'batearedfox', 'aardvark', 'porcupine'}

def hour_of(t):
    if not t: return None
    try: return int(t.split(':')[0])
    except Exception: return None

def night(h, a=True):
    if h is None: return None
    return (h >= 19 or h < 6) if a else (h >= 21 or h < 5)

# pass 1: images per capture
cap_imgs = defaultdict(int)
with open(BASE + 'SnapshotSerengeti_v2_1_images.csv', newline='', encoding='utf-8', errors='replace') as f:
    for row in csv.DictReader(f):
        cap_imgs[row['capture_id']] += 1

# pass 2: captures -> species set + hour
cap_species = defaultdict(set)
cap_hour = {}
with open(BASE + 'SnapshotSerengeti_v2_1_annotations.csv', newline='', encoding='utf-8', errors='replace') as f:
    for row in csv.DictReader(f):
        cid = row['capture_id']
        sp = (row['question__species'] or '').strip().lower()
        if sp and sp != 'blank': cap_species[cid].add(sp)
        if cid not in cap_hour: cap_hour[cid] = hour_of(row['capture_time_local'])

per_sp = defaultdict(lambda: [0, 0, 0, 0, 0, 0])  # img tot, img nightA, img nightB, cap tot, cap nightA, cap nightB
n_cap_with_time = 0
for cid, spset in cap_species.items():
    h = cap_hour.get(cid)
    if h is not None: n_cap_with_time += 1
    na, nb = night(h, True), night(h, False)
    n = cap_imgs.get(cid, 0)
    for sp in spset:
        r = per_sp[sp]
        r[0] += n; r[3] += 1
        if na: r[1] += n; r[4] += 1
        if nb: r[2] += n; r[5] += 1

pool = [0, 0, 0, 0, 0, 0]
seen_caps = set()
for cid, spset in cap_species.items():
    if spset & SS_SMALL_DARK and cid not in seen_caps:
        seen_caps.add(cid)
        h = cap_hour.get(cid); na, nb = night(h, True), night(h, False)
        n = cap_imgs.get(cid, 0)
        pool[0] += n; pool[3] += 1
        if na: pool[1] += n; pool[4] += 1
        if nb: pool[2] += n; pool[5] += 1

out = {'n_captures_total': len(cap_imgs), 'n_captures_with_species': len(cap_species),
       'n_captures_with_time': n_cap_with_time,
       'total_images': sum(cap_imgs.values()),
       'per_species_[imgTot,imgNightA,imgNightB,capTot,capNightA,capNightB]':
           {k: v for k, v in sorted(per_sp.items())},
       'small_dark_quad_pool_[imgTot,imgNightA,imgNightB,capTot,capNightA,capNightB]': pool,
       'pool_species': sorted(SS_SMALL_DARK)}
print(json.dumps(out, indent=1))
with open(BASE + 'counts_ss.json', 'w') as f: json.dump(out, f, indent=1)
