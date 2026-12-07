"""Nerd Pack scenes (v0.10.0): original artwork for Gear Works, Space Opera, Dungeon Delve and 8-Bit Arcade.
Generic subjects only (gears and beams, invented starships, a dice-and-dungeon table, an invented pixel hero):
no film, game or toy designs, characters, ships, logos or names.
Usage: python3 nerd_scenes.py <themes-dir>   (writes <themes-dir>/<code>/assets/scene.svg for each theme)"""
import sys, os, math, random

ROOT = sys.argv[1]


def write(code, svg):
    d = os.path.join(ROOT, code, 'assets'); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'scene.svg'), 'w').write(svg)


def head(w, h, note, css):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMax slice">'
            f'<!-- {note} (original artwork, MIT) --><style>{css}</style>')


# ------------------------------------------------------------------ Gear Works
def gear(cx, cy, r, teeth, fill, cls, holes=True):
    pts = []
    for i in range(teeth * 2):
        a = math.pi * i / teeth
        rr = r + (5 if i % 2 == 0 else 0)
        a0, a1 = a - math.pi / teeth * 0.45, a + math.pi / teeth * 0.45
        pts += [(cx + rr * math.cos(a0), cy + rr * math.sin(a0)), (cx + rr * math.cos(a1), cy + rr * math.sin(a1))]
    path = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z'
    g = [f'<g class="{cls}" style="transform-origin:{cx}px {cy}px">', f'<path d="{path}" fill="{fill}"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r*0.55:.1f}" fill="#000" opacity=".18"/>']
    if holes and r > 26:
        for k in range(4):
            a = k * math.pi / 2
            g.append(f'<circle cx="{cx + r*0.42*math.cos(a):.1f}" cy="{cy + r*0.42*math.sin(a):.1f}" r="{r*0.12:.1f}" fill="#24262a"/>')
    g.append(f'<path d="M{cx-4} {cy-1.5} h8 v3 h-8 z M{cx-1.5} {cy-4} h3 v8 h-3 z" fill="#111"/>')  # cross axle
    g.append('</g>')
    return ''.join(g)


def beam(x, y, holes, colour="#a0a5a9", dark="#6c6e68", vertical=False):
    L = holes * 16
    w, h = (14, L) if vertical else (L, 14)
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{colour}"/>', f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="none" stroke="{dark}" stroke-width="1"/>']
    for i in range(holes):
        cx, cy = (x + 7, y + 8 + i * 16) if vertical else (x + 8 + i * 16, y + 7)
        s.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="#2b2d30"/>')
    return ''.join(s)


def gear_works():
    W, H = 1600, 300
    css = ("@media (prefers-reduced-motion: no-preference){.cw{animation:cw 8s linear infinite}.ccw{animation:ccw 4s linear infinite}"
           ".cw2{animation:cw 12s linear infinite}.piston{animation:pis 2s ease-in-out infinite}.belt{animation:belt 2s linear infinite}"
           ".lamp{animation:lamp 1.2s steps(1,end) infinite}}"
           "@keyframes cw{to{transform:rotate(360deg)}}@keyframes ccw{to{transform:rotate(-360deg)}}"
           "@keyframes pis{0%,100%{transform:translateY(0)}50%{transform:translateY(-26px)}}"
           "@keyframes belt{from{stroke-dashoffset:0}to{stroke-dashoffset:-24}}@keyframes lamp{0%{opacity:1}50%{opacity:.25}}")
    p = [head(W, H, 'Gear Works: gear train, crank and piston on a beam frame', css)]
    p.append(f'<rect x="0" y="270" width="{W}" height="30" fill="#3a3c40"/>')
    # frame of beams
    p.append(beam(80, 254, 30) + beam(80, 110, 30) + beam(80, 110, 10, vertical=True) + beam(546, 110, 10, vertical=True))
    # gear train: big (r40, 24 teeth) -> small (r20, 12 teeth) at double speed; plus a third
    p.append(gear(180, 190, 40, 24, "#a0a5a9", "cw"))
    p.append(gear(180 + 66, 190, 20, 12, "#d7261e", "ccw"))
    p.append(gear(246 + 50, 190, 26, 16, "#6c6e68", "cw2"))
    # crank and piston: cylinder with a pumping rod
    p.append('<rect x="400" y="140" width="40" height="100" rx="4" fill="#6c6e68"/><rect x="406" y="146" width="28" height="88" rx="3" fill="#3a3c40"/>')
    p.append('<g class="piston"><rect x="410" y="170" width="20" height="44" rx="3" fill="#f7c600"/><rect x="417" y="214" width="6" height="40" fill="#a0a5a9"/></g>')
    # conveyor belt with boxes
    p.append(f'<path d="M620 238 H1480" stroke="#1b1c1f" stroke-width="14" stroke-linecap="round"/>')
    p.append(f'<path class="belt" d="M620 238 H1480" stroke="#55585e" stroke-width="10" stroke-dasharray="12 12" stroke-linecap="round"/>')
    for x in (640, 1460):
        p.append(gear(x, 238, 11, 8, "#a0a5a9", "cw", holes=False))
    for x in range(700, 1460, 140):
        p.append(f'<rect x="{x}" y="206" width="34" height="26" rx="2" fill="#d7261e"/><rect x="{x}" y="206" width="34" height="5" fill="#a51b15"/>')
    p.append(beam(600, 254, 56))
    # pins along the beams
    p.append('<g fill="#0b5ed7">' + ''.join(f'<circle cx="{x}" cy="117" r="3"/>' for x in range(88, 560, 48)) + '</g>')
    p.append('<circle class="lamp" cx="1500" cy="200" r="6" fill="#1f9a3c"/>')
    p.append('</svg>')
    return ''.join(p)


