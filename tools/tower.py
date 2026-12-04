import re, random, sys
random.seed(30)
p = sys.argv[1]
s = open(p).read()

# drop the old central tower (body, roof, mast, beacon, its windows, its tree)
def old(e):
    m = re.search(r'\bx="(\d+)"', e)
    return m and 720 <= int(m.group(1)) <= 880
s = re.sub(r'<rect [^>]*/>', lambda m: '' if old(m.group(0)) else m.group(0), s)
s = s.replace('<polygon points="720,40 800,8 880,40" fill="#101c44"/>', '')
s = re.sub(r'<g transform="translate\(742,148\)">.*?</g>\n?', '', s, flags=re.S)
s = re.sub(r'<circle class="beacon"[^>]*/>\n?', '', s)

L, R = 712, 888            # shaft edges
F1, F2 = 744, 856          # facet breaks (corner setbacks)
TOP, PITCH = 122, 14        # first finished floor, floor height
PARTY = 6                  # floor index from the top that holds the party
o = []
a = o.append
a('<g id="tower"><!-- the tower: original artwork, MIT -->')
a('<defs><filter id="glow" x="-30%" y="-200%" width="160%" height="500%"><feGaussianBlur stdDeviation="5"/></filter>'
  '<linearGradient id="tw-l" x1="0" x2="1"><stop offset="0" stop-color="#16285c"/><stop offset="1" stop-color="#122253"/></linearGradient></defs>')
# body: lit left face, middle face, shadowed right face, with recessed corners
a(f'<rect x="{L}" y="{TOP}" width="{F1-L}" height="{420-TOP}" fill="url(#tw-l)"/>')
a(f'<rect x="{F1}" y="{TOP-6}" width="{F2-F1}" height="{420-TOP+6}" fill="#101d47"/>')
a(f'<rect x="{F2}" y="{TOP}" width="{R-F2}" height="{420-TOP}" fill="#0b1536"/>')
a(f'<rect x="{F1-3}" y="{TOP}" width="3" height="{420-TOP}" fill="#070c1e"/>')
a(f'<rect x="{F2}" y="{TOP}" width="3" height="{420-TOP}" fill="#070c1e"/>')
# chamfered shoulders up to the crown
a(f'<polygon points="{L},{TOP} {L+12},{TOP-10} {F1},{TOP-10} {F1},{TOP}" fill="#13245a"/>')
a(f'<polygon points="{F2},{TOP} {F2},{TOP-10} {R-12},{TOP-10} {R},{TOP}" fill="#0a1332"/>')

