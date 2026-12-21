# Prediction — stale map (registered Dec 20, 2026, before seat run)

One variable: map state. Truth: new snowbank (40,24),(41,23),(42,22),
(43,21). Stale map: ghost trailer (30,34)..(35,29), no snowbank.
Arms: fresh_map; stale_corrected (sensor 3 m corrects map, replan
each step); stale_naive (trusts stale map, expected snowbank hits —
the finding that prices correction).

Bars: fresh+corrected reach B7 zero hits; all 10 corrections made
(4 learned + 6 cleared); discovery within 3 m; corrected extra moves
<=6 vs fresh; naive hits >=1; checker consistent all arms. Miss
stands. Fence: grid-simulation study of the unmapped/seasonal-change problem.
