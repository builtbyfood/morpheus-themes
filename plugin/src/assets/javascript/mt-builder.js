/* Morpheus Themes — theme builder (v0.11.1)
 *
 * Runs entirely in this browser. Opens with #theme-builder (or the "Theme builder" button on User
 * Settings). It previews a theme live on the real page you are on, by recolouring the appliance's own
 * base stylesheet exactly the way themectl.py does, and exports a .mtheme.json pack for themectl.py.
 * Nothing is saved on the server and nobody else sees the preview. Reload the page to drop it.
 */
(function () {
  'use strict';
  if (window.__mtBuilder) { window.__mtBuilder.open(); return; }

  var VERSION = '0.11.1';
  var STORE = 'mt-builder-state';
  var NONCE = window.mtNonce || '';

  // ------------------------------------------------------------------ colour engine (port of themectl.py)
  var HEX_RE = /#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])/g;
  var RGB_RE = /rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*(?:,\s*([\d.]+)(%?)\s*)?\)/g;
  var URL_RE = /url\([^)]*\)/g;
  var DECL_RE = /([;{]\s*)(--[\w-]+|[a-zA-Z-]+)(\s*:\s*)([^;{}]+)/g;

  function hexToRgba(h) {
    h = h.replace('#', '');
    if (h.length === 3 || h.length === 4) h = h.split('').map(function (c) { return c + c; }).join('');
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16),
            h.length === 8 ? parseInt(h.slice(6, 8), 16) / 255 : 1];
  }
  function clamp(v) { return Math.max(0, Math.min(255, Math.round(v))); }
  function fmt(r, g, b, a) {
    r = clamp(r); g = clamp(g); b = clamp(b);
    if (a >= 0.999) return '#' + [r, g, b].map(function (v) { return ('0' + v.toString(16)).slice(-2); }).join('');
    return 'rgba(' + r + ',' + g + ',' + b + ',' + String(+a.toFixed(3)) + ')';
  }
  function hls(r, g, b) {   // same maths as Python colorsys.rgb_to_hls, hue in degrees
    r /= 255; g /= 255; b /= 255;
    var mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, s = 0, h = 0, d = mx - mn;
    if (d !== 0) {
      s = l <= 0.5 ? d / (mx + mn) : d / (2 - mx - mn);
      var rc = (mx - r) / d, gc = (mx - g) / d, bc = (mx - b) / d;
      h = r === mx ? bc - gc : g === mx ? 2 + rc - bc : 4 + gc - rc;
      h = ((h / 6) % 1 + 1) % 1;
    }
    return [h * 360, l, s];
  }
  function fromHls(h, l, s) {
    h = ((h % 360) + 360) % 360 / 360; l = Math.max(0, Math.min(1, l)); s = Math.max(0, Math.min(1, s));
    if (s === 0) return [l * 255, l * 255, l * 255];
    var m2 = l <= 0.5 ? l * (1 + s) : l + s - l * s, m1 = 2 * l - m2;
    function v(hue) {
      hue = ((hue % 1) + 1) % 1;
      if (hue < 1 / 6) return m1 + (m2 - m1) * hue * 6;
      if (hue < 0.5) return m2;
      if (hue < 2 / 3) return m1 + (m2 - m1) * (2 / 3 - hue) * 6;
      return m1;
    }
    return [v(h + 1 / 3) * 255, v(h) * 255, v(h - 1 / 3) * 255];
  }

  function Palette(spec, prot) {
    var self = this;
    this.exact = {};
    Object.keys(spec.exact || {}).forEach(function (k) {
      var a = hexToRgba(k), b = hexToRgba(spec.exact[k]);
      self.exact[fmt(a[0], a[1], a[2], 1)] = [b[0], b[1], b[2]];
    });
    this.stops = (spec.neutrals || [[0, '#000000'], [1, '#ffffff']])
      .map(function (s) { var c = hexToRgba(s[1]); return [+s[0], [c[0], c[1], c[2]]]; })
      .sort(function (a, b) { return a[0] - b[0]; });
    this.nsat = spec.neutralSaturation != null ? +spec.neutralSaturation : 0.16;
    this.accents = (spec.accents || []).map(function (a) {
      var ref = hexToRgba(a.ref || '#01a982'), r = hls(ref[0], ref[1], ref[2]);
      var col = hexToRgba(a.color), c = hls(col[0], col[1], col[2]);
      return { lo: +a.hues[0], hi: +a.hues[1], minSat: a.minSat != null ? +a.minSat : 0.25,
               rl: r[1], rs: Math.max(r[2], 0.01), ch: c[0], cl: c[1], cs: c[2] };
    });
    this.hueShift = +(spec.hueShift || 0); this.satScale = spec.satScale != null ? +spec.satScale : 1;
    this.prot = prot || {}; this.cache = {};
  }
  Palette.prototype.neutral = function (l) {
    var st = this.stops;
    if (l <= st[0][0]) return st[0][1];
    for (var i = 1; i < st.length; i++) {
      if (l <= st[i][0]) {
        var p0 = st[i - 1][0], c0 = st[i - 1][1], p1 = st[i][0], c1 = st[i][1], t = p1 > p0 ? (l - p0) / (p1 - p0) : 0;
        return [c0[0] + (c1[0] - c0[0]) * t, c0[1] + (c1[1] - c0[1]) * t, c0[2] + (c1[2] - c0[2]) * t];
      }
    }
    return st[st.length - 1][1];
  };
  Palette.prototype.mapRgb = function (r, g, b) {
    var solid = fmt(r, g, b, 1);
    if (this.exact[solid]) return this.exact[solid];
    if (this.prot[solid]) return [r, g, b];
    var x = hls(r, g, b), h = x[0], l = x[1], s = x[2];
    if (s < this.nsat || l < 0.03 || l > 0.985) return this.neutral(l);
    for (var i = 0; i < this.accents.length; i++) {
      var ac = this.accents[i], inside = ac.lo <= ac.hi ? (h >= ac.lo && h <= ac.hi) : (h >= ac.lo || h <= ac.hi);
      if (inside && s >= ac.minSat) return fromHls(ac.ch, ac.cl + (l - ac.rl), ac.cs * Math.min(1.6, s / ac.rs));
    }
    return fromHls(h + this.hueShift, l, s * this.satScale);
  };
  Palette.prototype.map = function (r, g, b, a) {
    var k = r + ',' + g + ',' + b;
    if (!this.cache[k]) this.cache[k] = this.mapRgb(r, g, b);
    var c = this.cache[k];
    return fmt(c[0], c[1], c[2], a);
  };
  function recolourPlain(text, pal) {
    return text.replace(HEX_RE, function (m) { var c = hexToRgba(m); return pal.map(c[0], c[1], c[2], c[3]); })
               .replace(RGB_RE, function (m, r, g, b, a, pct) {
                 var al = a == null ? 1 : (+a) / (pct ? 100 : 1);
                 return pal.map(+r, +g, +b, al);
               });
  }
  function recolourValue(v, pal) {
    var out = '', last = 0;
    v.replace(URL_RE, function (m, off) { out += recolourPlain(v.slice(last, off), pal) + m; last = off + m.length; return m; });
    return out + recolourPlain(v.slice(last), pal);
  }
  function recolourCss(css, pal) {
    return css.replace(DECL_RE, function (m, a, b, c, d) { return a + b + c + recolourValue(d, pal); });
  }

  // tiny brace parser for style.css (same rules as themectl.py)
  function parseRules(css) {
    var rules = [], i = 0, n = css.length;
    while (i < n) {
      var j = css.indexOf('{', i); if (j < 0) break;
      var semi = css.indexOf(';', i);
      if (semi >= 0 && semi < j) { i = semi + 1; continue; }
      var pre = css.slice(i, j).trim(), depth = 1, k = j + 1, q = null;
      while (k < n && depth) {
        var ch = css[k];
        if (q) { if (ch === '\\') k++; else if (ch === q) q = null; }
        else if (ch === '"' || ch === "'") q = ch;
        else if (ch === '{') depth++;
        else if (ch === '}') depth--;
        k++;
      }
      var body = css.slice(j + 1, k - 1);
      rules.push([pre, body, pre.charAt(0) === '@' && body.indexOf('{') >= 0 ? parseRules(body) : null]);
      i = k;
    }
    return rules;
  }
  var THEME_HPE_RE = /\[data-theme=["']?hpe["']?\]/g;
  function canon(s) { return s.replace(/[\s"']/g, ''); }
  function tokenCss(style, code, dark, pal) {
    var rules = parseRules(style.replace(/\/\*[\s\S]*?\*\//g, '')), out = [];
    var want = dark ? ['[data-mode=dark]', ':root[data-mode=dark]']
                    : [':root,[data-mode=auto],[data-mode=light]', ':root[data-mode=light]', '[data-mode=light]'];
    for (var i = 0; i < rules.length; i++) {
      var r = rules[i];
      if (!r[2] && want.indexOf(canon(r[0])) >= 0) {
        var decls = r[1].split(';').filter(function (d) {
          var p = d.indexOf(':'); if (p < 0) return false;
          var name = d.slice(0, p).trim(), val = d.slice(p + 1);
          return name.indexOf('--') === 0 && (/#[0-9a-fA-F]{3}/.test(val) || /rgba?\(/.test(val));
        }).map(function (d) { var p = d.indexOf(':'); return d.slice(0, p).trim() + ':' + recolourValue(d.slice(p + 1).trim(), pal); });
        if (decls.length) out.push(':root[data-theme="' + code + '"]{' + decls.join(';') + '}');
        break;
      }
    }
    (function walk(rs, wraps) {
      rs.forEach(function (r) {
        if (r[2]) walk(r[2], wraps.concat([r[0]]));
        else if (THEME_HPE_RE.test(r[0])) {
          THEME_HPE_RE.lastIndex = 0;
          var block = r[0].replace(THEME_HPE_RE, '[data-theme="' + code + '"]') + '{' + recolourCss('{' + r[1], pal).slice(1) + '}';
          for (var w = wraps.length - 1; w >= 0; w--) block = wraps[w] + '{' + block + '}';
          out.push(block);
        }
        THEME_HPE_RE.lastIndex = 0;
      });
    })(rules, []);
    return out.join('\n');
  }

  // ------------------------------------------------------------------ effect presets (pure CSS, click-through)
  var EFFECTS = {
    none: { name: 'None', css: '' },
    snow: { name: 'Falling snow', css:
      'html[data-theme="@"]::after{content:"";position:fixed;inset:0;z-index:2147482999;pointer-events:none;opacity:.7;' +
      'background-image:radial-gradient(circle,rgba(255,255,255,.95) 0 1.6px,transparent 2.2px),radial-gradient(circle,rgba(255,255,255,.8) 0 2.4px,transparent 3px);' +
      'background-size:190px 190px,310px 310px;background-position:0 0,60px 90px}\n' +
      '@media (prefers-reduced-motion: no-preference){html[data-theme="@"]::after{animation:mt-@-snow 22s linear infinite}}\n' +
      '@keyframes mt-@-snow{to{background-position:40px 570px,0 1020px}}' },
    scanlines: { name: 'CRT scanlines', css:
      'html[data-theme="@"]::after{content:"";position:fixed;inset:0;z-index:2147482999;pointer-events:none;' +
      'background:repeating-linear-gradient(0deg,rgba(0,0,0,.22) 0 1px,transparent 1px 3px),radial-gradient(ellipse at center,transparent 60%,rgba(0,0,0,.45) 100%)}' },
    stars: { name: 'Starfield', css:
      'html[data-theme="@"]::after{content:"";position:fixed;inset:0;z-index:2147482999;pointer-events:none;opacity:.5;' +
      'background-image:radial-gradient(circle,#fff 0 1px,transparent 1.5px),radial-gradient(circle,rgba(200,215,255,.9) 0 .8px,transparent 1.3px);' +
      'background-size:233px 233px,157px 157px;background-position:13px 47px,71px 11px}\n' +
      '@media (prefers-reduced-motion: no-preference){html[data-theme="@"]::after{animation:mt-@-drift 120s linear infinite}}\n' +
      '@keyframes mt-@-drift{to{background-position:-220px 47px,-86px 11px}}' },
    grid: { name: 'Neon horizon grid', css:
      'html[data-theme="@"]::after{content:"";position:fixed;left:-25vw;right:-25vw;bottom:-6vh;height:42vh;z-index:2147482999;pointer-events:none;opacity:.16;' +
      'background:repeating-linear-gradient(90deg,var(--mt-accent-2,#0ff) 0 1px,transparent 1px 70px),repeating-linear-gradient(0deg,var(--mt-accent,#f0f) 0 1px,transparent 1px 44px);' +
      'transform:perspective(320px) rotateX(62deg);transform-origin:50% 100%}\n' +
      '@media (prefers-reduced-motion: no-preference){html[data-theme="@"]::after{animation:mt-@-roll 3s linear infinite}}\n' +
      '@keyframes mt-@-roll{to{background-position:0 0,0 44px}}' },
    hazard: { name: 'Hazard stripe', css:
      'html[data-theme="@"]::after{content:"";position:fixed;left:0;right:0;top:0;height:6px;z-index:2147483000;pointer-events:none;' +
      'background:repeating-linear-gradient(-45deg,var(--mt-accent,#f5c400) 0 14px,#111 14px 28px)}\n' +
      '@media (prefers-reduced-motion: no-preference){html[data-theme="@"]::after{animation:mt-@-march 1.2s linear infinite}}\n' +
      '@keyframes mt-@-march{to{background-position:39.6px 0}}' }
  };

  // ------------------------------------------------------------------ state
  var DEFAULTS = {
    name: 'My Theme', code: 'my-theme', base: 'hpedark',
    bg: '#101418', panel: '#151a20', raised: '#262d36', muted: '#7a8592', text: '#f2f4f7',
    accent: '#ff7a1a', link: '#ffb347', accent2: '#00e5ff', effect: 'none', css: ''
  };
  var LIGHT_DEFAULTS = { bg: '#ffffff', panel: '#f0f2f3', raised: '#e9e7e7', muted: '#767676', text: '#333333' };
  var state = load();
  function load() {
    try { var s = JSON.parse(sessionStorage.getItem(STORE) || 'null'); if (s) return Object.assign({}, DEFAULTS, s); } catch (e) {}
    return Object.assign({}, DEFAULTS);
  }
  function save() { try { sessionStorage.setItem(STORE, JSON.stringify(state)); } catch (e) {} }
  function slug(s) { return (s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').replace(/^([^a-z])/, 't-$1').slice(0, 40) || 'my-theme'; }

  function spec() {
    var dark = state.base === 'hpedark';
    var neutrals = dark
      ? [[0, '#000000'], [0.11, state.bg], [0.133, state.panel], [0.22, state.raised], [0.5, state.muted], [1, state.text]]
      : [[0, '#000000'], [0.27, state.text], [0.46, state.muted], [0.91, state.raised], [0.95, state.panel], [1, state.bg]];
    return {
      code: state.code, name: state.name, description: 'Made with the Morpheus Themes builder ' + VERSION,
      base: state.base, dark: dark, neutrals: neutrals,
      accents: [{ hues: [140, 195], minSat: 0.3, color: state.accent, ref: '#01a982' }],
      exact: dark ? { '#1ed8ae': state.link } : { '#146e97': state.link },
      vars: { '--mt-accent': state.accent, '--mt-accent-2': state.accent2, '--mt-bg': state.bg, '--mt-fg': state.text }
    };
  }
  function effectsCss() { var e = EFFECTS[state.effect] || EFFECTS.none; return e.css.replace(/@/g, state.code); }

  // ------------------------------------------------------------------ base css (fetched once per base)
  var cache = {};
  function fetchText(u) { return fetch(u, { credentials: 'same-origin' }).then(function (r) { if (!r.ok) throw new Error(u + ' ' + r.status); return r.text(); }); }
  function base(b) {
    if (cache[b]) return cache[b];
    var styleLink = document.querySelector('link[href*="/assets/style-"]');
    cache[b] = Promise.all([
      fetchText('/assets/themes/' + b + '/app.css'),
      styleLink ? fetchText(styleLink.getAttribute('href')) : Promise.resolve(''),
      fetchText('/assets/themes/' + b + '/theme-vars.css').catch(function () { return ''; })
    ]).then(function (r) {
      var prot = {};
      r[2].split('\n').forEach(function (line) {
        if (/status/i.test(line)) (line.match(HEX_RE) || []).forEach(function (h) { var c = hexToRgba(h); prot[fmt(c[0], c[1], c[2], 1)] = 1; });
      });
      return { app: r[0], style: r[1], prot: prot };
    });
    return cache[b];
  }

  // ------------------------------------------------------------------ preview
  var previewEl = null, original = null, busy = false, again = false;
  function apply() {
    if (busy) { again = true; return; }
    busy = true; status('Recolouring…');
    state._active = true; save();   // re-opens on the next page while the preview is on
    var t0 = performance.now(), sp = spec();
    base(state.base).then(function (b) {
      var pal = new Palette(sp, b.prot);
      var css = recolourCss(b.app, pal) + '\n' + tokenCss(b.style, sp.code, sp.dark, pal) + '\n' +
        ':root[data-theme="' + sp.code + '"]{' + Object.keys(sp.vars).map(function (k) { return k + ':' + sp.vars[k]; }).join(';') + '}\n' +
        (state.effect !== 'none' ? ':root[data-theme="' + sp.code + '"]{--mt-fx:1}\n' : '') +
        effectsCss().replace(/html\[data-theme="/g, 'html:not(.mt-fx-off)[data-theme="') + '\n' + (state.css || '');
      // stylesheet links only: the first /assets/themes/ link on a page is usually the favicon
      var links = [].slice.call(document.querySelectorAll('link[rel="stylesheet"][href*="/assets/themes/"], link#mt-newui'));
      if (!original) original = { theme: document.documentElement.dataset.theme, mode: document.documentElement.dataset.mode, links: links };
      links.forEach(function (l) { l.disabled = true; });
      if (!previewEl) { previewEl = document.createElement('style'); previewEl.id = 'mt-preview'; if (NONCE) previewEl.nonce = NONCE; document.head.appendChild(previewEl); }
      previewEl.textContent = css;
      want = { theme: sp.code, mode: sp.dark ? 'dark' : 'light' };
      hold();
      status('Preview: ' + sp.name + ' (' + Math.round(performance.now() - t0) + ' ms) — only you see this');
    }).catch(function (e) { status('Could not load the base theme: ' + e.message); })
      .then(function () { busy = false; if (again) { again = false; apply(); } });
  }
  // The React shell rewrites <html data-theme/data-mode> after load; keep ours while previewing.
  var want = null, watcher = null;
  function hold() {
    var r = document.documentElement;
    if (!want) return;
    if (r.dataset.theme !== want.theme) r.dataset.theme = want.theme;
    if (r.dataset.mode !== want.mode) r.dataset.mode = want.mode;
    if (!watcher) {
      watcher = new MutationObserver(function () { if (want) hold(); });
      watcher.observe(r, { attributes: true, attributeFilter: ['data-theme', 'data-mode'] });
    }
  }
  function stopPreview() {
    state._active = false; save();
    want = null;
    if (watcher) { watcher.disconnect(); watcher = null; }
    if (previewEl) { previewEl.remove(); previewEl = null; }
    if (original) {
      (original.links || []).forEach(function (l) { l.disabled = false; });
      document.documentElement.dataset.theme = original.theme;
      if (original.mode) document.documentElement.dataset.mode = original.mode;
      original = null;
    }
    status('Preview off — back to your own theme');
  }

  // ------------------------------------------------------------------ export / import
  function pack() {
    var sp = spec();
    return {
      format: 'morpheus-themes-pack', formatVersion: 1, builder: VERSION, created: new Date().toISOString(),
      theme: sp,
      files: { 'theme.css': state.css || '', 'effects.css': effectsCss() },
      builderState: state
    };
  }
  function download() {
    var blob = new Blob([JSON.stringify(pack(), null, 2) + '\n'], { type: 'application/json' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = state.code + '.mtheme.json';
    document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500);
    status('Saved ' + a.download + ' — install it with themectl.py (see the README)');
  }
  function importFile(file) {
    var rd = new FileReader();
    rd.onload = function () {
      try {
        var p = JSON.parse(rd.result);
        if (p.format !== 'morpheus-themes-pack') throw new Error('not a theme pack');
        if (p.builderState) state = Object.assign({}, DEFAULTS, p.builderState);
        else {
          var t = p.theme, n = t.neutrals || [];
          state = Object.assign({}, DEFAULTS, { name: t.name, code: t.code, base: t.base || 'hpedark', accent: (t.accents && t.accents[0] && t.accents[0].color) || DEFAULTS.accent,
            css: (p.files && p.files['theme.css']) || '' });
          if (t.dark !== false && n.length >= 6) Object.assign(state, { bg: n[1][1], panel: n[2][1], raised: n[3][1], muted: n[4][1], text: n[5][1] });
        }
        save(); render(); apply(); status('Loaded ' + file.name);
      } catch (e) { status('Could not read that file: ' + e.message); }
    };
    rd.readAsText(file);
  }

  // ------------------------------------------------------------------ panel
  var panel = null, statusEl = null;
  function status(t) { if (statusEl) statusEl.textContent = t; }
  function h(tag, attrs, kids) {
    var e = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) { if (k === 'style') e.style.cssText = attrs[k]; else if (k.indexOf('on') === 0) e[k] = attrs[k]; else e.setAttribute(k, attrs[k]); });
    (kids || []).forEach(function (c) { e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return e;
  }
  var timer = null;
  function changed(key, val) {
    state[key] = val;
    if (key === 'name' && (!state._codeTouched)) { state.code = slug(val); var ci = panel.querySelector('[data-k=code]'); if (ci) ci.value = state.code; }
    if (key === 'code') { state.code = slug(val); state._codeTouched = true; }
    if (key === 'base') {
      var d = val === 'hpedark' ? { bg: DEFAULTS.bg, panel: DEFAULTS.panel, raised: DEFAULTS.raised, muted: DEFAULTS.muted, text: DEFAULTS.text } : LIGHT_DEFAULTS;
      Object.assign(state, d); render();
    }
    save(); clearTimeout(timer); timer = setTimeout(apply, 250);
  }
  function row(label, input) { return h('label', { style: 'display:flex;align-items:center;justify-content:space-between;gap:8px;margin:5px 0;font-size:12px' }, [h('span', {}, [label]), input]); }
  function colour(key, label) {
    var i = h('input', { type: 'color', 'data-k': key, style: 'width:56px;height:24px;padding:0;border:1px solid #888;background:none;cursor:pointer' });
    i.value = state[key]; i.oninput = function () { changed(key, i.value); };
    return row(label, i);
  }
  function text(key, label) {
    var i = h('input', { type: 'text', 'data-k': key, style: 'width:170px;padding:3px 6px;font-size:12px;background:#0b0e13;color:#e6e9ee;border:1px solid #3a4250' });
    i.value = state[key]; i.oninput = function () { changed(key, i.value); };
    return row(label, i);
  }
  function select(key, label, opts) {
    var s = h('select', { 'data-k': key, style: 'width:182px;padding:3px;font-size:12px;background:#0b0e13;color:#e6e9ee;border:1px solid #3a4250' });
    Object.keys(opts).forEach(function (v) { var o = h('option', { value: v }, [opts[v]]); if (state[key] === v) o.selected = true; s.appendChild(o); });
    s.onchange = function () { changed(key, s.value); };
    return row(label, s);
  }
  function btn(label, fn, primary) {
    return h('button', { type: 'button', onclick: fn, style: 'flex:1;padding:6px 8px;font:600 12px system-ui,sans-serif;cursor:pointer;border-radius:4px;' +
      (primary ? 'background:#ff7a1a;color:#111;border:1px solid #ff7a1a' : 'background:#1c222c;color:#e6e9ee;border:1px solid #3a4250') }, [label]);
  }
  function render() {
    if (!panel) return;
    var body = panel.querySelector('.mt-b-body'); body.innerHTML = '';
    var dark = state.base === 'hpedark';
    var css = h('textarea', { 'data-k': 'css', spellcheck: 'false', placeholder: 'html[data-theme="' + state.code + '"] h1.title { … }',
      style: 'width:100%;height:110px;margin-top:4px;font:11px/1.4 Consolas,monospace;background:#0b0e13;color:#e6e9ee;border:1px solid #3a4250;resize:vertical' });
    css.value = state.css; css.oninput = function () { changed('css', css.value); };
    var file = h('input', { type: 'file', accept: '.json', style: 'display:none', onchange: function () { if (file.files[0]) importFile(file.files[0]); } });
    [
      text('name', 'Name'), text('code', 'Code'),
      select('base', 'Base', { hpedark: 'Dark (built on HPE dark)', hpe: 'Light (built on HPE)' }),
      h('div', { style: 'margin:10px 0 2px;font:700 11px system-ui;letter-spacing:.08em;text-transform:uppercase;color:#9aa4b2' }, ['Surfaces']),
      colour('bg', 'Page background'), colour('panel', 'Panels'), colour('raised', dark ? 'Raised / borders' : 'Borders'),
      colour('muted', 'Muted text'), colour('text', 'Text'),
      h('div', { style: 'margin:10px 0 2px;font:700 11px system-ui;letter-spacing:.08em;text-transform:uppercase;color:#9aa4b2' }, ['Colour']),
      colour('accent', 'Accent (buttons, nav)'), colour('link', 'Links'), colour('accent2', 'Second accent'),
      select('effect', 'Effect', Object.keys(EFFECTS).reduce(function (o, k) { o[k] = EFFECTS[k].name; return o; }, {})),
      h('div', { style: 'margin:10px 0 2px;font:700 11px system-ui;letter-spacing:.08em;text-transform:uppercase;color:#9aa4b2' }, ['Extra CSS']), css,
      h('div', { style: 'display:flex;gap:6px;margin-top:10px' }, [btn('Preview', apply), btn('Stop preview', stopPreview)]),
      h('div', { style: 'display:flex;gap:6px;margin-top:6px' }, [btn('Save pack…', download, true), btn('Open pack…', function () { file.click(); })]),
      file
    ].forEach(function (e) { body.appendChild(e); });
  }
  function open() {
    if (panel) { panel.style.display = 'block'; return; }
    panel = h('div', { id: 'mt-builder', style: 'position:fixed;top:70px;right:16px;width:300px;max-height:calc(100vh - 100px);overflow:auto;z-index:2147483002;' +
      'background:#141820;color:#e6e9ee;border:1px solid #3a4250;border-radius:8px;box-shadow:0 12px 40px rgba(0,0,0,.6);font:13px system-ui,sans-serif;padding:0 12px 12px' }, [
      h('div', { style: 'position:sticky;top:0;display:flex;align-items:center;justify-content:space-between;padding:10px 0 8px;background:#141820;border-bottom:1px solid #2a3140' }, [
        h('strong', { style: 'font-size:13px' }, ['Theme builder ' + VERSION]),
        h('button', { type: 'button', title: 'Close (the preview stays until you stop it or reload)', onclick: function () { panel.style.display = 'none'; },
          style: 'background:none;border:0;color:#9aa4b2;font-size:18px;cursor:pointer' }, ['×'])
      ]),
      h('div', { class: 'mt-b-body' }),
      (statusEl = h('div', { style: 'margin-top:8px;font-size:11px;color:#9aa4b2;min-height:28px' }, ['Changes preview on this page. Browse to other pages; the builder remembers your settings for this tab.']))
    ]);
    document.body.appendChild(panel);
    render();
  }

  window.__mtBuilder = { open: open, apply: apply, stop: stopPreview, pack: pack, engine: { Palette: Palette, recolourCss: recolourCss, tokenCss: tokenCss } };
  open();
  if (state._active) apply();
})();
