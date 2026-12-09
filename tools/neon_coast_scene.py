"""Neon Coast (v0.11.0) — backdrop for the Neon Coast theme, in three lights. 1600x360.
Writes scene-day.svg, scene-dusk.svg and scene-night.svg; the theme picks one from the user's own clock
(<html data-mt-tod>, set by the features runtime), dusk when scripts are off.

A pastel art-deco beach town on a neon coast: hotel with a neon sign and palms on the left, lifeguard tower,
pier and a turning Ferris wheel on the right, a low skyline across the bay in the middle, sea, sand, a
boardwalk and the coast road that the features layer drives traffic along. Everything busy sits at the sides;
the middle is sky, sea and road. Original artwork; no game, studio or real-place marks.
Usage: python3 neon_coast_scene.py <assets-dir>"""
import os, random, sys

W, H = 1600, 360
SEA_Y, SAND_Y, WALK_Y, ROAD_Y, CURB_Y = 236, 272, 290, 300, 344

TOD = {
    "day":   dict(sky=("#2f9ef0", "#8fd3ff", "#ffe8c2"), sea=("#19b5c9", "#0f8fa6"), sand="#f3dcb0", far="#7fa9c9",
                  win="#cfe8f5", lit=0.0, neon=0.55, sun=("#fff6c8", 1450, 62, 34, False), stars=0, road="#4a4a55"),
    "dusk":  dict(sky=("#2a0f4a", "#b8306e", "#ff9a4a"), sea=("#7a2f6e", "#3a1a4e"), sand="#d9a57e", far="#5a2a5e",
                  win="#ffcf8a", lit=0.45, neon=1.0, sun=("#ffcf5a", 1170, 226, 74, True), stars=30, road="#2e2338"),
    "night": dict(sky=("#03040f", "#120c34", "#3a1a5e"), sea=("#0e1238", "#060820"), sand="#3a3250", far="#1c1640",
                  win="#ffd88a", lit=1.0, neon=1.0, sun=("#e9ecff", 1430, 70, 26, False), stars=150, road="#1b1726"),
}
PINK, TEAL, ORANGE, MINT, PEACH = "#ff3e9a", "#22e3d3", "#ff8a3d", "#9ff0cf", "#ffb3c7"


def palm(x, base, h, lean, cls, col="#1d3b2a", trunk="#6b4a32"):
    tip = (x + lean, base - h)
    p = [f'<g class="{cls}" style="transform-origin:{x}px {base}px">',
         f'<path d="M{x-4} {base} Q{x+lean*0.4} {base-h*0.6} {tip[0]-2} {tip[1]} L{tip[0]+2} {tip[1]} Q{x+lean*0.4+6} {base-h*0.6} {x+4} {base} Z" fill="{trunk}"/>']
    for ang, ln in ((-160, 46), (-125, 52), (-80, 40), (-35, 54), (5, 48), (40, 38)):
        import math
        a = math.radians(ang)
        ex, ey = tip[0] + math.cos(a) * ln, tip[1] + math.sin(a) * ln * 0.55 + 10
        mx, my = tip[0] + math.cos(a) * ln * 0.5, tip[1] + math.sin(a) * ln * 0.5 - 12
        p.append(f'<path d="M{tip[0]:.0f} {tip[1]:.0f} Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f} Q{mx:.0f} {my+8:.0f} {tip[0]:.0f} {tip[1]+4:.0f} Z" fill="{col}"/>')
    p.append('</g>')
    return ''.join(p)


def neon_text(x, y, text, col, size, anchor="middle", cls="neon", strength=1.0, spacing=4):
    glow = (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Helvetica Neue,Arial,sans-serif" font-weight="700" '
            f'font-size="{size}" letter-spacing="{spacing}" fill="none" stroke="{col}" stroke-width="{size*0.32:.1f}" stroke-opacity="{0.28*strength:.2f}" stroke-linejoin="round">{text}</text>')
    core = (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Helvetica Neue,Arial,sans-serif" font-weight="700" '
            f'font-size="{size}" letter-spacing="{spacing}" fill="#fff" stroke="{col}" stroke-width="1.6">{text}</text>')
    return f'<g class="{cls}">{glow}{core}</g>'


