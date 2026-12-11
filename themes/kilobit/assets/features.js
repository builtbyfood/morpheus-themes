/* Kilobit — features.js (v0.12.0)
   A working 90s-style desktop player that lives in the margins of Morpheus, run by the Morpheus Themes runtime
   (window.MT). No audio is ever played: the "signal" is synthesised for the visuals only.
   Original artwork and jokes; no name, mascot, tagline or skin artwork from any real player.

   Windows (drag the main title bar; they move together; positions remembered in this browser):
     Player     time, mini analyzer / oscilloscope (click it to switch), scrolling title, kbps / kHz / stereo,
                seek, volume, balance, ⏮ ▶ ⏸ ⏹ ⏭ ⏏, shuffle, repeat, EQ and PL toggles, shade (_) and close (x).
     Playlist   your instances as the tracks when Morpheus lets the page read them, otherwise an invented
                tracklist; double-click to play.
     Equalizer  ten bands and a preamp that follow the music; click a band to set it (it shapes the visualizer),
                presets, ON and AUTO.
   Behind the page: a full-width spectrum analyzer that follows the player (it stops when you press stop).
   Keys (after clicking the player, never while typing): Z prev, X play, C pause, V stop, B next.
   Morpheus: a success notification scrolls "OK: …" and kicks the bass; an error scrolls "SKIPPED: …" and turns
   the bars red for a moment. Cheats: the up-up-down-down code (disco), ELEVEN, VISUAL. */
