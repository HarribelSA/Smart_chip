// Arabic -> English for the dashboard and ops board. English is the default; the choice is shared site-wide (localStorage "yaqiz-lang").
(function () {
  var D = {
    "داشبورد يَقِظ": "YAQIZ Dashboard", "غرفة عمليات يَقِظ": "YAQIZ Operations Room",
    "لوحة يَقِظ للعمليات والتأمين": "YAQIZ operations and insurance dashboard",
    "في آخر 90 يوماً رصدت شرائح يَقِظ": "In the last 90 days, YAQIZ chips detected", "حادثاً، منها": "incidents, of which",
    "عالية الخطورة، ووصل الإسعاف بمتوسط": "were high severity. Ambulances arrived in an average of", "دقيقة من لحظة الرصد.": "minutes from detection.",
    "بيانات تجريبية مولّدة للعرض، وليست عملاء حقيقيين": "Generated sample data for the demo, not real customers",
    "غرفة العمليات المباشرة": "Live operations room", "المركبات المشتركة": "Subscribed vehicles", "الشرائح المتصلة:": "Chips online:",
    "حوادث آخر 90 يوماً": "Incidents, last 90 days", "عالية الخطورة:": "High severity:", "متوسط زمن الرصد": "Avg. detection time",
    "من الصدمة إلى بدء الاستجابة": "From impact to response start", "متوسط وصول الإسعاف": "Avg. ambulance arrival",
    "في الحوادث التي طُلب لها إسعاف": "For incidents that needed an ambulance", "مطالبات مفتوحة": "Open claims", "بقيمة": "Worth", "ريال": "SAR",
    "متوسط نقاط القيادة": "Avg. driving score", "من 100، لكل المركبات": "Out of 100, all vehicles", "من 100": "out of 100",
    "الحوادث أسبوعياً حسب الخطورة": "Weekly incidents by severity", "آخر 13 أسبوعاً": "Last 13 weeks", "أنواع الحوادث": "Incident types",
    "عدد الحوادث في آخر 90 يوماً": "Incidents in the last 90 days", "المطالبات حسب الحالة": "Claims by status",
    "القيمة بالريال، وعدد المطالبات بجانب كل شريط": "Value in SAR, with the number of claims next to each bar",
    "مخالفات السرعة حسب الطريق": "Speeding violations by road", "آخر 30 يوماً، بعد هامش 5 كم/س فوق الحد": "Last 30 days, counted above a 5 km/h margin",
    "توزيع نقاط القيادة": "Driving score distribution", "عدد المركبات في كل فئة نقاط. النقاط الأعلى تعني خصم تأمين أكبر.": "Vehicles per score band. A higher score means a bigger insurance discount.",
    "الحوادث حسب المدينة": "Incidents by city", "آخر 90 يوماً": "Last 90 days", "آخر الحوادث المرصودة": "Latest detected incidents",
    "كل حادث كما سجلته الشريحة، مع الإسعاف ورقم المطالبة إن فُتحت": "Each incident as the chip logged it, with ambulance and claim number if opened",
    "مركبات تحتاج متابعة": "Vehicles needing follow-up", "نقاط قيادة أقل من 75، أو صحة مركبة أقل من 80، أو عطلان فأكثر": "Driving score under 75, vehicle health under 80, or two or more faults",
    "كيف تُحسب الأرقام": "How the numbers are calculated",
    "زمن الرصد: من لحظة الصدمة حتى بدء الشريحة للاستجابة. وصول الإسعاف: من الرصد حتى وصول الفرقة. المطالبة المفتوحة: حالتها «تم الإرسال» أو «قيد المراجعة». نقاط القيادة من السرعة والفرملة والتسارع والقيادة الليلية خلال 30 يوماً.": "Detection time: from impact until the chip starts the response. Ambulance arrival: from detection until the crew arrives. Open claim: status \"Submitted\" or \"Under review\". Driving score is based on speed, braking, acceleration and night driving over 30 days.",
    "التاريخ": "Date", "الوقت": "Time", "المركبة": "Vehicle", "المدينة": "City", "النوع": "Type", "الخطورة": "Severity", "الصدمة G": "Impact G",
    "السرعة": "Speed", "وصول الإسعاف (د)": "Ambulance (min)", "المطالبة": "Claim", "العميل": "Customer", "نقاط القيادة": "Driving score",
    "صحة المركبة": "Vehicle health", "أعطال": "Faults", "مخالفات الشهر": "Violations this month", "السبب": "Reason",
    "عالٍ": "High", "متوسط": "Medium", "منخفض": "Low", "تم الإرسال": "Submitted", "قيد المراجعة": "Under review", "تمت الموافقة": "Approved", "مرفوضة": "Rejected",
    "قيادة خطرة": "Risky driving", "صحة منخفضة": "Low health", "أعطال متعددة": "Multiple faults",
    "اصطدام أمامي شديد": "Severe frontal collision", "انقلاب المركبة": "Vehicle rollover", "فقدان وعي أثناء القيادة": "Loss of consciousness while driving", "مدينة الملك فهد الطبية": "King Fahad Medical City", "مدينة الملك سعود الطبية": "King Saud Medical City", "مستشفى الملك فيصل التخصصي": "King Faisal Specialist Hospital", "مدينة الملك عبدالعزيز الطبية (الحرس الوطني)": "King Abdulaziz Medical City (National Guard)", "أقرب مستشفى يحدده الإسعاف 911": "Nearest hospital assigned by 911", "حالة طبية": "Medical emergency", "اصطدام أمامي": "Frontal collision", "اصطدام جانبي": "Side collision", "اصطدام خفيف": "Minor collision", "اصطدام خلفي": "Rear collision", "حالة طبية": "Medical emergency",
    "الرياض": "Riyadh", "حي الياسمين": "Al Yasmin", "موقعك الحقيقي": "Your real location", "جدة": "Jeddah", "الدمام": "Dammam", "مكة": "Makkah",
    "الدائري الشمالي": "Northern Ring Rd", "شارع التحلية": "Tahlia St", "طريق الظهران": "Dhahran Rd", "طريق المدينة (جدة)": "Madinah Rd (Jeddah)",
    "طريق الملك سلمان": "King Salman Rd", "طريق الملك عبدالعزيز": "King Abdulaziz Rd", "طريق الملك فهد": "King Fahd Rd",
    "شامل": "Comprehensive", "ضد الغير": "Third party", "متصلة": "Online", "غير متصلة": "Offline", "نعم": "Yes", "لا": "No",
    "تعذر تحميل البيانات لهذا الرسم.": "Couldn't load data for this chart.", "تعذر تحميل الحوادث.": "Couldn't load incidents.", "تعذر تحميل المركبات.": "Couldn't load vehicles.",
    "عدد الحوادث في كل أسبوع حسب الخطورة": "Incidents per week by severity", "أسبوع": "Week",
    "بيانات مباشرة من شريحة المركبة. تتحدث لحظياً عند كل حادث.": "Live data from the vehicle chip. Updates instantly with every incident.",
    "جارٍ الاتصال…": "Connecting…", "افتح صفحة العرض المباشر في تبويب ثاني وشغّل سيناريو، والحادث يظهر هنا فوراً.": "Open the live demo in another tab and run a scenario: the incident appears here instantly.", "مركز الحوادث المباشر": "Live incident feed", "حادث نشط": "Active incident", "لا يوجد حادث مباشر الآن. شغّل سيناريو في العرض المباشر.": "No live incident right now. Run a scenario in the live demo.", "فتح غرفة العمليات": "Open the operations room", "مباشر": "Live", "بانتظار البيانات": "Waiting for data", "غير متصل بالمتجر المشترك": "Not connected to the live feed (works on the claude.ai link)",
    "حادث نشط الآن": "Active incident now", "حادث نشط": "Active incident", "المركبة الآن": "Vehicle now", "حوادث مسجلة": "Logged incidents", "آخر 50 حادثاً": "Last 50 incidents",
    "عالية الخطورة": "High severity", "طُلب لها إسعاف": "Ambulance requested", "دقيقة": "minutes", "سجل الحوادث المباشر": "Live incident log",
    "السرعة قبلها": "Speed before", "وصول الإسعاف": "Ambulance ETA", "الركاب": "Passengers", "المستشفى": "Hospital", "المسافة": "Distance", "الموقع": "Location", "الصدمة": "Impact",
    "لا حوادث بعد. شغّل سيناريو في صفحة الشريحة وسيظهر هنا خلال ثوانٍ.": "No incidents yet. Run a scenario on the chip page and it will appear here within seconds.",
    "التحليلات العامة للأسطول والتأمين (عينة تجريبية) في داشبورد يَقِظ المنفصل.": "Fleet and insurance analytics (sample data) are in the separate YAQIZ dashboard.",
    "آخر تحديث قديم": "stale update", "نزيف": "bleeding", "الإسعاف من": "Ambulance from", "خلال": "in", "كم/س": "km/h", "كم": "km", "ث": "s", "د": "min",
  };
  var AR = "ء-ي٠-٩ٱ-ۓً-ْ";
  var keys = Object.keys(D).sort(function (a, b) { return b.length - a.length; });
  var RE = new RegExp("(?<![" + AR + "])(" + keys.map(function (k) { return k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }).join("|") + ")(?![" + AR + "])", "g");
  var lang = "en"; try { if (localStorage.getItem("yaqiz-lang") === "ar") lang = "ar"; } catch (e) {}
  function T(s) {
    if (lang !== "en" || !s || !/[؀-ۿ]/.test(s)) return s;
    var w = D[s.trim()]; if (w) return s.replace(s.trim(), w);
    return s.replace(/عميل (\d+)/g, "Customer $1").replace(RE, function (m) { return D[m]; }).replace(/،/g, ",").replace(/؛/g, ";").replace(/؟/g, "?");
  }
  window.yqT = T; window.yqLang = function () { return lang; };
  var orig = new WeakMap(), shown = new WeakMap();
  function node(n) {
    if (n.nodeType === 3) {
      if (shown.get(n) !== n.data) orig.set(n, n.data);
      var src = orig.has(n) ? orig.get(n) : n.data, out = T(src);
      shown.set(n, out); if (n.data !== out) n.data = out;
    } else if (n.nodeType === 1 && n.tagName !== "SCRIPT" && n.tagName !== "STYLE") {
      ["aria-label", "title"].forEach(function (a) {
        if (!n.hasAttribute(a) || n.id === "yq-lang") return;
        var k = "yq" + a.replace("-", ""); if (n.dataset[k] === undefined) n.dataset[k] = n.getAttribute(a);
        var want = T(n.dataset[k]); if (n.getAttribute(a) !== want) n.setAttribute(a, want);
      });
      n.childNodes.forEach(node);
    }
  }
  var titleAr = null;
  function apply() {
    var de = document.documentElement; de.lang = lang; de.dir = lang === "en" ? "ltr" : "rtl";
    document.querySelectorAll("[data-yq-dir]").forEach(function (e) { e.dir = de.dir; e.lang = lang; e.style.direction = de.dir; });
    if (titleAr === null) titleAr = document.title; document.title = T(titleAr);
    node(document.body);
    var b = document.getElementById("yq-lang"); if (b) b.textContent = lang === "en" ? "عربي" : "English";
    if (window.dash && window.dash.draw) window.dash.draw("*");
  }
  document.addEventListener("DOMContentLoaded", function () {
    var b = document.createElement("button"); b.type = "button"; b.id = "yq-lang"; b.setAttribute("aria-label", "Switch language");
    b.style.cssText = "font:600 14px 'IBM Plex Sans Arabic',system-ui,sans-serif;color:#F4EFE6;background:#1D1A28;border:1px solid #2E2A3A;border-radius:999px;padding:8px 16px;min-width:84px;cursor:pointer";
    b.onclick = function () { lang = lang === "en" ? "ar" : "en"; try { localStorage.setItem("yaqiz-lang", lang); } catch (e) {} apply(); };
    var slot = document.getElementById("lang-slot"); (slot || document.body).prepend(b);
    new MutationObserver(function (ms) { ms.forEach(function (m) { if (m.type === "characterData") node(m.target); else m.addedNodes.forEach(node); }); })
      .observe(document.body, { subtree: true, childList: true, characterData: true });
    apply();
  });
})();
