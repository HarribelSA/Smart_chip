"""Speeding detection.

Each GPS fix is compared with the speed limit of the road the car is on.
A violation is opened when the car goes over (limit + tolerance) and closed
when it drops back; one continuous overspeed counts as one violation and
keeps its peak speed.
"""
import csv
import os
from dataclasses import dataclass, asdict
from datetime import datetime

from config import SPEED_TOLERANCE_KMH

# Speed limits (km/h) by road name. Unknown roads use DEFAULT_LIMIT.
ROAD_LIMITS = {
    "حي الياسمين": 50,
    "شارع التحلية": 60,
    "طريق الملك سلمان": 100,
    "طريق الملك فهد": 120,
    "الدائري الشمالي": 120,
}
DEFAULT_LIMIT = 80


def speed_limit_for(road):
    return ROAD_LIMITS.get(road, DEFAULT_LIMIT)


def classify_excess(excess_kmh):
    """Rough severity bands for how far over the limit the car went."""
    if excess_kmh <= 10:
        return "بسيطة"
    if excess_kmh <= 30:
        return "متوسطة"
    return "جسيمة"


@dataclass
class Violation:
    road: str
    limit_kmh: int
    peak_kmh: float
    lat: float
    lon: float
    started: str
    ended: str = ""

    @property
    def excess_kmh(self):
        return round(self.peak_kmh - self.limit_kmh, 1)

    @property
    def severity(self):
        return classify_excess(self.excess_kmh)

    def to_row(self):
        row = asdict(self)
        row["excess_kmh"] = self.excess_kmh
        row["severity"] = self.severity
        return row


class SpeedMonitor:
    FIELDS = ["started", "ended", "road", "limit_kmh", "peak_kmh",
              "excess_kmh", "severity", "lat", "lon"]

    def __init__(self, log_path=None, tolerance=SPEED_TOLERANCE_KMH):
        self.log_path = log_path
        self.tolerance = tolerance
        self.active = None
        self.history = []

    def update(self, fix):
        """Feed one GPS fix. Returns the Violation that just closed, if any."""
        limit = speed_limit_for(fix.road)
        now = datetime.fromtimestamp(fix.timestamp).strftime("%Y-%m-%d %H:%M:%S")
        over = fix.speed_kmh > limit + self.tolerance

        if over:
            if self.active is None:
                self.active = Violation(fix.road, limit, fix.speed_kmh,
                                        fix.lat, fix.lon, now)
            elif fix.speed_kmh > self.active.peak_kmh:
                self.active.peak_kmh = fix.speed_kmh
            return None

        if self.active is not None:
            closed = self.active
            closed.ended = now
            self.active = None
            self.history.append(closed)
            self._log(closed)
            return closed
        return None

    def status(self, fix):
        limit = speed_limit_for(fix.road)
        return {
            "limit": limit,
            "speeding": self.active is not None,
            "count": len(self.history) + (1 if self.active else 0),
        }

    def _log(self, v):
        if not self.log_path:
            return
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        new = not os.path.exists(self.log_path)
        with open(self.log_path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=self.FIELDS)
            if new:
                w.writeheader()
            w.writerow(v.to_row())
