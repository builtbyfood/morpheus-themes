"""Brick Space (v0.10.0): a brick-built space base in blue and light grey. 1600x320. Original artwork: generic
studded bricks and an invented shuttle and rover; no brand names, logos or set designs.
A shuttle sits on the pad, lifts off, and lands again (96 s cycle); a rover trundles across; the radar dish turns; the
beacon blinks; stars twinkle above a grey moon baseplate with craters.
Usage: python3 brick_space_scene.py <out.svg>"""
import sys, random
out = sys.argv[1]
W, H, FLOOR, U, BH = 1600, 320, 284, 24, 22
C = {"blue": ("#0b5ed7", "#08479f"), "lgrey": ("#a0a5a9", "#7d8286"), "dgrey": ("#6c6e68", "#4e504b"),
     "tyellow": ("#f7d117", "#c9a80f"), "black": ("#2b2b2e", "#151517"), "white": ("#e9eaec", "#bfc1c5")}
random.seed(8)


def brick(x, y, studs, col, alpha=1.0, studded=True):
    f, d = C[col]; w = studs * U; o = f' opacity="{alpha}"' if alpha < 1 else ''
    s = [f'<g{o}><rect x="{x}" y="{y}" width="{w}" height="{BH}" rx="2" fill="{f}"/><rect x="{x}" y="{y+BH-5}" width="{w}" height="5" rx="2" fill="{d}"/>'
         f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="2" fill="#fff" opacity=".22"/>']
    if studded:
        for i in range(studs):
            sx = x + i * U + 5
            s.append(f'<rect x="{sx}" y="{y-6}" width="14" height="7" rx="2" fill="{f}"/><rect x="{sx}" y="{y-3}" width="14" height="4" fill="{d}" opacity=".5"/>')
    s.append('</g>'); return ''.join(s)


def plate(x, y, studs, col):  # a thin plate (1/3 brick)
    f, d = C[col]; w = studs * U
    return (f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="1.5" fill="{f}"/><rect x="{x}" y="{y+6}" width="{w}" height="2" fill="{d}"/>'
            + ''.join(f'<rect x="{x+i*U+5}" y="{y-5}" width="14" height="6" rx="2" fill="{f}"/>' for i in range(studs)))


css = ("@media (prefers-reduced-motion: no-preference){.tw{animation:tw 3s ease-in-out infinite}.tw:nth-of-type(3n){animation-delay:1.3s}"
       ".shuttle{animation:shut 96s ease-in-out infinite}.flame{animation:flame 96s linear infinite}.jet{animation:jet .25s steps(2,end) infinite}"
       ".rover{animation:rover 64s linear 10s infinite}.dish{animation:dish 6s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:center bottom}"
       ".beacon{animation:bk 1.4s steps(1,end) infinite}.wheel{animation:spin 1.2s linear infinite;transform-box:fill-box;transform-origin:center}}"
       "@keyframes tw{0%,100%{opacity:.9}50%{opacity:.3}}"
       "@keyframes shut{0%,45%{transform:translateY(0)}58%,80%{transform:translateY(-380px)}92%,100%{transform:translateY(0)}}"
       "@keyframes flame{0%,44.5%{opacity:0}45%,58%{opacity:1}58.5%,79.5%{opacity:0}80%,92%{opacity:1}92.5%,100%{opacity:0}}"
       "@keyframes jet{0%{transform:scaleY(1)}50%{transform:scaleY(.7)}}"
       "@keyframes rover{0%{transform:translateX(-160px)}100%{transform:translateX(1760px)}}"
       "@keyframes dish{from{transform:rotate(-25deg)}to{transform:rotate(25deg)}}"
       "@keyframes bk{0%{opacity:1}50%{opacity:.15}}@keyframes spin{to{transform:rotate(360deg)}}")
p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">',
     '<!-- Brick Space: brick-built moon base in blue and grey (original artwork, MIT; generic bricks, no brand marks or set designs) -->',
     f'<style>{css}</style>', f'<rect width="{W}" height="{H}" fill="#070b18"/>']
p.append(''.join(f'<circle class="tw" cx="{random.randint(0,W)}" cy="{random.randint(0,200)}" r="{random.choice((.7,1,1.3))}" fill="#fff"/>' for _ in range(140)))
p.append('<circle cx="1260" cy="70" r="34" fill="#2f6fd0"/><path d="M1236 58 q12 -10 26 -2 q10 8 22 0" stroke="#6fbf6f" stroke-width="6" fill="none" opacity=".8"/>'
         '<circle cx="1260" cy="70" r="34" fill="none" stroke="#9fd0ff" stroke-width="2" opacity=".5"/>')
