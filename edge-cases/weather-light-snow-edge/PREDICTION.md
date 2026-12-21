# Prediction — weather / light / snow-edge (registered Dec 20, 2026, before seat run)

One variable per arm vs clear_day: condition sets detection range +
edge confidence (clear 12 m/0.95, night 7/0.80, glare 5/0.65,
snow_edge 3/0.50). Snowbank/debris hazard on diagonal (42,22),(43,21),
perceived only inside range. Policy: confidence<0.70 crawl every 2nd
step; first detection <=5 m adds 1-cell uncertainty buffer.

Bars: all arms reach B7; zero hits; snow detected later than clear;
buffer on glare+snow only; buffered arms keep >=2 m hazard clearance;
snow+glare slower than clear; snow steps <=2.2x clear; checker PASS.
Miss stands. Fence: ranges/confidences are chosen scenario values,
not measured sensor values; grid-simulation study only.