# ------------------------------------------------------------------ Space Opera
def ship(kind, fill="#c9ccd6", glow="#59c3ff"):
    """Invented starships, nose to the right, centred on (0,0)."""
    if kind == "corvette":
        return (f'<path d="M-60 -6 L30 -10 L70 0 L30 10 L-60 6 Z" fill="{fill}"/><path d="M-40 -6 L-10 -22 L10 -22 L0 -8 Z M-40 6 L-10 22 L10 22 L0 8 Z" fill="#8d92a3"/>'
                f'<rect x="-70" y="-5" width="12" height="10" rx="3" fill="{glow}"/><rect x="-86" y="-3" width="18" height="6" rx="3" fill="{glow}" opacity=".5"/>'
                f'<g fill="#ffe7a0">' + ''.join(f'<rect x="{x}" y="-2" width="3" height="2"/>' for x in range(-40, 30, 8)) + '</g>')
    if kind == "freighter":
        return (f'<rect x="-70" y="-18" width="110" height="36" rx="6" fill="#9aa0ae"/><rect x="-60" y="-24" width="40" height="12" fill="#7d8394"/>'
                f'<path d="M40 -14 L64 0 L40 14 Z" fill="#b5bac7"/><rect x="-80" y="-12" width="10" height="24" fill="{glow}"/>'
                f'<g fill="#5f6475">' + ''.join(f'<rect x="{x}" y="-8" width="14" height="16" rx="2"/>' for x in range(-56, 36, 20)) + '</g>')
    return (f'<path d="M-24 0 L10 -6 L26 0 L10 6 Z" fill="{fill}"/><path d="M-14 -4 L-4 -16 L4 -16 Z M-14 4 L-4 16 L4 16 Z" fill="#8d92a3"/>'
            f'<circle cx="-26" cy="0" r="4" fill="{glow}"/>')


