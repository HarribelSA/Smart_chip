"""Accident detection.

Signals, strongest first:
1. Accelerometer G-force (when an IMU such as an MPU-6050 is connected).
2. Sudden deceleration computed from consecutive GPS speeds.
3. Camera shock: the whole cabin image changes violently in one frame.

A crash is declared when the G-force passes CRASH_G, or when a hard
deceleration and a camera shock happen within a couple of seconds.
"""
import time
from collections import deque

import cv2
import numpy as np

G = 9.81
CRASH_G = 4.0          # sustained >4 G is far beyond hard braking (~1 G)
HARD_DECEL_G = 1.2     # emergency braking is about 0.8-1.0 G
SHOCK_THRESHOLD = 0.35  # fraction of pixels that changed strongly in one frame
WINDOW_S = 2.5


def severity_from_g(g_force):
    if g_force < 10:
        return "LOW"
    if g_force < 25:
        return "MEDIUM"
    return "HIGH"


def estimate_impact_g(speed_kmh):
    """Rough peak G if the car stops from this speed (stop time depends on speed)."""
    if speed_kmh <= 0:
        return 0.0
    speed_ms = speed_kmh / 3.6
    stop_time = 0.15 if speed_kmh <= 60 else 0.10 if speed_kmh <= 130 else 0.07
    return round(speed_ms / (stop_time * G), 1)


class CameraShock:
    def __init__(self, size=(160, 120)):
        self.size = size
        self.prev = None

    def update(self, frame):
        small = cv2.cvtColor(cv2.resize(frame, self.size), cv2.COLOR_BGR2GRAY)
        small = cv2.GaussianBlur(small, (5, 5), 0)
        if self.prev is None:
            self.prev = small
            return 0.0
        diff = cv2.absdiff(small, self.prev)
        self.prev = small
        return float(np.count_nonzero(diff > 40)) / diff.size


class CrashDetector:
    def __init__(self):
        self.shock = CameraShock()
        self.speeds = deque(maxlen=20)  # (t, speed_kmh)
        self.events = deque(maxlen=20)  # (t, kind)
        self.crash = None
        self.last_decel_g = 0.0
        self.last_shock = 0.0

    def reset(self):
        self.crash = None
        self.events.clear()

    def update(self, frame=None, speed_kmh=None, accel_g=None, now=None):
        now = now or time.time()

        if frame is not None:
            self.last_shock = self.shock.update(frame)
            if self.last_shock > SHOCK_THRESHOLD:
                self.events.append((now, "shock"))

        if speed_kmh is not None:
            if self.speeds:
                t0, s0 = self.speeds[-1]
                dt = max(now - t0, 1e-3)
                self.last_decel_g = max(0.0, (s0 - speed_kmh) / 3.6 / dt / G)
                if self.last_decel_g > HARD_DECEL_G:
                    self.events.append((now, "decel"))
            self.speeds.append((now, speed_kmh))

        while self.events and now - self.events[0][0] > WINDOW_S:
            self.events.popleft()
        kinds = {k for _, k in self.events}

        if self.crash is None:
            if accel_g is not None and accel_g > CRASH_G:
                self._declare(now, accel_g, "حساس التسارع")
            elif {"shock", "decel"} <= kinds:
                self._declare(now, None, "توقف مفاجئ مع اهتزاز الكاميرا")
        return self.crash

    def trigger(self, reason="محاكاة يدوية"):
        """Manual / simulated crash (used by the dashboard demo button)."""
        self._declare(time.time(), None, reason)
        return self.crash

    def _declare(self, now, accel_g, reason):
        speed_before = max((s for t, s in self.speeds if now - t < 5), default=0)
        g = accel_g if accel_g is not None else estimate_impact_g(speed_before)
        self.crash = {
            "time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now)),
            "reason": reason,
            "speed_before_kmh": round(speed_before, 1),
            "g_force": round(g, 1),
            "severity": severity_from_g(g),
        }
