"""Yaqiz web dashboard.

Run:  python web_app.py           (camera 0)
      CAMERA_SOURCE=vidos/mid.mp4 python web_app.py   (a video file)
Then open http://localhost:8000
"""
import os
import shutil
import tempfile
import time

import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

import config
from smart_chip import SmartChip

STATIC_DIR = os.path.join(config.BASE_DIR, "static")

app = FastAPI(title="Yaqiz Smart Chip")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
chip = SmartChip(use_yolo=os.environ.get("USE_YOLO", "1") == "1")


@app.on_event("startup")
def _start():
    if os.environ.get("CHIP_AUTOSTART", "1") == "1":
        chip.start()


@app.on_event("shutdown")
def _stop():
    chip.stop()


@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/api/state")
def state():
    return JSONResponse(chip.snapshot())


def _placeholder():
    img = np.full((480, 640, 3), (28, 18, 20), np.uint8)
    cv2.putText(img, "No camera signal", (190, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (43, 164, 240), 2)
    return cv2.imencode(".jpg", img)[1].tobytes()


@app.get("/video")
def video():
    def gen():
        empty = _placeholder()
        while True:
            jpg = chip.frame_jpeg() or empty
            yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg + b"\r\n"
            time.sleep(0.05)
    return StreamingResponse(gen(), media_type="multipart/x-mixed-replace; boundary=frame")


@app.post("/api/lost")
def report_lost():
    chip.tracker.report_lost()
    return {"ok": True}


@app.post("/api/found")
def mark_found():
    chip.tracker.mark_found()
    return {"ok": True}


@app.post("/api/crash/simulate")
def simulate_crash():
    return {"ok": True, "crash": chip.crash.trigger()}


@app.post("/api/crash/reset")
def reset_crash():
    chip.crash.reset()
    return {"ok": True}


@app.post("/api/diagnostics/clear")
def clear_codes():
    chip.obd.clear_dtcs()
    chip._last_obd = 0
    return {"ok": True}


@app.post("/api/report")
def report():
    json_path, txt_path = chip.write_report()
    return {"ok": True, "json": os.path.basename(json_path), "txt": os.path.basename(txt_path)}


@app.get("/reports/{name}")
def get_report(name: str):
    path = os.path.join(config.REPORTS_DIR, os.path.basename(name))
    if not os.path.isfile(path):
        return JSONResponse({"error": "not found"}, status_code=404)
    return FileResponse(path, filename=os.path.basename(path))


@app.post("/api/analyze")
async def analyze(file: UploadFile = File(...)):
    """Analyse an uploaded image or video with the AI model and the
    person/blood detectors."""
    from blood_detection import find_blood
    suffix = os.path.splitext(file.filename or "")[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        path = tmp.name
    try:
        if suffix in (".mp4", ".avi", ".mov", ".mkv"):
            level, conf = chip.model.classify_video(path)
            return {"type": "video", "model_level": level, "confidence": conf}
        frame = cv2.imread(path)
        if frame is None:
            return JSONResponse({"error": "تعذر قراءة الملف"}, status_code=400)
        level, conf = chip.model.classify(frame)
        people = chip.people.detect(frame)
        boxes = [p.box for p in people]
        blood, _ = find_blood(frame, boxes or None)
        return {"type": "image", "model_level": level, "confidence": conf,
                "people": len(people), "blood_score": blood,
                "postures": [p.posture for p in people]}
    finally:
        os.unlink(path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
