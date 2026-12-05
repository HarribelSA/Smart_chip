"""Final injury level for each person, combining every signal.

Inputs per person: blood score (0..1), posture (slumped or not), seconds
without movement, and the MobileNetV2 model's opinion of the whole frame.
A crash raises the weight of everything (a still person after a crash is
far more worrying than a still person at a red light).
"""

LEVELS = ["LOW", "MEDIUM", "HIGH"]
AR = {"LOW": "منخفض", "MEDIUM": "متوسط", "HIGH": "عالٍ"}


def person_risk(blood_score, slumped, still_seconds, crash_active):
    points = 0
    reasons = []
    if blood_score >= 0.5:
        points += 3
        reasons.append("نزيف محتمل على الجسم")
    elif blood_score >= 0.2:
        points += 1
        reasons.append("بقع حمراء على الجسم")
    if slumped:
        points += 2
        reasons.append("وضعية الرأس أو الجسم غير طبيعية")
    if still_seconds >= (5 if crash_active else 20):
        points += 2
        reasons.append(f"لا حركة منذ {int(still_seconds)} ثانية")
    if crash_active:
        points += 1

    level = "HIGH" if points >= 4 else "MEDIUM" if points >= 2 else "LOW"
    if not reasons:
        reasons.append("الشخص واعٍ ويتحرك")
    return level, reasons


def overall_level(person_levels, model_level=None, crash=None):
    """Worst of the people, the AI model and the crash severity."""
    candidates = list(person_levels)
    if model_level in LEVELS:
        candidates.append(model_level)
    if crash:
        candidates.append(crash["severity"])
    if not candidates:
        return "UNKNOWN"
    return max(candidates, key=LEVELS.index)


def injury_decision(frame, motion_detected):
    """Kept for the old desktop app: blood + motion on the whole frame."""
    from blood_detection import find_blood
    score, _ = find_blood(frame)
    if score >= 0.5:
        return "HIGH", "Bleeding or open wounds detected"
    if not motion_detected:
        return "MEDIUM", "No movement detected (possible unconsciousness)"
    return "LOW", "Driver is conscious and moving"
