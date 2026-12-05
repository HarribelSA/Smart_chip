// YAQIZ main site: language (shared localStorage "yaqiz-lang"), nav, reveal animations, counters, toast, demo accounts.
(function () {
  var Y = window.Y = {}, hooks = [];
  Y.lang = "en"; try { if (localStorage.getItem("yaqiz-lang") === "ar") Y.lang = "ar"; } catch (e) {}
  Y.t = function (en, ar) { return Y.lang === "ar" ? ar : en; };
  Y.onLang = function (f) { hooks.push(f); };
  Y.num = function (n) { return Number(n).toLocaleString("en-US"); };
  Y.apply = function (root) {
    var L = Y.lang, d = document.documentElement;
    d.lang = L; d.dir = L === "ar" ? "rtl" : "ltr";
    var tt = document.querySelector("meta[name=title-" + L + "]"); if (tt) document.title = tt.content;
    (root || document).querySelectorAll("[data-en]").forEach(function (n) { var v = n.getAttribute("data-" + L); if (v != null) n.textContent = v; });
    (root || document).querySelectorAll("[data-ph-en]").forEach(function (n) { n.placeholder = n.getAttribute("data-ph-" + L); });
    (root || document).querySelectorAll("[data-al-en]").forEach(function (n) { n.setAttribute("aria-label", n.getAttribute("data-al-" + L)); });
    document.querySelectorAll(".lang-toggle").forEach(function (b) { b.textContent = L === "ar" ? "English" : "عربي"; });
    if (!root) hooks.forEach(function (f) { try { f(L); } catch (e) { console.error(e); } });
  };
  Y.setLang = function (L) { Y.lang = L; try { localStorage.setItem("yaqiz-lang", L); } catch (e) {} Y.apply(); };

  // toast
  Y.toast = function (en, ar) {
    var t = document.getElementById("toast"); if (!t) { t = document.createElement("div"); t.id = "toast"; t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.textContent = Y.t(en, ar == null ? en : ar); t.classList.add("show");
    clearTimeout(t._h); t._h = setTimeout(function () { t.classList.remove("show"); }, 3200);
  };

  // ---- demo accounts (this browser only: GitHub Pages has no server) ----
  var UK = "yaqiz-users", SK = "yaqiz-session";
  function users() { try { return JSON.parse(localStorage.getItem(UK)) || {}; } catch (e) { return {}; } }
  function save(u) { try { localStorage.setItem(UK, JSON.stringify(u)); } catch (e) {} }
  async function hash(s) {
    try { var b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode("yaqiz:" + s)); return Array.from(new Uint8Array(b)).map(function (x) { return x.toString(16).padStart(2, "0"); }).join(""); }
    catch (e) { var h = 0; for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0; return "h" + h; }
  }
  Y.auth = {
    current: function () { var e; try { e = localStorage.getItem(SK); } catch (x) {} var u = users(); return e && u[e] ? u[e] : null; },
    signUp: async function (d) {
      var u = users(), e = d.email.trim().toLowerCase(); if (u[e]) throw "exists";
      var acc = Object.assign({}, d, { email: e, pass: await hash(d.pass), created: Date.now(), orders: [] }); u[e] = acc; save(u);
      try { localStorage.setItem(SK, e); } catch (x) {} return acc;
    },
    signIn: async function (email, pass) {
      var u = users(), e = email.trim().toLowerCase(); if (!u[e]) throw "nouser";
      if (u[e].pass !== await hash(pass)) throw "badpass"; try { localStorage.setItem(SK, e); } catch (x) {} return u[e];
    },
    update: function (patch) { var c = Y.auth.current(); if (!c) return null; var u = users(); u[c.email] = Object.assign(c, patch); save(u); return u[c.email]; },
    signOut: function () { try { localStorage.removeItem(SK); } catch (x) {} },
    remove: function () { var c = Y.auth.current(); if (!c) return; var u = users(); delete u[c.email]; save(u); Y.auth.signOut(); }
  };

  function init() {
    // language buttons
    document.querySelectorAll(".lang-toggle").forEach(function (b) { b.addEventListener("click", function () { Y.setLang(Y.lang === "ar" ? "en" : "ar"); }); });
    // account chip in nav
    var acc = document.querySelectorAll("[data-account]"), cur = Y.auth.current();
    if (cur) acc.forEach(function (a) { a.removeAttribute("data-en"); a.removeAttribute("data-ar"); a.textContent = (cur.name || cur.email).split(" ")[0]; a.classList.add("signed"); });
    // nav solid + progress
    var nav = document.querySelector(".nav"), prog = document.getElementById("progress");
    function onScroll() {
      var y = window.scrollY; if (nav) nav.classList.toggle("solid", y > 10 || document.body.classList.contains("menu-open"));
      if (prog) { var h = document.documentElement.scrollHeight - innerHeight; prog.style.width = (h > 0 ? y / h * 100 : 0) + "%"; }
    }
    addEventListener("scroll", onScroll, { passive: true }); onScroll();
    // mobile menu
    var mb = document.getElementById("menuBtn");
    if (mb) {
      mb.addEventListener("click", function () { var o = document.body.classList.toggle("menu-open"); mb.setAttribute("aria-expanded", o); onScroll(); });
      document.querySelectorAll(".drawer a").forEach(function (a) { a.addEventListener("click", function () { document.body.classList.remove("menu-open"); mb.setAttribute("aria-expanded", false); }); });
    }
    // active link
    var secs = Array.from(document.querySelectorAll("section[id]")), links = document.querySelectorAll(".links a[href^='#']");
    if ("IntersectionObserver" in window) {
      var so = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) links.forEach(function (l) { l.classList.toggle("on", l.getAttribute("href") === "#" + e.target.id); }); }); }, { rootMargin: "-45% 0px -50% 0px" });
      secs.forEach(function (s) { so.observe(s); });
      // reveal
      var ro = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); ro.unobserve(e.target); } }); }, { threshold: .12, rootMargin: "0px 0px -40px 0px" });
      document.querySelectorAll(".rv").forEach(function (n) { ro.observe(n); });
      // counters
      var co = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { count(e.target); co.unobserve(e.target); } }); }, { threshold: .6 });
      document.querySelectorAll("[data-count]").forEach(function (n) { co.observe(n); });
    } else document.querySelectorAll(".rv").forEach(function (n) { n.classList.add("in"); });
    // spotlight on cards
    document.addEventListener("pointermove", function (e) {
      var c = e.target.closest && e.target.closest(".card"); if (!c) return;
      var r = c.getBoundingClientRect(); c.style.setProperty("--mx", (e.clientX - r.left) + "px"); c.style.setProperty("--my", (e.clientY - r.top) + "px");
    }, { passive: true });
    // ripple
    document.addEventListener("pointerdown", function (e) {
      var b = e.target.closest && e.target.closest(".btn"); if (!b) return;
      var r = b.getBoundingClientRect(), s = Math.max(r.width, r.height), i = document.createElement("span");
      i.className = "rip"; i.style.cssText = "width:" + s + "px;height:" + s + "px;left:" + (e.clientX - r.left - s / 2) + "px;top:" + (e.clientY - r.top - s / 2) + "px";
      b.appendChild(i); setTimeout(function () { i.remove(); }, 650);
    });
    Y.apply();
  }
  function count(n) {
    var to = parseFloat(n.dataset.count), dec = (n.dataset.count.split(".")[1] || "").length, t0 = performance.now(), dur = 1600;
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) dur = 1;
    (function f(t) { var p = Math.min(1, (t - t0) / dur), v = to * (1 - Math.pow(1 - p, 3)); n.textContent = v.toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec }); if (p < 1) requestAnimationFrame(f); })(t0);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