# grey moon baseplate with craters and studs
p.append(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H-FLOOR}" fill="#8d9195"/><rect x="0" y="{FLOOR+22}" width="{W}" height="{H-FLOOR-22}" fill="#6c6e68"/>')
p.append('<g fill="#a0a5a9">' + ''.join(f'<rect x="{x}" y="{FLOOR-4}" width="12" height="5" rx="2"/>' for x in range(4, W, 20)) + '</g>')
p.append('<g fill="#7d8286">' + ''.join(f'<ellipse cx="{x}" cy="{FLOOR+10}" rx="{r}" ry="{r/3:.0f}"/>' for x, r in ((90, 26), (420, 18), (1000, 30), (1480, 22))) + '</g>')
# base building: blue and grey bricks, trans-yellow windows, radar dish, beacon
bx = 160
p.append(brick(bx, FLOOR-BH, 8, "lgrey") + brick(bx, FLOOR-2*BH, 2, "blue") + brick(bx+48, FLOOR-2*BH, 4, "tyellow", .8) + brick(bx+144, FLOOR-2*BH, 2, "blue"))
p.append(brick(bx, FLOOR-3*BH, 8, "blue") + plate(bx+24, FLOOR-3*BH-8, 6, "lgrey"))
p.append(f'<rect x="{bx+150}" y="{FLOOR-3*BH-48}" width="6" height="40" fill="#6c6e68"/>'
         f'<g class="dish"><path d="M{bx+128} {FLOOR-3*BH-60} q25 26 50 0 z" fill="#e9eaec"/><rect x="{bx+151}" y="{FLOOR-3*BH-58}" width="4" height="12" fill="#6c6e68"/></g>')
p.append(f'<rect x="{bx+40}" y="{FLOOR-3*BH-40}" width="4" height="30" fill="#6c6e68"/><circle class="beacon" cx="{bx+42}" cy="{FLOOR-3*BH-42}" r="5" fill="#ff3b3b"/>')
# landing pad
px0 = 760
p.append(plate(px0, FLOOR-8, 9, "dgrey") + f'<rect x="{px0+10}" y="{FLOOR-12}" width="{9*U-20}" height="3" fill="#f7d117" opacity=".8"/>')
# shuttle (invented): grey hull, blue wings, trans-yellow canopy, engine flames
sx = px0 + 30
sh = [brick(sx, FLOOR-8-BH, 6, "lgrey", studded=False),
      f'<path d="M{sx-20} {FLOOR-8-6} L{sx} {FLOOR-8-BH} L{sx} {FLOOR-8} Z" fill="#0b5ed7"/><path d="M{sx+144} {FLOOR-8-BH} L{sx+170} {FLOOR-8-14} L{sx+144} {FLOOR-8} Z" fill="#a0a5a9"/>',
      brick(sx+24, FLOOR-8-2*BH, 3, "blue", studded=False),
      f'<path d="M{sx+96} {FLOOR-8-2*BH} h26 l16 {BH} h-42 z" fill="#f7d117" opacity=".75"/>',
      f'<rect x="{sx-30}" y="{FLOOR-8-2*BH+8}" width="70" height="10" rx="3" fill="#0b5ed7"/><rect x="{sx+20}" y="{FLOOR-8-2*BH+10}" width="20" height="6" fill="#08479f"/>',
      f'<g class="flame" opacity="0"><g class="jet" style="transform-box:fill-box;transform-origin:center top"><path d="M{sx+30} {FLOOR-8} l12 26 l12 -26 z M{sx+90} {FLOOR-8} l12 26 l12 -26 z" fill="#ffb347"/>'
      f'<path d="M{sx+36} {FLOOR-8} l6 14 l6 -14 z M{sx+96} {FLOOR-8} l6 14 l6 -14 z" fill="#fff1b0"/></g></g>']
p.append('<g class="shuttle">' + ''.join(sh) + '</g>')
# rover: grey chassis, blue cab, trans-yellow canopy, antenna
p.append(f'<g class="rover"><g transform="translate(0,{FLOOR-6})">' + brick(0, -26, 4, "lgrey", studded=False) +
         f'<rect x="56" y="-44" width="36" height="18" rx="2" fill="#0b5ed7"/><rect x="64" y="-42" width="22" height="10" fill="#f7d117" opacity=".75"/>'
         f'<rect x="10" y="-52" width="3" height="26" fill="#6c6e68"/><circle cx="11" cy="-54" r="3" fill="#ff3b3b" class="beacon"/>'
         + ''.join(f'<g class="wheel"><circle cx="{wx}" cy="0" r="9" fill="#2b2b2e"/><rect x="{wx-1}" y="-7" width="2" height="14" fill="#6c6e68"/></g>' for wx in (14, 48, 82)) + '</g></g>')
p.append('</svg>')
open(out, 'w').write(''.join(p)); print('ok')
