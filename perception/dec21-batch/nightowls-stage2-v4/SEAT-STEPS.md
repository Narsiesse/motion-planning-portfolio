# Seat steps (3060)
1. Download zip, confirm landed. Extract All.
2. Double-click RUN.cmd in Downloads\nightowls-stage2-v4-dec21\
   - Smoke PASS (reuses v3 venv, no install), then CENSUS lap:
     manifest / raw_ann / bbox_space / gt_images / final train val.
   - Census gate fail = BLOCKED_DATA_CENSUS, stops before training - screenshot.
   - Gate pass = eval/TRAIN laps as v3. Expect roughly 20-40 min. Do not close.
3. Screenshot finished window, send nightowls-stage2-v4-results-dec21.json back.
Do NOT rerun v1/v2/v3 packs.
