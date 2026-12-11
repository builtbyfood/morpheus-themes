"""Kilobit (v0.12.0) — static backdrop for the Kilobit theme. 1600x300.
A dark stage with a classic green-to-red spectrum analyzer along the bottom, tall at both sides and low in the
middle, with peak caps and a mirrored reflection. The bars breathe gently with CSS when motion is allowed.
When the theme's features.js is running it draws a live analyzer instead and hides this one.
Original artwork; no player, brand or skin marks. Usage: python3 kilobit_scene.py <out.svg>"""
import math, random, sys

W, H, BASE = 1600, 300, 236
BAR, GAP = 14, 4


def colour(frac):  # classic analyzer ramp: green -> yellow -> orange -> red
    stops = [(0, (0, 200, 60)), (.55, (150, 230, 0)), (.75, (255, 210, 0)), (.9, (255, 120, 0)), (1, (255, 30, 30))]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if frac <= b:
            t = (frac - a) / (b - a)
            return '#%02x%02x%02x' % tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))
    return '#ff1e1e'


def build():
    rnd = random.Random(44)
    css = ("@media (prefers-reduced-motion: no-preference){.b{animation:br 1.6s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:50% 100%}"
           ".b:nth-of-type(3n){animation-duration:1.1s}.b:nth-of-type(4n+1){animation-duration:2.1s;animation-delay:-.7s}.b:nth-of-type(5n+2){animation-delay:-1.2s}}"
           "@keyframes br{from{transform:scaleY(.55)}to{transform:scaleY(1)}}")
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">',
         '<!-- Kilobit: original artwork (MIT); a generic spectrum analyzer, no player or brand marks -->',
         f'<style>{css}</style><defs>'
         '<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0b14"/><stop offset="1" stop-color="#151524"/></linearGradient>'
         '<linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
         '<mask id="m"><rect x="0" y="0" width="1600" height="300" fill="url(#r)"/></mask></defs>',
         f'<rect width="{W}" height="{H}" fill="url(#g)"/>',
         # faint LCD grid on the floor
         '<g stroke="#00ff66" stroke-opacity=".06">' + ''.join(f'<path d="M0 {y} H{W}"/>' for y in range(BASE, H, 8)) + '</g>']
    bars, refl = [], []
    n = W // (BAR + GAP)
    for i in range(n):
        x = i * (BAR + GAP) + 2
        side = abs((x + BAR / 2) - W / 2) / (W / 2)           # 0 in the middle, 1 at the edges
        level = 0.12 + 0.88 * side ** 1.6
        h = max(6, (level * (0.6 + 0.4 * rnd.random())) * 190)
        cells = int(h // 6)
        g = [f'<g class="b">']
        for c in range(cells):
            y = BASE - (c + 1) * 6
            g.append(f'<rect x="{x}" y="{y + 1}" width="{BAR}" height="5" fill="{colour(c * 6 / 190)}"/>')
        peak = BASE - cells * 6 - 10 - rnd.randint(0, 14)
        g.append(f'<rect x="{x}" y="{peak}" width="{BAR}" height="3" fill="#d8d8e8"/></g>')
        bars.append(''.join(g))
        refl.append(f'<rect x="{x}" y="{BASE + 2}" width="{BAR}" height="{min(h * 0.4, 56):.0f}" fill="{colour(0.2)}"/>')
    s.append(''.join(bars))
    s.append('<g mask="url(#m)" opacity=".45">' + ''.join(refl) + '</g>')
    s.append(f'<rect x="0" y="{BASE}" width="{W}" height="2" fill="#2f2f44"/>')
    s.append('</svg>')
    return ''.join(s)


if __name__ == "__main__":
    open(sys.argv[1], "w").write(build())
    print("ok")
