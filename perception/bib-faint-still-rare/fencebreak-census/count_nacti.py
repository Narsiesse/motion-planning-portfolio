#!/usr/bin/env python3
"""BIB fence-break census B: NACTI exact per-class image totals from the LILA metadata CSV.
The harmonised NACTI metadata (CSV and JSON alike) carries NO datetime field
(verified: 0 occurrences of 'datetime' in the full JSON), so no night split is
countable for NACTI; this script prices class totals only."""
import csv, json
from collections import Counter, defaultdict

BASE = '/home/hatch/workspace/.scratch-fencebreak/'
rows = 0
ids = set()
per_name = Counter()
per_common = Counter()
with open(BASE + 'nacti_metadata.csv', newline='', encoding='utf-8', errors='replace') as f:
    r = csv.DictReader(f)
    print('columns:', r.fieldnames)
    for row in r:
        rows += 1
        ids.add(row['id'])
        per_common[row['common_name']] += 1
        per_name[row['name']] += 1
out = {'rows': rows, 'unique_image_ids': len(ids),
       'per_common_name': dict(per_common.most_common()),
       'per_name': dict(per_name.most_common())}
print(json.dumps(out, indent=1))
with open(BASE + 'counts_nacti.json', 'w') as f:
    json.dump(out, f, indent=1)
