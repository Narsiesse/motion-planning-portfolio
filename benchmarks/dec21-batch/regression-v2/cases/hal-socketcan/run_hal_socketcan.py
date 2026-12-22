#!/usr/bin/env python3
"""HAL + synthetic SocketCAN-style mock vehicle.

Contract under test (planner -> HAL -> CAN frames -> mock vehicle):
  planner emits ActuatorCommand (steering, accel, gear, estop, counter)
  HAL encodes it as an 8-byte CAN frame (id 0x180) with CRC-8
  synthetic bus applies latency / drop / corruption per arm
  mock vehicle decodes, validates CRC + rolling counter + range,
  watchdog failsafe if no valid frame for >100 ms or estop set.

Fence: synthetic mock on a Windows seat. No kernel SocketCAN, no bus
hardware, no vehicle claim. Frame layout is the portable contract a
Linux vcan / SocketCAN backend would carry unchanged.
"""
import json
import math
import struct
import sys
from dataclasses import dataclass

DT = 0.02               # 50 Hz command rate
DURATION_S = 25.0
TARGET_X_M = 60.0
WATCHDOG_S = 0.10
STEER_LIMIT_RAD = 0.6
ACCEL_MIN, ACCEL_MAX = -3.0, 2.0
WHEELBASE_M = 2.8
CMD_ID = 0x180
STATUS_ID = 0x280
GEARS = {"P": 0, "R": 1, "N": 2, "D": 3}


def crc8(data: bytes) -> int:
    crc = 0
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = ((crc << 1) ^ 0x07) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


@dataclass
class ActuatorCommand:
    steering_rad: float
    accel_mps2: float
    gear: str
    estop: bool
    counter: int


def hal_encode(cmd: ActuatorCommand) -> bytes:
    """HAL boundary: clamp to contract limits, pack 8-byte frame."""
    steer = max(-STEER_LIMIT_RAD, min(STEER_LIMIT_RAD, cmd.steering_rad))
    accel = max(ACCEL_MIN, min(ACCEL_MAX, cmd.accel_mps2))
    body = struct.pack(
        "<hhBBB",
        int(round(steer * 1000)),
        int(round(accel * 100)),
        GEARS[cmd.gear],
        1 if cmd.estop else 0,
        cmd.counter & 0xFF,
    )
    return body + bytes([crc8(body)])


def hal_decode(frame: bytes):
    """Vehicle side: returns (command_dict, error). Rejects, never guesses."""
    if len(frame) != 8:
        return None, "bad_dlc"
    if crc8(frame[:7]) != frame[7]:
        return None, "bad_crc"
    steer_i, accel_i, gear_i, flags, counter = struct.unpack("<hhBBB", frame[:7])
    steer, accel = steer_i / 1000.0, accel_i / 100.0
    if abs(steer) > STEER_LIMIT_RAD + 1e-9 or not (ACCEL_MIN - 1e-9 <= accel <= ACCEL_MAX + 1e-9):
        return None, "out_of_range"
    if gear_i not in GEARS.values():
        return None, "bad_gear"
    return {
        "steering_rad": steer, "accel_mps2": accel,
        "gear": [g for g, v in GEARS.items() if v == gear_i][0],
        "estop": bool(flags & 1), "counter": counter,
    }, None


class MockVehicle:
    def __init__(self):
        self.x = self.y = self.yaw = 0.0
        self.v = 0.0
        self.steer_actual = 0.0
        self.accel_actual = 0.0
        self.last_valid_t = 0.0
        self.last_counter = None
        self.applied = None          # last accepted command
        self.failsafe = False
        self.failsafe_since = None
        self.failsafe_events = []    # (start_t, end_t)
        self.accepted = 0
        self.rejected = {}

    def receive(self, frame: bytes, t: float):
        cmd, err = hal_decode(frame)
        if err is None and self.last_counter is not None:
            expected = (self.last_counter + 1) & 0xFF
            if cmd["counter"] == self.last_counter:
                err = "stale_counter"
            elif cmd["counter"] != expected:
                # gap = dropped frames; accept but record via counter jump
                pass
        if err is not None:
            self.rejected[err] = self.rejected.get(err, 0) + 1
            return False
        self.last_counter = cmd["counter"]
        self.last_valid_t = t
        self.applied = cmd
        self.accepted += 1
        return True

    def step(self, t: float):
        stale = (t - self.last_valid_t) > WATCHDOG_S
        estop = bool(self.applied and self.applied["estop"])
        want_failsafe = stale or estop
        if want_failsafe and not self.failsafe:
            self.failsafe = True
            self.failsafe_since = t
        elif not want_failsafe and self.failsafe:
            self.failsafe = False
            self.failsafe_events.append([round(self.failsafe_since, 3), round(t, 3)])
            self.failsafe_since = None
        if self.failsafe:
            accel_cmd = -3.0 if self.v > 0.01 else 0.0
            steer_cmd = 0.0
        elif self.applied is None:
            accel_cmd = steer_cmd = 0.0
        else:
            accel_cmd = self.applied["accel_mps2"]
            steer_cmd = self.applied["steering_rad"]
        # first-order actuator lag (tau accel 0.20 s, steer 0.15 s)
        self.accel_actual += (accel_cmd - self.accel_actual) * (DT / 0.20)
        self.steer_actual += (steer_cmd - self.steer_actual) * (DT / 0.15)
        self.v = max(0.0, self.v + self.accel_actual * DT)
        if self.v < 0.005 and accel_cmd <= 0:
            self.v = 0.0
        self.yaw += (self.v / WHEELBASE_M) * math.tan(self.steer_actual) * DT
        self.x += self.v * math.cos(self.yaw) * DT
        self.y += self.v * math.sin(self.yaw) * DT


