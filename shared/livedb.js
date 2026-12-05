// Live link for the public (GitHub Pages) copy. On claude.ai the viewer provides window.claude with a shared store.
// Here there is no server, so this stand-in keeps the same small API on this browser's storage: pages open in
// other tabs or windows of the same browser see every change instantly (storage events + BroadcastChannel).
(function () {
  if (window.claude) return;
  try { if (window.parent !== window && window.parent.claude) return; } catch (e) {}
  var KEY = "yaqiz-live:", subs = {}, bc = null;
  try { bc = new BroadcastChannel("yaqiz-live"); } catch (e) {}
  function read(p) { try { var s = localStorage.getItem(KEY + p); return s ? JSON.parse(s) : null; } catch (e) { return null; } }
  function snap(p) { var d = read(p); return { exists: d !== null, data: function () { return d; } }; }
  function fire(p) { (subs[p] || []).forEach(function (f) { try { f(snap(p)); } catch (e) {} }); }
  function write(p, v) {
    try { localStorage.setItem(KEY + p, JSON.stringify(v)); } catch (e) {}
    fire(p); if (bc) bc.postMessage(p);
  }
  window.addEventListener("storage", function (e) { if (e.key && e.key.indexOf(KEY) === 0) fire(e.key.slice(KEY.length)); });
  if (bc) bc.onmessage = function (e) { fire(e.data); };
  var db = { doc: function (p) { return {
    get: function () { return Promise.resolve(snap(p)); },
    set: function (v) { write(p, v); return Promise.resolve(); },
    update: function (v) { write(p, Object.assign({}, read(p) || {}, v)); return Promise.resolve(); },
    delete: function () { try { localStorage.removeItem(KEY + p); } catch (e) {} fire(p); if (bc) bc.postMessage(p); return Promise.resolve(); },
    onSnapshot: function (cb) { (subs[p] = subs[p] || []).push(cb); setTimeout(function () { cb(snap(p)); }, 0);
      return function () { subs[p] = subs[p].filter(function (f) { return f !== cb; }); }; },
  }; } };
  window.claude = { use: function (n) { return Promise.resolve(n === "db" ? db : null); }, localLive: true };
})();
