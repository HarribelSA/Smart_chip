import os
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blood_detection import find_blood  # noqa: E402
from crash_detection import CrashDetector, estimate_impact_g, severity_from_g  # noqa: E402
from diagnostics import SimulatedOBD, check_readings, diagnose, explain_dtc  # noqa: E402
from gps_tracker import GPSFix, SimulatedGPS, haversine_m  # noqa: E402
from injury_logic import overall_level, person_risk  # noqa: E402
from injury_model import load_classes  # noqa: E402
from person_detection import analyse_posture  # noqa: E402
from speed_violations import SpeedMonitor  # noqa: E402
from vehicle_tracking import VehicleTracker  # noqa: E402


def fix(speed, road="طريق الملك فهد", t=0.0, lat=24.8235, lon=46.64):
    return GPSFix(lat, lon, speed, 0.0, 1_700_000_000 + t, road)


class GPSTests(unittest.TestCase):
    def test_haversine_one_degree_latitude(self):
        self.assertAlmostEqual(haversine_m(0, 0, 1, 0), 111195, delta=50)

    def test_simulated_gps_moves(self):
        gps = SimulatedGPS(seed=1)
        a, b = gps.read(), None
        for _ in range(30):
            b = gps.read()
        self.assertNotEqual((a.lat, a.lon), (b.lat, b.lon))
        self.assertGreaterEqual(b.speed_kmh, 0)


class SpeedTests(unittest.TestCase):
    def test_one_continuous_overspeed_is_one_violation(self):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "v.csv")
            m = SpeedMonitor(log, tolerance=5)
            for i, s in enumerate([110, 130, 150, 140, 100]):  # limit 120
                closed = m.update(fix(s, t=i))
            self.assertIsNotNone(closed)
            self.assertEqual(len(m.history), 1)
            self.assertEqual(m.history[0].peak_kmh, 150)
            self.assertEqual(m.history[0].excess_kmh, 30)
            self.assertTrue(os.path.exists(log))

    def test_within_tolerance_is_not_a_violation(self):
        m = SpeedMonitor(None, tolerance=5)
        for i, s in enumerate([124, 125, 90]):
            m.update(fix(s, t=i))
        self.assertEqual(m.history, [])


class TrackingTests(unittest.TestCase):
    def test_lost_mode_records_track_and_geofence_alert(self):
        with tempfile.TemporaryDirectory() as d:
            t = VehicleTracker(os.path.join(d, "t.jsonl"), home=(24.8235, 46.64), safe_radius_m=500)
            t.update(fix(0))
            t.report_lost()
            t.update(fix(60, lat=24.80))  # ~2.6 km away
            s = t.summary()
            self.assertTrue(s["lost_mode"])
            self.assertEqual(s["track_points"], 1)
            self.assertFalse(s["inside_safe_zone"])
            self.assertTrue(any("خرجت" in a for a in t.alerts))


class DiagnosticsTests(unittest.TestCase):
    def test_known_code_explained(self):
        f = explain_dtc("p0217")
        self.assertEqual(f.severity, "حرج")
        self.assertEqual(f.system, "التبريد")

    def test_unknown_code_still_reported(self):
        self.assertEqual(explain_dtc("P9999").system, "المحرك")

    def test_sensor_out_of_range(self):
        faults = check_readings({"coolant_temp": 118, "tire_rl": 26, "battery_voltage": 13.5})
        self.assertEqual({f.code for f in faults}, {"coolant_temp", "tire_rl"})

    def test_health_score_drops_with_faults(self):
        ok = diagnose([], {"coolant_temp": 90})
        bad = diagnose(["P0217"], {"coolant_temp": 118})
        self.assertEqual(ok.health_score, 100)
        self.assertLess(bad.health_score, 60)
        self.assertEqual(bad.system_status["التبريد"], "حرج")

    def test_simulator_shape(self):
        r = SimulatedOBD(seed=3).read_sensors(80)
        self.assertIn("coolant_temp", r)


class CrashTests(unittest.TestCase):
    def test_impact_g_and_severity(self):
        self.assertEqual(severity_from_g(estimate_impact_g(180)), "HIGH")
        self.assertEqual(estimate_impact_g(0), 0.0)

    def test_accelerometer_crash(self):
        c = CrashDetector()
        c.update(speed_kmh=100, now=1)
        self.assertIsNotNone(c.update(accel_g=8, now=2))

    def test_hard_brake_alone_is_not_crash(self):
        c = CrashDetector()
        c.update(speed_kmh=100, now=1)
        c.update(speed_kmh=60, now=2)  # ~1.1 G
        self.assertIsNone(c.crash)

    def test_decel_plus_camera_shock_is_crash(self):
        c = CrashDetector()
        dark = np.zeros((120, 160, 3), np.uint8)
        bright = np.full((120, 160, 3), 255, np.uint8)
        c.update(frame=dark, speed_kmh=110, now=1)
        c.update(frame=bright, speed_kmh=5, now=2)
        self.assertIsNotNone(c.crash)
        self.assertEqual(c.crash["speed_before_kmh"], 110)


class VisionLogicTests(unittest.TestCase):
    def test_blood_only_inside_person_box(self):
        frame = np.full((200, 200, 3), 200, np.uint8)
        frame[20:60, 20:60] = (20, 20, 150)  # dark red patch (BGR), outside the person
        self.assertEqual(find_blood(frame, [(100, 100, 100, 100)])[0], 0.0)
        frame[120:160, 120:160] = (20, 20, 150)  # inside
        self.assertGreater(find_blood(frame, [(100, 100, 100, 100)])[0], 0.5)

    def test_bright_orange_is_not_blood(self):
        frame = np.zeros((100, 100, 3), np.uint8)
        frame[:] = (0, 140, 255)  # orange
        self.assertEqual(find_blood(frame)[0], 0.0)

    def test_posture(self):
        kp = np.zeros((17, 3))
        kp[:, 2] = 1
        kp[5] = (100, 200, 1)
        kp[6] = (200, 200, 1)
        kp[0] = (150, 120, 1)  # head well above shoulders
        self.assertFalse(analyse_posture(kp)[1])
        kp[0] = (150, 210, 1)  # head dropped below shoulder line
        self.assertTrue(analyse_posture(kp)[1])

    def test_risk_combination(self):
        self.assertEqual(person_risk(0.8, True, 0, False)[0], "HIGH")
        self.assertEqual(person_risk(0.0, False, 30, True)[0], "MEDIUM")
        self.assertEqual(person_risk(0.0, False, 0, False)[0], "LOW")
        self.assertEqual(overall_level(["LOW"], "MEDIUM", {"severity": "HIGH"}), "HIGH")

    def test_class_order_matches_keras(self):
        self.assertEqual(load_classes(), ["HIGH", "LOW", "MEDIUM"])


if __name__ == "__main__":
    unittest.main()
