// Yaqiz dashboard: polls /api/state every second and renders everything.
const $ = (id) => document.getElementById(id);
const AR_LEVEL = { LOW: "منخفض", MEDIUM: "متوسط", HIGH: "عالٍ", UNKNOWN: "غير معروف" };
const READING_NAMES = {
  coolant_temp: "حرارة المحرك °م", battery_voltage: "البطارية (فولت)", rpm: "دوران المحرك",
  oil_pressure: "ضغط الزيت PSI", fuel_level: "الوقود %", tire_fl: "إطار أمامي أيسر",
  tire_fr: "إطار أمامي أيمن", tire_rl: "إطار خلفي أيسر", tire_rr: "إطار خلفي أيمن",
  brake_pad_wear: "تآكل الفرامل %",
};

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined && text !== null) e.textContent = text;
  return e;
}
function fill(node, children) { node.replaceChildren(...children); }

// ---- map ---------------------------------------------------------
let map, carMarker, trackLine, centered = false;
function initMap() {
  if (typeof L === "undefined") { $("map").textContent = "تعذر تحميل الخريطة"; return; }
  map = L.map("map", { zoomControl: true }).setView([24.77, 46.66], 12);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19, attribution: "© OpenStreetMap",
  }).addTo(map);
  carMarker = L.circleMarker([24.77, 46.66], { radius: 9, color: "#14121C", weight: 3, fillColor: "#F0A42B", fillOpacity: 1 }).addTo(map);
  trackLine = L.polyline([], { color: "#F0A42B", weight: 3, dashArray: "4 6" }).addTo(map);
}

// ---- render ------------------------------------------------------
function render(s) {
  if (!s || !s.time) return;
  $("clock").textContent = "آخر تحديث " + s.time;

  // camera
  $("cam-status").textContent = s.camera.connected ? "متصلة" : "غير متصلة";
  $("cam-backend").textContent = "كشف الأشخاص: " + s.camera.person_backend;

  // KPIs
  const risk = s.risk_level || "UNKNOWN";
  $("kpi-risk").className = "card kpi " + risk;
  $("risk").textContent = AR_LEVEL[risk];
  $("risk-en").textContent = risk;
  $("speed-now").textContent = Math.round(s.speed.current);
  $("speed-limit").textContent = s.speed.limit ? `الحد ${s.speed.limit} كم/س` + (s.speed.speeding ? " · تجاوز!" : "") : "";
  $("speed-limit").className = "small " + (s.speed.speeding ? "sev-حرج" : "muted");
  $("pcount").textContent = s.passenger_count;
  $("model-line").textContent = s.model.ready
    ? `النموذج: ${AR_LEVEL[s.model.level] || s.model.level} (${Math.round(s.model.confidence * 100)}%)`
    : "النموذج غير محمّل";
  $("health-score").textContent = s.diagnostics.health_score;
  $("vcount").textContent = s.speed.count;

  // crash
  const c = s.crash;
  $("crash-card").classList.toggle("on", !!c);
  if (c) {
    fill($("crash-body"), [
      el("div", "sev-" + c.severity, `حادث ${AR_LEVEL[c.severity]} · ${c.time}`),
      el("div", "small", `السبب: ${c.reason}`),
      el("div", "small", `السرعة قبل الحادث ${c.speed_before_kmh} كم/س · قوة الصدمة ${c.g_force} G`),
    ]);
  } else {
    $("crash-body").textContent = "لا يوجد حادث. الشريحة تراقب التباطؤ المفاجئ واهتزاز الكاميرا.";
  }
  $("decel").textContent = s.crash_signals.decel_g;
  $("shock").textContent = Math.round(s.crash_signals.camera_shock * 100);

  // passengers
  if (s.passengers.length) {
    fill($("people"), s.passengers.map((p, i) => {
      const it = el("div", "item");
      const head = el("div", "head");
      head.append(el("b", null, `راكب ${i + 1}`), el("span", "sev-" + p.level, p.level_ar));
      it.append(head,
        el("span", "small muted", `الوضعية: ${p.posture} · دون حركة ${Math.round(p.still_seconds)} ث · احتمال الدم ${Math.round(p.blood_score * 100)}%`),
        el("span", "small", p.reasons.join("، ")));
      return it;
    }));
  } else {
    fill($("people"), [el("p", "muted", "لا يوجد أشخاص أمام الكاميرا.")]);
  }

  // GPS + tracking
  const g = s.gps, t = s.tracking;
  if (g && map) {
    carMarker.setLatLng([g.lat, g.lon]);
    if (!centered) { map.setView([g.lat, g.lon], 13); centered = true; }
    trackLine.setLatLngs((t.track || []).map((p) => [p.lat, p.lon]));
  }
  $("road").textContent = g ? g.road : "";
  $("coords").textContent = t.location || "-";
  $("zone").textContent = t.distance_from_home_m !== undefined
    ? (t.inside_safe_zone ? "داخل النطاق" : `خارج النطاق · ${t.distance_from_home_m} م`) : "-";
  $("tpoints").textContent = t.track_points || 0;
  if (t.maps_link) $("maplink").href = t.maps_link;
  $("lost-pill").textContent = t.lost_mode ? "مفقودة · التتبع مفعّل" : "وضع طبيعي";
  $("lost-pill").className = "pill" + (t.lost_mode ? " warn" : "");
  fill($("alerts"), (t.alerts || []).map((a) => el("li", null, a)));

  // violations
  const vs = s.speed.violations;
  if (vs.length) {
    fill($("vbody"), vs.map((v) => {
      const tr = el("tr");
      [v.started.slice(11), v.road, v.limit_kmh, v.peak_kmh, "+" + v.excess_kmh, v.severity]
        .forEach((x, i) => tr.append(el("td", i === 3 ? "saffron" : null, x)));
      return tr;
    }));
  }

  // diagnostics
  const d = s.diagnostics;
  fill($("systems"), Object.entries(d.systems).map(([name, st]) => {
    const box = el("div", "sys");
    box.append(el("span", null, name), el("span", "small sev-" + st, st));
    return box;
  }));
  fill($("readings"), Object.entries(d.readings).filter(([, v]) => v !== null).map(([k, v]) => {
    const row = el("div");
    row.append(el("span", "muted", READING_NAMES[k] || k), el("b", null, v));
    return row;
  }));
  if (d.faults.length) {
    fill($("faults"), d.faults.map((f) => {
      const it = el("div", "item");
      const head = el("div", "head");
      head.append(el("b", null, f.description), el("span", "small sev-" + f.severity, f.severity));
      it.append(head,
        el("span", "small muted", `${f.source} · ${f.code} · ${f.system}${f.value ? " · " + f.value : ""}`),
        el("span", "small", f.advice));
      return it;
    }));
  } else {
    fill($("faults"), [el("p", "muted", "لا توجد أعطال.")]);
  }

  // vehicle + owner
  const veh = (s.vehicle && s.vehicle.vehicle) || {}, own = (s.vehicle && s.vehicle.owner) || {};
  const dl = (obj, names) => Object.entries(names).flatMap(([k, label]) => [el("dt", null, label), el("dd", null, obj[k] || "-")]);
  fill($("vinfo"), dl(veh, { type: "النوع", plate: "اللوحة", registration: "الاستمارة", insurance: "التأمين" }));
  fill($("oinfo"), dl(own, { name: "الاسم", id: "الهوية", phone: "الجوال" }));
}

