"""avi.py (v1.0.1) - original aviation artwork helpers shared by the Flight Deck and Concourse
scene generators. Generic aircraft and cockpit drawings only: no real aircraft model, livery or mark."""

import random


def airliner(kind="single", body="#f4f6fa", belly="#c9d0dc", tail="#1e4fa0", stripe="#1e4fa0",
             window="#2b3a55", engine="#aab3c2", gear=True):
    """Side profile of a generic airliner, nose to the right, wheels at y=0, origin at the tail end.
    kind: single (single-aisle), twin (twin-aisle), freighter (no windows, cargo door), long (longer twin)."""
    L = {"single": 150, "twin": 210, "freighter": 200, "long": 240}[kind]
    H = {"single": 18, "twin": 25, "freighter": 25, "long": 25}[kind]
    y0 = -16 - H  # fuselage top
    p = []
    # tail fin and stabiliser
    p.append(f'<path d="M6 {y0+4} L-2 {y0-H*1.35} L{L*0.12} {y0-H*1.35} L{L*0.2} {y0+4} Z" fill="{tail}"/>')
    p.append(f'<path d="M2 {y0+H*0.55} L{L*0.16} {y0+H*0.4} L{L*0.18} {y0+H*0.6} Z" fill="{belly}"/>')
    # fuselage: blunt tail cone, straight body, rounded nose
    p.append(f'<path d="M0 {y0+H*0.35} Q2 {y0} {L*0.12} {y0} H{L*0.86} Q{L} {y0+2} {L+4} {y0+H*0.75} '
             f'Q{L+2} {y0+H} {L*0.9} {y0+H} H{L*0.18} Q{L*0.06} {y0+H} 0 {y0+H*0.35} Z" fill="{body}"/>')
    p.append(f'<path d="M{L*0.18} {y0+H*0.72} H{L*0.9} Q{L+2} {y0+H*0.9} {L*0.9} {y0+H} H{L*0.18} Q{L*0.08} {y0+H} {L*0.06} {y0+H*0.8} Z" fill="{belly}"/>')
    p.append(f'<rect x="{L*0.14}" y="{y0+H*0.55}" width="{L*0.74}" height="2" fill="{stripe}"/>')
    # cockpit windows
    p.append(f'<path d="M{L*0.9} {y0+H*0.32} h{L*0.05} l3 {H*0.14} h-{L*0.06} z" fill="{window}"/>')
    if kind == "freighter":
        p.append(f'<rect x="{L*0.66}" y="{y0+4}" width="{L*0.14}" height="{H*0.42}" fill="none" stroke="{belly}" stroke-width="1.2"/>')
    else:
        x = L * 0.2
        while x < L * 0.86:
            p.append(f'<rect x="{x:.1f}" y="{y0+H*0.34}" width="2.2" height="3" rx="1" fill="{window}"/>')
            x += 5.2
    # wing root and engines
    p.append(f'<path d="M{L*0.38} {y0+H*0.78} L{L*0.62} {y0+H*0.78} L{L*0.5} {y0+H+6} Z" fill="{belly}"/>')
    ew, eh = (22, 9) if kind == "single" else (30, 13)
    p.append(f'<rect x="{L*0.52}" y="{y0+H+2}" width="{ew}" height="{eh}" rx="{eh/2}" fill="{engine}"/>')
    p.append(f'<rect x="{L*0.52+ew-4}" y="{y0+H+3}" width="4" height="{eh-2}" rx="2" fill="#5a6274"/>')
    if gear:
        for gx in (L * 0.44, L * 0.52):
            p.append(f'<rect x="{gx}" y="-8" width="2" height="6" fill="#5a6274"/><circle cx="{gx+1}" cy="-3" r="3.4" fill="#2a2f3a"/>')
        p.append(f'<rect x="{L*0.86}" y="-10" width="2" height="8" fill="#5a6274"/><circle cx="{L*0.86+1}" cy="-3" r="3" fill="#2a2f3a"/>')
    return "".join(p), L


