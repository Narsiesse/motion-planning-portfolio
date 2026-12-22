"""Pure contract + consumer logic. No ROS imports: desk-testable.

Interface contract (the doorway a real vehicle would fill with drivers;
here synthetic publishers fill it, simulation only):
  /raw/lidar   sensor_msgs/LaserScan   10 Hz  frame lidar_link
  /raw/camera  sensor_msgs/Image       10 Hz  frame camera_link
  /raw/gnss    sensor_msgs/NavSatFix   10 Hz  frame gnss_link
  /raw/imu     sensor_msgs/Imu         10 Hz  frame imu_link
Fault injector republishes on /interface/<name>, same types.
Consumer publishes /interface/cmd_vel (geometry_msgs/Twist) and
/interface/state (std_msgs/String). QoS: sensor-data profile
(best-effort, keep-last small queue): timeliness over completeness.
"""
import threading

TOPICS = ("lidar", "camera", "gnss", "imu")
RATE_HZ = 10.0
STALE_AGE_S = 0.5        # message older than this on arrival = stale, reject
FRESH_TIMEOUT_S = 0.5    # no fresh message for this long = watchdog stop
GRACE_S = 2.0            # startup grace before watchdog can fire
DRIVE_SPEED = 1.0
ARMS = ("nominal", "drop_burst", "delay", "stale_stamp")
FAULT_WINDOW = (5.0, 9.0)   # seconds into each arm, one variable per arm
DELAY_S = 0.8
STALE_SHIFT_S = 2.0
ARM_DURATION_S = 14.0


class ConsumerLogic:
    """Reject stale, stop on watchdog, recover on fresh. Pure, clock injected."""

    def __init__(self, t0):
        self.t0 = t0
        self.last_fresh = {}          # topic -> arrival time of last fresh msg
        self.state = "STOP"
        self.transitions = []         # {t, from, to, reason}
        self.stale_rejected = 0
        self.stale_used = 0           # must stay 0; checker recounts
        self.fresh_accepted = 0
        self.watchdog_fires = 0
        self.trace = []  # per-message rows checker recounts
        self._lock = threading.Lock()

    def _set(self, t, state, reason):
        if state != self.state:
            self.transitions.append(
                {"t": round(t - self.t0, 3), "from": self.state,
                 "to": state, "reason": reason})
            if state == "STOP" and reason == "watchdog":
                self.watchdog_fires += 1
            self.state = state

    def on_message(self, topic, stamp_s, now_s):
        age = now_s - stamp_s
        with self._lock:
            if age > STALE_AGE_S or age < -0.5:
                self.stale_rejected += 1
                self.trace.append({"topic": topic, "age": round(age, 3),
                                   "accepted": False})
                return False
            self.last_fresh[topic] = now_s
            self.fresh_accepted += 1
            self.trace.append({"topic": topic, "age": round(age, 3),
                               "accepted": True})
            return True

    def tick(self, now_s):
      with self._lock:
        rel = now_s - self.t0
        all_fresh = all(
            topic in self.last_fresh
            and now_s - self.last_fresh[topic] <= FRESH_TIMEOUT_S
            for topic in TOPICS)
        if all_fresh:
            self._set(now_s, "DRIVE", "all_topics_fresh")
        elif rel > GRACE_S:
            self._set(now_s, "STOP", "watchdog")
        return self.state

    def summary(self):
        return {
            "final_state": self.state,
            "transitions": self.transitions,
            "stale_rejected": self.stale_rejected,
            "stale_used": self.stale_used,
            "fresh_accepted": self.fresh_accepted,
            "watchdog_fires": self.watchdog_fires,
            "trace": self.trace,
        }


def fault_action(arm, rel_t):
    """What the injector does to a message at arm-relative time rel_t."""
    lo, hi = FAULT_WINDOW
    if arm == "nominal" or not (lo <= rel_t < hi):
        return "pass"
    if arm == "drop_burst":
        return "drop"
    if arm == "delay":
        return "delay"
    if arm == "stale_stamp":
        return "stale"
    raise ValueError(arm)