def space_opera():
    W, H = 1600, 360
    random.seed(77)
    css = ("@media (prefers-reduced-motion: no-preference){.tw{animation:tw 3s ease-in-out infinite}.tw:nth-of-type(3n){animation-delay:1s}"
           ".s1{animation:s1 70s linear infinite}.s2{animation:s2 110s linear 30s infinite}.s3{animation:s3 45s linear 12s infinite}"
           ".jump{animation:jump 97s ease-in 40s infinite}.dots{animation:dots 97s ease-in 40s infinite}.flash{animation:flash 97s linear 40s infinite}"
           ".ring{animation:ring 60s linear infinite;transform-origin:1200px 150px}}"
           "@keyframes tw{0%,100%{opacity:.9}50%{opacity:.35}}"
           "@keyframes s1{0%{transform:translateX(-200px)}100%{transform:translateX(1800px)}}"
           "@keyframes s2{0%{opacity:0;transform:translateX(1800px) scale(-1,1)}1%{opacity:1}30%{opacity:1;transform:translateX(-300px) scale(-1,1)}30.1%,100%{opacity:0}}"
           "@keyframes s3{0%{transform:translate(-100px,0)}100%{transform:translate(1800px,-60px)}}"
           "@keyframes jump{0%,4%{opacity:0;transform:scaleX(0)}5%{opacity:.9;transform:scaleX(1)}7%{opacity:.9;transform:scaleX(6)}8%,100%{opacity:0;transform:scaleX(6)}}"
           "@keyframes dots{0%,4%{opacity:1}5%,8%{opacity:0}9%,100%{opacity:1}}"
           "@keyframes flash{0%,6.8%{opacity:0}7%{opacity:.5}8%,100%{opacity:0}}")
    p = [head(W, H, 'Space Opera: starfield, ringed planet, invented starships, a hyperspace jump now and then', css)]
    p.append('<defs><radialGradient id="pl" cx=".35" cy=".35"><stop offset="0" stop-color="#e8b04a"/><stop offset="1" stop-color="#7a4a1e"/></radialGradient>'
             '<linearGradient id="neb" x1="0" x2="1"><stop offset="0" stop-color="#3a1f5a" stop-opacity="0"/><stop offset=".5" stop-color="#3a1f5a" stop-opacity=".55"/><stop offset="1" stop-color="#1f3a5a" stop-opacity="0"/></linearGradient></defs>')
    p.append(f'<rect width="{W}" height="{H}" fill="#05060f"/><ellipse cx="700" cy="120" rx="700" ry="90" fill="url(#neb)"/>')
    stars = []
    for _ in range(220):
        x, y = random.randint(0, W), random.randint(0, H)
        stars.append((x, y, random.choice((0.7, 1, 1.4))))
    p.append('<g class="dots">' + ''.join(f'<circle class="tw" cx="{x}" cy="{y}" r="{r}" fill="#fff"/>' for x, y, r in stars) + '</g>')
    # the jump: stars stretch into streaks from the centre
    p.append(f'<g class="jump" opacity="0" style="transform-origin:{W/2}px {H/2}px">' +
             ''.join(f'<rect x="{x-3}" y="{y-0.6}" width="6" height="1.2" fill="#cfe6ff"/>' for x, y, r in stars[:160]) + '</g>')
    p.append(f'<rect class="flash" width="{W}" height="{H}" fill="#cfe6ff" opacity="0"/>')
    # ringed gas giant and two small moons
    p.append('<circle cx="1200" cy="150" r="70" fill="url(#pl)"/>'
             '<g class="ring"><ellipse cx="1200" cy="150" rx="120" ry="22" fill="none" stroke="#e8c88a" stroke-width="5" opacity=".7"/></g>'
             '<circle cx="1050" cy="70" r="10" fill="#9aa0ae"/><circle cx="1330" cy="260" r="6" fill="#c9ccd6"/>')
    # ships
    p.append(f'<g class="s1"><g transform="translate(0,230) scale(1.1)">{ship("corvette")}</g></g>')
    p.append(f'<g class="s2" opacity="0"><g transform="translate(0,300)">{ship("freighter", glow="#ff9a4a")}</g></g>')
    p.append(f'<g class="s3"><g transform="translate(0,120) scale(.8)">{ship("fighter")}</g></g><g class="s3" style="animation-delay:12.6s"><g transform="translate(0,140) scale(.8)">{ship("fighter")}</g></g>')
    p.append('</svg>')
    return ''.join(p)