def cockpit(width=1600, height=400, views="", frame="#0b0f16", frame2="#151b26", glow="#00d7ff", glow2="#ff4fd8",
            amber="#ffbf00", green="#3cff6e"):
    """A generic airliner cockpit seen from the captain's seat: overhead edge, window posts, glareshield and a
    row of glass displays. `views` is SVG drawn inside the windows (it is clipped to them)."""
    W, Hh = width, height
    wins = (f'<path d="M80 70 L560 40 L600 250 L60 250 Z"/>'
            f'<path d="M620 36 L980 36 L1000 250 L600 250 Z"/>'
            f'<path d="M1040 40 L1520 70 L1540 250 L1000 250 Z"/>')
    p = [f'<defs><clipPath id="cp-win">{wins}</clipPath></defs>',
         f'<g clip-path="url(#cp-win)">{views}</g>',
         # frame: everything that is not window
         f'<path d="M0 0 H{W} V{Hh} H0 Z M80 70 L560 40 L600 250 L60 250 Z M620 36 L980 36 L1000 250 L600 250 Z '
         f'M1040 40 L1520 70 L1540 250 L1000 250 Z" fill="{frame}" fill-rule="evenodd"/>',
         f'<path d="M560 40 L600 250 L620 36 Z M980 36 L1000 250 L1040 40 Z" fill="{frame2}"/>',
         # glareshield and panel
         f'<path d="M0 248 Q800 226 {W} 248 V286 H0 Z" fill="{frame2}"/>',
         f'<rect x="0" y="286" width="{W}" height="{Hh-286}" fill="{frame}"/>']
    # displays: two attitude displays, two nav displays, centre engine display
    def att(x):
        return (f'<g transform="translate({x},300)"><rect width="150" height="96" rx="4" fill="#05080c" stroke="#2a3446"/>'
                f'<g class="att"><rect x="5" y="5" width="140" height="44" fill="#1e6fd9"/><rect x="5" y="49" width="140" height="42" fill="#7a4a1e"/>'
                f'<rect x="5" y="48" width="140" height="2" fill="#fff"/></g>'
                f'<path d="M50 52 h18 v6 M100 52 h-18 v6" stroke="{amber}" stroke-width="3" fill="none"/><rect x="73" y="50" width="4" height="4" fill="{amber}"/>'
                f'<rect x="8" y="10" width="16" height="76" fill="#05080c" opacity=".75"/><rect x="126" y="10" width="16" height="76" fill="#05080c" opacity=".75"/></g>')
    def nav(x):
        return (f'<g transform="translate({x},300)"><rect width="150" height="96" rx="4" fill="#05080c" stroke="#2a3446"/>'
                f'<path d="M15 88 A60 60 0 0 1 135 88" fill="none" stroke="{glow}" stroke-width="1.5"/>'
                f'<path d="M35 88 A40 40 0 0 1 115 88" fill="none" stroke="{glow}" stroke-width="1" opacity=".6"/>'
                f'<path d="M75 88 L75 30" stroke="{glow2}" stroke-width="2"/><path d="M75 30 L95 20 L120 34" stroke="{glow2}" stroke-width="1.5" fill="none"/>'
                f'<path d="M70 90 l5 -9 l5 9 z" fill="#fff"/><circle class="wpt" cx="120" cy="34" r="3" fill="none" stroke="{glow2}"/></g>')
    def eng(x):
        return (f'<g transform="translate({x},300)"><rect width="150" height="96" rx="4" fill="#05080c" stroke="#2a3446"/>'
                f'<path d="M20 50 A22 22 0 1 1 64 50" fill="none" stroke="#5a6274" stroke-width="3"/><path class="n1" d="M20 50 A22 22 0 0 1 56 34" fill="none" stroke="{green}" stroke-width="3"/>'
                f'<path d="M86 50 A22 22 0 1 1 130 50" fill="none" stroke="#5a6274" stroke-width="3"/><path class="n1 n1b" d="M86 50 A22 22 0 0 1 122 34" fill="none" stroke="{green}" stroke-width="3"/>'
                f'<rect x="20" y="66" width="110" height="6" fill="#1a2230"/><rect class="fuel" x="20" y="66" width="80" height="6" fill="{glow}"/>'
                f'<rect x="20" y="78" width="40" height="5" fill="{amber}" opacity=".8"/></g>')
    cx = W / 2
    p += [att(cx - 560), nav(cx - 400), eng(cx - 75), nav(cx + 250), att(cx + 410)]
    # a few switches and annunciators on the glareshield
    for i, x in enumerate(range(int(cx - 150), int(cx + 150), 22)):
        col = (amber, green, "#5a6274")[i % 3]
        p.append(f'<rect class="ann" x="{x}" y="262" width="14" height="8" rx="1" fill="{col}" opacity=".85"/>')
    return "".join(p)


def cockpit_css():
    return ("@media (prefers-reduced-motion: no-preference){"
            ".bank{animation:bank 22s ease-in-out infinite;transform-origin:800px 200px}"
            ".att{animation:att 22s ease-in-out infinite;transform-origin:75px 48px}"
            ".wpt{animation:blink 1.6s steps(1,end) infinite}.n1{animation:n1 7s ease-in-out infinite;transform-origin:42px 50px}"
            ".n1b{transform-origin:108px 50px;animation-delay:.6s}.ann:nth-of-type(4n){animation:blink 2.6s steps(1,end) infinite}"
            ".star{animation:tw 3s ease-in-out infinite}.star:nth-of-type(3n){animation-delay:1s}.star:nth-of-type(3n+1){animation-delay:2s}"
            ".rabbit{animation:rab 1.2s linear infinite}"
            "}"
            "@keyframes bank{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}"
            "@keyframes att{0%,100%{transform:rotate(2.5deg)}50%{transform:rotate(-2.5deg)}}"
            "@keyframes blink{0%{opacity:1}50%{opacity:.2}}@keyframes n1{0%,100%{transform:rotate(0)}50%{transform:rotate(6deg)}}"
            "@keyframes tw{0%,100%{opacity:.9}50%{opacity:.3}}"
            "@keyframes rab{0%{opacity:0}10%{opacity:1}30%{opacity:0}100%{opacity:0}}")


