# Nav2 drives the Gazebo yard (Dec 22 seat pack v7)

v7: PLAN GATE. v6 RPP drove 63.19 m and stopped at the B7 pocket
mouth (endpoint 2.371 m, BAR_MISS stands): the Smac plan's final
segment (62,2)->(63,1) crosses blocked cell (62,1), and the v6
path check only tested pose cells, never segments.

v7 gates the plan before any drive (segment sampling, clearance
>= robot radius, endpoint err), applies the declared correction
(half-cell centre shift when poses are integer cell corners,
straight approach point (63.5,2.5) inserted), re-gates, and only
then sends the gated path to controller_server FollowPath.
BLOCKED_PLAN_GATE = corrected plan failed, no drive attempted.
Controller/costmaps/params unchanged from v6. Bars unchanged:
endpoint <=1.0 m, zero blocked hits, drive <=300 s, path cells
free (now segment-gated). Prediction/fence: PREDICTION.md.
Seat steps: SEAT-STEPS.md. Results JSON
ros-nav2-drive-results-dec22-v7.json always written, with raw and
corrected plan-gate verdicts.

Desk grade: (a) checker + plan-gate self-test ran at desk,
including the v6 segment fixture; (b) live Nav2/Gazebo seam
untested at desk - seat JSON is the claim.
Fence: simulation only, no traction/contact/AMCL/sensor/hardware
claim. 36/50 unchanged; graded loop 9,987.4 m unchanged.
