"""Shared paths and settings for the Smart Chip project.

All paths are relative to this folder, so the project runs on any machine.
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR, "model", "injury_model.h5")
CLASS_INDEX_PATH = os.path.join(BASE_DIR, "model", "class_indices.json")
VEHICLE_DATA_PATH = os.path.join(BASE_DIR, "vehicle_data.json")
TRAINING_DIR = os.path.join(BASE_DIR, "training_data")
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

VIOLATIONS_LOG = os.path.join(DATA_DIR, "speed_violations.csv")
TRACK_LOG = os.path.join(DATA_DIR, "tracking_log.jsonl")
DIAGNOSTICS_LOG = os.path.join(DATA_DIR, "diagnostics_log.jsonl")

# Keras flow_from_directory sorts class folders alphabetically:
# high -> 0, low -> 1, medium -> 2. Used only when class_indices.json is missing.
DEFAULT_CLASSES = ["HIGH", "LOW", "MEDIUM"]

# Run the AI model on every Nth camera frame (the model is slow on a CPU).
MODEL_EVERY_N_FRAMES = 10

# Speed tolerance before a violation is recorded (km/h above the limit).
SPEED_TOLERANCE_KMH = 5

# Safe zone (geofence) around home, used by lost-vehicle tracking.
HOME_LOCATION = (24.8235, 46.6400)  # Riyadh, example only
SAFE_ZONE_RADIUS_M = 500


def ensure_dirs():
    for d in (DATA_DIR, REPORTS_DIR):
        os.makedirs(d, exist_ok=True)
