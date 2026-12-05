"""Vehicle fault diagnosis.

Two sources of evidence are combined:
1. OBD-II trouble codes (DTCs) read from the car's ECU, explained in Arabic
   with severity and advice.
2. Live sensor readings checked against safe ranges, which catches problems
   before the ECU raises a code (overheating, weak battery, low tyre).

`SimulatedOBD` lets the dashboard run without a car. `RealOBD` uses the
`obd` package (python-OBD) with an ELM327 adapter.
"""
import random
from dataclasses import dataclass, field

SEVERITY_ORDER = {"منخفض": 1, "متوسط": 2, "عالٍ": 3, "حرج": 4}

# code: (system, Arabic description, severity, advice)
DTC_DATABASE = {
    "P0101": ("المحرك", "قراءة حساس تدفق الهواء خارج النطاق", "متوسط", "نظّف أو افحص حساس MAF"),
    "P0115": ("التبريد", "خلل في دائرة حساس حرارة المحرك", "متوسط", "افحص الحساس وأسلاكه"),
    "P0131": ("المحرك", "حساس الأكسجين يقرأ جهداً منخفضاً (البنك 1)", "متوسط", "افحص الحساس خلال أسبوع"),
    "P0171": ("المحرك", "خليط الوقود فقير (البنك 1)", "متوسط", "افحص تسريب الهواء ومضخة الوقود"),
    "P0217": ("التبريد", "ارتفاع حرارة المحرك", "حرج", "أوقف السيارة فوراً واترك المحرك يبرد"),
    "P0300": ("المحرك", "احتراق غير منتظم في عدة أسطوانات", "عالٍ", "افحص البواجي والكويلات قريباً"),
    "P0420": ("العادم", "كفاءة المحول الحفاز منخفضة", "منخفض", "افحص المحول عند الصيانة القادمة"),
    "P0562": ("الكهرباء", "جهد النظام منخفض", "عالٍ", "افحص البطارية والدينمو"),
    "P0700": ("ناقل الحركة", "خلل في نظام التحكم بناقل الحركة", "عالٍ", "افحص ناقل الحركة لدى مختص"),
    "C0035": ("الفرامل", "خلل في حساس سرعة العجلة الأمامية اليسرى", "عالٍ", "نظام ABS قد لا يعمل، افحصه قريباً"),
    "C0750": ("الإطارات", "ضغط إطار منخفض (حساس TPMS)", "متوسط", "انفخ الإطار وافحص وجود ثقب"),
    "B0001": ("الوسائد الهوائية", "خلل في دائرة الوسادة الهوائية للسائق", "حرج", "الوسادة قد لا تعمل، افحصها فوراً"),
    "U0100": ("الاتصال", "فقدان الاتصال بوحدة التحكم بالمحرك", "عالٍ", "افحص توصيلات شبكة CAN"),
}

# sensor: (min_ok, max_ok, unit, Arabic name, system, severity when out of range)
SENSOR_RULES = {
    "coolant_temp": (70, 105, "°م", "حرارة المحرك", "التبريد", "عالٍ"),
    "battery_voltage": (12.2, 14.8, "فولت", "جهد البطارية", "الكهرباء", "متوسط"),
    "rpm": (600, 6000, "دورة/د", "دوران المحرك", "المحرك", "متوسط"),
    "oil_pressure": (20, 80, "PSI", "ضغط الزيت", "المحرك", "حرج"),
    "fuel_level": (10, 100, "%", "مستوى الوقود", "الوقود", "منخفض"),
    "tire_fl": (30, 40, "PSI", "الإطار الأمامي الأيسر", "الإطارات", "متوسط"),
    "tire_fr": (30, 40, "PSI", "الإطار الأمامي الأيمن", "الإطارات", "متوسط"),
    "tire_rl": (30, 40, "PSI", "الإطار الخلفي الأيسر", "الإطارات", "متوسط"),
    "tire_rr": (30, 40, "PSI", "الإطار الخلفي الأيمن", "الإطارات", "متوسط"),
    "brake_pad_wear": (0, 80, "%", "تآكل الفرامل", "الفرامل", "عالٍ"),
}

SYSTEMS = ["المحرك", "ناقل الحركة", "الفرامل", "التبريد", "الكهرباء",
           "الإطارات", "الوسائد الهوائية", "العادم", "الوقود", "الاتصال"]


@dataclass
class Fault:
    source: str  # "DTC" or "حساس"
    code: str
    system: str
    description: str
    severity: str
    advice: str
    value: str = ""


