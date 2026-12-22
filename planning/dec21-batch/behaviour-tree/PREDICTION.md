# Prediction - reactive behaviour tree (3050, Dec 21)

Registered before the seat run. A miss stands as a miss.

Question: does a reactive behaviour tree preempt a running drive
action the tick a hazard appears, and still finish the job when the
hazard clears - where a latched controller drives through it?

Tree (Fallback = priority selector, re-ticked from the top at 10 Hz):
Fallback [ Sequence[BatteryCritical?, SafeStop],
           Sequence[ObstacleClose?, EmergencyStop],
           Sequence[PathBlocked?, Fallback[Replan, Wait]],
           Sequence[AtGoal?, Dock],
           DriveToGoal ]
Statuses SUCCESS / FAILURE / RUNNING. Drive needs 50 drive ticks;
replan takes 5 ticks, one attempt, then Wait on failure.
Contrast arm: latched controller - picks DriveToGoal at tick 0 and
runs it to completion before re-checking any condition.

Scenarios: normal (clear run); obstacle_mid_drive (obstacle close
ticks 20-29, then clears); battery_mid_drive (battery critical from
tick 20); blocked_replan_ok (path blocked at start, replan succeeds);
blocked_replan_fails (path blocked, no route exists).

Bars:
1. Preemption on the first hazard tick: tick 20 is already an
   EmergencyStop tick (obstacle) / SafeStop tick (battery) - latency
   at most 1 tick, 0.1 s.
2. BT arm: zero DriveToGoal ticks while obstacle_close,
   battery_critical or path_blocked is up, in every scenario.
3. BT docks in normal, obstacle_mid_drive (resumes after the pause)
   and blocked_replan_ok.
4. BT ends safe where finishing is wrong: battery scenario ends on
   SafeStop undocked; replan-fails ends on Wait undocked.
5. Contrast is not rigged: latched arm docks cleanly in normal with
   zero hazard-drive ticks, but drives through the obstacle window
   (>= 5 drive-while-obstacle ticks).
6. The obstacle pause is real: exactly 10 EmergencyStop ticks and
   still exactly 50 drive ticks total (paused, not skipped).
7. Independent checker recounts drive-while-hazard, dock ordering
   (no dock before at_goal, no drive after dock) and preemption
   ticks from the raw traces; agreement required.

Fence: synthetic tick-level decision model, chosen tick counts and
flags, scripted world; no perception, planner, controller, ROS or
hardware claim. Adds no study; 36/50 unchanged. Generic wording only.
