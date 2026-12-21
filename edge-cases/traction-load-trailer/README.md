# Traction / load / trailer

Variable traction and load/trailer configurations. One variable per arm vs dry/empty/bobtail baseline.

Seat result Dec 20, 2026 (3050, grade a; deterministic):
baseline 23.0 s; icy 41.5 s; loaded 29.5 s; trailer 31.0 s;
icy+loaded+trailer 52.5 s (2.28x baseline); zero ego/trailer hits
all arms; stopping distance from cap <=1.65 m; checker PASS.
Trade: safety on ice under load is paid in time, capped by bar.
Run: `py run_traction_load_trailer.py`