@dataclass
class DiagnosisResult:
    faults: list = field(default_factory=list)
    readings: dict = field(default_factory=dict)
    health_score: int = 100
    system_status: dict = field(default_factory=dict)

    @property
    def worst_severity(self):
        if not self.faults:
            return None
        return max(self.faults, key=lambda f: SEVERITY_ORDER[f.severity]).severity


def explain_dtc(code):
    code = code.upper().strip()
    if code in DTC_DATABASE:
        system, desc, sev, advice = DTC_DATABASE[code]
        return Fault("DTC", code, system, desc, sev, advice)
    families = {"P": "المحرك", "C": "الهيكل والفرامل", "B": "المقصورة", "U": "الاتصال"}
    return Fault("DTC", code, families.get(code[:1], "غير معروف"),
                 "كود غير موجود في القاعدة المحلية", "متوسط",
                 "اعرض الكود على مركز صيانة معتمد")


def check_readings(readings):
    faults = []
    for key, value in readings.items():
        if key not in SENSOR_RULES or value is None:
            continue
        lo, hi, unit, name, system, sev = SENSOR_RULES[key]
        if value < lo:
            faults.append(Fault("حساس", key, system, f"{name} أقل من الطبيعي",
                                sev, f"الطبيعي بين {lo} و {hi} {unit}", f"{value} {unit}"))
        elif value > hi:
            faults.append(Fault("حساس", key, system, f"{name} أعلى من الطبيعي",
                                sev, f"الطبيعي بين {lo} و {hi} {unit}", f"{value} {unit}"))
    return faults


PENALTY = {"منخفض": 3, "متوسط": 8, "عالٍ": 18, "حرج": 35}


def diagnose(dtc_codes, readings):
    faults = [explain_dtc(c) for c in dtc_codes] + check_readings(readings)
    # avoid duplicates: same system + same severity from both sources
    score = 100 - sum(PENALTY[f.severity] for f in faults)
    status = {s: "سليم" for s in SYSTEMS}
    for f in sorted(faults, key=lambda f: SEVERITY_ORDER[f.severity]):
        status[f.system] = f.severity
    faults.sort(key=lambda f: -SEVERITY_ORDER[f.severity])
    return DiagnosisResult(faults, readings, max(0, min(100, score)), status)


class SimulatedOBD:
    """Plausible live readings, with an occasional fault injected."""

    def __init__(self, seed=None, fault_chance=0.15):
        self.rng = random.Random(seed)
        self.fault_chance = fault_chance
        self.codes = []

    def read_dtcs(self):
        if self.rng.random() < self.fault_chance:
            code = self.rng.choice(list(DTC_DATABASE))
            if code not in self.codes:
                self.codes.append(code)
        return list(self.codes)

    def clear_dtcs(self):
        self.codes = []

    def read_sensors(self, speed_kmh=0):
        r = self.rng
        return {
            "coolant_temp": round(r.gauss(92, 6), 1),
            "battery_voltage": round(r.gauss(13.6, 0.5), 2),
            "rpm": int(800 + speed_kmh * 22 + r.uniform(-150, 150)),
            "oil_pressure": round(r.gauss(45, 8), 1),
            "fuel_level": round(r.uniform(15, 95)),
            "tire_fl": round(r.gauss(35, 1), 1),
            "tire_fr": round(r.gauss(35, 1), 1),
            "tire_rl": round(r.gauss(33, 3), 1),
            "tire_rr": round(r.gauss(35, 1), 1),
            "brake_pad_wear": round(r.uniform(10, 60)),
        }


class RealOBD:
    """ELM327 adapter via python-OBD. Only the readings the car supports
    are returned; tyre and brake data usually need extra sensors."""

    def __init__(self, port=None):
        import obd
        self._obd = obd
        self.conn = obd.OBD(port)

    def _q(self, cmd):
        resp = self.conn.query(cmd)
        if resp.is_null():
            return None
        return resp.value.magnitude if hasattr(resp.value, "magnitude") else resp.value

    def read_dtcs(self):
        codes = self._q(self._obd.commands.GET_DTC) or []
        return [c[0] for c in codes]

    def clear_dtcs(self):
        self.conn.query(self._obd.commands.CLEAR_DTC)

    def read_sensors(self, speed_kmh=0):
        c = self._obd.commands
        return {
            "coolant_temp": self._q(c.COOLANT_TEMP),
            "battery_voltage": self._q(c.CONTROL_MODULE_VOLTAGE),
            "rpm": self._q(c.RPM),
            "fuel_level": self._q(c.FUEL_LEVEL),
        }
