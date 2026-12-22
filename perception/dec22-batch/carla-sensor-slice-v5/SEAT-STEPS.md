# Seat steps - 3060 only

Machine: 3060 (CARLA already on E:). Not the 3050.
Download volume: this zip only. No install, no CARLA download.
Disk: result JSON + saved lidar frames, a few MB beside RUN.cmd.
Time: server cold start can take minutes; RPC retry budget 300 s.

1. Download `carla-sensor-slice-dec22-v5.zip`, confirm it landed.
2. Extract All, open the extracted folder.
3. Double-click `RUN.cmd`. Keep the window open.
4. Screenshot the final lines.
5. Send back `carla-sensor-slice-results-dec22-v5.json`.

RUN.cmd uses the E: venv python (where the carla module lives).
If the server was not running, the pack starts it headless and
stops it at the end. If it was already running, it stays running.