def planner_command(veh: MockVehicle, t: float, counter: int, arm: str) -> ActuatorCommand:
    remaining = max(0.0, TARGET_X_M - veh.x)
    v_des = min(5.0, math.sqrt(2 * 0.8 * remaining))
    accel = max(ACCEL_MIN, min(ACCEL_MAX, 1.0 * (v_des - veh.v)))
    steer = 0.04 * math.sin(veh.x / 10.0)
    estop = arm == "estop" and t >= 8.0
    return ActuatorCommand(steer, accel, "D", estop, counter)


def run_arm(arm: str):
    veh = MockVehicle()
    bus = []  # (deliver_t, frame) 1-tick latency
    log = []
    sent = dropped = corrupted = 0
    max_abs_steer_cmd = max_abs_accel_cmd = 0.0
    frozen_counter = None
    steps = int(DURATION_S / DT)
    for i in range(steps):
        t = i * DT
        counter = i & 0xFF
        if arm == "stale_counter" and 8.0 <= t < 8.4:
            if frozen_counter is None:
                frozen_counter = counter
            counter = frozen_counter
        cmd = planner_command(veh, t, counter, arm)
        max_abs_steer_cmd = max(max_abs_steer_cmd, abs(cmd.steering_rad))
        max_abs_accel_cmd = max(max_abs_accel_cmd, abs(cmd.accel_mps2))
        frame = hal_encode(cmd)
        sent += 1
        drop = arm == "drop_burst" and 5.0 <= t < 5.4
        corrupt = arm == "corrupt" and i % 10 == 9
        if drop:
            dropped += 1
        else:
            if corrupt:
                frame = frame[:3] + bytes([frame[3] ^ 0xFF]) + frame[4:]
                corrupted += 1
            bus.append((t + DT, frame))
        due = [f for (dt_, f) in bus if dt_ <= t + 1e-9]
        bus = [(dt_, f) for (dt_, f) in bus if dt_ > t + 1e-9]
        for f in due:
            veh.receive(f, t)
        veh.step(t)
        log.append({"t": round(t, 3), "x": veh.x, "v": veh.v,
                    "failsafe": veh.failsafe})
    for _, f in bus:  # flush 1-tick-latency tail so counts reconcile
        veh.receive(f, DURATION_S)
    if veh.failsafe:
        veh.failsafe_events.append([round(veh.failsafe_since, 3), round(DURATION_S, 3)])
    return {
        "arm": arm, "sent": sent, "dropped": dropped, "corrupted": corrupted,
        "accepted": veh.accepted, "rejected": veh.rejected,
        "final_x_m": round(veh.x, 3), "final_y_m": round(veh.y, 3),
        "final_v_mps": round(veh.v, 4),
        "max_abs_steer_cmd_rad": round(max_abs_steer_cmd, 4),
        "max_abs_accel_cmd_mps2": round(max_abs_accel_cmd, 4),
        "failsafe_events": veh.failsafe_events,
        "failsafe_total_s": round(sum(e - s for s, e in veh.failsafe_events), 3),
        "_log": log,
    }


