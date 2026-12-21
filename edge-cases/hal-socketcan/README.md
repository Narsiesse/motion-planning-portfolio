# HAL + synthetic SocketCAN mock

Hardware abstraction layer contract between planner output and a future
actuator backend, exercised end to end against a synthetic CAN bus and
mock vehicle. Built for the Jan 5 in-house target: show the integration
seam a hardware team would probe, with honest fences.

## Contract (the deliverable)

Planner emits `ActuatorCommand` at 50 Hz:
- `steering_rad` in [-0.6, 0.6], `accel_mps2` in [-3.0, 2.0]
- `gear` P/R/N/D, `estop` bool, rolling `counter` 0-255

HAL encodes one 8-byte CAN frame, id `0x180`:
| bytes | field | encoding |
|---|---|---|
| 0-1 | steering | int16 LE, milliradians |
| 2-3 | accel | int16 LE, cm/s^2 |
| 4 | gear | uint8 enum |
| 5 | flags | bit0 = estop |
| 6 | counter | uint8 rolling |
| 7 | CRC-8 | poly 0x07 over bytes 0-6 |

Status id `0x280` is reserved for vehicle feedback (speed/pose) in the
next iteration; this build's planner reads mock state directly, labelled.

Vehicle side rejects, never guesses: bad DLC, bad CRC, out-of-range,
bad gear, stale (repeated) counter. Counter gaps (dropped frames) are
accepted and visible. Watchdog: no valid frame for >100 ms, or estop,
forces failsafe decel -3 m/s^2 to stop, steering to 0. Recovery is
automatic on the next valid frame (estop arm excepted: held).

HAL clamps at the boundary, so an out-of-contract planner command can
never reach the bus as-is; the checker verifies command magnitudes.

## Arms (one fault variable each, same scenario/seed)

60 m drive-and-stop, cruise 5 m/s, steering wiggle, actuator lag
(accel tau 0.20 s, steer tau 0.15 s), bicycle model wheelbase 2.8 m,
1-tick bus latency.
- nominal: no faults
- drop_burst: all frames dropped t 5.0-5.4 s
- corrupt: every 10th frame bit-flipped
- stale_counter: counter frozen t 8.0-8.4 s
- estop: estop asserted from t 8.0 s

## Fence

Synthetic mock on a Windows seat: no kernel SocketCAN, no CAN hardware,
no vehicle or retrofit claim. The frame layout + watchdog contract is
the portable part; a Linux vcan/SocketCAN backend would carry the same
bytes. Dynamics are a labelled bicycle+lag model, not measured vehicle
response. Seat reproduction is the claim.
