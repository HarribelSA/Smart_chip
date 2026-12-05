# Smart Accident Detection AI Chip

## AI-Powered Vehicle Emergency Response & Passenger Monitoring System

---

# Overview

Smart Accident Detection AI Chip is an advanced intelligent safety platform designed to enhance vehicle emergency response using Artificial Intelligence, IoT, smart sensors, and real-time computer vision analysis.

The system integrates directly with:

* Vehicle seatbelts
* Airbag systems
* Dash cameras
* Vehicle sensors
* Smart emergency modules

It automatically analyzes accidents, passenger conditions, vehicle damage, and emergency severity in real time.

The platform is designed to support future smart transportation systems aligned with Saudi Vision 2030.

---

# Quick Start

```bash
cd PythonProject
pip install -r requirements.txt

# Web dashboard (recommended) -> open http://localhost:8000
python web_app.py

# Use a video file instead of the webcam
CAMERA_SOURCE=vidos/mid.mp4 python web_app.py

# Desktop (Tkinter) version
python main.py

# Tests
python -m pytest tests
```

On first run YOLOv8-pose (~6 MB) is downloaded automatically. Without it
(`USE_YOLO=0`) the camera falls back to OpenCV face detection.

## What is implemented in the code

| Module | What it does |
| ------ | ------------ |
| `web_app.py` + `static/` | Web dashboard: live camera stream, map, every reading, actions |
| `smart_chip.py` | Engine that connects all modules in a background thread |
| `person_detection.py` | Finds each person (YOLOv8-pose) and judges posture (slumped head / leaning body) and stillness |
| `blood_detection.py` | Dark-red blob detection **inside each person's box only** |
| `injury_model.py` | MobileNetV2 injury model, correct class order, BGR to RGB |
| `injury_logic.py` | Combines blood, posture, stillness, model and crash into one level per person |
| `crash_detection.py` | Crash from accelerometer G, or sudden deceleration + camera shock |
| `speed_violations.py` | Speed limit per road, violations logged to `data/speed_violations.csv` |
| `vehicle_tracking.py` | Lost/stolen mode: route log, safe-zone (geofence) alerts, Google Maps link |
| `diagnostics.py` | OBD-II trouble codes explained in Arabic + live sensor range checks + health score |
| `gps_tracker.py` | Simulated GPS route, or a real NMEA GPS module over serial |

GPS and OBD-II data are **simulated** until real hardware is connected
(`SerialGPS` and `RealOBD` are ready for a GPS module and an ELM327 adapter).
Blood detection is a colour-based hint, not a medical diagnosis; a dedicated
model trained on real injury images is needed for clinical accuracy.

---

# Key Features

## Real-Time Accident Analysis

The AI system can:

* Detect vehicle collisions
* Analyze crash severity
* Detect vehicle rollover
* Detect heavy impact
* Monitor passenger movement
* Analyze driver condition
* Detect unconscious passengers
* Detect blood/injuries
* Estimate emergency level

---

# Smart Vehicle Integration

The AI chip is connected directly to:

* Seatbelt system
* Vehicle ECU
* Airbag sensors
* Vehicle CAN Bus
* Dash cameras
* Vehicle telemetry systems

The system reacts instantly when:

* Airbags deploy
* Seatbelts lock
* Sudden impact occurs
* Rollover is detected
* Passenger movement stops

---

# AI Computer Vision System

The dash camera streams live video to the AI engine.

The AI analyzes:

* Passenger positions
* Driver behavior
* Injury estimation
* Blood detection
* Unconsciousness
* Passenger count
* Cabin conditions

The AI uses:

* YOLOv8 Object Detection
* Pose Estimation
* Deep Learning Models
* OpenCV Vision Processing
* MediaPipe Tracking
* TensorFlow / PyTorch

---

# Smart Emergency Response

When a severe accident occurs:

1. AI analyzes the accident
2. Passenger conditions are estimated
3. GPS coordinates are collected
4. Emergency level is calculated
5. Ambulance alert is triggered
6. Real-time medical report is generated

---

# Dashboard Features

The platform includes a futuristic smart dashboard featuring:

* Live accident monitoring
* Passenger status
* Injury indicators
* Vehicle health monitoring
* Airbag deployment alerts
* GPS live tracking
* Emergency notifications
* AI analytics panels
* Live dashcam feed

---

# Hardware Components

## AI Processing Unit

* NVIDIA Jetson Nano / Xavier
* Raspberry Pi 5
* Intel NUC (optional)

## Sensors

* Accelerometer
* Gyroscope
* Pressure sensors
* Seat occupancy sensors
* Seatbelt tension sensors
* Airbag trigger sensors
* Vibration sensors
* Heart-rate sensors (optional)

## Cameras

* Front dash camera
* Cabin monitoring camera
* Rear camera (optional)

## Connectivity

* GPS Module
* 4G/5G Module
* WiFi / Bluetooth
* CAN Bus Interface

---

# AI Technologies Used

| Technology   | Purpose                      |
| ------------ | ---------------------------- |
| YOLOv8       | Passenger & injury detection |
| OpenCV       | Real-time video processing   |
| TensorFlow   | AI model training            |
| PyTorch      | Deep learning inference      |
| MediaPipe    | Human pose tracking          |
| FastAPI      | Backend APIs                 |
| React.js     | Smart dashboard              |
| Tailwind CSS | Modern UI styling            |
| WebSocket    | Real-time updates            |

---

# Emergency Detection Logic

The system evaluates:

* Vehicle speed before collision
* Impact force
* Airbag activation
* Passenger movement
* Cabin damage
* Driver responsiveness
* Blood/injury probability

Then calculates:

* Accident severity score
* Passenger injury risk
* Required emergency response level

---

# GPS & Smart Mapping

Integrated with Google Maps API to display:

* Live vehicle location
* Accident coordinates
* Ambulance route
* Emergency ETA
* Smart traffic routing

---

# AI Generated Medical Report

The system automatically creates:

* Passenger count
* Driver condition
* Injury estimations
* Airbag status
* Vehicle damage assessment
* Emergency priority level
* GPS coordinates
* Timestamp

Export formats:

* PDF
* JSON
* CSV

---

# Future Enhancements

* Hospital integration
* Traffic authority integration
* AI voice emergency assistant
* Biometric health monitoring
* Cloud AI analytics
* Smart city integration

---

# Vision

This project aims to revolutionize road safety by combining:

* Artificial Intelligence
* Smart sensors
* Real-time emergency systems
* Intelligent transportation technologies

The goal is to reduce emergency response time, improve accident analysis accuracy, and save lives using advanced AI technologies.

---

# License

This project is intended for research, innovation, and smart transportation development purposes.
