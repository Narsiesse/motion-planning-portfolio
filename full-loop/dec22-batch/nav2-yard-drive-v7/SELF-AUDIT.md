# Adversarial self-audit v7 (builder; independent audit separate)

- Root cause read from v6 seat JSON, not guessed: plan poses
  integer, final segment midpoint (62.5,1.5) inside blocked
  (62,1); controller collision-ahead x2 + patience exceeded;
  endpoint 2.371 m. Segment sampling reproduced at desk.
- Gate discriminates on v6 evidence: raw plan segment hits >=1,
  clearance 0, goal err 0.707 -> FAIL. Corrected (centre shift +
  approach insert) zero hits, min clearance 0.5 m -> PASS.
  Self-test carries the v6 tail fixture both ways.
- Correction is evidence-gated: shift only if ALL poses integer;
  approach insert only if final segment diagonal and approach
  cell free. Anything else must pass the gate as-is or BLOCKED.
- BT bypass closed: gated path goes to FollowPath directly;
  NavigateToPose would replan raw. Goal fields set only if the
  action type has them (hasattr), fields recorded in JSON.
- Feedback field: FollowPath distance_to_goal with
  distance_remaining fallback (getattr), watchdog unchanged.
- Bars unchanged; path_cells_free now means segment-gated pass,
  strictly stronger than v6 pose-cell check. v6 BAR_MISS stands.
- Residual: live FollowPath seam + RPP pocket entry untested at
  desk (grade b). Seat JSON is the claim.
