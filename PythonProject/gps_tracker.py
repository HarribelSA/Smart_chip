"""GPS position source and helpers.

`SimulatedGPS` drives a car along a fixed route in Riyadh so the dashboard
works without hardware. `SerialGPS` reads NMEA sentences from a real GPS
module (for example a NEO-6M on a Raspberry Pi) when `pyserial` and
`pynmea2` are installed.
"""
import math
import random
import time
from dataclasses import dataclass, asdict

EARTH_RADIUS_M = 6371000


@dataclass
class GPSFix:
    lat: float
    lon: float
    speed_kmh: float
    heading: float
    timestamp: float
    road: str = ""

    def to_dict(self):
        return asdict(self)


def haversine_m(lat1, lon1, lat2, lon2):
    """Distance in metres between two coordinates."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(a))


def bearing_deg(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    x = math.sin(dl) * math.cos(p2)
    y = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


# Example route: (lat, lon, road name, typical speed km/h)
DEFAULT_ROUTE = [
    (24.8235, 46.6400, "حي الياسمين", 40),
    (24.8150, 46.6520, "طريق الملك سلمان", 105),
    (24.7900, 46.6610, "طريق الملك فهد", 125),
    (24.7600, 46.6700, "طريق الملك فهد", 135),
    (24.7350, 46.6750, "شارع التحلية", 70),
    (24.7200, 46.6800, "الدائري الشمالي", 128),
]


class SimulatedGPS:
    """Moves along a route, with realistic speed noise."""

    def __init__(self, route=None, step_s=1.0, seed=None):
        self.route = route or DEFAULT_ROUTE
        self.step_s = step_s
        self.rng = random.Random(seed)
        self.segment = 0
        self.progress = 0.0  # 0..1 along the current segment
        self.speed_kmh = self.route[0][3]

    def read(self):
        lat1, lon1, road, target = self.route[self.segment]
        lat2, lon2, _, _ = self.route[(self.segment + 1) % len(self.route)]

        # ease toward the road's typical speed, plus noise
        self.speed_kmh += (target - self.speed_kmh) * 0.2 + self.rng.uniform(-4, 6)
        self.speed_kmh = max(0.0, self.speed_kmh)

        seg_len = max(haversine_m(lat1, lon1, lat2, lon2), 1.0)
        self.progress += (self.speed_kmh / 3.6) * self.step_s / seg_len
        while self.progress >= 1.0:
            self.progress -= 1.0
            self.segment = (self.segment + 1) % len(self.route)
            lat1, lon1, road, target = self.route[self.segment]
            lat2, lon2, _, _ = self.route[(self.segment + 1) % len(self.route)]

        lat = lat1 + (lat2 - lat1) * self.progress
        lon = lon1 + (lon2 - lon1) * self.progress
        return GPSFix(
            lat=round(lat, 6),
            lon=round(lon, 6),
            speed_kmh=round(self.speed_kmh, 1),
            heading=round(bearing_deg(lat1, lon1, lat2, lon2), 1),
            timestamp=time.time(),
            road=road,
        )


class SerialGPS:
    """Real GPS module over serial (NMEA). Optional dependency."""

    def __init__(self, port="/dev/ttyAMA0", baud=9600):
        import serial  # pyserial
        import pynmea2
        self._nmea = pynmea2
        self._ser = serial.Serial(port, baud, timeout=1)
        self._last = None

    def read(self):
        for _ in range(20):
            line = self._ser.readline().decode("ascii", errors="ignore").strip()
            if not line.startswith(("$GPRMC", "$GNRMC")):
                continue
            try:
                msg = self._nmea.parse(line)
            except self._nmea.ParseError:
                continue
            if msg.status != "A":
                continue
            self._last = GPSFix(
                lat=msg.latitude,
                lon=msg.longitude,
                speed_kmh=round(float(msg.spd_over_grnd or 0) * 1.852, 1),
                heading=float(msg.true_course or 0),
                timestamp=time.time(),
            )
            break
        return self._last
