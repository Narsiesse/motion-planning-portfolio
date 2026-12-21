# Weather / light / snow-edge

Snow/glare/night obscuring edges and cutting perception
contrast. One variable per arm: detection range + edge confidence;
snowbank hazard perceived only inside range; low confidence crawls,
late detection adds uncertainty buffer.

Seat result Dec 20, 2026 (3050, grade a; deterministic):
clear 55 steps detected 11.31 m; night 55 / 5.66 m; glare 113 /
4.24 m buffered; snow_edge 113 / 2.83 m buffered, >=2 m clearance;
zero hits all arms; checker PASS.
Trade: late detection is paid in crawl time + wider detour.
Run: `py run_weather_light_snow_edge.py`
