"""Concourse (v0.8.0): through the terminal's glass wall. A jet at the gate with its jet bridge, another taxiing
past, one taking off now and then, a baggage tug with carts, the tower in the distance. Original art; generic
aircraft only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import avi
out = sys.argv[1]
W, H = 1600, 320
css = ("@media (prefers-reduced-motion: no-preference){"
       ".taxi{animation:taxi 70s linear 10s infinite}.tko{animation:tko 113s ease-in 40s infinite}"
       ".tug{animation:tug 47s linear 5s infinite}.bcn{animation:bc 1.2s steps(1,end) infinite}"
       ".cloud{animation:cl 140s linear infinite}.cl2{animation-duration:190s}"
       ".twr{animation:bc 2s steps(1,end) infinite}}"
       "@keyframes taxi{0%{transform:translateX(1800px)}100%{transform:translateX(-500px)}}"
       "@keyframes tko{0%{opacity:0;transform:translate(-400px,0) rotate(0)}1%{opacity:1}10%{transform:translate(600px,0) rotate(0)}"
       "14%{transform:translate(900px,-18px) rotate(-7deg)}22%{opacity:1;transform:translate(1700px,-150px) rotate(-9deg)}22.5%,100%{opacity:0;transform:translate(1700px,-150px)}}"
       "@keyframes tug{0%{transform:translateX(-260px)}100%{transform:translateX(1800px)}}"
       "@keyframes bc{0%{opacity:1}50%{opacity:.2}}"
       "@keyframes cl{from{transform:translateX(0)}to{transform:translateX(-800px)}}")
p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">',
     '<!-- Concourse: the view through the terminal glass (original artwork, MIT; generic aircraft, no airline liveries) -->',
     f'<style>{css}</style>',
     '<defs><linearGradient id="c-sky" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#8fc3ef"/><stop offset="1" stop-color="#dff0fb"/></linearGradient></defs>',
     f'<rect width="{W}" height="{H}" fill="url(#c-sky)"/>']
p.append('<g class="cloud">' + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*0.28:.0f}" fill="#fff" opacity=".8"/>' for x, y, r in ((200,60,70),(700,40,90),(1200,70,60),(1700,50,80),(2200,64,70))) + '</g>')
p.append('<g class="cloud cl2">' + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*0.25:.0f}" fill="#fff" opacity=".55"/>' for x, y, r in ((450,100,60),(1050,90,80),(1650,110,70),(2250,96,60))) + '</g>')
# far field: runway, tower, hangars
p.append(f'<rect x="0" y="182" width="{W}" height="12" fill="#b9c4cf"/><rect x="0" y="186" width="{W}" height="2" fill="#fff" opacity=".6"/>')
p.append('<rect x="1330" y="90" width="12" height="92" fill="#8f9aa8"/><path d="M1314 90 h44 l-6 -22 h-32 z" fill="#5f6b7a"/><rect x="1318" y="72" width="36" height="12" fill="#1f2a3a" opacity=".8"/><circle class="twr" cx="1336" cy="64" r="3" fill="#ff3b3b"/>')
p.append('<path d="M60 182 v-40 q60 -24 120 0 v40 z M200 182 v-30 q50 -18 100 0 v30 z" fill="#c3ccd6"/>')
# taking-off jet on the far runway
tk, Lt = avi.airliner("single", tail="#2f6db5", stripe="#2f6db5")
p.append(f'<g class="tko" opacity="0"><g transform="translate(0,184) scale(.55)">{tk}</g></g>')
# apron
p.append(f'<rect x="0" y="194" width="{W}" height="{H-194}" fill="#9aa5b1"/>')
for x in range(0, W, 120):
    p.append(f'<rect x="{x}" y="250" width="60" height="3" fill="#ffcc00"/>')
# jet at the gate (nose right, toward the terminal side), jet bridge
gj, Lg = avi.airliner("twin", tail="#c8312b", stripe="#c8312b")
p.append(f'<g transform="translate({744 - Lg},262)">{gj}</g>')
p.append('<path d="M760 214 L1040 196 L1040 222 L764 236 Z" fill="#d7dde4" stroke="#aab3bf"/><rect x="750" y="208" width="22" height="32" fill="#c3cbd5"/>'
         '<rect x="900" y="230" width="6" height="40" fill="#8f9aa8"/><rect x="890" y="268" width="26" height="6" fill="#5f6b7a"/>')
p.append('<rect x="780" y="270" width="6" height="12" fill="#ff8a00"/><rect x="820" y="272" width="6" height="10" fill="#ff8a00"/>')  # cones
# taxiing jet crossing behind the gate jet
tx, Lx = avi.airliner("long", tail="#1d8a5a", stripe="#1d8a5a")
p.append(f'<g class="taxi"><g transform="translate(0,226) scale(.7) scale(-1,1)">{tx}<circle class="bcn" cx="{Lx*0.5}" cy="-46" r="3" fill="#ff3b3b"/></g></g>')
# baggage tug and carts in the foreground
cart = '<rect x="0" y="-16" width="38" height="14" rx="2" fill="#5f6b7a"/><rect x="3" y="-22" width="12" height="8" fill="#c8a165"/><rect x="17" y="-24" width="16" height="10" fill="#2f6db5"/><circle cx="7" cy="-1" r="3" fill="#222"/><circle cx="31" cy="-1" r="3" fill="#222"/>'
tug = ('<g class="tug"><g transform="translate(0,300)">' + ''.join(f'<g transform="translate({i*44},0)">{cart}</g>' for i in range(3)) +
       '<g transform="translate(134,0)"><rect x="0" y="-18" width="34" height="16" rx="3" fill="#ffcc00"/><rect x="18" y="-28" width="12" height="12" fill="#1f2329" opacity=".7"/>'
       '<circle class="bcn" cx="22" cy="-31" r="2.4" fill="#ff8a00"/><circle cx="7" cy="-1" r="3.4" fill="#222"/><circle cx="27" cy="-1" r="3.4" fill="#222"/></g></g></g>')
p.append(tug)
# terminal glass: mullions and transoms over everything, faint reflection
p.append(f'<rect width="{W}" height="{H}" fill="#ffffff" opacity=".06"/>')
p.append('<g fill="#2a2f37">' + ''.join(f'<rect x="{x}" y="0" width="10" height="{H}"/>' for x in range(0, W + 1, 200)) +
         f'<rect x="0" y="0" width="{W}" height="10"/><rect x="0" y="150" width="{W}" height="5"/></g>')
p.append(f'<path d="M0 {H} L{W} {H}" stroke="#2a2f37" stroke-width="10"/>')
p.append('</svg>')
open(out, 'w').write(''.join(p)); print('ok')