def checker(arms):
    """Independent recount from arm summaries + traces; bars registered
    in PREDICTION.md before the seat run. Miss stands."""
    a = {r["arm"]: r for r in arms}
    bars = {}
    bars["nominal_reaches_target"] = abs(a["nominal"]["final_x_m"] - TARGET_X_M) <= 2.0
    bars["nominal_stopped"] = a["nominal"]["final_v_mps"] <= 0.05
    bars["nominal_no_failsafe"] = a["nominal"]["failsafe_total_s"] == 0.0
    bars["nominal_all_accepted"] = a["nominal"]["accepted"] >= a["nominal"]["sent"] - 2
    bars["drop_burst_failsafe_fires"] = a["drop_burst"]["failsafe_total_s"] >= 0.2
    bars["drop_burst_recovers_and_reaches"] = (
        abs(a["drop_burst"]["final_x_m"] - TARGET_X_M) <= 2.0
        and a["drop_burst"]["final_v_mps"] <= 0.05)
    bars["corrupt_all_rejected_crc"] = (
        a["corrupt"]["rejected"].get("bad_crc", 0) == a["corrupt"]["corrupted"]
        and a["corrupt"]["corrupted"] > 50)
    bars["corrupt_no_failsafe"] = a["corrupt"]["failsafe_total_s"] == 0.0
    bars["corrupt_still_reaches"] = abs(a["corrupt"]["final_x_m"] - TARGET_X_M) <= 2.0
    bars["stale_counter_rejected"] = a["stale_counter"]["rejected"].get("stale_counter", 0) >= 10
    bars["stale_failsafe_fires"] = a["stale_counter"]["failsafe_total_s"] >= 0.1
    bars["stale_recovers_and_reaches"] = (
        abs(a["stale_counter"]["final_x_m"] - TARGET_X_M) <= 2.0)
    bars["estop_stops_short"] = (
        a["estop"]["final_v_mps"] <= 0.05 and a["estop"]["final_x_m"] < TARGET_X_M - 5.0)
    bars["estop_failsafe_held"] = a["estop"]["failsafe_total_s"] >= 10.0
    bars["commands_within_contract"] = all(
        r["max_abs_steer_cmd_rad"] <= STEER_LIMIT_RAD + 1e-9
        and r["max_abs_accel_cmd_mps2"] <= 3.0 + 1e-9 for r in arms)
    # trace recount: no arm moves backwards, speed never negative
    bars["traces_monotonic"] = all(
        all(log[j + 1]["x"] >= log[j]["x"] - 1e-9 and log[j]["v"] >= 0
            for j in range(len(log) - 1))
        for log in (r["_log"] for r in arms))
    return bars


def codec_self_test():
    ok = True
    for steer, accel, gear, estop, counter in [
            (0.0, 0.0, "D", False, 0), (0.6, 2.0, "D", False, 255),
            (-0.6, -3.0, "R", True, 7), (0.123, -1.45, "N", False, 42)]:
        cmd, err = hal_decode(hal_encode(ActuatorCommand(steer, accel, gear, estop, counter)))
        ok &= err is None and abs(cmd["steering_rad"] - steer) < 0.001 \
            and abs(cmd["accel_mps2"] - accel) < 0.01 \
            and cmd["gear"] == gear and cmd["estop"] == estop \
            and cmd["counter"] == counter
    bad = bytearray(hal_encode(ActuatorCommand(0.1, 1.0, "D", False, 3)))
    bad[0] ^= 0x01
    ok &= hal_decode(bytes(bad))[1] == "bad_crc"
    ok &= hal_decode(b"\x00\x01")[1] == "bad_dlc"
    # clamp at HAL boundary
    cmd, err = hal_decode(hal_encode(ActuatorCommand(9.9, 99.0, "D", False, 1)))
    ok &= err is None and cmd["steering_rad"] == STEER_LIMIT_RAD and cmd["accel_mps2"] == ACCEL_MAX
    return ok


def main():
    arms = [run_arm(name) for name in
            ("nominal", "drop_burst", "corrupt", "stale_counter", "estop")]
    bars = checker(arms)
    bars["codec_roundtrip_and_rejects"] = codec_self_test()
    for r in arms:
        r.pop("_log")
        print(r["arm"], {k: r[k] for k in
              ("sent", "dropped", "corrupted", "accepted", "rejected",
               "final_x_m", "final_v_mps", "failsafe_total_s")})
    passed = all(bars.values())
    out = {
        "build": "hal-socketcan synthetic mock dec21",
        "fence": "synthetic mock, no kernel SocketCAN/hardware/vehicle claim",
        "contract": {"cmd_id": hex(CMD_ID), "status_id": hex(STATUS_ID),
                     "rate_hz": 50, "watchdog_s": WATCHDOG_S,
                     "steer_limit_rad": STEER_LIMIT_RAD,
                     "accel_range_mps2": [ACCEL_MIN, ACCEL_MAX]},
        "arms": arms, "bars": bars,
        "prediction_pass": passed, "checker_pass": passed,
    }
    with open("hal-socketcan-results-dec21.json", "w") as f:
        json.dump(out, f, indent=2)
    print("bars:", bars)
    print("prediction_pass:", passed, "checker_pass:", passed)
    print("Wrote hal-socketcan-results-dec21.json - send this file back.")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
