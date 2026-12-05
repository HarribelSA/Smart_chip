<div align="center">

# YAQIZ · يَقِظ

### An eye that never sleeps on the road · عينٌ لا تنام على الطريق

A smart in-car chip that detects a crash, reads the condition of everyone inside with an AI camera, and calls **911** with the location on its own. Every day it also warns on speeding, tracks a stolen car and explains car faults.

**[🌐 Official website](https://harribelsa.github.io/Smart_chip/yaqiz/)** · **[▶️ Live demo](https://harribelsa.github.io/Smart_chip/site/)** · **[📱 Driver app](https://harribelsa.github.io/Smart_chip/app/)** · **[📊 Company dashboard](https://harribelsa.github.io/Smart_chip/dashboard/)** · **[🚨 Operations room](https://harribelsa.github.io/Smart_chip/site/#ops)**

[العربية ⬇](#-بالعربي)

</div>

---

## Links

| What | Link | What you will find |
|---|---|---|
| **Official website** | https://harribelsa.github.io/Smart_chip/yaqiz/ | About us, vision and mission, features, the chip, plans, business, FAQ, sign-in |
| QR landing page | https://harribelsa.github.io/Smart_chip/ | The page the poster's QR code opens: promo video and buttons to everything below |
| Live demo | https://harribelsa.github.io/Smart_chip/site/ | AI cabin camera in the browser, 5 crash scenarios, injured-person and vehicle reports |
| Driver app | https://harribelsa.github.io/Smart_chip/app/ | Car health, trips, safety score, insurance, SOS |
| Company dashboard | https://harribelsa.github.io/Smart_chip/dashboard/ | Incidents, claims and violations for companies and insurers (sample data) |
| Operations room | https://harribelsa.github.io/Smart_chip/site/#ops | Live log of incidents sent by the chip |

All pages work in **English and Arabic** (button at the top) and on phones.

### Official website pages

| Page | Link |
|---|---|
| Home | [yaqiz/](https://harribelsa.github.io/Smart_chip/yaqiz/) |
| About us (vision, mission, values) | [yaqiz/about/](https://harribelsa.github.io/Smart_chip/yaqiz/about/) |
| Features + crash simulation | [yaqiz/features/](https://harribelsa.github.io/Smart_chip/yaqiz/features/) |
| The chip (parts, editions, made to order) | [yaqiz/chip/](https://harribelsa.github.io/Smart_chip/yaqiz/chip/) |
| Plans (individuals and companies) | [yaqiz/plans/](https://harribelsa.github.io/Smart_chip/yaqiz/plans/) |
| Business | [yaqiz/business/](https://harribelsa.github.io/Smart_chip/yaqiz/business/) |
| FAQ and waiting list | [yaqiz/faq/](https://harribelsa.github.io/Smart_chip/yaqiz/faq/) |
| Sign in / create account | [yaqiz/account/](https://harribelsa.github.io/Smart_chip/yaqiz/account/) |

---

## The problem

- **4,448** road deaths in Saudi Arabia in 2025, close to 12 every day (up from 4,113 in 2024).
- **24,290** people injured and **17,805** serious crashes in 2025, 37.5% of them outside cities.
- **16.7 million** registered vehicles.

*Source: General Authority for Statistics (GASTAT), Land Transport Statistics 2025.*

After a crash the first minutes decide the outcome, and often the driver cannot call for help. YAQIZ does it for them.

---

## What YAQIZ does

| Feature | How |
|---|---|
| **Crash detection** | Accelerometer + gyroscope tell a real impact or rollover apart from a speed bump |
| **Injury assessment by camera** | Cabin AI counts passengers and reads movement, consciousness and signs of bleeding, then sorts each person by urgency |
| **Automatic 911 call** | If the driver does not answer "Are you OK?", it calls 911 and sends location, number of people and severity |
| **Speeding alerts** | Instant alert to the driver and a documented log for families and companies |
| **Stolen car tracking** | Live location, geofence, alert when the car moves without you |
| **Fault diagnosis** | Reads OBD-II codes from the car computer and explains them in plain Arabic |

## How it works

```
 1. Impact        A force above the normal limit opens an incident file
 2. Camera        Passengers, movement, consciousness, possible bleeding
 3. "Are you OK?" Voice prompt; the driver can cancel with one tap
 4. Call 911      Exact location and severity go to the ambulance
 5. Notify        Family, insurer and company on the app and dashboard
```

Four layers: **sensors** (motion, camera, GPS, OBD) → **AI on the chip** (works without internet) → **cloud** over 4G (only when a crash happens) → **response** (911, family, insurer, company).

**Privacy first:** images are analysed inside the device and are only sent when a crash happens. With no coverage, the chip stores the incident and sends it when the network returns.

---

## The chip

| Part | Component |
|---|---|
| AI processor | Rockchip RV1106 (Luckfox Pico Max) |
| 4G module | Quectel EG915 |
| OBD-II reader | STN1110 |
| Connectivity SIM | 1NCE IoT SIM, 10 years |
| Motion sensor | Accelerometer + gyroscope |
| Location | GPS |
| Cabin camera | Watches the passengers, not the road |

It plugs into the car's **OBD port** in minutes.

**Made to order:** every YAQIZ device is assembled, set up for the customer's car and tested after the order is confirmed. There is no ready stock.

## Plans (proposed prices, SAR)

| | Price |
|---|---|
| YAQIZ device | **499** one-time per car |
| Family plan (individuals) | **30** per month |
| Companies plan | **120** per vehicle per month |
| Insurance partners | by negotiation |

Prices are proposals based on tracking services Saudi customers already pay for, and will be tested with the first customers. No payment is taken on the website yet.

---

## Repository structure

```
main branch
├── README.md
└── PythonProject/          Original desktop prototype (Python)
    ├── main.py             Tkinter dashboard: load an image or video, classify injury level, write a report
    ├── motion_detection.py Movement / stillness check with OpenCV
    ├── blood_detection.py  Red-pixel based blood check with OpenCV
    ├── injury_logic.py     Combines motion + blood into a decision
    ├── rain_model.py       Trains the MobileNetV2 injury model
    ├── model/injury_model.h5
    ├── training_data/      Training images (low / medium / high)
    └── vidos/              Sample videos

gh-pages branch             Everything that is live on GitHub Pages
├── index.html              QR landing page (promo video + buttons)
├── yaqiz/                  Official website (multi-page) and account pages
├── site/                   Live demo: MediaPipe pose + face models in the browser
├── app/                    Driver app
├── dashboard/              Company dashboard (sample CSV data)
└── shared/                 Language switch and live incident link between pages
```

### Run the Python prototype

```bash
cd PythonProject
pip install opencv-python tensorflow pillow numpy
python main.py
```

`main.py` reads `vehicle_data.json` from an absolute path; change it to `vehicle_data.json` if you run it on another computer.

### Run the website locally

```bash
git checkout gh-pages
python -m http.server 8000
# open http://localhost:8000/
```

The live demo's camera needs `http://localhost` or `https`.

---

## Status: what is real and what is simulated

| Real today | Simulated for the demo |
|---|---|
| Person and pose detection in the browser (MediaPipe) | Vehicle sensors, GPS route and OBD data |
| Eye closure, stillness and breathing estimates from the camera | Smartwatch vitals and medical file |
| Blood-colour detection per body area | Insurance claim and damage estimate |
| Injury classifier (MobileNetV2) in the Python prototype | Company dashboard data (sample customers) |
| Website, app and dashboard interfaces | Sign-in: saved only in the browser, no server yet |

## Roadmap

1. **Prototype** ✅ working today
2. **Integrated device**: from prototype to one finished chip
3. **Pilot on 500 vehicles** with a company partner, measuring real accuracy and false alarms
4. **Launch** for families, companies and insurers

---

## Credits

| Role | Name |
|---|---|
| Idea | **Razan Rashid Al-Rashidi** · رزان راشد الرشيدي |
| Development | **Rana Rashid Al-Rashidi** · رنا راشد الرشيدي |

---

## 🇸🇦 بالعربي

**يَقِظ** شريحة ذكية للسيارة: تكشف الحادث، وتقرأ حالة كل من في السيارة بالكاميرا والذكاء الاصطناعي، وتتصل بالإسعاف **911** مع الموقع تلقائياً. وكل يوم تنبّه على السرعة، وتتبع السيارة لو انسرقت، وتشرح الأعطال قبل ما تصير حادث.

### الروابط

- **الموقع الرسمي:** https://harribelsa.github.io/Smart_chip/yaqiz/
- صفحة الكيو آر: https://harribelsa.github.io/Smart_chip/
- العرض المباشر: https://harribelsa.github.io/Smart_chip/site/
- تطبيق السائق: https://harribelsa.github.io/Smart_chip/app/
- داشبورد الشركات: https://harribelsa.github.io/Smart_chip/dashboard/
- غرفة العمليات: https://harribelsa.github.io/Smart_chip/site/#ops

### رؤيتنا
طرق ما يُترك فيها أحد وحيداً بعد الحادث: كل سيارة في المملكة معها عين لا تنام.

### رسالتنا
نقصّر الوقت بين الحادث والمساعدة، ببناء شريحة عربية أولاً وبسعر في المتناول، تكشف وتفهم وتطلب المساعدة بنفسها، مع احترام خصوصية كل من في السيارة.

### كيف تعمل
1. **الصدمة:** قوة تتجاوز الحد المعتاد تُرصد ويُفتح ملف الحادث.
2. **قراءة الكاميرا:** عدد الركاب، الحركة، الوعي، احتمال النزيف.
3. **«هل أنت بخير؟»:** تنبيه صوتي، ويقدر السائق يلغي البلاغ بلمسة.
4. **الاتصال بـ 911:** الموقع الدقيق ومستوى الخطورة يوصلون للإسعاف.
5. **إشعار الجميع:** الأسرة وشركة التأمين والشركة على التطبيق ولوحة التحكم.

الصور تُحلَّل داخل الجهاز ولا تُرسل إلا عند الحادث، وبدون تغطية يخزّن الحادث ويرسله أول ما ترجع الشبكة.

### الشريحة
معالج ذكاء اصطناعي (RV1106)، وحدة اتصال 4G، قارئ OBD-II، شريحة اتصال لعشر سنوات، حساس حركة، GPS، وكاميرا للمقصورة. تُركّب في منفذ OBD خلال دقائق.

**تُصنع حسب الطلب:** كل جهاز يُجمَّع ويُضبط على سيارة العميل ويُختبر بعد تأكيد الطلب، وما فيه مخزون جاهز.

### الأسعار (مقترحة، بالريال)
- الجهاز: **499** مرة واحدة لكل سيارة
- اشتراك الأسرة: **30** شهرياً
- اشتراك الشركات: **120** لكل مركبة شهرياً
- شركات التأمين: بالتفاوض

### الحالة
النموذج الأولي يعمل اليوم. بيانات المركبة والتأمين والداشبورد في العرض محاكاة، والتسجيل في الموقع تجريبي ومحفوظ في المتصفح فقط. الخطوة القادمة: جهاز متكامل وتجربة على 500 مركبة.

### الفريق
- **الفكرة:** رزان راشد الرشيدي
- **التطوير:** رنا راشد الرشيدي

---

<div align="center">

**YAQIZ · يَقِظ** · In an emergency always call **911**

</div>