# ------------------------------------------------------------------ Dungeon Delve
def dungeon_delve():
    W, H = 1600, 300
    random.seed(13)
    css = ("@media (prefers-reduced-motion: no-preference){.fl{animation:fl .9s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:center bottom}"
           ".fl2{animation-duration:1.2s}.glow{animation:glow 1.1s ease-in-out infinite alternate}"
           ".die{animation:die 83s cubic-bezier(.3,.6,.4,1) 20s infinite}.face{animation:face 83s steps(1,end) 20s infinite}"
           ".crit{animation:crit 83s steps(1,end) 20s infinite}}"
           "@keyframes fl{from{transform:scale(1,1)}to{transform:scale(.85,1.12)}}@keyframes glow{from{opacity:.35}to{opacity:.6}}"
           "@keyframes die{0%{opacity:0;transform:translate(-200px,-40px) rotate(0)}0.5%{opacity:1}4%{transform:translate(380px,0) rotate(720deg)}"
           "5%{transform:translate(420px,0) rotate(760deg)}14%{opacity:1;transform:translate(420px,0) rotate(760deg)}15%,100%{opacity:0;transform:translate(420px,0) rotate(760deg)}}"
           "@keyframes face{0%,4.9%{opacity:0}5%,14%{opacity:1}15%,100%{opacity:0}}"
           "@keyframes crit{0%,5.5%{opacity:0}6%,12%{opacity:1}13%,100%{opacity:0}}")
    p = [head(W, H, 'Dungeon Delve: stone dungeon, torches, a d20 rolling now and then', css)]
    p.append(f'<rect width="{W}" height="{H}" fill="#1d1712"/>')
    # stone wall
    for row in range(9):
        y = 40 + row * 26
        off = 0 if row % 2 else 30
        for x in range(-60 + off, W, 60):
            c = random.choice(("#3b322a", "#41372e", "#362e27", "#463b31"))
            p.append(f'<rect x="{x+2}" y="{y+2}" width="56" height="22" rx="3" fill="{c}"/>')
    # arch doorway
    p.append('<path d="M700 280 V150 Q760 90 820 150 V280 Z" fill="#0d0a08"/><path d="M700 280 V150 Q760 90 820 150 V280" fill="none" stroke="#5a4a3a" stroke-width="8"/>')
    # torches
    for tx in (560, 960, 200, 1360):
        p.append(f'<circle class="glow" cx="{tx}" cy="120" r="60" fill="#ff9a3c" opacity=".45"/>'
                 f'<rect x="{tx-4}" y="122" width="8" height="34" fill="#5a3a22"/><rect x="{tx-8}" y="120" width="16" height="6" fill="#3a2a1a"/>'
                 f'<path class="fl" d="M{tx} 88 Q{tx+12} 108 {tx+6} 120 H{tx-6} Q{tx-12} 108 {tx} 88 Z" fill="#ffb347"/>'
                 f'<path class="fl fl2" d="M{tx} 98 Q{tx+6} 110 {tx+3} 120 H{tx-3} Q{tx-6} 110 {tx} 98 Z" fill="#fff1b0"/>')
    # floor (wooden table edge)
    p.append(f'<rect x="0" y="268" width="{W}" height="32" fill="#5a3a22"/><rect x="0" y="268" width="{W}" height="5" fill="#7a5232"/>')
    # treasure chest
    p.append('<g transform="translate(1100,268)"><rect x="-30" y="-30" width="60" height="30" fill="#7a4a22"/><path d="M-30 -30 Q0 -50 30 -30 Z" fill="#8a5a2a"/>'
             '<rect x="-30" y="-32" width="60" height="4" fill="#c9a227"/><rect x="-4" y="-26" width="8" height="10" fill="#c9a227"/></g>')
    # d20: an icosahedron silhouette rolling in; shows 20 and a "CRIT!" flash
    die = ('<polygon points="0,-24 21,-12 21,12 0,24 -21,12 -21,-12" fill="#b0122a"/>'
           '<polygon points="0,-24 21,-12 0,-4 -21,-12" fill="#d0243e"/><polygon points="-21,-12 0,-4 -12,16 -21,12" fill="#8c0e22"/>'
           '<polygon points="21,-12 21,12 12,16 0,-4" fill="#9a1026"/><polygon points="0,-4 12,16 -12,16" fill="#c41c34"/>')
    p.append(f'<g class="die" opacity="0"><g transform="translate(560,244)">{die}'
             '<text class="face" x="0" y="10" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="11" fill="#fff" opacity="0">20</text></g></g>')
    p.append('<text class="crit" x="980" y="200" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="26" fill="#ffd34a" opacity="0">CRITICAL HIT!</text>')
    p.append('</svg>')
    return ''.join(p)


# ------------------------------------------------------------------ 8-Bit Arcade
def px(sprite, x, y, s, palette):
    out = []
    for r, line in enumerate(sprite):
        for c, ch in enumerate(line):
            if ch != '.':
                out.append(f'<rect x="{x + c*s}" y="{y + r*s}" width="{s}" height="{s}" fill="{palette[ch]}"/>')
    return ''.join(out)


