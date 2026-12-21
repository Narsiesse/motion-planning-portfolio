# Prediction — traction / load / trailer (registered Dec 20, 2026, before seat run)

One variable per arm vs baseline (dry mu=0.80, load 1.0, bobtail):
icy mu=0.25; loaded 1.6x; trailer L=5 m; combined icy+loaded+trailer.
Same yard/path/policy/checker. Policy: vcap=3.0*sqrt(mu/0.8)/sqrt(load),
trailer cap 2.2 m/s, amax=0.35*mu*g/load, dt=0.5 s.

Bars: all arms reach B7; zero ego/trailer blocked hits; icy, loaded,
and trailer each slower than baseline; combined slowest and
<=2.5x baseline time; stopping distance from vcap <=2 m all arms;
max articulation <=50 deg; independent checker PASS. Miss stands.
Fence: arc-length following, no lateral slip dynamics; grid-simulation study of the traction and load/trailer problem, no hardware
or field claim.
