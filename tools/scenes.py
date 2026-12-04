"""Holiday Heist 0.7.0: night-time happenings around the tower, each on its own long, uneven cycle so they
seem random. Original artwork. Everything starts hidden, so with reduced motion nothing appears."""
import sys
p = sys.argv[1]; s = open(p).read()
G = 418  # street level

def cruiser(x, flip=False):
    t = f'translate({x},{G})' + (' scale(-1,1)' if flip else '')
    return (f'<g transform="{t}">'
            '<path d="M0 -4 v-7 l4 -2 h9 l5 -6 h14 l6 6 h6 l2 2 v7 z" fill="#0d1226"/>'
            '<rect x="2" y="-10" width="40" height="3" fill="#dfe6ff" opacity=".85"/>'
            '<path d="M19 -18 h12 l4 5 h-19 z" fill="#3a4a7a"/>'
            '<rect class="lr" x="22" y="-21" width="5" height="2.4" fill="#ff2b2b"/><rect class="lb" x="28" y="-21" width="5" height="2.4" fill="#2b6bff"/>'
            '<circle class="lr" cx="24.5" cy="-20" r="9" fill="#ff2b2b" fill-opacity=".35"/><circle class="lb" cx="30.5" cy="-20" r="9" fill="#2b6bff" fill-opacity=".35"/>'
            '<circle cx="9" cy="-3" r="3.2" fill="#05070f"/><circle cx="35" cy="-3" r="3.2" fill="#05070f"/>'
            '<rect x="42" y="-9" width="3" height="2" fill="#fff6c8"/></g>')

o = []
a = o.append
a('<g id="scenes">')
# 1) police: three cruisers roll in from the left and park at the tower, spotlights sweep up the facade
a('<g class="sc police" opacity="0">')
a('<polygon class="sweep" points="700,406 760,120 800,120" fill="#dfe6ff" opacity=".10"/>')
a('<polygon class="sweep s2" points="880,406 840,140 880,140" fill="#dfe6ff" opacity=".10"/>')
a(cruiser(640)); a(cruiser(694)); a(cruiser(840, flip=True))
a('</g>')
# 2) helicopter: comes in from the right, hovers with a searchlight, lands on the roof deck, leaves
a('<g class="sc heli" opacity="0"><g transform="translate(800,61)">'
  '<polygon class="beam" points="-4,0 4,0 26,60 -26,60" fill="#fff6c8" opacity=".14"/>'
  '<path d="M-14 -2 h22 q8 0 8 -6 q0 -7 -9 -7 h-15 q-6 0 -6 6 z" fill="#5b6f9e"/>'
  '<path d="M-14 -5 h30 q2 -1 2 -3 h-32 z" fill="#f4f7ff"/>'
  '<path d="M6 -14 q7 1 8 6 h-8 z" fill="#ffe9a8"/>'
  '<rect x="-34" y="-10" width="22" height="3" fill="#5b6f9e"/><rect x="-37" y="-14" width="3" height="9" fill="#8fa2cc"/>'
  '<rect x="-14" y="0" width="26" height="1.6" fill="#c9d3ea"/><rect x="-10" y="-2" width="1.4" height="3" fill="#c9d3ea"/><rect x="6" y="-2" width="1.4" height="3" fill="#c9d3ea"/>'
  '<rect x="-3" y="-19" width="2" height="4" fill="#8fa2cc"/>'
  '<rect class="rotor" x="-26" y="-20" width="50" height="1.8" fill="#c9d3ea" opacity=".85"/>'
  '<circle cx="-3" cy="-1" r="1.3" fill="#ff3b3b"/><circle cx="13" cy="-1" r="1.3" fill="#2bd96b"/>'
  '<circle class="strobe" cx="-36" cy="-14" r="1.6" fill="#ffffff"/>'
  '<circle class="lr" cx="-2" cy="-16" r="1.4" fill="#ff2b2b"/></g></g>')
# 3) news van: pulls up on the right, dish goes up, camera light on
a(f'<g class="sc news" opacity="0"><g transform="translate(1010,{G})">'
  '<path d="M0 -4 v-20 h34 l8 9 v11 z" fill="#d9dee9"/><rect x="34" y="-21" width="6" height="6" fill="#3a4a7a"/>'
  '<rect x="4" y="-16" width="24" height="5" fill="#c8102e"/>'
  '<circle cx="9" cy="-3" r="3.2" fill="#05070f"/><circle cx="34" cy="-3" r="3.2" fill="#05070f"/>'
  '<g class="mast"><rect x="12" y="-46" width="2" height="22" fill="#9aa3b8"/><ellipse cx="13" cy="-48" rx="7" ry="3" fill="#d9dee9"/></g>'
  '<circle cx="-6" cy="-14" r="2" fill="#fff6c8"/><polygon points="-6,-14 -60,-40 -60,10" fill="#fff6c8" opacity=".08"/></g></g>')
