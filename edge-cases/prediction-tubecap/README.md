# Prediction tube-cap
Gain 2.0 fixed (retune chosen). One variable: planner tube radius cap
min(cap, ceil(2 sigma_eff)); sigma/coverage formula unchanged, escape
route stays open instead of tube trapping ego.
Cap sweep 2,3,4,5,6,8,10,12 + uncapped anchor on tuning set (all prior
geometries/seeds, labelled tuning, no claim). Smallest cap meeting all
tuning bars fixed; if none, miss disclosed and safety-meeting cap with
highest coverage fixed. Fresh independence: seeds 20270201-05, 6 new
geometries. Independent checker: collisions incl swap-crossing, static
hits, min distance, pooled coverage, sigma audit, centre identity,
tube-radius cap audit.
Fence: grid sim, one actor, chosen noise; tuning not evidence; fresh is
independence inside simulator only; no hardware claim. Miss stands.
