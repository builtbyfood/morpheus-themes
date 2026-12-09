/* Neon Coast — features.js (v0.11.0)
   Scripted extras for the Neon Coast theme, run by the Morpheus Themes runtime (window.MT).
   Original artwork and jokes; no game, studio, logo or character from any real game.

   Behind the page (scene layer, same side-weighted mask as the backdrop):
     traffic on the coast road both ways, police chases, a speedboat, banner planes with sysadmin wisdom,
     and at night a helicopter sweeping a searchlight. Truly random timing; paused when the tab is hidden.
   Above the page (HUD layer, only in the empty margins of wide screens, never takes a click except the radio):
     a minimap with a blip per cluster (red when alarms are open), "cash" from your instance count, heat stars
     from open alarms, and a radio with invented stations.
   Reacting to Morpheus: a success notification shows JOB DONE (+cash); an error shows HEAT RISING, flashes
     the edges red and blue and sends a police chase down the road.
   Cheats (type anywhere outside a text field): the classic up-up-down-down code (flamingo traffic), HEATWAVE,
     COOLDOWN, PATCHNOW, NIGHTDRIVE, SUNRISE, RADIO. */
(function () {
  var MT = window.MT;
  if (!MT || MT.theme !== 'neon-coast' || window.__ncLoaded) return;
  window.__ncLoaded = true;
  var PINK = '#ff3e9a', TEAL = '#22e3d3', ORANGE = '#ff8a3d', SUN = '#ffd23f';

  /* ---- styles for everything below (style-src allows inline styles) ------------------------------------ */
  var st = document.createElement('style');
  if (MT.nonce) st.nonce = MT.nonce;
  st.textContent = [
    '.nc-lb-r{animation:nc-lb .5s steps(1,end) infinite}.nc-lb-b{animation:nc-lb .5s steps(1,end) -.25s infinite}',
    '@keyframes nc-lb{0%{opacity:1}50%{opacity:.15}}',
    '.nc-rot{animation:nc-rot .12s linear infinite;transform-box:fill-box;transform-origin:center}@keyframes nc-rot{to{transform:scaleX(-1)}}',
    '.nc-pulse{animation:nc-pulse 1.2s ease-in-out infinite}@keyframes nc-pulse{50%{opacity:.25}}',
    '.nc-map{animation:nc-spin 140s linear infinite;transform-origin:75px 75px}@keyframes nc-spin{to{transform:rotate(360deg)}}',
    '.nc-hud{font-family:"MT Bebas","Bebas Neue",Impact,sans-serif;letter-spacing:.06em}',
    '.nc-radio{pointer-events:auto;cursor:pointer;position:fixed;right:12px;bottom:12px;max-width:min(46vw,560px);white-space:nowrap;overflow:hidden;' +
      'text-overflow:ellipsis;padding:5px 12px 4px;border-radius:14px;background:rgba(20,10,36,.82);border:1px solid ' + TEAL + ';color:#fbeffa;' +
      'font:600 11px/1.4 "MT Poppins",system-ui,sans-serif;letter-spacing:.03em;opacity:.7;transition:opacity .2s}',
    '.nc-radio:hover{opacity:1}.nc-radio b{color:' + PINK + ';font-weight:800}',
    '@media (max-width:1199px){.nc-radio{display:none}}@media (max-width:1479px){.nc-wide{display:none!important}}'
  ].join('');
  document.head.appendChild(st);

  var scene = MT.layer('scene'), hud = MT.layer('hud');

  /* geometry of the backdrop: the 1600x360 artwork drawn 32vh tall, full width, cropped from the top */
  var G = {};
  function measure() {
    var box = innerHeight * 0.32;
    G.s = Math.max(innerWidth / 1600, box / 360);
    G.box = box;
    G.near = 18 * G.s;     // wheels of the near lane, px above the bottom of the window
    G.far = 41 * G.s;      // far lane
    G.sea = 96 * G.s;      // waterline
    G.sky = Math.min(250 * G.s, box * 0.78);
  }
  measure(); addEventListener('resize', measure);

  /* ---- artwork (side views, facing right) --------------------------------------------------------------- */
  function wheels(xs, r) { return xs.map(function (x) { return '<circle cx="' + x + '" cy="' + (36 - r) + '" r="' + r + '" fill="#111"/><circle cx="' + x + '" cy="' + (36 - r) + '" r="' + (r * .5) + '" fill="#c9c2dc"/>'; }).join(''); }
  var ART = {
    coupe: function (c) { return '<path d="M4 30 L6 22 L34 18 L54 8 L84 7 L104 17 L118 21 L120 30 Z" fill="' + c + '"/><path d="M40 18 L56 10 L82 10 L96 18 Z" fill="#1b1440" fill-opacity=".85"/><path d="M112 21 h8 v3 h-8z" fill="#fff6c8"/><path d="M4 23 h5 v3 h-5z" fill="#ff3b3b"/>' + wheels([26, 98], 7); },
    convertible: function (c) { return '<path d="M4 30 L4 21 L44 18 L56 12 L60 18 L118 20 L120 30 Z" fill="' + c + '"/><path d="M56 12 L64 4 L66 5 L60 18 Z" fill="#cfe8f5"/><circle cx="46" cy="12" r="4" fill="#2a1a12"/><path d="M40 10 q6 -6 12 0" stroke="' + SUN + '" stroke-width="2" fill="none"/>' + wheels([26, 98], 7); },
    suv: function (c) { return '<path d="M4 30 L4 12 Q6 6 14 6 L80 6 L96 16 L118 19 L120 30 Z" fill="' + c + '"/><path d="M16 9 L78 9 L90 17 L16 17 Z" fill="#1b1440" fill-opacity=".8"/>' + wheels([26, 96], 8); },
    cruiser: function () { return '<path d="M4 30 L6 21 L32 17 L48 8 L86 8 L102 17 L118 20 L120 30 Z" fill="#f4f4f8"/><path d="M4 23 L120 23 L120 30 L4 30 Z" fill="#14142a"/><path d="M40 17 L52 10 L84 10 L94 17 Z" fill="#1b1440"/><rect x="56" y="3" width="10" height="5" rx="1" fill="#ff2a2a" class="nc-lb-r"/><rect x="66" y="3" width="10" height="5" rx="1" fill="#2a6bff" class="nc-lb-b"/>' + wheels([26, 98], 7); },
    flamingo: function () { return '<g fill="' + PINK + '"><ellipse cx="60" cy="14" rx="20" ry="9"/><path d="M76 12 Q92 2 86 -10 Q84 -16 90 -18 Q98 -18 96 -12 L92 -12 Q90 -6 94 2 Q90 14 76 16 Z"/><path d="M96 -15 l9 3 l-8 2 z" fill="#222"/></g><path d="M56 22 L54 36 M64 22 L68 36" stroke="' + PINK + '" stroke-width="2"/>'; },
    boat: function () { return '<path d="M4 18 L110 18 L118 10 L96 10 L90 4 L52 4 L46 10 L8 10 Z" fill="#f4f4f8"/><path d="M4 18 L110 18 L116 12 L8 12 Z" fill="' + PINK + '"/><path d="M-60 20 Q-30 14 4 18" stroke="#fff" stroke-opacity=".6" stroke-width="3" fill="none"/>'; },
    plane: function (msg) {
      var w = Math.max(200, msg.length * 11 + 30);
      return '<svg width="' + (w + 150) + '" height="44" viewBox="0 0 ' + (w + 150) + ' 44"><rect x="0" y="8" width="' + w + '" height="26" fill="#fbeffa" stroke="' + PINK + '" stroke-width="2"/>' +
        '<text x="' + (w / 2) + '" y="28" text-anchor="middle" font-family="MT Bebas,Impact,sans-serif" font-size="20" letter-spacing="1.5" fill="#2a0f4a">' + esc(msg) + '</text>' +
        '<path d="M' + w + ' 21 L' + (w + 60) + ' 21" stroke="#555" stroke-width="1"/>' +
        '<g transform="translate(' + (w + 60) + ',6)"><path d="M0 16 L10 12 L70 12 Q86 14 86 18 Q86 22 70 22 L10 22 Z" fill="' + TEAL + '"/><path d="M30 12 L44 0 L52 0 L44 12 Z M30 22 L44 34 L52 34 L44 22 Z" fill="' + PINK + '"/><path d="M0 10 L8 4 L12 12 Z" fill="' + PINK + '"/><circle cx="66" cy="16" r="3" fill="#1b1440"/><rect x="86" y="8" width="3" height="20" fill="#ccc" class="nc-rot"/></g></svg>';
    },
    heli: function () { return '<svg width="150" height="60" viewBox="0 0 150 60"><rect x="10" y="4" width="120" height="3" fill="#bbb" class="nc-rot"/><rect x="68" y="7" width="4" height="8" fill="#555"/><path d="M40 15 Q40 34 64 36 L96 36 Q110 34 110 24 Q108 15 90 15 Z" fill="#2b2b3a"/><path d="M92 18 Q106 18 106 26 L92 26 Z" fill="#9fd8ff" fill-opacity=".7"/><path d="M40 22 L4 20 L0 12 L6 12 L12 18 L40 18 Z" fill="#2b2b3a"/><path d="M56 40 L104 40 M64 36 L62 40 M96 36 L98 40" stroke="#555" stroke-width="2"/><circle cx="100" cy="34" r="2" fill="#ff3b3b" class="nc-pulse"/></svg>'; }
  };
  var COLOURS = [PINK, TEAL, ORANGE, SUN, '#9ff0cf', '#ffb3c7', '#b38bff', '#f4f4f8'];
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function carSvg(inner, scale, flip) {
    var w = 124 * scale, h = 40 * scale;
    return '<svg width="' + w + '" height="' + h + '" viewBox="-2 -20 124 58" style="display:block;' + (flip ? 'transform:scaleX(-1)' : '') + '">' + inner + '</svg>';
  }

  /* ---- events on the road, the water and in the sky ---------------------------------------------------- */
  var flamingos = 0;
  function drive(art, lane, speed, delay) {
    var near = lane === 'near', sc = G.s * (near ? 1.15 : .95), w = 124 * sc;
    var bottom = (near ? G.near : G.far) - 2 * sc;
    var from = near ? -w - 20 : innerWidth + 20, to = near ? innerWidth + 20 : -w - 20;
    var dur = Math.abs(to - from) / (speed * G.s) * 1000;
    var e = MT.el('div', { style: 'position:absolute;left:0;bottom:' + bottom + 'px;will-change:transform;z-index:' + (near ? 3 : 2) }, carSvg(art, sc, !near));
    scene.appendChild(e);
    var a = e.animate([{ transform: 'translateX(' + from + 'px)' }, { transform: 'translateX(' + to + 'px)' }], { duration: dur, delay: delay || 0, easing: 'linear', fill: 'both' });
    a.onfinish = function () { e.remove(); };
  }
  function traffic() {
    var lane = Math.random() < .55 ? 'near' : 'far';
    if (flamingos > Date.now()) { drive(ART.flamingo(), lane, 70); return; }
    var kind = MT.pick(['coupe', 'coupe', 'convertible', 'suv']);
    drive(ART[kind](MT.pick(COLOURS)), lane, MT.rand(150, 260));
  }
  function chase() {
    var lane = Math.random() < .5 ? 'near' : 'far';
    drive(ART.coupe(MT.pick([PINK, ORANGE, SUN])), lane, 360);
    drive(ART.cruiser(), lane, 360, 900);
    drive(ART.cruiser(), lane, 360, 1700);
  }
  function boat() {
    var sc = G.s * .55, right = Math.random() < .5, w = 124 * sc;
    var from = right ? -w - 80 : innerWidth + 80, to = right ? innerWidth + 80 : -w - 80;
    MT.once(scene, carSvg(ART.boat(), sc, !right), 'left:0;bottom:' + (G.sea - 6 * sc) + 'px;z-index:1',
      [{ transform: 'translateX(' + from + 'px)' }, { transform: 'translateX(' + to + 'px)' }], { duration: Math.abs(to - from) / (200 * G.s) * 1000, easing: 'linear' });
  }
  var BANNERS = ['PATCH TUESDAY IS COMING', 'YOUR SNAPSHOTS ARE OLDER THAN YOUR CAR', 'IT WAS DNS. IT IS ALWAYS DNS', 'NO CHANGES ON FRIDAY',
    'BACKUPS OR IT DIDN\'T HAPPEN', 'SUNSCREEN + 2FA', 'HAPPY HOUR: 50% OFF DOWNTIME', 'HAVE YOU TRIED TURNING IT OFF AND ON AGAIN',
    'READ THE RELEASE NOTES', 'CHANGE FREEZE STARTS NOW', 'LIVE MIGRATE RESPONSIBLY', 'WHO LEFT A VM RUNNING SINCE 2019?'];
  function plane(msg) {
    msg = msg || MT.pick(BANNERS);
    var e = MT.el('div', { style: 'position:absolute;left:0;bottom:' + G.sky + 'px;transform-origin:left bottom;z-index:1' }, ART.plane(msg));
    e.firstChild.style.transform = 'scale(' + Math.max(.8, G.s * .9) + ')';
    e.firstChild.style.transformOrigin = 'left bottom';
    scene.appendChild(e);
    var w = e.firstChild.getBoundingClientRect().width || 600;
    var a = e.animate([{ transform: 'translate(' + (-w - 20) + 'px,0)' }, { transform: 'translate(' + (innerWidth * .5 - w / 2) + 'px,-8px)', offset: .5 }, { transform: 'translate(' + (innerWidth + 20) + 'px,0)' }],
      { duration: (innerWidth + w) / 70 * 1000, easing: 'linear' });
    a.onfinish = function () { e.remove(); };
  }
  function heli() {
    if (document.documentElement.getAttribute('data-mt-tod') !== 'night') return;
    var side = Math.random() < .5 ? 'left' : 'right';
    var x = side === 'left' ? Math.max(20, (innerWidth - 1180) / 4 - 75) : innerWidth - Math.max(170, (innerWidth - 1180) / 4 + 75);
    var e = MT.el('div', { style: 'position:absolute;left:' + x + 'px;bottom:' + (G.box * .8) + 'px;z-index:1' },
      '<div style="position:absolute;left:30px;top:44px;width:90px;height:' + (G.box * .8) + 'px;transform-origin:50% 0;' +
      'background:linear-gradient(rgba(255,246,200,.35),rgba(255,246,200,0));clip-path:polygon(44% 0,56% 0,100% 100%,0 100%)" class="nc-beam"></div>' + ART.heli());
    scene.appendChild(e);
    var beam = e.firstChild;
    beam.animate([{ transform: 'rotate(-18deg)' }, { transform: 'rotate(18deg)' }], { duration: 3800, iterations: Infinity, direction: 'alternate', easing: 'ease-in-out' });
    var a = e.animate([{ transform: 'translateY(-40vh)', opacity: 0 }, { transform: 'translateY(0)', opacity: 1, offset: .15 },
      { transform: 'translateY(6px)', offset: .5 }, { transform: 'translateY(0)', opacity: 1, offset: .85 }, { transform: 'translateY(-40vh)', opacity: 0 }],
      { duration: 26000, easing: 'ease-in-out' });
    a.onfinish = function () { e.remove(); };
  }

  /* ---- HUD ---------------------------------------------------------------------------------------------- */
  var cash = 0, heatBase = 0, heatTemp = [], clusters = null, alarms = 0;
  function heat() { var now = Date.now(); heatTemp = heatTemp.filter(function (t) { return t > now; }); return Math.min(5, heatBase + heatTemp.length); }
  var stats = MT.el('div', { 'class': 'nc-hud nc-wide', style: 'position:fixed;right:18px;text-align:right;line-height:1' });
  var map = MT.el('div', { 'class': 'nc-hud nc-wide', style: 'position:fixed;left:16px;bottom:48px;width:150px' });
  hud.appendChild(stats); hud.appendChild(map);
  function placeStats() {
    var h = document.getElementById('app-header'), b = h ? h.getBoundingClientRect().bottom : 90;
    stats.style.top = Math.max(70, b + 14) + 'px';
  }
  placeStats(); addEventListener('resize', placeStats);
  function fmt(n) { return '$' + Math.round(n).toLocaleString('en-US'); }
  function drawStats() {
    var h = heat(), stars = '';
    for (var i = 0; i < 5; i++) stars += '<span style="color:' + (i < h ? '#fff' : 'rgba(255,255,255,.18)') + ';text-shadow:' + (i < h ? '0 0 6px ' + PINK : 'none') + ';margin-left:3px">★</span>';
    stats.innerHTML = '<div id="nc-cash" style="font-size:40px;color:#7dffb0;-webkit-text-stroke:1.5px #0b2a1a;text-shadow:3px 3px 0 rgba(0,0,0,.45)">' + fmt(cash) + '</div>' +
      '<div style="font-size:26px;margin-top:2px">' + stars + '</div>';
  }
  function drawMap() {
    var n = clusters == null ? 0 : Math.min(clusters, 12), blips = '', rnd = mulberry(7);
    for (var i = 0; i < n; i++) {
      var a = rnd() * Math.PI * 2, r = 22 + rnd() * 42, x = 75 + Math.cos(a) * r, y = 75 + Math.sin(a) * r, bad = i < Math.min(alarms, n);
      blips += '<rect x="' + (x - 4) + '" y="' + (y - 4) + '" width="8" height="8" rx="2" fill="' + (bad ? '#ff3b3b' : TEAL) + '"' + (bad ? ' class="nc-pulse"' : '') + '/>';
    }
    var roads = '', r2 = mulberry(3);
    for (var k = 0; k < 9; k++) roads += '<path d="M' + (r2() * 150) + ' 0 L' + (r2() * 150) + ' 150" stroke="#3a2a5e" stroke-width="' + (2 + r2() * 4) + '"/>' +
      '<path d="M0 ' + (r2() * 150) + ' L150 ' + (r2() * 150) + '" stroke="#3a2a5e" stroke-width="' + (2 + r2() * 4) + '"/>';
    map.innerHTML = '<svg width="150" height="150" viewBox="0 0 150 150" style="display:block;filter:drop-shadow(0 4px 10px rgba(0,0,0,.5))"><defs><clipPath id="nc-mc"><circle cx="75" cy="75" r="72"/></clipPath></defs>' +
      '<g clip-path="url(#nc-mc)"><rect width="150" height="150" fill="#160c2a"/><g class="nc-map"><path d="M0 110 Q60 96 150 118 L150 150 L0 150 Z" fill="#123a5a"/>' + roads + blips + '</g></g>' +
      '<circle cx="75" cy="75" r="72" fill="none" stroke="' + PINK + '" stroke-width="3"/><path d="M75 66 L82 84 L75 80 L68 84 Z" fill="#fff"/>' +
      '<text x="75" y="14" text-anchor="middle" font-family="MT Bebas,Impact" font-size="13" fill="#fbeffa">N</text></svg>' +
      '<div style="text-align:center;font-size:15px;color:#fbeffa;margin-top:4px;text-shadow:1px 1px 0 #000">' +
      (clusters == null ? 'TURF' : 'TURF · ' + clusters + ' ' + (clusters === 1 ? 'BLOCK' : 'BLOCKS') + (alarms ? ' · <span style="color:#ff6b6b">' + alarms + ' HOT</span>' : '')) + '</div>';
  }
  function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function countUp(to) {
    var from = cash, t0 = performance.now();
    (function step(t) {
      var k = Math.min(1, (t - t0) / 900); cash = from + (to - from) * k; var e = document.getElementById('nc-cash');
      if (e) e.textContent = fmt(cash); if (k < 1) requestAnimationFrame(step);
    })(t0);
  }
  var bonus = 0; try { bonus = parseInt(sessionStorage.getItem('nc-bonus') || '0', 10) || 0; } catch (e) {}
  function refresh() {
    MT.counts().then(function (c) {
      clusters = c.clusters != null ? c.clusters : null;
      alarms = c.alarms || 0; heatBase = Math.min(5, alarms);
      var target = (c.instances || 0) * 1000 + (c.hosts || 0) * 2500 + bonus;
      drawMap(); drawStats(); countUp(target);
    });
  }
  cash = bonus; drawStats(); drawMap(); refresh(); setInterval(function () { if (MT.live()) refresh(); }, 90000);

  /* ---- big centre banners (JOB DONE / HEAT RISING / CHEAT ACTIVATED) ------------------------------------ */
  var lastBanner = 0;
  function banner(title, sub, colour, shadow, ms) {
    if (Date.now() - lastBanner < 2500) return; lastBanner = Date.now();
    var e = MT.el('div', { 'class': 'nc-hud', style: 'position:fixed;left:0;right:0;top:20vh;text-align:center;pointer-events:none' },
      '<div style="font-size:clamp(48px,7vw,104px);line-height:.95;color:' + colour + ';-webkit-text-stroke:2px #1a0d2e;text-shadow:4px 4px 0 ' + shadow + ',0 0 30px ' + shadow + '">' + esc(title) + '</div>' +
      (sub ? '<div style="font-size:clamp(20px,2.4vw,34px);color:#fbeffa;text-shadow:2px 2px 0 #000;margin-top:6px">' + esc(sub) + '</div>' : ''));
    hud.appendChild(e);
    var a = e.animate(MT.reduced ? [{ opacity: 0 }, { opacity: 1, offset: .1 }, { opacity: 1, offset: .85 }, { opacity: 0 }]
      : [{ opacity: 0, transform: 'scale(1.6)' }, { opacity: 1, transform: 'scale(1)', offset: .12 }, { opacity: 1, transform: 'scale(1)', offset: .82 }, { opacity: 0, transform: 'scale(.96)' }],
      { duration: ms || 2600, easing: 'ease-out' });
    a.onfinish = function () { e.remove(); };
  }
  function sirens() {
    var e = MT.el('div', { style: 'position:fixed;inset:0;pointer-events:none' });
    hud.appendChild(e);
    var a = e.animate([{ boxShadow: 'inset 0 0 120px rgba(255,40,40,.55)' }, { boxShadow: 'inset 0 0 120px rgba(40,90,255,.55)' }],
      { duration: 380, iterations: 8, direction: 'alternate' });
    a.onfinish = function () { e.remove(); };
  }

  MT.onToast(function (kind, text) {
    if (!MT.fxOn()) return;
    if (kind === 'success') {
      var gain = 500 * (1 + Math.floor(Math.random() * 10));
      bonus += gain; try { sessionStorage.setItem('nc-bonus', String(bonus)); } catch (e) {}
      banner('JOB DONE', '+' + fmt(gain), SUN, PINK); countUp(cash + gain);
    } else if (kind === 'error') {
      heatTemp.push(Date.now() + 90000); drawStats();
      banner('HEAT RISING', text.length > 60 ? text.slice(0, 57) + '…' : text, '#ff5a5a', '#2a6bff', 3000);
      if (!MT.reduced) { sirens(); chase(); }
    }
  });

  /* ---- radio (text only, no audio; click to change station) ---------------------------------------------- */
  var STATIONS = [
    { name: '103.7 SUNSET FM', items: ['"Midnight on the Causeway" — The Pastel Getaways', '"Neon Tan Lines" — Coral Static', '"Heatwave Protocol" — Vapor Concierge', '"Chrome Flamingo" — Lisa & the Tidelines', '"Rear-View Sunrise" — Night Valet'] },
    { name: '1040 GATOR TALK', items: ['Caller insists it\'s DNS. Host agrees. Ratings soar.', 'Local admin reads release notes; neighbours stunned.', 'Tonight: are snapshots backups? (No.)', 'Listener says ↑↑↓↓←→←→BA still works on the coast.', 'Traffic: heavy on I-95, light on the change board.'] },
    { name: '99.1 KICK BASS', items: ['"Uptime (Extended Mix)" — DJ Failover', '"Four on the Floor, Five Nines" — Load Balancer', '"Packet Loss (Drop It)" — MC Jitter', '"Cold Boot Hot Night" — The Hypervisors'] },
    { name: '88.3 SWAMP COUNTRY', items: ['"My Truck, My Dog, My Hypervisor" — Tammy Ray Raid', '"Long Haul Migration" — The Cutover Boys', '"Gone Fishin\' (Change Freeze)" — Dusty Snapshot', '"Ain\'t No Rollback in Texas" — Wanda Witness'] }
  ];
  var st0 = 0; try { st0 = parseInt(localStorage.getItem('nc-station') || '0', 10) || 0; } catch (e) {}
  var station = st0 % STATIONS.length, track = Math.floor(Math.random() * 5);
  var radio = MT.el('div', { 'class': 'nc-radio', title: 'Neon Coast radio — click to change station (text only, no sound)', role: 'button' });
  hud.appendChild(radio);
  function tune() {
    var s = STATIONS[station];
    radio.innerHTML = '📻 <b>' + esc(s.name) + '</b> · ' + esc(s.items[track % s.items.length]);
  }
  radio.addEventListener('click', function () { station = (station + 1) % STATIONS.length; track = Math.floor(Math.random() * 5); try { localStorage.setItem('nc-station', String(station)); } catch (e) {} tune(); });
  tune(); setInterval(function () { if (MT.live()) { track++; tune(); } }, 80000);

  /* ---- cheats -------------------------------------------------------------------------------------------- */
  function cheatOk(what) { banner('CHEAT ACTIVATED', what, TEAL, PINK, 2200); }
  MT.cheat(['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'B', 'A'], function () {
    flamingos = Date.now() + 60000; cheatOk('FLAMINGO TRAFFIC · 60 SECONDS');
    for (var i = 0; i < 4; i++) setTimeout(traffic, i * 700);
  });
  MT.cheat('HEATWAVE', function () { heatTemp.push(Date.now() + 60000, Date.now() + 60000); drawStats(); cheatOk('HEATWAVE'); sirens(); chase(); });
  MT.cheat('COOLDOWN', function () { heatTemp = []; drawStats(); cheatOk('HEAT CLEARED'); });
  MT.cheat('PATCHNOW', function () { cheatOk('ALL HOSTS PATCHED (NOT REALLY)'); plane('ALL HOSTS PATCHED · NOT REALLY · GO PATCH'); });
  MT.cheat('NIGHTDRIVE', function () { document.documentElement.setAttribute('data-mt-tod', 'night'); cheatOk('NIGHT DRIVE'); setTimeout(heli, 1200); });
  MT.cheat('SUNRISE', function () { document.documentElement.setAttribute('data-mt-tod', 'day'); cheatOk('GOOD MORNING, COAST'); });
  MT.cheat('RADIO', function () { radio.click(); cheatOk(STATIONS[station].name); });

  /* ---- schedule: truly random, paused while hidden / effects off / reduced motion ------------------------ */
  MT.every(5000, 15000, traffic, { first: 1500 });
  MT.every(150000, 360000, chase, { first: MT.rand(45000, 90000) });
  MT.every(80000, 180000, boat, { first: MT.rand(15000, 40000) });
  MT.every(180000, 360000, function () { plane(); }, { first: MT.rand(20000, 45000) });
  MT.every(160000, 300000, heli, { first: MT.rand(30000, 70000) });
  /* the effects switch: clear what's on screen when it goes off */
  MT.onFx(function (on) { if (!on) scene.innerHTML = ''; });
})();
