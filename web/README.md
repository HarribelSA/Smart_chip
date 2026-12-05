# يَقِظ · YAQIZ web versions

Everything here runs in the browser; vehicle, OBD and insurance data are **simulated** until the chip is connected to a real vehicle.

| Folder | What it is |
|---|---|
| `site/` | Live chip page: cabin camera AI (MediaPipe pose, blood detection), crash scenarios, emergency response, map, OBD, speeding. `#phone` opens the phone app, `#ops` the live operations board, both sharing the same live data. |
| `phone-app/` | Driver phone app (vehicle, safety, insurance, account), Arabic/English. |
| `dashboard/` | Company/insurer analytics dashboard: page source (runs inside the hosted dashboard, it uses its `dash` API) and its **sample** CSV data (generated, not real customers). |

## Run the site with a live camera

Browsers only allow the camera on `localhost` or HTTPS, and the AI files must be served with the right types:

- **Windows:** double-click `site/START-YAQIZ.bat` (uses PowerShell, nothing to install).
- **Mac/Linux:** `python3 site/server.py` (or double-click `start-mac.command`).

Then open http://localhost:8000/index.html and press «تشغيل الكاميرا».

Live link between pages (site → phone → operations board) uses the hosted version's shared store; run locally, each page works on its own with simulated data.

## Promo video

`../video/yaqiz-promo.mp4` (46 s, 1080p). Source in `../video/source/` (HTML animation rendered frame by frame with Playwright, then ffmpeg).
