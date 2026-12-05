"""Blood detection.

The old version counted every red pixel in the whole frame, so a red shirt
or a red seat raised a "bleeding" alarm. This version:
- looks only inside the regions where a person was detected (when given),
- uses a stricter colour range for blood (dark, saturated red),
- ignores tiny specks and needs a real blob (minimum area),
- returns the blob boxes so the dashboard can draw them.

Colour alone can never prove an injury: the result is a probability hint
that the injury logic combines with posture, movement and the AI model.
"""
import cv2
import numpy as np

# Blood is a deep, saturated red; bright orange-red objects are excluded.
LOWER_RED1 = np.array([0, 120, 40])
UPPER_RED1 = np.array([8, 255, 200])
LOWER_RED2 = np.array([168, 120, 40])
UPPER_RED2 = np.array([180, 255, 200])

MIN_BLOB_FRACTION = 0.004  # blob must cover 0.4% of the searched area


def blood_mask(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, LOWER_RED1, UPPER_RED1) | cv2.inRange(hsv, LOWER_RED2, UPPER_RED2)
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    return mask


def find_blood(frame, regions=None):
    """Return (score 0..1, list of boxes (x, y, w, h)).

    regions: optional list of person boxes (x, y, w, h). When given, only
    those areas are searched.
    """
    h, w = frame.shape[:2]
    if not regions:
        regions = [(0, 0, w, h)]

    boxes = []
    best = 0.0
    for (rx, ry, rw, rh) in regions:
        rx, ry = max(0, int(rx)), max(0, int(ry))
        rw, rh = int(min(rw, w - rx)), int(min(rh, h - ry))
        if rw <= 0 or rh <= 0:
            continue
        roi = frame[ry:ry + rh, rx:rx + rw]
        mask = blood_mask(roi)
        area = rw * rh
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        blob_total = 0
        for c in contours:
            a = cv2.contourArea(c)
            if a < area * MIN_BLOB_FRACTION:
                continue
            blob_total += a
            x, y, bw, bh = cv2.boundingRect(c)
            boxes.append((rx + x, ry + y, bw, bh))
        # 8% of a person's box covered in blood-red -> score 1.0
        best = max(best, min(1.0, (blob_total / area) / 0.08))
    return round(best, 2), boxes


def detect_blood(frame, pixel_threshold=None, regions=None):
    """Backwards compatible yes/no answer."""
    score, _ = find_blood(frame, regions)
    return score >= 0.5
