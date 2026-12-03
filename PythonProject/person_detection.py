"""Person and posture detection for the cabin camera.

Preferred backend: YOLOv8-pose (package `ultralytics`). It finds every
person, their box and 17 body keypoints, which lets us count passengers
and judge posture (head slumped forward or sideways = possible loss of
consciousness).

Fallback backend (no extra install): OpenCV's built-in face detector,
which can count faces but cannot judge posture.
"""
import time

import cv2
import numpy as np

# COCO keypoint indices used by YOLOv8-pose
NOSE, L_SHOULDER, R_SHOULDER, L_HIP, R_HIP = 0, 5, 6, 11, 12


class Person:
    def __init__(self, box, confidence, keypoints=None):
        self.box = tuple(int(v) for v in box)  # x, y, w, h
        self.confidence = float(confidence)
        self.keypoints = keypoints  # array (17, 3): x, y, conf  or None
        self.posture = "غير معروف"
        self.slumped = False
        self.still_seconds = 0.0

    def to_dict(self):
        return {
            "box": self.box,
            "confidence": round(self.confidence, 2),
            "posture": self.posture,
            "slumped": self.slumped,
            "still_seconds": round(self.still_seconds, 1),
        }


def analyse_posture(kp):
    """Return (posture text, slumped flag) from 17 keypoints."""
    def ok(i):
        return kp[i][2] > 0.4

    if not (ok(NOSE) and ok(L_SHOULDER) and ok(R_SHOULDER)):
        return "الرأس غير ظاهر", False

    ls, rs, nose = kp[L_SHOULDER], kp[R_SHOULDER], kp[NOSE]
    shoulder_w = max(abs(ls[0] - rs[0]), 1.0)
    shoulder_y = (ls[1] + rs[1]) / 2
    mid_x = (ls[0] + rs[0]) / 2

    head_drop = (nose[1] - shoulder_y) / shoulder_w   # >0: nose below shoulders
    head_side = abs(nose[0] - mid_x) / shoulder_w     # sideways tilt
    shoulder_tilt = abs(ls[1] - rs[1]) / shoulder_w   # body leaning over

    if head_drop > -0.15:
        return "الرأس متدلٍ للأمام", True
    if head_side > 0.6 or shoulder_tilt > 0.5:
        return "الجسم مائل بشدة", True
    return "جلسة طبيعية", False


class PersonDetector:
    def __init__(self, prefer_yolo=True):
        self.backend = "opencv-face"
        self.model = None
        if prefer_yolo:
            try:
                from ultralytics import YOLO
                # downloads yolov8n-pose.pt (~6 MB) on first run
                self.model = YOLO("yolov8n-pose.pt")
                self.backend = "yolov8-pose"
            except Exception as e:  # package missing or no internet
                print(f"[person_detection] YOLO unavailable ({e}); using face detector")
        if self.model is None:
            path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            self.face = cv2.CascadeClassifier(path)

        self._prev_kp = []
        self._still_since = {}

    def detect(self, frame):
        if self.model is not None:
            people = self._detect_yolo(frame)
        else:
            people = self._detect_faces(frame)
        self._track_stillness(people)
        return people

    def _detect_yolo(self, frame):
        res = self.model(frame, verbose=False, conf=0.4)[0]
        people = []
        if res.boxes is None:
            return people
        boxes = res.boxes.xyxy.cpu().numpy()
        confs = res.boxes.conf.cpu().numpy()
        kps = res.keypoints.data.cpu().numpy() if res.keypoints is not None else None
        for i, (x1, y1, x2, y2) in enumerate(boxes):
            kp = kps[i] if kps is not None else None
            p = Person((x1, y1, x2 - x1, y2 - y1), confs[i], kp)
            if kp is not None:
                p.posture, p.slumped = analyse_posture(kp)
            people.append(p)
        return people

    def _detect_faces(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face.detectMultiScale(gray, 1.1, 5, minSize=(60, 60))
        people = []
        h, w = frame.shape[:2]
        for (x, y, fw, fh) in faces:
            # extend the face box down to cover the upper body
            bx, by = max(0, x - fw // 2), y
            bw, bh = min(w - bx, fw * 2), min(h - by, fh * 3)
            p = Person((bx, by, bw, bh), 0.6)
            p.posture = "وجه ظاهر"
            people.append(p)
        return people

    def _track_stillness(self, people):
        """Seconds each person has barely moved (matched by order)."""
        now = time.time()
        centers = []
        for i, p in enumerate(people):
            x, y, w, h = p.box
            c = np.array([x + w / 2, y + h / 2])
            centers.append(c)
            moved = True
            if i < len(self._prev_kp):
                moved = np.linalg.norm(c - self._prev_kp[i]) > max(w, h) * 0.03
            if moved or i not in self._still_since:
                self._still_since[i] = now
            p.still_seconds = now - self._still_since[i]
        self._prev_kp = centers
