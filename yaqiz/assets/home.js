// Home page interactions. Depends on yaqiz.js (window.Y).
(function () {
  var Y = window.Y, $ = function (s) { return document.querySelector(s); };
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---- splash ----
  (function () {
    var sp = $("#splash"); if (!sp) return;
    if (sessionStorage.getItem("yaqiz-site-splash")) { sp.remove(); return; }
    try { sessionStorage.setItem("yaqiz-site-splash", "1"); } catch (e) {}
    var ar = Y.lang === "ar";
    var T = ar ? [["يَقِظ", "عينٌ لا تنام على الطريق"], ["الرصد", "تكشف الحادث لحظة وقوعه"], ["الكاميرا", "تفهم حالة كل راكب"], ["الاستجابة", "تتصل بـ 911 وترسل موقعك تلقائياً"]]
               : [["YAQIZ", "An eye that never sleeps on the road"], ["DETECT", "Detects a crash the moment it happens"], ["CABIN AI", "Reads the condition of every passenger"], ["RESPOND", "Calls 911 and sends your location on its own"]];
    var tag = $("#sp-tag"), i = 0;
    if (ar) { sp.dir = "rtl"; $("#sp-word").textContent = "يَقِظ"; }
    function show() { tag.innerHTML = ""; var s = document.createElement("span"), k = document.createElement("small"); k.textContent = T[i][0]; s.append(k, document.createTextNode(T[i][1])); tag.append(s); i = (i + 1) % T.length; }
    show(); var iv = setInterval(show, 800), t0 = Date.now(), done = false;
    function hide() { if (done) return; done = true; setTimeout(function () { clearInterval(iv); sp.classList.add("out"); setTimeout(function () { sp.remove(); }, 700); }, Math.max(0, 3000 - (Date.now() - t0))); }
    addEventListener("load", hide); setTimeout(hide, 5000); sp.addEventListener("click", function () { t0 = 0; hide(); });
  })();

  if (document.querySelector("#v")) (function () {
  // ---- hero video (Arabic / English cut) ----
  var v = $("#v"), snd = $("#snd");
  function sndLabel() { snd.textContent = v.muted ? Y.t("Sound on", "تشغيل الصوت") : Y.t("Mute", "كتم الصوت"); }
  snd.onclick = function () { v.muted = !v.muted; if (v.paused) v.play(); sndLabel(); };
  Y.onLang(function (L) {
    var want = L === "ar" ? "../intro.mp4" : "../intro-en.mp4";
    if (v.getAttribute("src") !== want) { v.setAttribute("poster", L === "ar" ? "../intro-poster.jpg" : "../intro-poster-en.jpg"); v.setAttribute("src", want); v.load(); v.play().catch(function () {}); }
    sndLabel();
  });
  var p = v.play(); if (p && p.catch) p.catch(function () { document.addEventListener("touchstart", function () { v.play(); }, { once: true }); });

  // hero tilt follows pointer
  var stage = $("#stage"), frame = $("#frame");
  if (!reduce && matchMedia("(hover:hover)").matches) {
    stage.addEventListener("pointermove", function (e) { var r = stage.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5; frame.style.setProperty("--ry", (x * 10) + "deg"); frame.style.setProperty("--rx", (-y * 8) + "deg"); });
    stage.addEventListener("pointerleave", function () { frame.style.removeProperty("--ry"); frame.style.removeProperty("--rx"); });
  }

  })();
  if (document.querySelector("#mq")) (function () {
  // ---- marquee ----
  Y.onLang(function () {
    var w = Y.lang === "ar" ? ["كشف الحادث", "تقييم الإصابة", "اتصال تلقائي بـ 911", "تنبيه السرعة", "تتبع السيارة", "تشخيص الأعطال", "إشعار الأسرة", "ملف التأمين", "يُصنع حسب الطلب"]
                            : ["Crash detection", "Injury assessment", "Automatic 911 call", "Speeding alerts", "Car tracking", "Fault diagnosis", "Family alerts", "Insurance file", "Made to order"];
    var h = w.map(function (x) { return "<span>" + x + "</span>"; }).join(""); $("#mq").innerHTML = h + h;
  });

  })();
  if (document.querySelector("#road")) (function () {
  // ---- crash simulator ----
  var road = $("#road"), steps = document.querySelectorAll("#steps .step"), btn = $("#simBtn"), okq = $("#okq"), okN = $("#okN");
  var hS = $("#hSpeed"), hG = $("#hG"), hSt = $("#hSt"), timers = [], running = false, cancelled = false;
  function T(f, ms) { timers.push(setTimeout(f, ms)); }
  function setStep(n) { steps.forEach(function (s, i) { s.classList.toggle("done", i < n); s.classList.toggle("on", i === n); }); }
  function status(en, ar, c) { hSt.dataset.en = en; hSt.dataset.ar = ar; hSt.textContent = Y.t(en, ar); hSt.style.color = c; }
  function reset() {
    timers.forEach(clearTimeout); timers = []; running = false;
    road.className = "road rv in"; steps.forEach(function (s) { s.classList.remove("on", "done"); });
    hS.textContent = "92"; hG.textContent = "0.2 g"; status("Normal", "طبيعي", "var(--jade)"); okq.classList.remove("show");
    btn.firstElementChild.dataset.en = "Simulate a crash"; btn.firstElementChild.dataset.ar = "محاكاة حادث"; btn.firstElementChild.textContent = Y.t("Simulate a crash", "محاكاة حادث");
  }
  function run() {
    if (running) { reset(); return; }
    running = true; cancelled = false;
    btn.firstElementChild.dataset.en = "Reset"; btn.firstElementChild.dataset.ar = "إعادة"; btn.firstElementChild.textContent = Y.t("Reset", "إعادة");
    road.classList.add("hit", "stop"); setStep(0); hS.textContent = "0"; hG.textContent = "4.6 g"; status("Crash", "حادث", "var(--ember)");
    T(function () { road.classList.remove("hit"); hG.textContent = "0.0 g"; setStep(1); status("Reading cabin", "قراءة المقصورة", "var(--saffron)"); }, 1500);
    T(function () {
      setStep(2); okq.classList.add("show"); var n = 10; okN.textContent = n;
      var iv = setInterval(function () { n--; okN.textContent = n; if (n <= 0 || cancelled || !running) { clearInterval(iv); } if (n <= 0 && !cancelled && running) call(); }, 450); timers.push(iv);
    }, 3200);
  }
  function call() {
    okq.classList.remove("show"); setStep(3); road.classList.add("call"); status("Calling 911", "اتصال بـ 911", "var(--ember)");
    T(function () { setStep(4); road.classList.add("arrive"); status("Help on the way", "المساعدة بالطريق", "var(--jade)"); }, 2200);
    T(function () { setStep(5); }, 4200);
  }
  btn.addEventListener("click", run);
  $("#okBtn").addEventListener("click", function () { cancelled = true; okq.classList.remove("show"); setStep(-1); steps[0].classList.add("done"); steps[1].classList.add("done"); steps[2].classList.add("done"); status("Cancelled by driver", "ألغاه السائق", "var(--jade)"); Y.toast("Alert cancelled. Drive safe.", "تم إلغاء البلاغ. الله يحفظك."); });

  })();
  if (document.querySelector("#specs")) (function () {
  // ---- chip explorer ----
  var PARTS = [
    { k: "ai", en: ["AI processor", "Rockchip RV1106 vision chip (Luckfox Pico Max)", "Runs the crash and passenger models inside the car, with no internet needed."], ar: ["معالج الذكاء الاصطناعي", "شريحة رؤية Rockchip RV1106 (Luckfox Pico Max)", "تشغّل نماذج الحادث والركاب داخل السيارة بدون إنترنت."], ic: '<path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/><rect x="6" y="6" width="12" height="12" rx="3"/>' },
    { k: "cam", en: ["Cabin camera", "Watches the passengers, not the road", "Counts people, reads movement, consciousness and signs of bleeding."], ar: ["كاميرا المقصورة", "تراقب الركاب، مو الطريق", "تعد الأشخاص وتقرأ الحركة والوعي وعلامات النزيف."], ic: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>' },
    { k: "imu", en: ["Motion sensor", "Accelerometer + gyroscope", "Tells a real impact or rollover apart from a speed bump."], ar: ["حساس الحركة", "حساس تسارع + جيروسكوب", "يميّز الصدمة أو الانقلاب الحقيقي عن المطبات."], ic: '<path d="M3 12h4l3-8 4 16 3-8h4"/>' },
    { k: "lte", en: ["4G module", "Quectel EG915 LTE", "Sends the report, location and a camera frame when a crash happens."], ar: ["وحدة اتصال 4G", "Quectel EG915 LTE", "ترسل التقرير والموقع ولقطة من الكاميرا عند الحادث."], ic: '<path d="M5 12a10 10 0 0114 0M8.5 15.5a5 5 0 017 0"/><circle cx="12" cy="19" r="1"/>' },
    { k: "sim", en: ["Connectivity SIM", "1NCE IoT SIM, 10 years, 500 MB", "Connectivity is built in, so there is no separate data plan to buy."], ar: ["شريحة الاتصال", "شريحة 1NCE لإنترنت الأشياء، 10 سنوات، 500 ميجا", "الاتصال مدمج، ما تحتاج باقة بيانات منفصلة."], ic: '<path d="M7 3h7l4 4v14H7z"/><rect x="10" y="11" width="6" height="6" rx="1"/>' },
    { k: "obd", en: ["OBD-II reader", "STN1110 interpreter", "Reads speed and fault codes from the car's computer, and powers the chip."], ar: ["قارئ OBD-II", "شريحة STN1110", "تقرأ السرعة ورموز الأعطال من كمبيوتر السيارة، ومنها تاخذ الشريحة طاقتها."], ic: '<path d="M14.7 6.3a4 4 0 00-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 005.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>' },
    { k: "gps", en: ["GPS", "Exact location", "For the ambulance, the family and stolen-car tracking."], ar: ["GPS", "الموقع الدقيق", "للإسعاف والأسرة وتتبع السيارة المسروقة."], ic: '<path d="M12 21s-7-5.5-7-11a7 7 0 0114 0c0 5.5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>' }
  ];
  var specs = $("#specs"), cur = "ai";
  function drawSpecs() {
    specs.innerHTML = PARTS.map(function (p) { var t = p[Y.lang]; return '<button type="button" class="spec' + (p.k === cur ? " on" : "") + '" data-k="' + p.k + '"><span class="si"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">' + p.ic + '</svg></span><span><b>' + t[0] + '</b><span>' + t[1] + '</span><span class="more">' + t[2] + '</span></span></button>'; }).join("");
  }
  function pick(k) { cur = k; specs.querySelectorAll(".spec").forEach(function (s) { s.classList.toggle("on", s.dataset.k === k); }); document.querySelectorAll("#chipviz .comp").forEach(function (c) { c.classList.toggle("on", c.dataset.k === k); }); }
  specs.addEventListener("click", function (e) { var b = e.target.closest(".spec"); if (b) pick(b.dataset.k); });
  document.querySelectorAll("#chipviz .comp").forEach(function (c) { c.addEventListener("click", function () { pick(c.dataset.k); }); });
  Y.onLang(function () { drawSpecs(); pick(cur); });
  // pins
  var pg = $("#pins"), pins = [], ns = "http://www.w3.org/2000/svg";
  [120, 200, 280].forEach(function (a) {
    [["M", a, 20, a, 55], ["M", a, 345, a, 380], ["M", 20, a, 55, a], ["M", 345, a, 380, a]].forEach(function (d) { var l = document.createElementNS(ns, "path"); l.setAttribute("d", "M" + d[1] + " " + d[2] + "L" + d[3] + " " + d[4]); l.setAttribute("class", "pin"); pg.appendChild(l); pins.push(l); });
  });
  if (!reduce) setInterval(function () { pins.forEach(function (p) { p.classList.toggle("lit", Math.random() < .3); }); }, 700);
  // eye follows pointer
  var eye = $("#eye");
  addEventListener("pointermove", function (e) { var r = eye.ownerSVGElement.getBoundingClientRect(); if (!r.width) return; var cx = r.left + r.width / 2, cy = r.top + r.height / 2, dx = e.clientX - cx, dy = e.clientY - cy, d = Math.hypot(dx, dy) || 1, m = Math.min(9, d / 40); eye.setAttribute("cx", 50 + dx / d * m); eye.setAttribute("cy", 35 + dy / d * m * .5); }, { passive: true });

  })();
  if (document.querySelector("#seg")) (function () {
  // ---- plans toggle ----
  var seg = $("#seg"), pill = seg.querySelector(".pill");
  function movePill() { var b = seg.querySelector("button.on"); pill.style.left = b.offsetLeft + "px"; pill.style.width = b.offsetWidth + "px"; }
  function setPane(p) { seg.querySelectorAll("button").forEach(function (b) { var on = b.dataset.p === p; b.classList.toggle("on", on); b.setAttribute("aria-selected", on); }); document.querySelectorAll(".pane").forEach(function (x) { x.classList.toggle("on", x.dataset.p === p); }); movePill(); }
  seg.addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) setPane(b.dataset.p); });
  Y.onLang(function () { requestAnimationFrame(movePill); }); addEventListener("resize", movePill);
  if (document.fonts) document.fonts.ready.then(movePill);
  if (/[?&]tab=biz/.test(location.search) || location.hash === "#business") setPane("biz");
  document.querySelectorAll('a[href="#business"]').forEach(function (a) { a.addEventListener("click", function () { setPane("biz"); }); });

  })();
  if (document.querySelector("#fleetN")) (function () {
  // ---- fleet calculator ----
  var fN = $("#fleetN");
  function anim(el, to) { var from = parseFloat(el.dataset.v || 0), t0 = performance.now(); el.dataset.v = to; (function f(t) { var k = Math.min(1, (t - t0) / 400), v = from + (to - from) * (1 - Math.pow(1 - k, 3)); el.textContent = Y.num(Math.round(v)); if (k < 1) requestAnimationFrame(f); })(t0); }
  function calc() { var n = +fN.value; $("#fleetV").textContent = n; anim($("#cDev"), n * 499); anim($("#cMon"), n * 120); anim($("#cYr"), n * 499 + n * 120 * 12); fN.style.background = ""; }
  fN.addEventListener("input", calc); calc();

  })();
  if (document.querySelector("#lead")) (function () {
  // ---- lead form (stored on this device only) ----
  $("#lead").addEventListener("submit", function (e) {
    e.preventDefault(); var ok = true;
    ["#lName", "#lPhone"].forEach(function (s) { var i = $(s), f = i.parentNode; f.classList.remove("bad"); if (!i.value.trim()) { void f.offsetWidth; f.classList.add("bad"); ok = false; } });
    if (!ok) { Y.toast("Please fill in your name and contact.", "فضلاً اكتب اسمك ووسيلة التواصل."); return; }
    var L = []; try { L = JSON.parse(localStorage.getItem("yaqiz-leads")) || []; } catch (x) {}
    L.push({ name: $("#lName").value, contact: $("#lPhone").value, type: $("#lType").value, at: new Date().toISOString() });
    try { localStorage.setItem("yaqiz-leads", JSON.stringify(L)); } catch (x) {}
    e.target.reset(); Y.toast("You're on the list. Demo: saved in this browser only.", "تم تسجيلك. نسخة تجريبية: محفوظ في متصفحك فقط.");
  });
  })();
})();