def build(tod):
    t = TOD[tod]
    rnd = random.Random(7)
    css = ("@media (prefers-reduced-motion: no-preference){"
           ".sway{animation:sw 6s ease-in-out infinite alternate}.sway2{animation:sw 7.3s ease-in-out -2s infinite alternate}"
           ".sway3{animation:sw 5.4s ease-in-out -4s infinite alternate}"
           ".neon{animation:fl 5.3s steps(1,end) infinite}.neon2{animation:fl 7.1s steps(1,end) -2s infinite}"
           ".wheel{animation:spin 40s linear infinite;transform-box:fill-box;transform-origin:center}"
           ".wave{animation:wv 4s ease-in-out infinite alternate}.tw{animation:tw 3s ease-in-out infinite}.tw:nth-of-type(3n){animation-delay:-1.4s}"
           ".beam{animation:bm 9s ease-in-out infinite alternate;transform-origin:1312px 196px}}"
           "@keyframes sw{from{transform:rotate(-1.6deg)}to{transform:rotate(1.8deg)}}"
           "@keyframes fl{0%,86%{opacity:1}88%{opacity:.35}90%{opacity:1}93%{opacity:.5}95%,100%{opacity:1}}"
           "@keyframes spin{to{transform:rotate(360deg)}}@keyframes wv{from{transform:translateX(-6px)}to{transform:translateX(6px)}}"
           "@keyframes tw{0%,100%{opacity:.9}50%{opacity:.3}}@keyframes bm{from{transform:rotate(-14deg)}to{transform:rotate(10deg)}}")
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">',
         f'<!-- Neon Coast ({tod}): original artwork (MIT), no game, studio or real-place marks -->',
         f'<style>{css}</style>',
         '<defs>'
         f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["sky"][0]}"/><stop offset=".62" stop-color="{t["sky"][1]}"/><stop offset="1" stop-color="{t["sky"][2]}"/></linearGradient>'
         f'<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["sea"][0]}"/><stop offset="1" stop-color="{t["sea"][1]}"/></linearGradient>'
         '</defs>',
         f'<rect width="{W}" height="{SEA_Y}" fill="url(#sky)"/>']
    for _ in range(t["stars"]):
        s.append(f'<circle class="tw" cx="{rnd.randint(0, W)}" cy="{rnd.randint(4, 170)}" r="{rnd.choice((.6, .9, 1.2))}" fill="#fff"/>')
    # sun / moon
    sc, sx, sy, sr, striped = t["sun"]
    if striped:   # big striped sunset sun, half under the horizon line
        s.append(f'<clipPath id="sunclip"><rect x="0" y="0" width="{W}" height="{SEA_Y}"/></clipPath><g clip-path="url(#sunclip)">'
                 f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{sc}"/><circle cx="{sx}" cy="{sy}" r="{sr}" fill="{ORANGE}" fill-opacity=".45"/>'
                 + ''.join(f'<rect x="{sx-sr}" y="{sy-30+k*12}" width="{2*sr}" height="{2+k}" fill="{t["sky"][1]}"/>' for k in range(6)) + '</g>')
    else:
        s.append(f'<circle cx="{sx}" cy="{sy}" r="{sr*2.2:.0f}" fill="{sc}" fill-opacity=".12"/><circle cx="{sx}" cy="{sy}" r="{sr}" fill="{sc}"/>')
    # far skyline across the bay (middle)
    s.append(f'<g fill="{t["far"]}">')
    x = 380
    while x < 1220:
        w, h = rnd.randint(18, 44), rnd.randint(26, 92)
        s.append(f'<rect x="{x}" y="{SEA_Y-h}" width="{w}" height="{h}"/>')
        if rnd.random() < .25:
            s.append(f'<rect x="{x + w/2 - 1:.0f}" y="{SEA_Y-h-14}" width="2" height="14"/>')
        x += w + rnd.randint(2, 14)
    s.append('</g>')
    if t["lit"]:
        rnd2 = random.Random(11)
        s.append(f'<g fill="{t["win"]}" fill-opacity="{0.55*t["lit"]:.2f}">' + ''.join(
            f'<rect x="{rnd2.randint(390, 1200)}" y="{rnd2.randint(160, 228)}" width="2" height="3"/>' for _ in range(160)) + '</g>')
    # sea, reflection, waves
    s.append(f'<rect x="0" y="{SEA_Y}" width="{W}" height="{SAND_Y-SEA_Y}" fill="url(#sea)"/>')
    s.append(f'<g class="wave" fill="{sc}" fill-opacity=".55">' + ''.join(
        f'<rect x="{sx - 60 + rnd.randint(-30, 30)}" y="{SEA_Y + 4 + k*5}" width="{rnd.randint(30, 110)}" height="2" rx="1"/>' for k in range(6)) + '</g>')
    s.append('<g class="wave" fill="#ffffff" fill-opacity=".18">' + ''.join(
        f'<rect x="{rnd.randint(0, W)}" y="{rnd.randint(SEA_Y+3, SAND_Y-4)}" width="{rnd.randint(10, 40)}" height="1.5"/>' for _ in range(40)) + '</g>')
    # sand
    s.append(f'<path d="M0 {SAND_Y} Q400 {SAND_Y-6} 800 {SAND_Y} T1600 {SAND_Y} V{WALK_Y} H0 Z" fill="{t["sand"]}"/>')

    # ---- left: art-deco hotel with neon sign, palms ----------------------------------------------------------
    s.append(f'<g><rect x="40" y="128" width="250" height="{WALK_Y-128}" rx="10" fill="{PEACH if tod != "night" else "#5a3550"}"/>'
             f'<rect x="120" y="96" width="90" height="40" rx="8" fill="{MINT if tod != "night" else "#2f4f4f"}"/>'
             f'<rect x="150" y="70" width="30" height="28" rx="6" fill="{PEACH if tod != "night" else "#5a3550"}"/>'
             + ''.join(f'<rect x="40" y="{150+k*26}" width="250" height="4" fill="{MINT if tod != "night" else "#2f4f4f"}" fill-opacity=".8"/>' for k in range(5))
             + ''.join(f'<rect x="{58+c*40}" y="{160+r*26}" width="24" height="12" rx="2" fill="{t["win"] if (rnd.random() < .35+.5*t["lit"]) and t["lit"] else "#6fa8c4"}" />'
                       for r in range(4) for c in range(6)) + '</g>')
    s.append(neon_text(165, 122, "CORAL", PINK, 24, strength=t["neon"]))
    s.append(neon_text(165, 92, "HOTEL", TEAL, 11, cls="neon2", strength=t["neon"], spacing=3))
    # beach umbrellas
    for ux, col in ((320, PINK), (372, TEAL)):
        s.append(f'<rect x="{ux-1}" y="{SAND_Y-26}" width="2" height="28" fill="#555"/><path d="M{ux-22} {SAND_Y-24} Q{ux} {SAND_Y-44} {ux+22} {SAND_Y-24} Z" fill="{col}"/>')
    s.append(palm(26, WALK_Y + 4, 150, 18, "sway") + palm(300, WALK_Y + 4, 128, -14, "sway2") + palm(340, WALK_Y + 4, 168, 22, "sway3"))

    # ---- right: lifeguard tower with searchlight, pier and Ferris wheel, palms -----------------------------
    s.append(f'<g><path d="M1290 {SAND_Y} L1300 214 M1334 {SAND_Y} L1324 214" stroke="#8a7a6a" stroke-width="4"/>'
             f'<rect x="1286" y="190" width="52" height="26" rx="3" fill="{TEAL}"/><rect x="1286" y="200" width="52" height="5" fill="#ffffff"/>'
             f'<path d="M1280 192 L1312 172 L1344 192 Z" fill="{PINK}"/><rect x="1270" y="214" width="84" height="4" fill="#8a7a6a"/></g>')
    if tod == "night":
        s.append('<path class="beam" d="M1312 196 L1150 150 L1170 132 Z" fill="#fff6c8" fill-opacity=".12"/>')
    # pier
    s.append(f'<rect x="1380" y="226" width="220" height="6" fill="#6b5340"/>' + ''.join(f'<rect x="{x}" y="230" width="4" height="{SAND_Y-230+6}" fill="#5a4535"/>' for x in range(1384, 1600, 24)))
    wx, wy, wr = 1500, 150, 70
    spokes = ''.join(f'<path d="M{wx} {wy} L{wx + wr*__import__("math").cos(k*0.5236):.1f} {wy + wr*__import__("math").sin(k*0.5236):.1f}" stroke="#e9e3f5" stroke-width="1.5"/>' for k in range(12))
    cars = ''.join(f'<circle cx="{wx + wr*__import__("math").cos(k*0.5236):.1f}" cy="{wy + wr*__import__("math").sin(k*0.5236):.1f}" r="6" fill="{(PINK, TEAL, ORANGE, MINT)[k % 4]}"/>' for k in range(12))
    s.append(f'<path d="M{wx-40} 226 L{wx} {wy} L{wx+40} 226" stroke="#c9c2dc" stroke-width="4" fill="none"/>'
             f'<g class="wheel"><circle cx="{wx}" cy="{wy}" r="{wr}" fill="none" stroke="#e9e3f5" stroke-width="3"/>{spokes}{cars}'
             f'<circle cx="{wx}" cy="{wy}" r="{wr}" fill="none" stroke="{PINK}" stroke-width="2" stroke-opacity="{0.9*t["neon"]:.2f}" stroke-dasharray="3 9"/></g>'
             f'<circle cx="{wx}" cy="{wy}" r="6" fill="#c9c2dc"/>')
    s.append(palm(1260, WALK_Y + 4, 140, -20, "sway2") + palm(1580, WALK_Y + 4, 156, -16, "sway"))

    # ---- boardwalk, road, curb (traffic from the features layer drives here) -------------------------------
    s.append(f'<rect x="0" y="{WALK_Y}" width="{W}" height="{ROAD_Y-WALK_Y}" fill="#c9b8a6" fill-opacity="{1 if tod == "day" else .55}"/>'
             f'<rect x="0" y="{ROAD_Y}" width="{W}" height="{CURB_Y-ROAD_Y}" fill="{t["road"]}"/>'
             f'<path d="M0 {(ROAD_Y+CURB_Y)//2} H{W}" stroke="#ffd23f" stroke-width="2.5" stroke-dasharray="30 22"/>'
             f'<rect x="0" y="{CURB_Y}" width="{W}" height="{H-CURB_Y}" fill="#8f8199"/>'
             f'<rect x="0" y="{CURB_Y}" width="{W}" height="2" fill="{PINK}" fill-opacity="{0.7*t["neon"]:.2f}"/>')
    # street lamps with neon rings at the sides
    for lx in (420, 1180):
        s.append(f'<rect x="{lx}" y="232" width="3" height="{WALK_Y-232}" fill="#3a3346"/><circle cx="{lx+1.5}" cy="230" r="5" fill="{TEAL}" fill-opacity="{0.4+0.6*t["lit"]:.2f}"/>')
    s.append('</svg>')
    return ''.join(s)


if __name__ == "__main__":
    out = sys.argv[1]
    for tod in TOD:
        open(os.path.join(out, f"scene-{tod}.svg"), "w").write(build(tod))
    print("ok")
