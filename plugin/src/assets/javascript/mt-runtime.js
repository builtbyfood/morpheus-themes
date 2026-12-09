/* Morpheus Themes runtime (v0.11.0) — shared helpers for themes that ship assets/features.js.
   Loaded by the plugin only when the user's theme declares --mt-features, before that theme's features.js.
   Nothing leaves the browser: data comes from the page itself and from same-origin GETs the user's own
   session can already make. Everything stops while effects are switched off, the tab is hidden, or the
   user asked the OS for reduced motion (static HUD bits stay). */
(function () {
  if (window.MT) return;
  var root = document.documentElement;
  var reduced = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var fxCbs = [], timers = [], toastCbs = [], keyCbs = [];

  function fxOn() { return !root.classList.contains('mt-fx-off'); }
  function live() { return fxOn() && !document.hidden; }

  /* tell listeners when the effects switch flips (no reload needed) */
  new MutationObserver(function () {
    var on = fxOn();
    if (on !== MT._lastFx) { MT._lastFx = on; fxCbs.forEach(function (cb) { try { cb(on); } catch (e) {} }); }
  }).observe(root, { attributes: true, attributeFilter: ['class'] });

  function el(tag, attrs, html) {
    var e = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      if (k === 'style') e.style.cssText = attrs[k]; else e.setAttribute(k, attrs[k]);
    });
    if (html != null) e.innerHTML = html;
    return e;
  }

  /* Two layers: "scene" sits behind the page content (like the CSS backdrop), "hud" floats above it but never
     takes a click unless a child opts in with pointer-events:auto. Both vanish with the effects switch. */
  function layer(name) {
    var id = 'mt-layer-' + name, e = document.getElementById(id);
    if (e) return e;
    var behind = name === 'scene';
    e = el('div', { id: id, 'aria-hidden': 'true', 'class': 'mt-layer mt-layer-' + name,
      style: 'position:fixed;left:0;right:0;bottom:0;top:0;pointer-events:none;overflow:hidden;' +
             'z-index:' + (behind ? '-1' : '2147482000') });
    document.body.appendChild(e);
    var sync = function (on) { e.style.display = on ? '' : 'none'; };
    sync(fxOn()); fxCbs.push(sync);
    return e;
  }

  /* run fn at random intervals between min and max ms; skipped while hidden / effects off / reduced motion */
  function every(min, max, fn, opts) {
    opts = opts || {};
    var t = { stopped: false };
    function next(first) {
      if (t.stopped) return;
      var wait = first && opts.first != null ? opts.first : min + Math.random() * (max - min);
      t.id = setTimeout(function () {
        if (live() && (!reduced || opts.evenReduced)) { try { fn(); } catch (e) { console.warn('[mt]', e); } }
        next(false);
      }, wait);
    }
    next(true); timers.push(t);
    return t;
  }

  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function rand(a, b) { return a + Math.random() * (b - a); }

  /* ---- Morpheus notifications ----------------------------------------------------------------------------
     Morpheus shows results of actions as toasts/alerts. We watch for new ones and report kind + text.
     Several selector families, because the classic pages and the React pages use different components. */
  var TOAST = [
    '.toast', '.toast-success', '.toast-error', '.alert-success', '.alert-danger', '.alert-error',
    '.notification', '.noty_bar', '.jGrowl-notification', '.Toastify__toast', '.growl',
    '[class*="_toast_"]', '[class*="toast-"]', '[class*="_notification_"]', '[role="alert"]', '[role="status"]'
  ].join(',');
  function kindOf(n) {
    var s = ((n.className && n.className.baseVal != null ? n.className.baseVal : n.className) || '') + ' ' + (n.getAttribute('data-type') || '');
    var t = (n.textContent || '').toLowerCase();
    if (/success|ok\b|positive/.test(s) || /success|saved|created|completed|updated|deleted|started/.test(t)) return 'success';
    if (/error|danger|fail|negative/.test(s) || /error|failed|unable|denied|invalid/.test(t)) return 'error';
    if (/warn/.test(s)) return 'warning';
    return 'info';
  }
  var seen = new WeakSet();
  function scan(node) {
    if (!node || node.nodeType !== 1) return;
    var list = node.matches && node.matches(TOAST) ? [node] : [];
    if (node.querySelectorAll) list = list.concat([].slice.call(node.querySelectorAll(TOAST)));
    list.forEach(function (n) {
      if (seen.has(n) || n.closest('.mt-layer')) return;
      var txt = (n.textContent || '').replace(/\s+/g, ' ').trim();
      if (!txt) return;
      seen.add(n);
      var k = kindOf(n);
      toastCbs.forEach(function (cb) { try { cb(k, txt, n); } catch (e) {} });
    });
  }
  function startToasts() {
    new MutationObserver(function (ms) {
      ms.forEach(function (m) { [].forEach.call(m.addedNodes, scan); });
    }).observe(document.body, { childList: true, subtree: true });
  }

  /* ---- keyboard sequences (cheat codes); ignored while typing in a field ---------------------------------- */
  var buf = [];
  document.addEventListener('keydown', function (e) {
    var a = document.activeElement;
    if (a && (/^(input|textarea|select)$/i.test(a.tagName) || a.isContentEditable)) return;
    var k = e.key.length === 1 ? e.key.toUpperCase() : e.key;
    buf.push(k); if (buf.length > 24) buf.shift();
    var s = buf.join(',');
    keyCbs.forEach(function (c) { if (s.slice(-c.seq.length) === c.seq) { buf = []; try { c.fn(); } catch (err) {} } });
  });
  function cheat(keys, fn) {
    var seq = (Array.isArray(keys) ? keys : keys.toUpperCase().split('')).join(',');
    keyCbs.push({ seq: seq, fn: fn });
  }

  /* ---- numbers from Morpheus -------------------------------------------------------------------------------
     Same-origin JSON the logged-in UI can already read, tried in order; falls back to counts printed on the
     dashboard. Cached for 60 s. Every value may be null if the appliance doesn't expose it. */
  var cache = null, cacheAt = 0;
  function getJSON(url) {
    return fetch(url, { credentials: 'same-origin', headers: { Accept: 'application/json', 'X-Requested-With': 'XMLHttpRequest' } })
      .then(function (r) {
        var ct = r.headers.get('content-type') || '';
        if (!r.ok || ct.indexOf('json') < 0) throw new Error('no json');
        return r.json();
      });
  }
  function fromDashboard() {
    var out = {};
    [].forEach.call(document.querySelectorAll('.dashboard-widget, [class*="_stat"], .count-widget, .stat'), function (w) {
      var t = (w.textContent || '').replace(/\s+/g, ' ');
      var re = /(\d[\d,]*)\s*(Groups|Clouds|Clusters|Apps|Instances|Users|Hosts|Alarms|VMs)\b/gi, m;
      while ((m = re.exec(t))) out[m[2].toLowerCase()] = parseInt(m[1].replace(/,/g, ''), 10);
    });
    return out;
  }
  function counts() {
    if (cache && Date.now() - cacheAt < 60000) return Promise.resolve(cache);
    var out = fromDashboard();
    var probes = (MT.probes || []).map(function (p) {
      return getJSON(p.url).then(function (j) { try { var v = p.read(j); if (v != null) out[p.key] = v; } catch (e) {} }).catch(function () {});
    });
    return Promise.all(probes).then(function () { cache = out; cacheAt = Date.now(); return out; });
  }

  /* time of day on the user's own clock: day / dusk / night, written to <html data-mt-tod> for CSS */
  function tod() {
    var h = new Date().getHours();
    var v = h >= 7 && h < 17 ? 'day' : (h >= 17 && h < 20) || (h >= 5 && h < 7) ? 'dusk' : 'night';
    if (root.getAttribute('data-mt-tod') !== v) root.setAttribute('data-mt-tod', v);
    return v;
  }

  var MT = window.MT = {
    version: '0.11.0',
    theme: root.getAttribute('data-theme') || '',
    page: (document.body && document.body.getAttribute('data-page')) || '',
    nonce: window.mtNonce || '',
    reduced: reduced,
    fxOn: fxOn, live: live, _lastFx: fxOn(),
    onFx: function (cb) { fxCbs.push(cb); },
    el: el, layer: layer, every: every, pick: pick, rand: rand,
    onToast: function (cb) { if (!toastCbs.length) startToasts(); toastCbs.push(cb); },
    cheat: cheat, counts: counts, getJSON: getJSON, tod: tod,
    probes: [
      { key: 'instances', url: '/api/instances?max=1', read: function (j) { return j.meta ? j.meta.total : null; } },
      { key: 'clusters', url: '/api/clusters?max=50', read: function (j) { return j.clusters ? j.clusters.length : null; } },
      { key: 'alarms', url: '/api/monitoring/alarms?max=1&status=open', read: function (j) { return j.meta ? j.meta.total : null; } }
    ],
    /* a short-lived element in a layer that removes itself after an animation */
    once: function (parent, html, css, keyframes, opts) {
      var e = el('div', { style: 'position:absolute;' + css }, html);
      parent.appendChild(e);
      var a = e.animate(keyframes, opts);
      a.onfinish = function () { e.remove(); };
      return e;
    }
  };
  document.addEventListener('visibilitychange', function () { if (!document.hidden) tod(); });
  setInterval(tod, 5 * 60000); tod();
})();
