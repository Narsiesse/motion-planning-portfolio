# Fence-break census — Camera-trap corpora counts

This folder counts night and small-dark-quadruped content in public camera-trap corpora, to size the data available for the fence-break lanes. Counts are computed from the corpora's own metadata files by the three counting scripts.

Results (from the count files in this folder): the NACTI metadata contains 3,382,215 rows, including 139,439 wild boar and 37,875 raccoon image records. Snapshot Serengeti contains 2,659,222 captures and 7,178,440 images in total, of which 660,767 captures carry a species label and a time. The camera-trap count file covers datasets including ENA24 (public), with 8,789 annotated images.

Entry points: `count_traps.py`, `count_nacti.py`, `count_ss.py`. Count outputs: `counts_traps.json`, `counts_nacti.json`, `counts_ss.json`.
