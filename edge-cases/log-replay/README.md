# Log replay harness
Timestamped synthetic log (perception/localization 10Hz, planner 5Hz, control 20Hz) replayed preserving timestamps. Arms jitter/drop/out-of-order. Checker recounts traces. Fence: synthetic log, no real-log/hardware claim; harness contract portable to real logs.
