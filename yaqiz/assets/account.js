// Account page: demo sign-in / sign-up and a simple customer area. Data lives only in this browser (see yaqiz.js Y.auth).
(function () {
  var Y = window.Y, $ = function (s) { return document.querySelector(s); }, qs = new URLSearchParams(location.search);
  var authV = $("#authView"), dashV = $("#dashView"), tabs = document.querySelector(".tabs");
  var DEV = 499, FAM = 30, FLEET = 120;

  function route() {
    var u = Y.auth.current();
    authV.hidden = !!u; dashV.hidden = !u;
    if (u) renderDash(u);
    document.querySelectorAll("[data-account]").forEach(function (a) { if (u) { a.removeAttribute("data-en"); a.removeAttribute("data-ar"); a.textContent = (u.name || u.email).split(" ")[0]; } });
    scrollTo(0, 0);
  }

  // ---------- auth ----------
  function setTab(t) {
    tabs.classList.toggle("up", t === "up");
    tabs.querySelectorAll("button").forEach(function (b) { var on = b.dataset.t === t; b.classList.toggle("on", on); b.setAttribute("aria-selected", on); });
    $("#inForm").classList.toggle("on", t === "in"); $("#upForm").classList.toggle("on", t === "up");
    var h = $("#sideTitle"); h.dataset.en = t === "up" ? "Join YAQIZ" : "Welcome back"; h.dataset.ar = t === "up" ? "انضم إلى يَقِظ" : "حيّاك من جديد"; h.textContent = h.dataset[Y.lang];
  }
  tabs.addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) setTab(b.dataset.t); });
  if (qs.get("signup")) setTab("up");
  if (qs.get("type") === "business") document.querySelector('input[name=atype][value=business]').checked = true;
  function syncType() { $("#upForm").classList.toggle("is-biz", document.querySelector('input[name=atype]:checked').value === "business"); }
  document.querySelectorAll("input[name=atype]").forEach(function (r) { r.addEventListener("change", syncType); }); syncType();

  document.querySelectorAll(".eye-btn").forEach(function (b) { b.addEventListener("click", function () { var i = b.previousElementSibling, show = i.type === "password"; i.type = show ? "text" : "password"; b.classList.toggle("on", show); }); });
  $("#upPass").addEventListener("input", function () {
    var p = this.value, s = (p.length >= 8) + /[A-Z]/.test(p) + /[0-9]/.test(p) + /[^A-Za-z0-9]/.test(p) + (p.length >= 12);
    var m = this.closest(".field").querySelector(".meter i"); m.style.width = (s / 5 * 100) + "%"; m.style.background = s < 2 ? "var(--ember)" : s < 4 ? "var(--saffron)" : "var(--jade)";
  });

  function err(id, en, ar) { var i = $(id), f = i.closest(".field"), e = f.querySelector(".err"); f.classList.remove("bad"); void f.offsetWidth; f.classList.add("bad"); e.dataset.en = en; e.dataset.ar = ar; e.textContent = Y.t(en, ar); return false; }
  function clear(form) { form.querySelectorAll(".field").forEach(function (f) { f.classList.remove("bad"); var e = f.querySelector(".err"); if (e) { e.textContent = ""; e.removeAttribute("data-en"); e.removeAttribute("data-ar"); } }); }
  var emailRx = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  function busy(form, on) { var b = form.querySelector("button[type=submit]"); b.disabled = on; b.style.opacity = on ? .7 : 1; }

  $("#inForm").addEventListener("submit", async function (e) {
    e.preventDefault(); clear(this); var ok = true, em = $("#inEmail").value, pw = $("#inPass").value;
    if (!emailRx.test(em)) ok = err("#inEmail", "Enter a valid email.", "اكتب بريد إلكتروني صحيح.");
    if (!pw) ok = err("#inPass", "Enter your password.", "اكتب كلمة المرور.");
    if (!ok) return; busy(this, true);
    try { await Y.auth.signIn(em, pw); Y.toast("Signed in.", "تم تسجيل الدخول."); route(); }
    catch (x) { if (x === "nouser") err("#inEmail", "No account with this email on this browser. Create one first.", "ما فيه حساب بهذا البريد في هذا المتصفح. أنشئ حساب أول."); else err("#inPass", "Wrong password.", "كلمة المرور غلط."); }
    busy(this, false);
  });
  $("#forgot").addEventListener("click", function (e) { e.preventDefault(); Y.toast("Demo: password reset needs the real server, coming with launch.", "نسخة تجريبية: استعادة كلمة المرور تحتاج الخادم الحقيقي، تجي مع الإطلاق."); });
  $("#nafath").addEventListener("click", function () { Y.toast("National single sign-on will be added with the real launch.", "الدخول الوطني الموحد ينضاف مع الإطلاق الفعلي."); });

  $("#upForm").addEventListener("submit", async function (e) {
    e.preventDefault(); clear(this); var ok = true;
    var type = document.querySelector('input[name=atype]:checked').value, biz = type === "business";
    var d = { type: type, name: $("#upName").value.trim(), email: $("#upEmail").value.trim(), phone: $("#upPhone").value.trim(), pass: $("#upPass").value };
    if (d.name.length < 2) ok = err("#upName", "Enter your name.", "اكتب اسمك.");
    if (biz) { d.company = $("#upCo").value.trim(); d.fleet = Math.max(1, parseInt($("#upFleet").value, 10) || 0); if (!d.company) ok = err("#upCo", "Enter the company name.", "اكتب اسم الشركة."); if (!(parseInt($("#upFleet").value, 10) > 0)) ok = err("#upFleet", "At least 1 vehicle.", "مركبة وحدة على الأقل."); }
    if (!emailRx.test(d.email)) ok = err("#upEmail", "Enter a valid email.", "اكتب بريد إلكتروني صحيح.");
    if (!/^(05\d{8}|\+?9665\d{8})$/.test(d.phone.replace(/\s/g, ""))) ok = err("#upPhone", "Use a Saudi mobile like 05XXXXXXXX.", "اكتب جوال سعودي مثل 05XXXXXXXX.");
    if (d.pass.length < 8) ok = err("#upPass", "At least 8 characters.", "8 خانات على الأقل.");
    if (!$("#upTerms").checked) { ok = false; Y.toast("Please tick the agreement box.", "فضلاً وافق على الشروط."); }
    if (!ok) return; busy(this, true);
    d.plan = biz ? "fleet" : "family"; d.cars = [];
    try { await Y.auth.signUp(d); Y.toast("Account created. Welcome to YAQIZ!", "تم إنشاء الحساب. حيّاك في يَقِظ!"); confetti(); route(); }
    catch (x) { err("#upEmail", "This email already has an account here. Sign in instead.", "هذا البريد له حساب هنا. سجّل دخول بدلاً من ذلك."); }
    busy(this, false);
  });

  // ---------- dashboard ----------
  function T(el, en, ar) { el.dataset.en = en; el.dataset.ar = ar; el.textContent = Y.t(en, ar); }
  function renderDash(u) {
    var biz = u.type === "business", n = biz ? (u.fleet || 1) : Math.max(1, (u.cars || []).length);
    T($("#dType"), biz ? "Business account" : "Individual account", biz ? "حساب أعمال" : "حساب أفراد");
    $("#dName").textContent = biz && u.company ? u.company : u.name.split(" ")[0];
    var dt = new Date(u.created);
    T($("#dSince"), "Member since " + dt.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }), "عضو منذ " + dt.toLocaleDateString("ar-SA-u-nu-latn", { day: "numeric", month: "long", year: "numeric" }));
    var o = $("#dOpen"); o.href = biz ? "../../dashboard/" : "../../app/"; T(o, biz ? "Open fleet dashboard →" : "Open driver app →", biz ? "افتح لوحة الأسطول ←" : "افتح تطبيق السائق ←");
    T($("#pName"), biz ? "Fleet plan" : "Family plan", biz ? "اشتراك الأساطيل" : "اشتراك الأسرة");
    $("#pAmt").textContent = Y.num(biz ? FLEET * n : FAM);
    T($("#pPer"), biz ? "SAR / month for " + n + " vehicles" : "SAR / month", biz ? "ريال / شهرياً لـ " + n + " مركبة" : "ريال / شهرياً");
    $("#bizRow").style.display = biz ? "" : "none"; $("#dFleet").value = n;
    renderOrder(u); renderCars(u); renderProfile(u);
  }
  document.querySelectorAll(".stepper button").forEach(function (b) { b.addEventListener("click", function () { var i = $("#dFleet"); i.value = Math.max(1, (+i.value || 1) + +b.dataset.d); i.dispatchEvent(new Event("change")); }); });
  $("#dFleet").addEventListener("change", function () { var n = Math.max(1, parseInt(this.value, 10) || 1); renderDash(Y.auth.update({ fleet: n })); });

  function renderOrder(u) {
    var box = $("#orderBox"), biz = u.type === "business", n = biz ? (u.fleet || 1) : 1, ord = u.order;
    if (!ord) {
      box.innerHTML = '<div class="sumrow"><span data-en="YAQIZ device" data-ar="جهاز يَقِظ"></span><b>' + n + ' × 499</b></div>' +
        '<div class="sumrow"><span data-en="Production" data-ar="التصنيع"></span><b data-en="Made to order" data-ar="حسب الطلب"></b></div>' +
        '<div class="sumrow"><span data-en="Installation" data-ar="التركيب"></span><b data-en="Included in the pilot" data-ar="ضمن التجربة"></b></div>' +
        '<div class="sumrow tot"><span data-en="Total, once" data-ar="الإجمالي، مرة واحدة"></span><b>' + Y.num(n * DEV) + ' <span data-en="SAR" data-ar="ريال"></span></b></div>' +
        '<button class="btn pri wide" id="preBtn" type="button" style="margin-top:12px"><span data-en="Order my device (no payment)" data-ar="اطلب جهازي (بدون دفع)"></span><span class="arr">→</span></button>';
      Y.apply(box);
      $("#preBtn").onclick = function () { renderDash(Y.auth.update({ order: { n: n, at: Date.now(), ref: "YQ-" + Math.random().toString(36).slice(2, 8).toUpperCase() } })); confetti(); Y.toast("Ordered! Your device will be made to order once we confirm.", "تم الطلب! جهازك يُصنع حسب الطلب بعد التأكيد."); };
      return;
    }
    var d = new Date(ord.at).toLocaleDateString(Y.lang === "ar" ? "ar-SA-u-nu-latn" : "en-GB");
    box.innerHTML = '<div class="sumrow"><span data-en="Reference" data-ar="رقم الحجز"></span><b>' + ord.ref + '</b></div>' +
      '<div class="sumrow"><span data-en="Devices" data-ar="الأجهزة"></span><b>' + ord.n + ' × 499 = ' + Y.num(ord.n * DEV) + '</b></div>' +
      '<ol class="track-o" style="margin-top:16px">' +
      '<li class="done"><i></i><div><b data-en="Reserved" data-ar="تم الحجز"></b><span>' + d + '</span></div></li>' +
      '<li class="now"><i></i><div><b data-en="Confirming your order" data-ar="تأكيد طلبك"></b><span data-en="We will contact you to confirm" data-ar="بنتواصل معك للتأكيد"></span></div></li>' +
      '<li><i></i><div><b data-en="Made to order" data-ar="التصنيع حسب الطلب"></b><span data-en="Your device is built, set up for your car and tested" data-ar="يُصنع جهازك ويُضبط على سيارتك ويُختبر"></span></div></li>' +
      '<li><i></i><div><b data-en="Installation" data-ar="التركيب"></b><span data-en="In minutes, through the OBD port" data-ar="خلال دقائق عبر منفذ OBD"></span></div></li>' +
      '<li><i></i><div><b data-en="Protected" data-ar="محمي"></b><span data-en="Your plan starts" data-ar="يبدأ اشتراكك"></span></div></li></ol>' +
      '<button class="chip-btn" id="cancelOrd" type="button" data-en="Cancel reservation" data-ar="إلغاء الحجز"></button>';
    Y.apply(box);
    $("#cancelOrd").onclick = function () { renderDash(Y.auth.update({ order: null })); Y.toast("Reservation cancelled.", "تم إلغاء الحجز."); };
  }

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function renderCars(u) {
    var L = $("#carList"), cars = u.cars || [];
    L.innerHTML = cars.length ? cars.map(function (c, i) { return '<li><span class="plate">' + esc(c.plate) + '</span><span>' + esc(c.model) + '</span><span class="st" data-en="Awaiting device" data-ar="بانتظار الجهاز"></span><button class="x" data-i="' + i + '" aria-label="Remove">×</button></li>'; }).join("")
      : '<li class="empty" data-en="No vehicles yet. Add your first car." data-ar="ما فيه مركبات للحين. أضف أول سيارة."></li>';
    Y.apply(L);
  }
  $("#addCarBtn").onclick = function () { var f = $("#carForm"); f.hidden = !f.hidden; if (!f.hidden) $("#cPlate").focus(); };
  $("#carForm").addEventListener("submit", function (e) {
    e.preventDefault(); var p = $("#cPlate").value.trim(), m = $("#cModel").value.trim();
    if (!p || !m) { Y.toast("Add the plate and the model.", "اكتب اللوحة والموديل."); return; }
    var u = Y.auth.current(), cars = (u.cars || []).concat([{ plate: p, model: m }]); this.reset(); this.hidden = true; renderDash(Y.auth.update({ cars: cars }));
  });
  $("#carList").addEventListener("click", function (e) { var b = e.target.closest(".x"); if (!b) return; var u = Y.auth.current(), cars = (u.cars || []).slice(); cars.splice(+b.dataset.i, 1); renderDash(Y.auth.update({ cars: cars })); });

  function renderProfile(u) {
    var rows = [["Name", "الاسم", u.name], ["Email", "البريد", u.email], ["Mobile", "الجوال", u.phone]];
    if (u.type === "business") rows.push(["Company", "الشركة", u.company]);
    $("#profDl").innerHTML = rows.map(function (r) { return '<dt data-en="' + r[0] + '" data-ar="' + r[1] + '"></dt><dd>' + esc(r[2] || "") + '</dd>'; }).join("");
    Y.apply($("#profDl"));
  }
  $("#signOut").onclick = function () { Y.auth.signOut(); Y.toast("Signed out.", "تم تسجيل الخروج."); location.href = "./"; };
  var delArmed = false;
  $("#delAcc").onclick = function () {
    if (!delArmed) { delArmed = true; T(this, "Tap again to delete", "اضغط مرة ثانية للحذف"); var b = this; setTimeout(function () { delArmed = false; T(b, "Delete account", "حذف الحساب"); }, 3000); return; }
    Y.auth.remove(); Y.toast("Account deleted from this browser.", "تم حذف الحساب من هذا المتصفح."); setTimeout(function () { location.href = "./"; }, 600);
  };

  Y.onLang(function () { var u = Y.auth.current(); if (u && !dashV.hidden) renderDash(u); });

  // little celebration in brand colours
  function confetti() {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    var c = document.createElement("canvas"), x = c.getContext("2d"), W = c.width = innerWidth, H = c.height = innerHeight, P = [], cols = ["#F0A42B", "#1FA38A", "#F4EFE6", "#8E86A6"];
    c.style.cssText = "position:fixed;inset:0;pointer-events:none;z-index:95"; document.body.appendChild(c);
    for (var i = 0; i < 120; i++) P.push({ x: W / 2, y: H / 3, vx: (Math.random() - .5) * 14, vy: Math.random() * -12 - 2, r: Math.random() * 6 + 3, c: cols[i % 4], a: Math.random() * 6 });
    var t = 0; (function f() { x.clearRect(0, 0, W, H); P.forEach(function (p) { p.vy += .35; p.x += p.vx; p.y += p.vy; p.a += .2; x.save(); x.translate(p.x, p.y); x.rotate(p.a); x.fillStyle = p.c; x.fillRect(-p.r / 2, -p.r / 4, p.r, p.r / 2); x.restore(); }); if (++t < 110) requestAnimationFrame(f); else c.remove(); })();
  }
  route();
})();