HERO = [  # an invented pixel hero: green hood with a gold visor, orange tunic, boots (12x12)
    "....aaaa....",
    "...aaaaaa...",
    "..aabbbbaa..",
    "..abwbbwba..",
    "..aabbbbaa..",
    "...cccccc...",
    "..dccccccd..",
    ".ddccccccdd.",
    ".d.cccccc.d.",
    "...ccc.ccc..",
    "...ee...ee..",
    "..eee...eee.",
]
COIN = ["..yy..", ".yyyy.", "yyooyy", "yyooyy", ".yyyy.", "..yy.."]


def arcade():
    W, H = 1600, 300
    css = ("@media (prefers-reduced-motion: no-preference){.run{animation:run 24s linear infinite}.hop{animation:hop 2.4s ease-in-out infinite}"
           ".coin{animation:coin 1s steps(2,end) infinite}.blink{animation:blink 1s steps(1,end) infinite}.cloud{animation:cloud 60s linear infinite}"
           ".score{animation:blink 2s steps(1,end) infinite}}"
           "@keyframes run{from{transform:translateX(-80px)}to{transform:translateX(1680px)}}"
           "@keyframes hop{0%,35%,100%{transform:translateY(0)}50%{transform:translateY(-56px)}65%{transform:translateY(0)}}"
           "@keyframes coin{0%{transform:scaleX(1)}50%{transform:scaleX(.35)}}@keyframes blink{0%{opacity:1}50%{opacity:0}}"
           "@keyframes cloud{from{transform:translateX(0)}to{transform:translateX(-800px)}}")
    p = [head(W, H, '8-Bit Arcade: an invented pixel hero running a platformer level, coins, INSERT COIN', css)]
    p.append(f'<rect width="{W}" height="{H}" fill="#0b0b1e"/>')
    p.append('<g class="cloud" fill="#2a2a55">' + ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="16"/><rect x="{x+16}" y="{y-12}" width="{w-32}" height="12"/>'
             for x, y, w in ((120, 60, 112), (620, 40, 96), (1100, 70, 128), (1720, 50, 112), (2200, 66, 96))) + '</g>')
    # ground of blocks
    for x in range(0, W, 32):
        p.append(f'<rect x="{x}" y="252" width="32" height="48" fill="#7a3d1c"/><rect x="{x}" y="252" width="32" height="8" fill="#3fbf3f"/>'
                 f'<rect x="{x+2}" y="264" width="12" height="10" fill="#8f4a22"/><rect x="{x+18}" y="280" width="12" height="10" fill="#8f4a22"/>')
    # floating platforms and question-free plain blocks
    for x, y, n in ((300, 170, 4), (900, 150, 3), (1250, 180, 5)):
        for k in range(n):
            p.append(f'<rect x="{x+k*32}" y="{y}" width="32" height="32" fill="#c98a2e"/><rect x="{x+k*32+2}" y="{y+2}" width="28" height="28" fill="none" stroke="#7a4a12" stroke-width="2"/>')
    # coins
    pal = {'y': '#ffd34a', 'o': '#c98a1e'}
    for x, y in ((340, 130), (380, 130), (930, 110), (1290, 140), (1330, 140), (600, 200), (1520, 200)):
        p.append(f'<g class="coin" style="transform-origin:{x+9}px {y+9}px;transform-box:view-box">{px(COIN, x, y, 3, pal)}</g>')
    # the hero
    hp = {'a': '#2f9e6b', 'b': '#1b1b2a', 'w': '#ffe36b', 'c': '#f08a24', 'd': '#ffcc99', 'e': '#5a3a22'}
    p.append(f'<g class="run"><g class="hop">{px(HERO, 0, 204, 4, hp)}</g></g>')
    # HUD
    p.append('<text x="40" y="34" font-family="Courier New,monospace" font-weight="700" font-size="18" fill="#fff">SCORE 004200</text>'
             '<text x="760" y="34" font-family="Courier New,monospace" font-weight="700" font-size="18" fill="#ffd34a">x 37</text>'
             '<text class="blink" x="1340" y="34" font-family="Courier New,monospace" font-weight="700" font-size="18" fill="#ff5a8a">INSERT COIN</text>')
    p.append('</svg>')
    return ''.join(p)


write('gear-works', gear_works())
write('space-opera', space_opera())
write('dungeon-delve', dungeon_delve())
write('arcade-8bit', arcade())
print('ok')
