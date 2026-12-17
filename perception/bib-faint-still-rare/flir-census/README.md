# FLIR census — Thermal corpus inventory

This census inventories the FLIR ADAS v2 archive from the archive itself: file counts, class counts, channel properties, and the animal content, as a published-ceiling reference for thermal detection.

Result: the archive inventory matched at 46,447 members, with 80 declared classes and 16 annotated. Dog counts were 4 in train, 0 in val, and 42 in video-test. Person counts were 85,485 (train) and 7,693 (val); car counts were 144,904 (train) and 14,418 (val). Stills are 16-bit (BitsPerSample [8, 16]). Night content was not determinable from the archive.

Entry point: `flir-census-v2.ipynb`. Full record: `flir-census-build-note.md`; summaries in `flir-census-summary-dec1.json` and `flir-census-summary-v2-dec1.json`.
