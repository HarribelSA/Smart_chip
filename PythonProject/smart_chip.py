"""The Smart Chip engine: connects every module and keeps the live state.

One background thread reads the camera and sensors, runs the analysis and
stores the latest results. The web dashboard (web_app.py) only reads that
state, so the analysis never waits for the browser.
"""
import json
import os
import threading
import time
from datetime import datetime

import cv2
import numpy as np

import config
from blood_detection import find_blood
from crash_detection import CrashDetector
from diagnostics import SimulatedOBD, diagnose
from gps_tracker import SimulatedGPS
from injury_logic import AR, overall_level, person_risk
from injury_model import InjuryModel
from person_detection import PersonDetector
from speed_violations import SpeedMonitor, speed_limit_for
from vehicle_tracking import VehicleTracker

COLORS = {"LOW": (138, 163, 31), "MEDIUM": (43, 164, 240), "HIGH": (58, 85, 224)}  # BGR


def load_vehicle_data(path=config.VEHICLE_DATA_PATH):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"owner": {}, "vehicle": {}}


class SmartChip:
    def __init__(self, camera_source=None, gps=None, obd=None, use_yolo=True):
        config.ensure_dirs()
        self.vehicle = load_vehicle_data()
        src = camera_source if camera_source is not None else os.environ.get("CAMERA_SOURCE", "0")
        self.camera_source = int(src) if str(src).isdigit() else src

        self.gps = gps or SimulatedGPS()
        self.obd = obd or SimulatedOBD()
        self.speed = SpeedMonitor(config.VIOLATIONS_LOG)
        self.tracker = VehicleTracker(config.TRACK_LOG)
        self.crash = CrashDetector()
        self.people = PersonDetector(prefer_yolo=use_yolo)
        self.model = InjuryModel()

        self.lock = threading.Lock()
        self.jpeg = None
        self.state = {}
        self.frame_no = 0
        self.model_result = ("UNKNOWN", 0.0)
        self.diagnosis = diagnose([], {})
        self._last_gps = 0.0
        self._last_obd = 0.0
        self._running = False
        self.cap = None

    # ---- lifecycle -------------------------------------------------
    def start(self):
        if self._running:
            return
        self._running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self):
        self._running = False
        if self.cap is not None:
            self.cap.release()

    def _open_camera(self):
        self.cap = cv2.VideoCapture(self.camera_source)
        return self.cap.isOpened()

    def _read_frame(self):
        if self.cap is None or not self.cap.isOpened():
            if not self._open_camera():
                return None
        ok, frame = self.cap.read()
        if not ok and isinstance(self.camera_source, str):  # loop a video file
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ok, frame = self.cap.read()
        return frame if ok else None

    def _loop(self):
        while self._running:
            frame = self._read_frame()
            try:
                self.step(frame)
            except Exception as e:  # keep the chip alive whatever happens
                print(f"[smart_chip] step failed: {e}")
            time.sleep(0.03)

    # ---- one analysis step -----------------------------------------
    def step(self, frame, now=None):
        now = now or time.time()
        self.frame_no += 1

        if now - self._last_gps >= 1.0:
            self._last_gps = now
            fix = self.gps.read()
            if fix:
                self.speed.update(fix)
                self.tracker.update(fix)
                self.crash.update(speed_kmh=fix.speed_kmh, now=now)
        fix = self.tracker.last_fix

        if now - self._last_obd >= 5.0:
            self._last_obd = now
            spd = fix.speed_kmh if fix else 0
            self.diagnosis = diagnose(self.obd.read_dtcs(), self.obd.read_sensors(spd))

        people_out = []
        if frame is not None:
            frame = cv2.resize(frame, (640, 480))
            self.crash.update(frame=frame, now=now)
            people = self.people.detect(frame)
            crash_active = self.crash.crash is not None
            for p in people:
                score, blobs = find_blood(frame, [p.box])
                level, reasons = person_risk(score, p.slumped, p.still_seconds, crash_active)
                d = p.to_dict()
                d.update(blood_score=score, blood_boxes=blobs, level=level,
                         level_ar=AR[level], reasons=reasons)
                people_out.append(d)
            if self.frame_no % config.MODEL_EVERY_N_FRAMES == 0 and self.model.ready:
                self.model_result = self.model.classify(frame)
            self._draw(frame, people_out)
            ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
            if ok:
                with self.lock:
                    self.jpeg = buf.tobytes()

        self._build_state(fix, people_out, frame is not None, now)

    def _draw(self, frame, people):
        for i, p in enumerate(people):
            x, y, w, h = p["box"]
            color = COLORS[p["level"]]
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            cv2.putText(frame, f"P{i + 1} {p['level']}", (x + 4, max(18, y - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            for (bx, by, bw, bh) in p["blood_boxes"]:
                cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (58, 85, 224), 1)
        if self.crash.crash:
            cv2.putText(frame, "CRASH DETECTED", (10, 470),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (58, 85, 224), 2)

    def _build_state(self, fix, people, camera_ok, now):
        crash = self.crash.crash
        model_level, model_conf = self.model_result
        level = overall_level([p["level"] for p in people],
                              model_level if model_conf >= 0.6 else None, crash)
        dg = self.diagnosis
        state = {
            "time": datetime.fromtimestamp(now).strftime("%Y-%m-%d %H:%M:%S"),
            "camera": {"connected": camera_ok, "source": str(self.camera_source),
                       "person_backend": self.people.backend},
            "risk_level": level,
            "risk_level_ar": AR.get(level, "غير معروف"),
            "passengers": people,
            "passenger_count": len(people),
            "model": {"ready": self.model.ready, "level": model_level,
                      "confidence": model_conf, "classes": self.model.classes,
                      "error": self.model.error},
            "crash": crash,
            "crash_signals": {"decel_g": round(self.crash.last_decel_g, 2),
                              "camera_shock": round(self.crash.last_shock, 2)},
            "gps": fix.to_dict() if fix else None,
            "speed": {
                "current": fix.speed_kmh if fix else 0,
                "limit": speed_limit_for(fix.road) if fix else None,
                "speeding": self.speed.active is not None,
                "violations": [v.to_row() for v in self.speed.history[-20:]][::-1],
                "count": len(self.speed.history),
            },
            "tracking": {**self.tracker.summary(), "alerts": self.tracker.alerts[-10:][::-1],
                         "track": self.tracker.track[-200:]},
            "diagnostics": {
                "health_score": dg.health_score,
                "systems": dg.system_status,
                "readings": dg.readings,
                "faults": [f.__dict__ for f in dg.faults],
            },
            "vehicle": self.vehicle,
        }
        with self.lock:
            self.state = state

    # ---- actions ---------------------------------------------------
    def snapshot(self):
        with self.lock:
            return dict(self.state)

    def frame_jpeg(self):
        with self.lock:
            return self.jpeg

    def write_report(self):
        s = self.snapshot()
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base = os.path.join(config.REPORTS_DIR, f"accident_report_{stamp}")
        slim = {k: v for k, v in s.items() if k != "tracking"}
        slim["tracking"] = {k: v for k, v in s.get("tracking", {}).items() if k != "track"}
        with open(base + ".json", "w", encoding="utf-8") as f:
            json.dump(slim, f, ensure_ascii=False, indent=2)
        with open(base + ".txt", "w", encoding="utf-8") as f:
            f.write(format_report(s))
        return base + ".json", base + ".txt"


def format_report(s):
    v, o = s.get("vehicle", {}).get("vehicle", {}), s.get("vehicle", {}).get("owner", {})
    gps = s.get("gps") or {}
    crash = s.get("crash") or {}
    lines = [
        "===== تقرير يَقِظ الطبي =====",
        f"الوقت: {s.get('time')}",
        f"مستوى الخطورة: {s.get('risk_level_ar')} ({s.get('risk_level')})",
        "",
        "--- الحادث ---",
        f"السبب: {crash.get('reason', 'لا يوجد حادث')}",
        f"السرعة قبل الحادث: {crash.get('speed_before_kmh', '-')} كم/س",
        f"قوة الصدمة: {crash.get('g_force', '-')} G",
        "",
        "--- الموقع ---",
        f"الإحداثيات: {gps.get('lat', '-')}, {gps.get('lon', '-')}",
        f"الطريق: {gps.get('road', '-')}",
        f"الرابط: https://maps.google.com/?q={gps.get('lat')},{gps.get('lon')}" if gps else "الرابط: -",
        "",
        f"--- الركاب ({s.get('passenger_count', 0)}) ---",
    ]
    for i, p in enumerate(s.get("passengers", []), 1):
        lines.append(f"راكب {i}: {p['level_ar']} · {p['posture']} · {'، '.join(p['reasons'])}")
    m = s.get("model", {})
    lines += ["", f"نموذج الذكاء الاصطناعي: {m.get('level')} بثقة {m.get('confidence')}", "",
              "--- حالة المركبة ---",
              f"مؤشر الصحة: {s.get('diagnostics', {}).get('health_score')}/100"]
    for f in s.get("diagnostics", {}).get("faults", []):
        lines.append(f"- [{f['severity']}] {f['code']} {f['description']}")
    lines += ["", "--- المالك والمركبة ---",
              f"الاسم: {o.get('name', '-')} · الجوال: {o.get('phone', '-')}",
              f"المركبة: {v.get('type', '-')} · اللوحة: {v.get('plate', '-')}",
              f"التأمين: {v.get('insurance', '-')}", "=" * 30]
    return "\n".join(lines) + "\n"
