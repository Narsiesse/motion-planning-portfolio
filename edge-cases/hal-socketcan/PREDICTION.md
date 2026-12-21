# Prediction (registered before seat run, miss stands)

All 17 checker bars pass on the 3050 seat, reproducing desk numbers:
- nominal reaches 60 m target within 2 m, stopped, zero failsafe,
  all 1250 frames accepted
- drop_burst: watchdog failsafe fires (>=0.2 s), recovers, still
  reaches target and stops
- corrupt: all 125 corrupted frames rejected on CRC, no failsafe
  (20 ms gaps under the 100 ms watchdog), still reaches
- stale_counter: >=10 stale rejections, failsafe fires, recovers,
  still reaches
- estop: stops >5 m short of target, failsafe held >=10 s
- every command inside HAL contract limits; traces monotonic;
  codec roundtrip + reject paths verified

Desk smoke (grade a, fresh unzip): nominal final_x 61.579 m,
drop failsafe 0.32 s, corrupt 125/125 CRC rejects, stale 19 rejects /
0.30 s failsafe, estop stops at 36.6 m. Seat JSON is the claim.
