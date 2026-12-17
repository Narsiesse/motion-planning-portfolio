# Korean boar census — Public Korean wildlife sets

This census downloads and verifies two public Hugging Face sets on the Korean wildlife trail, checking inventory, label integrity, classes, night/infrared content, box sizes, and licence terms from the files themselves.

Result: the set named for Korean wild animals contains no boar \u2014 its 1,000 images are 100% night and 100% IR, with category counts of inermis 1,006 and pygargus 2, and 646 of 1,000 boxes under 5% of frame area. The second set contains 700 wild-boar boxes in 385 of 387 images, at 640\u00d7640, with a median boar box of 17.8% of frame area. Both downloads reconciled exactly: 536,812,820 B / 3,009 files and 56,551,868 B / 777 files, 0 bad in each.

Entry point: `census_boar.py`. Full record: `korean-boar-census-dec1.md`; results in `census_results.json`.