floors = range((420-TOP)//PITCH)
for i in floors:
    y = TOP + 4 + i*PITCH
    # ribbon windows: one dark glass band per floor
    a(f'<rect x="{L+3}" y="{y}" width="{R-L-6}" height="6" fill="#060b1d" opacity=".85"/>')
    if i == PARTY:
        y -= 3
        a(f'<rect x="{L-8}" y="{y-8}" width="{R-L+16}" height="26" fill="#ffb347" opacity=".5" filter="url(#glow)"/>')
        a(f'<rect x="{L+3}" y="{y}" width="{R-L-6}" height="11" fill="#ffcf5a"/>')
        a(f'<rect x="{L+3}" y="{y+8}" width="{R-L-6}" height="3" fill="#e0782a" opacity=".55"/>')
        for x in range(L+12, R-6, 13):       # mullions on the party floor
            a(f'<rect x="{x}" y="{y}" width="1.5" height="11" fill="#7a4a1e" opacity=".55"/>')
        for cx in (L+22, R-40):              # trees at the windows
            a(f'<g transform="translate({cx},{y+10})"><polygon points="0,-10 -5,-1 5,-1" fill="#1f8a4c"/>'
              f'<circle cx="0" cy="-10.5" r="1.3" fill="#fff4c2"/><circle cx="-2" cy="-4" r=".9" fill="#c8102e"/><circle cx="2" cy="-2.5" r=".9" fill="#2e7dd7"/></g>')
        a(f'<rect class="party" x="{L+3}" y="{y}" width="{R-L-6}" height="11" fill="#fff" opacity="0"/>')
        continue
    x = L + 4
    while x < R - 10:
        w = random.choice((10, 10, 13, 23))
        if random.random() < (0.16 if i > PARTY else 0.08):
            cls = ' class="tw"' if random.random() < .35 else ''
            op = random.choice((.45, .6, .8))
            a(f'<rect{cls} x="{x}" y="{y+1}" width="{min(w, R-4-x)}" height="4" fill="#f2c14e" fill-opacity="{op}"/>')
        x += w + 3

# unfinished floors above the shaft: open steel, plastic sheeting, work lamps
top_unf = TOP - 10 - 3*PITCH
a(f'<rect x="{L+14}" y="{top_unf}" width="{R-L-28}" height="{3*PITCH}" fill="#0c1738" opacity=".55"/>')
for k in range(4):
    yy = top_unf + k*PITCH
    a(f'<rect x="{L+12}" y="{yy}" width="{R-L-24}" height="2" fill="#1d2f66"/>')
for x in range(L+14, R-12, 19):
    a(f'<rect x="{x}" y="{top_unf}" width="2" height="{3*PITCH}" fill="#1d2f66"/>')
for (x, k) in ((L+40, 1), (L+97, 2), (R-44, 0)):
    yy = top_unf + k*PITCH + 9
    a(f'<circle cx="{x}" cy="{yy}" r="1.6" fill="#ffd27a"/><circle cx="{x}" cy="{yy}" r="5" fill="#ffd27a" opacity=".25" filter="url(#glow)"/>')
# roof slab, helipad deck, mast and beacon
roof = top_unf - 4
a(f'<rect x="{L+10}" y="{roof}" width="{R-L-20}" height="4" fill="#15275c"/>')
a(f'<rect x="772" y="{roof-3}" width="56" height="3" fill="#1b2e66"/><rect x="780" y="{roof-4}" width="40" height="1" fill="#f4f7ff" opacity=".35"/>')
a(f'<rect x="862" y="{roof-30}" width="4" height="27" fill="#101c44"/>')
a(f'<circle class="beacon" cx="864" cy="{roof-32}" r="3" fill="#ff3b3b"/>')
# tower crane on the unfinished floors
cm = L + 28
a(f'<rect x="{cm}" y="{roof-44}" width="5" height="44" fill="#14244f"/>')
for yy in range(roof-42, roof, 7):
    a(f'<path d="M{cm} {yy} l5 6 M{cm+5} {yy} l-5 6" stroke="#22356f" stroke-width=".8"/>')
a(f'<rect x="{cm-36}" y="{roof-48}" width="76" height="4" fill="#14244f"/>')
a(f'<rect x="{cm-36}" y="{roof-44}" width="14" height="7" fill="#101c44"/>')
a(f'<path d="M{cm+2} {roof-56} L{cm-30} {roof-48} M{cm+2} {roof-56} L{cm+38} {roof-48}" stroke="#22356f" stroke-width="1"/>')
a(f'<rect x="{cm}" y="{roof-58}" width="5" height="10" fill="#14244f"/>')
a(f'<path d="M{cm+30} {roof-44} v14" stroke="#22356f" stroke-width=".8"/><rect x="{cm+27}" y="{roof-30}" width="6" height="4" fill="#14244f"/>')
a(f'<circle class="beacon b2" cx="{cm+39}" cy="{roof-47}" r="2" fill="#ff3b3b"/>')
a('</g>')

s = s.replace('</svg>', '\n'.join(o) + '\n</svg>')
s = s.replace('.beacon{animation:bk 1.6s steps(1,end) infinite}',
              '.beacon{animation:bk 1.6s steps(1,end) infinite} .b2{animation-delay:.8s} .party{animation:party 4s ease-in-out infinite}')
s = s.replace('@keyframes bk{', '@keyframes party{0%,100%{opacity:0}30%{opacity:.35}45%{opacity:0}70%{opacity:.2}}\n@keyframes bk{')
s = s.replace('<!-- Holiday Heist skyline (original artwork, MIT) -->', '<!-- Holiday Heist skyline v0.8.1 (original artwork, MIT) -->')
open(p, 'w').write(s)
print(len(s), 'roof', roof, 'party y', TOP+4+PARTY*PITCH)