def view_sunset(W=1600):
    random.seed(3)
    p = ['<defs><linearGradient id="v-sun" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#2a2160"/>'
         '<stop offset=".55" stop-color="#e0703a"/><stop offset=".8" stop-color="#ffc46b"/><stop offset="1" stop-color="#ffd9a0"/></linearGradient></defs>',
         f'<rect x="-200" y="-100" width="{W+400}" height="500" fill="url(#v-sun)"/>',
         '<circle cx="1180" cy="190" r="34" fill="#fff0c8" opacity=".95"/><circle cx="1180" cy="190" r="70" fill="#ffd9a0" opacity=".35"/>']
    for i in range(26):
        x = random.randint(-150, W + 100); y = random.randint(200, 250); r = random.randint(40, 110)
        p.append(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*0.22:.0f}" fill="#f6d6c0" opacity=".85"/>')
    p.append(f'<rect x="-200" y="236" width="{W+400}" height="200" fill="#e8c2b0"/>')
    return "".join(p)


def view_night(W=1600):
    random.seed(5)
    p = [f'<rect x="-200" y="-100" width="{W+400}" height="500" fill="#060a1a"/>',
         '<circle cx="420" cy="100" r="16" fill="#f2f4ff"/><circle cx="426" cy="96" r="16" fill="#060a1a"/>']
    for _ in range(90):
        p.append(f'<circle class="star" cx="{random.randint(-100, W+100)}" cy="{random.randint(-60, 200)}" r="{random.choice((0.8,1,1.3))}" fill="#fff"/>')
    p.append(f'<rect x="-200" y="214" width="{W+400}" height="220" fill="#0b1024"/>')
    for _ in range(260):
        x = random.randint(-150, W + 150); y = random.randint(220, 260)
        p.append(f'<circle cx="{x}" cy="{y}" r="{random.choice((0.8,1.1,1.5))}" fill="{random.choice(("#ffd27a","#ffe9b0","#ffb347","#cfe2ff"))}" opacity=".85"/>')
    return "".join(p)


def view_approach(W=1600):
    """Dusk approach: horizon high in the windscreen, runway widening toward the glareshield, edge lights,
    threshold lights and sequenced approach lights running toward the runway."""
    p = ['<defs><linearGradient id="v-dusk" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#101a3a"/>'
         '<stop offset=".6" stop-color="#4a3a6a"/><stop offset="1" stop-color="#c77a5a"/></linearGradient></defs>',
         f'<rect x="-200" y="-100" width="{W+400}" height="240" fill="url(#v-dusk)"/>',
         f'<rect x="-200" y="138" width="{W+400}" height="300" fill="#1a1a22"/>',
         '<g fill="#ffd27a" opacity=".7">' + ''.join(f'<circle cx="{x}" cy="{138 + (x*7)%9}" r="1"/>' for x in range(-100, 1700, 23)) + '</g>',
         '<path d="M780 150 L820 150 L1010 260 L590 260 Z" fill="#2a2a32"/>',
         '<path d="M798 152 L802 152 L808 260 L792 260 Z" fill="#e8e8e8" opacity=".45"/>']
    for i in range(10):  # edge lights converging on the far end
        t = i / 9
        y = 152 + t * 106
        xl = 780 - t * 190; xr = 820 + t * 190
        r = 1 + t * 2.6
        p.append(f'<circle cx="{xl:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff6c8"/><circle cx="{xr:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff6c8"/>')
    p.append('<g fill="#2bd96b">' + ''.join(f'<circle cx="{x}" cy="258" r="3"/>' for x in range(600, 1001, 25)) + '</g>')
    for i in range(6):  # approach lights before the threshold, nearest at the bottom of the windscreen
        y = 246 - i * 0 + 0
    p.append('<g fill="#ff3b3b"><circle cx="760" cy="150" r="1.8"/><circle cx="840" cy="150" r="1.8"/></g>')
    # the "rabbit": a strobe running from the near approach lights up the centreline to the runway
    for i in range(8):
        y = 250 - i * 12
        p.append(f'<circle class="rabbit" style="animation-delay:{i*0.1:.2f}s" cx="800" cy="{y}" r="{4.4 - i*0.4:.1f}" fill="#ffffff"/>')
    return "".join(p)
