# Grok weakness items 1/3/4/5 - Dec 22 filing index

Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt -
Faint, Still, Rare: night, winter, small animals. Count **36 of 50**
unchanged pending bookkeeping ruling; no cuts. Simulation only unless a
row says real CADC data; no hardware claim. Graded loop 9,987.4 m
unchanged. Ground measuring (localization v9 tape) excluded - his field
hands, when it happens. Item 2 localization labels ship in their own pack.

## Item 1 - priority / bookkeeping
- `perception/dec22-batch/rule-of-nines-priority/PRIORITY-LIST.md` -
  remaining 14 ranked most to least important, no cuts; 6 already
  graded/measured behind stale rows, 8 genuinely ungraded.
- `perception/dec22-batch/rule-of-nines-priority/BOOKKEEPING-OPTIONS.md` -
  options A-D priced in that file only. No count change without his ruling; #50 never
  double-counted.

## Item 3 - XYZ provenance labels
- `perception/dec22-batch/xyz-provenance-labels/XYZ-PROVENANCE-LABELS.md` -
  real CADC val (14 drives, 1,324 frames) separated from 60-frame sim
  probe; Car recall 0.5205 -> 0.4215, Pedestrian recall 0.1900 -> 0.0297,
  Pedestrian precision 0.2913 -> 0.1614, sim vehicles 22/480 -> 270/480.
  Frozen mute/zero is a different experiment. Misses stand.

## Item 4 - ROS 2 interface + fault injection
- `full-loop/dec22-batch/ros-interface-fault/` - code, prediction, seat
  steps and full seat JSON. Seat PASS Dec 22, checker PASS: nominal 560
  fresh / stale used 0; drop burst watchdog + recovery; delay 160 stale
  rejected; stale stamps 156 rejected; stale used 0 in every arm.
  Synthetic publishers, no drivers, no hardware claim.

## Item 5 - stats family + power
- `perception/dec22-batch/stats-family-power/STATS-FAMILY-POWER.md` and
  `stats_power.py` - four primary paired contrasts declared before formal
  testing, Holm registered if p-values ever reported (first-step alpha
  0.0125), no blanket correction across 50, discordant-pair power
  template or descriptive-only label.
