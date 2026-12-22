# Prediction (registered before seat run, miss stands)

All four arms pass every checker bar on the VM:
- every arm: stale_used = 0, DRIVE reached before 5 s, final state
  DRIVE, fresh_accepted > 100
- nominal: zero watchdog stops, zero stale rejections
- drop_burst / delay / stale_stamp: watchdog STOP within 2.0 s of
  fault window opening (5 s), DRIVE recovery at/after 9 s
- delay / stale_stamp: stale_rejected > 0
- drop_burst: injector dropped > 0

Desk grade (a): pure-logic simulation of all arms + 3 negative
controls pass self-test. Live rclpy/DDS seam grade (b); seat JSON is
the claim. Fence: synthetic publishers, simulation only, no driver
or hardware claim; 36/50 and graded 9,987.4 m unchanged.
