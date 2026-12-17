# Wiser Run 5 — the Dec 2 measured yard, footprint planner

The Wiser path search over the yard as his Dec 2, 2026 ground
measurements fixed it (13 reefers in the entry row, counted on site;
satellite images do not show enough — trailers under tree cover are
invisible from above). All trailers are do-not-hit blocked ground —
hard constraint, never a soft cost. The planner of record is the
footprint-aware A* from `../wiser-footprint/`; the Runs 2–4 point A*
runs alongside as the comparison, and his road (entry preset,
137 steps / cost 1458) is the reference.

**Result:** route found — footprint planner 102 steps, cost **1248**
(210 under his road), **0 trailer incursions** (0 path cells on
trailer ground; 0 swept contact poses of 523; min trailer clearance
0.20 m; peak articulation 44.8° vs his 50° line). The point A*'s
cheaper 1188 is a fiction: swept against trailer ground it makes
**195 contact poses of 503** (first: tractor at hitch (105.5, 119.5)
vs trailer cell (109, 115)).

Run it: `python3 run_all.py` — one command, headless, log in
`run-output/run_log.txt`, resumable via stage markers. Artefacts:
`run-output/route.json`, `run-output/wiser-run5-map.svg`,
`run-output/wiser_run5_summary.json`. Full record:
`wiser-run5-note.md`.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse
