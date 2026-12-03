"""Lost / stolen vehicle tracking.

Normal mode: remembers the last known position and watches a safe zone
(geofence). Lost mode (after the owner reports the car lost or stolen):
every fix is written to a track log so the full route can be shared with
the police, and an alert is raised whenever the car moves.
"""
import json
import os
from datetime import datetime

from config import HOME_LOCATION, SAFE_ZONE_RADIUS_M
from gps_tracker import haversine_m


class VehicleTracker:
    def __init__(self, log_path=None, home=HOME_LOCATION,
                 safe_radius_m=SAFE_ZONE_RADIUS_M):
        self.log_path = log_path
        self.home = home
        self.safe_radius_m = safe_radius_m
        self.lost_mode = False
        self.lost_since = None
        self.last_fix = None
        self.track = []
        self.alerts = []
        self._was_inside = None

    def report_lost(self):
        self.lost_mode = True
        self.lost_since = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.track = []
        self._alert("تم تفعيل وضع المركبة المفقودة وبدأ تسجيل المسار")

    def mark_found(self):
        self.lost_mode = False
        self._alert("تم إيقاف وضع المركبة المفقودة")

    def distance_from_home_m(self, fix):
        return haversine_m(self.home[0], self.home[1], fix.lat, fix.lon)

    def update(self, fix):
        self.last_fix = fix
        inside = self.distance_from_home_m(fix) <= self.safe_radius_m

        if self._was_inside is True and not inside:
            self._alert("المركبة خرجت من نطاق الأمان")
        elif self._was_inside is False and inside:
            self._alert("المركبة عادت إلى نطاق الأمان")
        self._was_inside = inside

        if self.lost_mode:
            point = fix.to_dict()
            self.track.append(point)
            if fix.speed_kmh > 3 and len(self.track) % 10 == 1:
                self._alert(f"المركبة المفقودة تتحرك: {fix.road} بسرعة {fix.speed_kmh} كم/س")
            if self.log_path:
                os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
                with open(self.log_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(point, ensure_ascii=False) + "\n")

    def summary(self):
        fix = self.last_fix
        if fix is None:
            return {"lost_mode": self.lost_mode, "location": "غير معروف"}
        return {
            "lost_mode": self.lost_mode,
            "lost_since": self.lost_since,
            "location": f"{fix.lat:.5f}, {fix.lon:.5f}",
            "road": fix.road,
            "maps_link": f"https://maps.google.com/?q={fix.lat},{fix.lon}",
            "inside_safe_zone": bool(self._was_inside),
            "distance_from_home_m": round(self.distance_from_home_m(fix)),
            "track_points": len(self.track),
        }

    def _alert(self, text):
        stamp = datetime.now().strftime("%H:%M:%S")
        self.alerts.append(f"[{stamp}] {text}")
        self.alerts = self.alerts[-50:]