async function poll() {
  try {
    const r = await fetch("/api/state");
    render(await r.json());
    $("live-pill").textContent = "مباشر";
  } catch (e) {
    $("live-pill").textContent = "انقطع الاتصال";
  }
}

async function post(url) {
  const r = await fetch(url, { method: "POST" });
  return r.json();
}

$("btn-crash").onclick = () => post("/api/crash/simulate").then(poll);
$("btn-reset").onclick = () => post("/api/crash/reset").then(poll);
$("btn-lost").onclick = () => post("/api/lost").then(poll);
$("btn-found").onclick = () => post("/api/found").then(poll);
$("btn-clear").onclick = () => post("/api/diagnostics/clear").then(poll);
$("btn-report").onclick = async () => {
  const r = await post("/api/report");
  if (r.ok) window.open("/reports/" + encodeURIComponent(r.txt), "_blank");
};
$("upload").onsubmit = async (e) => {
  e.preventDefault();
  $("analyze-out").textContent = "جارٍ التحليل...";
  const r = await fetch("/api/analyze", { method: "POST", body: new FormData(e.target) });
  const j = await r.json();
  if (j.error) { $("analyze-out").textContent = j.error; return; }
  let txt = `النموذج: ${AR_LEVEL[j.model_level] || j.model_level} (${Math.round(j.confidence * 100)}%)`;
  if (j.type === "image") txt += ` · أشخاص: ${j.people} · احتمال الدم ${Math.round(j.blood_score * 100)}%`;
  $("analyze-out").textContent = txt;
};

initMap();
poll();
setInterval(poll, 1000);
