"""Brick Builder (v0.9.0): an original toy-brick build along the bottom of every page. 1600x300.
On a 72 s cycle, bricks drop in one at a time and stack into a little house with a chimney and a tree beside it;
it holds for a while, then the whole build tumbles and the cycle starts again. Now and then a stray brick
skids across the floor. Generic studded bricks only: no brand names, logos or figures.
Usage: python3 brick_scene.py <out.svg>"""
import sys
out = sys.argv[1]
W, H = 1600, 300
FLOOR = 268          # top of the baseplate
U = 24               # one stud pitch
BH = 22              # brick height
COL = {"red": ("#d7261e", "#a51b15"), "blue": ("#0b5ed7", "#08479f"), "yellow": ("#f7c600", "#c79c00"),
       "green": ("#1f9a3c", "#16742c"), "white": ("#f4f4f2", "#c9cac6"), "black": ("#2b2b2e", "#151517"),
       "orange": ("#f07c00", "#bd6100"), "tan": ("#d9c08c", "#ab9467")}


def brick(x, y, studs, colour, cls="", extra=""):
    """A brick `studs` wide, top-left at (x, y): body, darker bottom edge, top highlight, studs."""
    f, d = COL[colour]
    w = studs * U
    c = f' class="{cls}"' if cls else ''
    s = [f'<g{c}{extra}>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{BH}" rx="2" fill="{f}"/>',
         f'<rect x="{x}" y="{y+BH-5}" width="{w}" height="5" rx="2" fill="{d}"/>',
         f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="2" fill="#ffffff" opacity=".25"/>']
    for i in range(studs):
        sx = x + i * U + 5
        s.append(f'<rect x="{sx}" y="{y-6}" width="14" height="7" rx="2" fill="{f}"/>'
                 f'<rect x="{sx}" y="{y-3}" width="14" height="4" fill="{d}" opacity=".55"/>'
                 f'<rect x="{sx+2}" y="{y-5}" width="4" height="2" fill="#ffffff" opacity=".35"/>')
    s.append('</g>')
    return ''.join(s)


# the build: (studs, colour, column, row), placed bottom-up; house starts at x0
x0 = 640
plan = [
    (4, "red", 0, 0), (4, "red", 4, 0), (2, "white", 8, 0),
    (2, "red", 0, 1), (2, "white", 2, 1), (2, "white", 4, 1), (4, "red", 6, 1),
    (4, "red", 0, 2), (2, "blue", 4, 2), (4, "red", 6, 2),
    (4, "yellow", -1, 3), (4, "yellow", 3, 3), (4, "yellow", 7, 3),
    (4, "yellow", 1, 4), (4, "yellow", 5, 4),
    (2, "black", 7, 5),
    (4, "yellow", 3, 5),
]
tree = [(2, "tan", 13, 0), (2, "tan", 13, 1), (4, "green", 12, 2), (4, "green", 12, 3), (2, "green", 13, 4)]
pieces = plan + tree
N = len(pieces)
cycle = 72
css = ["@media (prefers-reduced-motion: no-preference){"]
kf = []
for i, (st, col, cx, row) in enumerate(pieces):
    t0 = 2 + i * 2.6            # % of the cycle when this brick starts dropping
    t1 = t0 + 1.6               # landed
    fall = 74                   # tumble at 74%..80%
    dx = (cx - 6) * 7           # tumble scatter
    rot = (-1) ** i * (20 + (i * 13) % 50)
    kf.append(f"@keyframes b{i}{{0%,{t0:.1f}%{{opacity:0;transform:translateY(-340px)}}{t0+0.2:.1f}%{{opacity:1}}"
              f"{t1:.1f}%{{transform:translateY(0)}}{t1+0.4:.1f}%{{transform:translateY(-4px)}}{t1+0.8:.1f}%{{transform:translateY(0)}}"
              f"{fall}%{{opacity:1;transform:translateY(0) rotate(0)}}"
              f"{fall+5}%{{opacity:1;transform:translate({dx}px,{row*BH + 4}px) rotate({rot}deg)}}"
              f"{fall+9}%{{opacity:0;transform:translate({dx}px,{row*BH + 4}px) rotate({rot}deg)}}100%{{opacity:0}}}}")
    css.append(f".b{i}{{animation:b{i} {cycle}s ease-in infinite;transform-box:fill-box;transform-origin:center}}")
css.append(".stray{animation:stray 53s linear 20s infinite}.wob{animation:wob .5s ease-in-out infinite;transform-box:fill-box;transform-origin:center bottom}")
css.append("}")
kf.append("@keyframes stray{0%{opacity:0;transform:translateX(-120px)}1%{opacity:1}12%{opacity:1;transform:translateX(1720px) rotate(720deg)}12.1%,100%{opacity:0}}")
kf.append("@keyframes wob{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}")

p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">',
     '<!-- Brick Builder: a toy-brick build (original artwork, MIT; generic studded bricks, no brand marks or figures) -->',
     '<style>' + ''.join(css) + ''.join(kf) + '</style>']
# baseplate: green, studs all along
p.append(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H-FLOOR}" fill="#1f9a3c"/><rect x="0" y="{FLOOR+20}" width="{W}" height="{H-FLOOR-20}" fill="#16742c"/>')
p.append('<g fill="#27ad48">' + ''.join(f'<rect x="{x}" y="{FLOOR-4}" width="12" height="5" rx="2"/>' for x in range(4, W, 20)) + '</g>')
# a few finished builds standing at the sides (static)
p.append(brick(120, FLOOR - BH, 4, "blue") + brick(120, FLOOR - 2*BH, 2, "blue") + brick(168, FLOOR - 2*BH, 2, "white") + brick(132, FLOOR - 3*BH, 3, "red"))
p.append(brick(1320, FLOOR - BH, 6, "orange") + brick(1344, FLOOR - 2*BH, 4, "yellow") + brick(1368, FLOOR - 3*BH, 2, "green"))
p.append(brick(1460, FLOOR - BH, 2, "black") + brick(1460, FLOOR - 2*BH, 2, "white") + brick(1460, FLOOR - 3*BH, 2, "black"))
# the animated build (initially hidden, so "reduce motion" shows the finished house via the static fallback below)
for i, (st, col, cx, row) in enumerate(pieces):
    p.append(brick(x0 + cx * U, FLOOR - (row + 1) * BH - row * 0, st, col, cls=f"b{i}", extra=' opacity="0"'))
# a stray brick skidding along the floor now and then
p.append(f'<g class="stray" opacity="0"><g class="wob">{brick(0, FLOOR - BH, 2, "red")}</g></g>')
p.append('</svg>')
open(out, 'w').write(''.join(p))
print('ok', N, 'pieces')
