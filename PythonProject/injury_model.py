"""Wrapper around the trained MobileNetV2 injury model.

Fixes from the original main.py:
- class order comes from model/class_indices.json (written by the training
  script) instead of a hard-coded list that did not match Keras's
  alphabetical order;
- frames are converted from OpenCV's BGR to RGB, the order used in training;
- a video is summarised by averaging class probabilities, not class numbers.
"""
import json
import os

import cv2
import numpy as np

from config import CLASS_INDEX_PATH, DEFAULT_CLASSES, MODEL_PATH


def load_classes(path=CLASS_INDEX_PATH):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            idx = json.load(f)  # {"high": 0, "low": 1, "medium": 2}
        return [name.upper() for name, _ in sorted(idx.items(), key=lambda kv: kv[1])]
    return list(DEFAULT_CLASSES)


class InjuryModel:
    def __init__(self, path=MODEL_PATH):
        self.classes = load_classes()
        self.model = None
        self.error = None
        try:
            from tensorflow.keras.models import load_model
            self.model = load_model(path, compile=False)
        except Exception as e:
            self.error = str(e)
            print(f"[injury_model] model not loaded: {e}")

    @property
    def ready(self):
        return self.model is not None

    def _prep(self, frame_bgr):
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        img = cv2.resize(rgb, (224, 224)).astype("float32") / 255.0
        return np.expand_dims(img, 0)

    def probabilities(self, frame_bgr):
        if not self.ready or frame_bgr is None:
            return None
        pred = self.model.predict(self._prep(frame_bgr), verbose=0)[0]
        return {c: float(p) for c, p in zip(self.classes, pred)}

    def classify(self, frame_bgr):
        probs = self.probabilities(frame_bgr)
        if probs is None:
            return "UNKNOWN", 0.0
        best = max(probs, key=probs.get)
        return best, round(probs[best], 3)

    def classify_video(self, path, every_n=5):
        cap = cv2.VideoCapture(path)
        total, n, i = None, 0, 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if i % every_n == 0:
                p = self.probabilities(frame)
                if p is None:
                    break
                vec = np.array([p[c] for c in self.classes])
                total = vec if total is None else total + vec
                n += 1
            i += 1
        cap.release()
        if not n:
            return "UNKNOWN", 0.0
        avg = total / n
        k = int(np.argmax(avg))
        return self.classes[k], round(float(avg[k]), 3)