# 4) limo: glides in from the right, waits at the lobby, glides off left
a(f'<g class="sc limo" opacity="0"><g transform="translate(760,{G})">'
  '<path d="M0 -4 v-6 l5 -3 h14 l4 -4 h34 l4 4 h12 l3 3 v6 z" fill="#05070f"/>'
  '<rect x="24" y="-15" width="32" height="3" fill="#3a4a7a" opacity=".8"/>'
  '<circle cx="11" cy="-3" r="3" fill="#000"/><circle cx="64" cy="-3" r="3" fill="#000"/>'
  '<rect x="-1" y="-9" width="2" height="2" fill="#ff3b3b"/><rect x="74" y="-9" width="3" height="2" fill="#fff6c8"/></g></g>')
# 5) lights out: the tower goes dark for a moment, flickers, comes back
a('<rect class="sc dark" x="706" y="40" width="188" height="380" fill="#050816" opacity="0"/>')
a('</g>')

css = """
@media (prefers-reduced-motion: no-preference){
.lr{animation:fl .5s steps(1,end) infinite}.lb{animation:fl .5s steps(1,end) infinite;animation-delay:.25s}
.police{animation:police 97s linear 20s infinite}.sweep{animation:sw 6s ease-in-out infinite alternate;transform-origin:730px 406px}.s2{transform-origin:880px 406px;animation-delay:2s}
.heli{animation:heli 131s ease-in-out 50s infinite}.strobe{animation:st 1.1s steps(1,end) infinite}.rotor{animation:rot .12s linear infinite;transform-origin:799px 41px}.beam{animation:beam 131s linear 50s infinite}
.news{animation:news 173s ease-out 85s infinite}.mast{animation:mast 173s ease-out 85s infinite;transform-origin:1023px 394px}
.limo{animation:limo 211s ease-in-out 120s infinite}
.dark{animation:dark 239s linear 160s infinite}
}
@keyframes fl{0%{opacity:1}50%{opacity:.15}}
@keyframes st{0%{opacity:1}12%{opacity:0}}
@keyframes police{0%{opacity:0;transform:translateX(-560px)}1%{opacity:1}6%{transform:translateX(0)}22%{opacity:1;transform:translateX(0)}24%,100%{opacity:0;transform:translateX(0)}}
@keyframes sw{from{transform:rotate(-6deg)}to{transform:rotate(7deg)}}
@keyframes heli{0%{opacity:0;transform:translate(760px,-70px)}1%{opacity:1}6%{transform:translate(0,-26px)}9%{transform:translate(0,-26px)}11%{transform:translate(0,0)}17%{transform:translate(0,0)}19%{transform:translate(0,-26px)}24%{opacity:1;transform:translate(-820px,-90px)}25%,100%{opacity:0;transform:translate(-820px,-90px)}}
@keyframes rot{0%{transform:scaleX(1)}50%{transform:scaleX(.15)}100%{transform:scaleX(1)}}
@keyframes beam{0%,9%{opacity:.12}10%,19%{opacity:0}20%{opacity:.12}}
@keyframes news{0%{opacity:0;transform:translateX(620px)}1%{opacity:1}5%{transform:translateX(0)}16%{opacity:1;transform:translateX(0)}18%,100%{opacity:0;transform:translateX(0)}}
@keyframes mast{0%,6%{transform:scaleY(0)}8%,16%{transform:scaleY(1)}18%,100%{transform:scaleY(0)}}
@keyframes limo{0%{opacity:0;transform:translateX(900px)}1%{opacity:1}5%{transform:translateX(0)}11%{transform:translateX(0)}16%{opacity:1;transform:translateX(-900px)}17%,100%{opacity:0;transform:translateX(-900px)}}
@keyframes dark{0%{opacity:0}.4%{opacity:.85}.6%{opacity:.3}.8%,3%{opacity:.85}3.3%{opacity:.4}3.5%{opacity:.85}4%,100%{opacity:0}}
"""
s = s.replace('</style>', css + '</style>', 1)
s = s.replace('</svg>', '\n'.join(o) + '\n</svg>')
open(p, 'w').write(s)
print('ok', len(s))