(function () {
  var MT = window.MT;
  if (!MT || MT.theme !== 'kilobit' || window.__kbLoaded) return;
  window.__kbLoaded = true;
  var root = document.documentElement;
  var LCD = '#00ff66', DIM = '#0aa84a';

  /* ---- state, remembered per browser ------------------------------------------------------------------ */
  var S = { x: null, y: null, shade: false, pl: true, eq: false, playing: true, track: 0, pos: 0, vol: 72, bal: 0,
            mode: 0, shuffle: false, repeat: true, eqOn: true, eqAuto: true, gains: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], pre: 0, closed: false };
  try { var saved = JSON.parse(localStorage.getItem('kb-state') || '{}'); for (var k in saved) if (k in S) S[k] = saved[k]; } catch (e) {}
  function save() { try { localStorage.setItem('kb-state', JSON.stringify(S)); } catch (e) {} }

  /* ---- tracks: your instances if the page can read them, else an invented album --------------------------- */
  var ALBUM = [
    ['DJ Failover', 'Uptime (Extended Mix)'], ['The Hypervisors', 'Cold Boot Hot Night'], ['Packet Loss', 'Drop It (Jitter Remix)'],
    ['Tammy Ray Raid', 'My Truck, My Dog, My Hypervisor'], ['Load Balancer', 'Four on the Floor, Five Nines'],
    ['The Snapshots', 'Older Than Your Car'], ['Null Route', 'Silence Is Golden'], ['Dusty Snapshot', 'Gone Fishin\' (Change Freeze)'],
    ['MC Jitter', '44.1 kHz Forever'], ['Vapor Concierge', 'Heatwave Protocol'], ['The Rollbacks', 'Take It From the Top'],
    ['Quorum of Three', 'Split Brain Blues'], ['Kernel Sanders', 'Finger Lickin\' Panic'], ['Bit Rot', 'Slowly, Then All at Once']
  ];
  function hash(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function mk(artist, title) { var h = hash(artist + title); return { artist: artist, title: title, len: 150 + h % 240, bpm: 84 + h % 70 }; }
  var tracks = ALBUM.map(function (a) { return mk(a[0], a[1]); }), listName = 'PLAYLIST EDITOR';
  function useNames(list) {
    list = list.filter(Boolean).slice(0, 40);
    if (list.length < 2) return;
    tracks = list.map(function (n) { return mk(n.name, n.status || 'running'); });
    listName = 'PLAYLIST · YOUR INSTANCES';
    if (S.track >= tracks.length) S.track = 0;
    drawList(); setTitle();
  }
  MT.getJSON('/api/instances?max=40').then(function (j) {
    useNames((j.instances || []).map(function (i) { return { name: i.name, status: i.status }; }));
  }).catch(function () {
    var names = [].map.call(document.querySelectorAll('table a[href*="/provisioning/instances/"]'), function (a) { return { name: a.textContent.trim() }; });
    useNames(names);
  });

  /* ---- styles ------------------------------------------------------------------------------------------- */
  var st = document.createElement('style');
  if (MT.nonce) st.nonce = MT.nonce;
  var bev = 'box-shadow:inset 1px 1px 0 #565672,inset -1px -1px 0 #0f0f17,0 0 0 1px #000;';
  var sunk = 'box-shadow:inset 1px 1px 0 #0f0f17,inset -1px -1px 0 #565672;';
  st.textContent = [
    '#kb{position:fixed;width:300px;pointer-events:auto;user-select:none;font:400 11px/1.2 "MT Silkscreen","Courier New",monospace;color:#e8e8f2;filter:drop-shadow(0 8px 18px rgba(0,0,0,.55))}',
    '#kb .w{background:#2b2b39;' + bev + 'padding:3px;margin-bottom:0}',
    '#kb .tb{height:14px;display:flex;align-items:center;gap:6px;cursor:move;padding:0 2px 2px}',
    '#kb .tb .r{flex:1;height:7px;background:repeating-linear-gradient(#b9a96e 0 1px,transparent 1px 3px)}',
    '#kb .tb .t{font-weight:700;letter-spacing:.14em;font-size:9px;color:#e8e8f2}',
    '#kb .tb .b{width:9px;height:9px;background:#45455c;' + bev + 'cursor:pointer;font-size:8px;line-height:8px;text-align:center;color:#e8e8f2}',
    '#kb .lcd{background:#000;' + sunk + 'color:' + LCD + ';font-family:"MT VT323",monospace}',
    '#kb .row{display:flex;gap:4px;align-items:center}',
    '#kb .time{font-size:30px;line-height:30px;width:92px;padding:2px 6px;text-shadow:0 0 6px rgba(0,255,102,.45);cursor:pointer}',
    '#kb canvas.mini{display:block;width:76px;height:18px;cursor:pointer}',
    '#kb .mq{flex:1;min-width:0;height:18px;overflow:hidden;white-space:nowrap;font-size:17px;line-height:18px;padding:0 4px}',
    '#kb .mq span{display:inline-block;padding-left:100%}',
    '#kb .info{font-size:15px;line-height:15px;padding:1px 4px;color:' + DIM + '}#kb .info b{color:' + LCD + ';font-weight:400}',
    '#kb input[type=range]{-webkit-appearance:none;appearance:none;background:transparent;height:12px;margin:0;min-width:0;width:0}',
    '#kb input[type=range]::-webkit-slider-runnable-track{height:6px;background:#000;' + sunk + '}',
    '#kb input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:14px;height:10px;margin-top:-2px;background:linear-gradient(#6a6a88,#3a3a4e);' + bev + '}',
    '#kb input[type=range]::-moz-range-track{height:6px;background:#000}#kb input[type=range]::-moz-range-thumb{width:14px;height:10px;border:0;border-radius:0;background:#55556e}',
    '#kb .tr{display:flex;gap:2px;margin-top:3px}',
    '#kb .btn{min-width:22px;height:16px;padding:0 4px;background:linear-gradient(#45455c,#2f2f40);' + bev + 'cursor:pointer;font:700 9px/16px "MT Silkscreen",monospace;color:#e8e8f2;text-align:center}',
    '#kb .btn:active,#kb .btn.on{' + sunk + 'background:#1c1c27;color:' + LCD + '}',
    '#kb .sp{flex:1}',
    '#kb .list{height:150px;overflow:auto;font-size:16px;line-height:16px;padding:2px 0}',
    '#kb .list div{padding:0 6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:default;display:flex;gap:6px}',
    '#kb .list div span:first-child{flex:1;overflow:hidden;text-overflow:ellipsis}',
    '#kb .list div.cur{color:#fff}#kb .list div.sel{background:#1d36b8}',
    '#kb .eq{display:flex;gap:6px;align-items:flex-end;height:74px;padding:4px 8px 2px}',
    '#kb .band{width:11px;height:62px;position:relative;cursor:ns-resize;background:#000;' + sunk + '}',
    '#kb .band i{position:absolute;left:2px;right:2px;bottom:2px;background:linear-gradient(0deg,#00c83c,#a6e600 55%,#ffd200 75%,#ff3c1e);transition:height .08s linear}',
    '#kb .band b{position:absolute;left:0;right:0;height:3px;background:#d8d8e8}',
    '#kb .lab{display:flex;gap:6px;padding:0 8px 3px;font-size:7px;color:#9a9ab4}#kb .lab span{width:11px;text-align:center}',
    '#kb.shade .full{display:none}#kb .shd{display:none;font-size:15px;padding:0 6px;gap:6px}#kb.shade .shd{display:flex}',
    '#kb-pill{position:fixed;left:12px;bottom:44px;pointer-events:auto;cursor:pointer;padding:3px 8px;background:#2b2b39;' + bev + 'font:700 9px "MT Silkscreen",monospace;color:' + LCD + '}',
    '@media (max-width:899px){#kb,#kb-pill{display:none!important}}'
  ].join('');
  document.head.appendChild(st);

  /* ---- the windows ---------------------------------------------------------------------------------------- */
  var hud = MT.layer('hud');
  var kb = MT.el('div', { id: 'kb' });
  var titleBar = function (t, btns) { return '<div class="tb" data-drag><div class="r"></div><span class="t">' + t + '</span><div class="r"></div>' + (btns || '') + '</div>'; };
  kb.innerHTML =
    '<div class="w main">' + titleBar('KILOBIT', '<span class="b" data-a="shade" title="Shade">_</span><span class="b" data-a="close" title="Close">×</span>') +
      '<div class="full">' +
        '<div class="row"><div class="lcd time" data-a="timemode" title="Click: elapsed / remaining">▶ 00:00</div>' +
        '<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:3px"><div class="lcd mq"><span>KILOBIT</span></div>' +
        '<div class="row"><div class="lcd"><canvas class="mini" width="152" height="36" title="Click: analyzer / oscilloscope / off"></canvas></div>' +
        '<div class="lcd info" style="flex:1;min-width:0;overflow:hidden;white-space:nowrap"><b class="kbps">128</b> kbps <b>44</b> kHz <b class="ster">stereo</b></div></div></div></div>' +
        '<div class="row" style="margin-top:4px"><input type="range" class="vol" min="0" max="100" title="Volume" style="flex:2">' +
        '<input type="range" class="bal" min="-50" max="50" title="Balance" style="flex:1"><span class="btn" data-a="eq">EQ</span><span class="btn" data-a="pl">PL</span></div>' +
        '<input type="range" class="seek" min="0" max="1000" value="0" title="Seek" style="width:100%;display:block;margin-top:3px">' +
        '<div class="tr"><span class="btn" data-a="prev" title="Previous (Z)">|◀</span><span class="btn" data-a="play" title="Play (X)">▶</span>' +
        '<span class="btn" data-a="pause" title="Pause (C)">❚❚</span><span class="btn" data-a="stop" title="Stop (V)">■</span>' +
        '<span class="btn" data-a="next" title="Next (B)">▶|</span><span class="btn" data-a="eject" title="Eject">⏏</span><span class="sp"></span>' +
        '<span class="btn" data-a="shuffle">SHUF</span><span class="btn" data-a="repeat">REP</span></div>' +
      '</div>' +
      '<div class="shd lcd"><span class="stime">00:00</span><span class="smq" style="flex:1;overflow:hidden;white-space:nowrap"></span></div>' +
    '</div>' +
    '<div class="w eqw full">' + titleBar('EQUALIZER') +
      '<div class="row"><span class="btn" data-a="eqon">ON</span><span class="btn" data-a="eqauto">AUTO</span><span class="sp"></span><span class="btn" data-a="preset">PRESETS</span></div>' +
      '<div class="eq"></div><div class="lab"></div></div>' +
    '<div class="w plw full">' + titleBar('<span class="pln">PLAYLIST EDITOR</span>') +
      '<div class="lcd list"></div>' +
      '<div class="row" style="margin-top:3px"><span class="btn" data-a="add">+ADD</span><span class="btn" data-a="rem">-REM</span><span class="btn" data-a="sel">SEL</span>' +
      '<span class="btn" data-a="misc">MISC</span><span class="sp"></span><span class="lcd" style="font-size:15px;padding:0 6px" data-total></span></div></div>';
  hud.appendChild(kb);
  var pill = MT.el('div', { id: 'kb-pill', title: 'Open the player' }, '♪ KILOBIT');
  hud.appendChild(pill);
  var $ = function (s) { return kb.querySelector(s); };

  var BANDS = ['60', '170', '310', '600', '1K', '3K', '6K', '12K', '14K', '16K'];
  $('.eq').innerHTML = '<div class="band pre" title="Preamp"><i></i><b></b></div><span style="width:4px"></span>' +
    BANDS.map(function (b, i) { return '<div class="band" data-i="' + i + '" title="' + b + ' Hz"><i></i><b></b></div>'; }).join('');
  $('.lab').innerHTML = '<span>PRE</span><span style="width:4px"></span>' + BANDS.map(function (b) { return '<span>' + b + '</span>'; }).join('');

  /* placement: in the left margin if there is room, else shaded in the bottom-right corner */
  function place(force) {
    var margin = (innerWidth - 1180) / 2, h = document.getElementById('app-header');
    var top = (h ? h.getBoundingClientRect().bottom : 90) + 12;
    if (force || S.x == null) {
      if (margin >= 316) { S.x = Math.max(8, (margin - 300) / 2); S.y = top; }
      else { S.shade = true; S.x = innerWidth - 312; S.y = innerHeight - 60; }
    }
    S.x = Math.min(Math.max(0, S.x), innerWidth - 300); S.y = Math.min(Math.max(0, S.y), innerHeight - 24);
    kb.style.left = S.x + 'px'; kb.style.top = S.y + 'px';
  }
  function layout() {
    kb.classList.toggle('shade', S.shade);
    $('.eqw').style.display = S.eq && !S.shade ? '' : 'none';
    $('.plw').style.display = S.pl && !S.shade ? '' : 'none';
    kb.style.display = S.closed ? 'none' : '';
    pill.style.display = S.closed ? '' : 'none';
    ['eq', 'pl', 'shuffle', 'repeat', 'eqon', 'eqauto'].forEach(function (a) {
      var on = { eq: S.eq, pl: S.pl, shuffle: S.shuffle, repeat: S.repeat, eqon: S.eqOn, eqauto: S.eqAuto }[a];
      var b = kb.querySelector('[data-a="' + a + '"]'); if (b) b.classList.toggle('on', !!on);
    });
    $('.vol').value = Math.min(100, S.vol); $('.bal').value = S.bal;
  }
  place(); layout();
  addEventListener('resize', function () { place(); });

  /* dragging by any title bar moves the whole stack */
  kb.addEventListener('mousedown', function (e) {
    focusPlayer = true;
    if (!e.target.closest('[data-drag]') || e.target.closest('[data-a]')) return;
    var ox = e.clientX - S.x, oy = e.clientY - S.y;
    function mv(ev) { S.x = ev.clientX - ox; S.y = ev.clientY - oy; place(); }
    function up() { removeEventListener('mousemove', mv); removeEventListener('mouseup', up); save(); }
    addEventListener('mousemove', mv); addEventListener('mouseup', up); e.preventDefault();
  });
  var focusPlayer = false;
  document.addEventListener('mousedown', function (e) { if (!e.target.closest || !e.target.closest('#kb')) focusPlayer = false; });

  /* ---- playback model (no sound; time and a synthetic signal for the visuals) ------------------------------ */
  var stopped = !S.playing && S.pos === 0, remaining = false, msgUntil = 0, msgText = '', redUntil = 0, kick = 0, disco = 0;
  function cur() { return tracks[S.track % tracks.length]; }
  function fmt(t) { t = Math.max(0, Math.floor(t)); return ('0' + Math.floor(t / 60)).slice(-2) + ':' + ('0' + t % 60).slice(-2); }
  function label(i) { var t = tracks[i]; return (i + 1) + '. ' + t.artist + ' - ' + t.title; }
  function setTitle() {
    var t = cur(), txt = msgUntil > Date.now() ? msgText : '*** ' + label(S.track % tracks.length) + ' (' + fmt(t.len).replace(/^0/, '') + ') ***';
    var span = $('.mq span');
    if (span.textContent !== txt) {
      span.textContent = txt;
      span.getAnimations().forEach(function (a) { a.cancel(); });
      if (!MT.reduced) span.animate([{ transform: 'translateX(0)' }, { transform: 'translateX(-100%)' }], { duration: Math.max(6000, txt.length * 180), iterations: Infinity });
    }
    kb.querySelector('.smq').textContent = txt;
  }
  function say(t, ms) { msgText = '*** ' + t + ' ***'; msgUntil = Date.now() + (ms || 8000); setTitle(); setTimeout(setTitle, (ms || 8000) + 50); }
  function play(i) {
    if (i != null) { S.track = (i + tracks.length) % tracks.length; S.pos = 0; }
    S.playing = true; stopped = false; save(); drawList(); setTitle();
  }
  function next(dir) {
    var i = S.shuffle ? Math.floor(Math.random() * tracks.length) : S.track + (dir || 1);
    if (!S.repeat && !S.shuffle && (i >= tracks.length || i < 0)) { act('stop'); return; }
    play(i);
  }
  var JOKES = { eject: 'Nothing to eject. Your ISOs live in Library > Virtual Images', add: 'Drag and drop not supported. Provision an instance instead',
    rem: 'Removing tracks is a change. Raise a ticket', sel: 'Selected: everything. Bold move', misc: 'MISC: sort by uptime, descending' };
  function act(a) {
    switch (a) {
      case 'play': if (stopped) S.pos = 0; play(); break;
      case 'pause': if (!stopped) { S.playing = !S.playing; save(); } break;
      case 'stop': S.playing = false; stopped = true; S.pos = 0; save(); break;
      case 'prev': S.pos > 3 ? (S.pos = 0) : next(-1); break;
      case 'next': next(1); break;
      case 'shade': S.shade = !S.shade; break;
      case 'close': S.closed = true; break;
      case 'eq': S.eq = !S.eq; break;
      case 'pl': S.pl = !S.pl; break;
      case 'shuffle': S.shuffle = !S.shuffle; break;
      case 'repeat': S.repeat = !S.repeat; break;
      case 'eqon': S.eqOn = !S.eqOn; break;
      case 'eqauto': S.eqAuto = !S.eqAuto; break;
      case 'timemode': remaining = !remaining; break;
      case 'preset': preset(); break;
      default: if (JOKES[a]) say(JOKES[a]);
    }
    save(); layout();
  }
  kb.addEventListener('click', function (e) {
    var b = e.target.closest('[data-a]'); if (b) act(b.getAttribute('data-a'));
    if (e.target.classList.contains('mini')) { S.mode = (S.mode + 1) % 3; save(); }
  });
  pill.addEventListener('click', function () { S.closed = false; save(); layout(); place(); });
  $('.vol').addEventListener('input', function (e) { S.vol = +e.target.value; say('VOLUME: ' + S.vol + '%', 1500); save(); });
  $('.bal').addEventListener('input', function (e) { S.bal = +e.target.value; say('BALANCE: ' + (S.bal === 0 ? 'CENTER' : Math.abs(S.bal) + '% ' + (S.bal < 0 ? 'LEFT' : 'RIGHT')), 1500); save(); });
  $('.seek').addEventListener('input', function (e) { S.pos = cur().len * e.target.value / 1000; if (stopped) { stopped = false; S.playing = true; } });

  /* playlist */
  var selected = -1;
  function drawList() {
    var tot = 0;
    $('.list').innerHTML = tracks.map(function (t, i) {
      tot += t.len;
      return '<div data-i="' + i + '" class="' + (i === S.track % tracks.length ? 'cur' : '') + (i === selected ? ' sel' : '') + '"><span>' + esc(label(i)) + '</span><span>' + fmt(t.len).replace(/^0/, '') + '</span></div>';
    }).join('');
    kb.querySelector('.pln').textContent = listName;
    kb.querySelector('[data-total]').textContent = fmt(S.pos).replace(/^0/, '') + '/' + Math.floor(tot / 60) + ':' + ('0' + tot % 60).slice(-2);
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  $('.list').addEventListener('click', function (e) { var r = e.target.closest('[data-i]'); if (r) { selected = +r.getAttribute('data-i'); drawList(); } });
  $('.list').addEventListener('dblclick', function (e) { var r = e.target.closest('[data-i]'); if (r) play(+r.getAttribute('data-i')); });
  drawList();

  /* equalizer */
  var PRESETS = [['FLAT', [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]], ['ROCK', [5, 3, -2, -4, -1, 2, 5, 6, 6, 6]], ['DATACENTER', [9, 8, 6, 2, 0, -2, -4, -6, -8, -9]],
    ['FAN NOISE', [-6, -2, 4, 8, 10, 10, 8, 4, 0, -4]], ['POP', [-1, 2, 4, 5, 4, 0, -1, -1, -1, -1]], ['TECHNO', [8, 6, 0, -4, -3, 0, 6, 8, 8, 7]]];
  var pi = 0;
  function preset() { pi = (pi + 1) % PRESETS.length; S.gains = PRESETS[pi][1].slice(); say('EQ PRESET: ' + PRESETS[pi][0], 2500); save(); }
  $('.eq').addEventListener('mousedown', function (e) {
    var b = e.target.closest('.band'); if (!b) return;
    function setg(ev) {
      var r = b.getBoundingClientRect(), v = Math.round(12 - 24 * (ev.clientY - r.top) / r.height);
      v = Math.max(-12, Math.min(12, v));
      if (b.classList.contains('pre')) S.pre = v; else S.gains[+b.getAttribute('data-i')] = v;
      S.eqAuto = false; layout();
    }
    setg(e);
    function up() { removeEventListener('mousemove', setg); removeEventListener('mouseup', up); save(); }
    addEventListener('mousemove', setg); addEventListener('mouseup', up); e.preventDefault();
  });

  /* ---- the synthetic signal ------------------------------------------------------------------------------- */
  var N = 64, levels = new Float32Array(N), peaks = new Float32Array(N), seed = 1;
  function noise() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
  function signal(t) {
    var tr = cur(), beat = 60 / tr.bpm, ph = (t % beat) / beat, env = Math.exp(-ph * 6);   // kick on every beat
    var hat = Math.exp(-((t + beat / 2) % (beat / 2)) / (beat / 2) * 9);                  // off-beat hi-hat
    var vol = Math.min(S.vol, 110) / 100, live = S.playing && !stopped;
    for (var i = 0; i < N; i++) {
      var f = i / (N - 1), g = 1;
      if (S.eqOn) { var bi = Math.min(9, Math.floor(f * 10)); g = Math.pow(10, (S.gains[bi] + S.pre) / 40); }
      var target = 0;
      if (live) {
        target = (0.75 * env * Math.pow(1 - f, 2.2) + 0.32 * hat * Math.pow(f, 1.5) + 0.22 * (0.5 + 0.5 * Math.sin(t * (1.3 + f * 4) + i)) * (1 - f * 0.4)
          + 0.18 * noise()) * vol * g + kick * Math.pow(1 - f, 3);
      }
      levels[i] += (Math.min(1.2, target) - levels[i]) * (target > levels[i] ? 0.55 : 0.12);
      peaks[i] = Math.max(levels[i], peaks[i] - 0.012);
    }
    kick *= 0.9;
  }

  /* ---- drawing: mini analyzer / oscilloscope, EQ bars, time, seek, big background analyzer --------------- */
  var mini = $('canvas.mini'), mc = mini.getContext('2d');
  var big = null, bc = null;
  var scene = MT.layer('scene');
  if (!MT.reduced) {
    big = MT.el('canvas', { style: 'position:absolute;left:0;bottom:0;width:100%;height:26vh' });
    scene.appendChild(big); bc = big.getContext('2d');
    root.classList.add('kb-live');
  }
  function ramp(f) {
    if (disco > Date.now()) return 'hsl(' + ((f * 300 + Date.now() / 8) % 360) + ',100%,55%)';
    if (redUntil > Date.now()) return f > .5 ? '#ff2a2a' : '#b40000';
    return f < .55 ? '#00c83c' : f < .75 ? '#a6e600' : f < .9 ? '#ffd200' : '#ff3c1e';
  }
  function drawMini(t) {
    var w = mini.width, h = mini.height;
    mc.clearRect(0, 0, w, h);
    if (S.mode === 2) return;
    if (S.mode === 1) {   // oscilloscope
      mc.strokeStyle = LCD; mc.lineWidth = 2; mc.beginPath();
      for (var x = 0; x < w; x++) {
        var k = levels[Math.floor(x / w * N)], y = h / 2 + Math.sin(x * 0.3 + t * 40) * k * h * 0.4 + Math.sin(x * 0.07 + t * 9) * k * h * 0.2;
        x ? mc.lineTo(x, y) : mc.moveTo(x, y);
      }
      mc.stroke(); return;
    }
    var bars = 19, bw = w / bars;
    for (var i = 0; i < bars; i++) {
      var v = levels[Math.floor(i / bars * N)], cells = Math.round(Math.min(1, v) * 8);
      for (var c = 0; c < cells; c++) { mc.fillStyle = ramp(c / 8); mc.fillRect(i * bw + 1, h - (c + 1) * (h / 8) + 1, bw - 2, h / 8 - 1); }
      mc.fillStyle = '#d8d8e8'; mc.fillRect(i * bw + 1, h - Math.min(1, peaks[Math.floor(i / bars * N)]) * h, bw - 2, 2);
    }
  }
  function drawBig() {
    if (!big) return;
    var dpr = Math.min(2, devicePixelRatio || 1), W = big.clientWidth, H = big.clientHeight;
    if (big.width !== Math.round(W * dpr)) { big.width = Math.round(W * dpr); big.height = Math.round(H * dpr); }
    bc.setTransform(dpr, 0, 0, dpr, 0, 0); bc.clearRect(0, 0, W, H);
    var bw = Math.max(10, W / 96), cols = Math.ceil(W / bw), cell = Math.max(4, H / 40), base = H * 0.8;
    for (var i = 0; i < cols; i++) {
      var x = i * bw, mid = Math.abs((x + bw / 2) - W / 2) / (W / 2);          // 0 centre .. 1 edge
      var band = Math.floor((Math.abs(i - cols / 2) / (cols / 2)) * (N - 1));  // low notes in the middle, mirrored
      band = N - 1 - band;
      var v = 1.7 * levels[band] * (0.35 + 0.65 * Math.pow(mid, 1.3)), hpx = Math.min(1, v) * base, cells = Math.floor(hpx / cell);
      for (var c = 0; c < cells; c++) { bc.fillStyle = ramp(c * cell / base); bc.fillRect(x + 1, base - (c + 1) * cell + 1, bw - 3, cell - 2); }
      var pk = Math.min(1, 1.7 * peaks[band] * (0.35 + 0.65 * Math.pow(mid, 1.3))) * base;
      bc.fillStyle = '#d8d8e8'; bc.fillRect(x + 1, base - pk - 4, bw - 3, 2);
      bc.globalAlpha = 0.18; bc.fillStyle = ramp(0.2); bc.fillRect(x + 1, base + 2, bw - 3, Math.min(hpx * 0.35, H - base - 2)); bc.globalAlpha = 1;
    }
  }
  function drawEq() {
    var bands = kb.querySelectorAll('.eq .band');
    [].forEach.call(bands, function (b, j) {
      var g;
      if (j === 0) g = S.pre;
      else if (S.eqAuto && S.playing && !stopped) { var l = levels[Math.floor((j - 1) / 10 * N)]; g = Math.round(-12 + 24 * Math.min(1, l)); }
      else g = S.gains[j - 1];
      var pct = (g + 12) / 24;
      b.firstChild.style.height = (pct * 56) + 'px'; b.lastChild.style.bottom = (pct * 56) + 'px';
    });
  }
  var last = 0, lastTick = performance.now(), frame = 0;
  function loop(now) {
    requestAnimationFrame(loop);
    var dt = (now - lastTick) / 1000; lastTick = now;
    if (S.playing && !stopped) {
      S.pos += Math.min(dt, 1);
      if (S.pos >= cur().len) { S.pos = 0; next(1); }
    }
    if (!MT.live() || S.closed && !big) return;
    if (now - last < 33) return; last = now; frame++;           // ~30 fps is plenty
    var t = now / 1000;
    if (!MT.reduced) signal(t);
    var shown = remaining ? -(cur().len - S.pos) : S.pos;
    var tt = (stopped ? '■ ' : S.playing ? '▶ ' : '❚❚ ') + (shown < 0 ? '-' : '') + fmt(Math.abs(shown));
    var tel = $('.time');
    tel.textContent = tt; kb.querySelector('.stime').textContent = fmt(S.pos);
    tel.style.visibility = (!S.playing && !stopped && frame % 30 < 15) ? 'hidden' : '';   // blink while paused
    if (document.activeElement !== $('.seek')) $('.seek').value = Math.round(S.pos / cur().len * 1000);
    if (!S.closed) { drawMini(t); if (S.eq) drawEq(); }
    drawBig();
    if (frame % 30 === 0) { kb.querySelector('[data-total]').textContent = fmt(S.pos).replace(/^0/, '') + '/' + kb.querySelector('[data-total]').textContent.split('/')[1]; save(); }
    var kbps = kb.querySelector('.kbps'); if (frame % 45 === 0) kbps.textContent = MT.pick(['128', '128', '160', '192', '128', '112']);
  }
  requestAnimationFrame(loop);
  setTitle();

  /* ---- keys: Z X C V B once the player has been clicked, never while typing ------------------------------- */
  document.addEventListener('keydown', function (e) {
    if (!focusPlayer || e.ctrlKey || e.metaKey || e.altKey) return;
    var a = document.activeElement;
    if (a && (/^(input|textarea|select)$/i.test(a.tagName) && a.type !== 'range' || a.isContentEditable)) return;
    var m = { z: 'prev', x: 'play', c: 'pause', v: 'stop', b: 'next' }[e.key.toLowerCase()];
    if (m) { act(m); e.preventDefault(); }
  });

  /* ---- Morpheus notifications ------------------------------------------------------------------------------ */
  MT.onToast(function (kind, text) {
    if (!MT.fxOn()) return;
    var short = text.length > 70 ? text.slice(0, 67) + '…' : text;
    if (kind === 'success') { say('OK: ' + short); kick = 0.9; }
    else if (kind === 'error') { say('SKIPPED: ' + short, 10000); redUntil = Date.now() + 2500; }
  });

  /* ---- cheats ---------------------------------------------------------------------------------------------- */
  MT.cheat(['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'B', 'A'], function () {
    disco = Date.now() + 30000; say('CHEAT: DISCO MODE · 30 SECONDS', 4000); play();
  });
  MT.cheat('ELEVEN', function () { S.vol = 110; save(); layout(); say('VOLUME: 11 · ONE LOUDER', 4000); kick = 1.2; });
  MT.cheat('VISUAL', function () { S.mode = (S.mode + 1) % 3; save(); say('VISUALIZER: ' + ['ANALYZER', 'OSCILLOSCOPE', 'OFF'][S.mode], 2500); });

  MT.onFx(function (on) { if (!on) root.classList.remove('kb-live'); else if (big) root.classList.add('kb-live'); });
})();
