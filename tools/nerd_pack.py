"""Nerd Pack (v0.10.0): writes theme.json, theme.css, effects.css and fonts for gear-works, space-opera,
dungeon-delve, arcade-8bit and brick-space. The scene art comes from nerd_scenes.py and brick_space_scene.py.
All artwork, names and captions are original; no franchise names, logos, characters or quotes.
Usage: python3 nerd_pack.py <themes-dir> <fonts-dir>"""
import json, os, shutil, sys

THEMES, FONTS = sys.argv[1], sys.argv[2]
VER = "0.10.0"
DARK_NEUTRALS = lambda bg, mid, fg: [[0, "#000000"], [0.11, bg], [0.133, bg], [0.22, mid], [0.5, "#6d7396"], [1, fg]]
LIGHT_NEUTRALS = [[0, "#000000"], [0.3, "#1c1c1f"], [0.46, "#45464d"], [0.8, "#b4b6bd"], [0.91, "#dcdde2"], [0.95, "#eeeff2"], [1, "#ffffff"]]

FONT_SRC = {
    "mona": ("x-fontsource-mona-sans-5.3.0", "mona-sans-latin-{w}-normal.woff2", "MT Mona Sans"),
    "inter": ("x-fontsource-inter-5.3.0", "inter-latin-{w}-normal.woff2", "MT Inter"),
    "nunito": ("x-nunito", "nunito-latin-{w}-normal.woff2", "MT Nunito"),
    "orbitron": ("x-orbitron", "orbitron-latin-{w}-normal.woff2", "MT Orbitron"),
    "cinzel": ("x-cinzel", "cinzel-latin-{w}-normal.woff2", "MT Cinzel"),
    "pixel": ("x-press-start-2p", "press-start-2p-latin-{w}-normal.woff2", "MT Pixel"),
}


def fonts(code, wanted):
    """Copy the woff2 files into assets/ and return the @font-face block."""
    out = []
    for key, weights in wanted:
        d, pat, fam = FONT_SRC[key]
        for w in weights:
            src = os.path.join(FONTS, d, "package", "files", pat.format(w=w))
            dst = f"{key}-{w}.woff2"
            shutil.copyfile(src, os.path.join(THEMES, code, "assets", dst))
            out.append(f'@font-face {{ font-family: "{fam}"; font-weight: {w}; font-display: swap; src: url("mt/{dst}") format("woff2"); }}')
    return "\n".join(out)


def captions(S, rows, banner, empty, cap_css):
    c = [f'{S} h1.title::after {{ display: inline-block; margin: 4px 0 0; {cap_css} }}']
    for page, text in rows:
        sel = f'{S} body h1.title::after' if page == "*" else f'{S} body[data-page{page}] h1.title::after'
        c.append(f'{sel} {{ content: "{text}"; }}')
    c.append(f'{S} body[data-page="dashboard/index"] .main.container::before {{ content: "{banner[0]}"; display: block; margin: 16px 0 14px; {banner[1]} }}')
    c.append(f'{S} tr.empty-table-tableRow td {{ font-size: 0 !important; }}')
    c.append(f'{S} tr.empty-table-tableRow td::after {{ content: "{empty[0]}"; font-size: 13px; color: {empty[1]}; }}')
    return "\n".join(c)


def common(S, body_font, head_font, v):
    """Shared structure: fonts, header, nav, panels, buttons. v holds the colours."""
    return f"""
{S} body, {S} input, {S} select, {S} textarea, {S} button {{ font-family: {body_font}; }}
{S} h1, {S} h2, {S} h3, {S} .dashboard-widget-header {{ font-family: {head_font}; }}
{S} body {{ background-color: {v['bg']} !important; }}

/* header and nav */
{S} #app-header > header, {S} #app-header {{ background: {v['head']} !important; }}
{S} #app-header {{ box-shadow: {v['head_shadow']} !important; }}
{S} #app-header a, {S} #app-header a *, {S} #app-header [class*="_toolbar-right_"], {S} #app-header [class*="_toolbar-right_"] * {{ color: {v['head_fg']} !important; }}
{S} #app-header [class*="_top-nav_"], {S} #app-header [class*="_sub-nav_"] {{ background: {v['nav']} !important; box-shadow: {v['nav_shadow']} !important; }}
{S} #app-header [class*="_top-nav_"] *, {S} #app-header [class*="_sub-nav_"] * {{ color: {v['nav_fg']} !important; }}
{S} #app-header [class*="_top-nav_"] a:hover {{ background: {v['nav_hover']} !important; }}
{S} #app-header input {{ background: {v['input_bg']} !important; color: {v['input_fg']} !important; }}

/* panels */
{S} .dashboard-widget {{ background: {v['panel']} !important; border: {v['panel_border']} !important; border-radius: {v['radius']} !important; box-shadow: {v['panel_shadow']} !important; }}
{S} .dashboard-widget-header {{ position: relative; background: {v['wh']} !important; border-radius: {v['radius']} {v['radius']} 0 0; margin: 0 0 8px !important; padding-left: 12px !important; box-shadow: {v['wh_shadow']} !important; }}
{S} .dashboard-widget-header, {S} .dashboard-widget-header * {{ color: {v['wh_fg']} !important; }}

/* buttons and links */
{S} .btn-primary, {S} .btn.btn-primary {{ background: {v['btn']} !important; border: 0 !important; color: {v['btn_fg']} !important; border-radius: {v['radius']} !important; box-shadow: {v['btn_shadow']} !important; }}
{S} .btn-primary:hover {{ filter: brightness(1.1); }}
{S} .btn-primary:active {{ transform: translateY(2px); }}
{S} a {{ color: {v['link']}; }}
{S} footer.footer {{ border-top: {v['footer']} !important; }}
"""


def effects(code, title, blurb, svg, h_vh, w, h, focal_px):
    focal = round(focal_px / h * h_vh, 1)
    return f"""/* {title} — effects.css (v{VER})
   {blurb}
   Click-through; nothing moves with "reduce motion". Fainter away from the dashboard. */
/* artwork {w}x{h} drawn {h_vh}vh tall; its focal point sits {focal}vh in: centred in the empty margin left of the
   ~1180px content column, never closer than 9vw to the edge */
html[data-theme="{code}"] body::after {{
  content: ""; position: fixed; left: 0; right: 0; bottom: 0; height: {h_vh}vh; z-index: -1; pointer-events: none;
  background: url("mt/{svg}") calc(max(9vw, (100vw - 1180px) / 4) - {focal}vh) 100% / auto 100% repeat-x; opacity: .9;
}}
html[data-theme="{code}"] body:not([data-page="dashboard/index"])::after {{ opacity: .5; }}
"""


def accents(c1, c2):
    return [{"hues": [140, 195], "minSat": 0.3, "color": c1, "ref": "#01a982"},
            {"hues": [195, 225], "minSat": 0.3, "color": c2, "ref": "#146e97"}]


def write(code, meta, css, fx):
    d = os.path.join(THEMES, code)
    json.dump(meta, open(os.path.join(d, "theme.json"), "w"), indent=2)
    open(os.path.join(d, "theme.css"), "w").write(css)
    open(os.path.join(d, "effects.css"), "w").write(fx)


# ------------------------------------------------------------------------------------------------ Gear Works
def gear_works():
    code, S = "gear-works", 'html[data-theme="gear-works"]'
    ff = fonts(code, [("mona", (400, 700, 800))])
    v = dict(bg="#1b1d20", head="#2a2d31", head_shadow="inset 0 -4px 0 #c91a09", head_fg="#eef0f2",
             nav="#6c6e68", nav_shadow="inset 0 -3px 0 #4e504b", nav_fg="#ffffff", nav_hover="rgba(255,255,255,.15)",
             input_bg="#1b1d20", input_fg="#eef0f2", panel="#25282c", panel_border="1px solid #3a3d42", radius="4px",
             panel_shadow="0 2px 0 rgba(0,0,0,.35)", wh="#a0a5a9", wh_shadow="inset 0 -3px 0 #7d8286", wh_fg="#15171a",
             btn="#c91a09", btn_fg="#fff", btn_shadow="inset 0 -3px 0 #8c1206", link="#f2cd37", footer="4px solid #f2cd37")
    body = '"MT Mona Sans", "Segoe UI", Arial, sans-serif'
    css = f"""/* Gear Works — theme.css (v{VER}). Technic-style build: grey studless beams with pin holes, red, yellow and
   blue pins, gears turning along the bottom. Original artwork and captions; no brand names or set designs. */
{ff}
{common(S, body, body, v)}
/* a faint workshop mat: a grid of beam holes */
{S} body {{ background-image: radial-gradient(circle, #24272b 0 3px, transparent 3.5px) !important; background-size: 22px 22px !important; }}
/* panel titles are grey beams: a row of round pin holes along the bottom edge, a blue pin at each end */
{S} .dashboard-widget-header {{ font-weight: 800; letter-spacing: .03em; }}
{S} .dashboard-widget-header::after {{
  content: ""; position: absolute; left: 6px; right: 6px; bottom: 4px; height: 8px; pointer-events: none; opacity: .55;
  background: radial-gradient(circle at 8px 4px, #4e504b 0 3px, transparent 3.5px) 0 0 / 16px 8px repeat-x;
}}
{S} .dashboard-widget-header::before {{
  content: ""; position: absolute; right: 8px; top: 50%; width: 10px; height: 10px; margin-top: -5px; border-radius: 50%;
  background: #0055bf; box-shadow: -16px 0 0 #f2cd37, -32px 0 0 #c91a09;
}}
{captions(S, [
    ("*", "Assembly · check the gear ratio"),
    ('="instances/index"', "Running builds · all axles turning"),
    ('="serverGroups/index"', "Chassis"),
    ('^="backups/"', "Spare pins · you can never have too many"),
    ('^="networks/"', "Drive train · shafts, joints and couplings"),
    ('^="storage"', "Parts trays"),
    ('^="provisioning/catalog"', "Build manuals · 2-in-1 models"),
    ('^="workflows/"', "Gearbox · one stage drives the next"),
    ('^="tasks/"', "Gearbox · one stage drives the next"),
    ('^="policies"', "Torque limits"),
    ('^="logs"', "Parts list"),
    ('^="users"', "Engineers"),
], ("TORQUE NOMINAL · 3 OF 3 GEARS MESHING · NO PINS LEFT OVER (SUSPICIOUS)",
    'padding: 9px 14px; border-radius: 4px; background: #f2cd37; box-shadow: inset 0 -4px 0 #c9a80f; color: #15171a; font: 800 12.5px/1.4 "MT Mona Sans", Arial, sans-serif; letter-spacing: .08em;'),
   ("Missing pin. It's in the carpet. It's always in the carpet.", "#a0a5a9"),
   'padding: 2px 10px; border-radius: 3px; background: #6c6e68; color: #fff; font: 800 11px/1.6 "MT Mona Sans", Arial, sans-serif; letter-spacing: .06em; text-transform: uppercase;')}
"""
    meta = dict(code=code, name="Gear Works", base="hpedark", dark=True,
                description="Technic-style build: grey beams with pin holes, red, yellow and blue pins, and along the bottom of every page a gear train, a pumping piston and a conveyor of crates",
                neutrals=DARK_NEUTRALS("#1b1d20", "#2a2d31", "#eef0f2"), accents=accents("#c91a09", "#0055bf"),
                vars={"--mt-accent": "#c91a09", "--mt-bg": "#1b1d20", "--mt-fg": "#eef0f2", "--mt-yellow": "#f2cd37", "--mt-blue": "#0055bf", "--mt-grey": "#a0a5a9"})
    write(code, meta, css, effects(code, "Gear Works", "Along the bottom: gears meshing at their real ratios, a crank driving a piston, crates riding a belt.",
                                   "scene.svg", 26, 1600, 300, 210))


# ------------------------------------------------------------------------------------------------ Space Opera
def space_opera():
    code, S = "space-opera", 'html[data-theme="space-opera"]'
    ff = fonts(code, [("inter", (400, 600, 700)), ("orbitron", (600, 800))])
    v = dict(bg="#060914", head="#0b1024", head_shadow="inset 0 -2px 0 #e8b04a", head_fg="#e8ecf8",
             nav="#0f1730", nav_shadow="inset 0 -1px 0 rgba(89,195,255,.45)", nav_fg="#cfe9ff", nav_hover="rgba(89,195,255,.14)",
             input_bg="#060914", input_fg="#e8ecf8", panel="rgba(13,19,40,.92)", panel_border="1px solid rgba(89,195,255,.28)", radius="2px",
             panel_shadow="0 0 0 1px rgba(0,0,0,.4), 0 0 18px rgba(89,195,255,.08)", wh="linear-gradient(90deg, rgba(89,195,255,.16), transparent 70%)",
             wh_shadow="inset 3px 0 0 #e8b04a", wh_fg="#e8b04a", btn="#e8b04a", btn_fg="#0b1024", btn_shadow="0 0 12px rgba(232,176,74,.35)",
             link="#59c3ff", footer="1px solid #e8b04a")
    body, head = '"MT Inter", "Segoe UI", Arial, sans-serif', '"MT Orbitron", "MT Inter", Arial, sans-serif'
    css = f"""/* Space Opera — theme.css (v{VER}). Starship bridge: deep navy, holo-blue readouts, gold trim, wide-set
   display type. Original artwork, ships and captions; no franchise names, logos, characters or quotes. */
{ff}
{common(S, body, head, v)}
/* the void behind everything: a few fixed stars */
{S} body {{ background-image:
  radial-gradient(1px 1px at 12% 18%, #fff 50%, transparent 51%), radial-gradient(1px 1px at 68% 9%, #cfe9ff 50%, transparent 51%),
  radial-gradient(1.5px 1.5px at 41% 33%, #fff 50%, transparent 51%), radial-gradient(1px 1px at 88% 41%, #fff 50%, transparent 51%),
  radial-gradient(1px 1px at 23% 62%, #ffe6b0 50%, transparent 51%), radial-gradient(1px 1px at 77% 71%, #fff 50%, transparent 51%) !important;
  background-size: 640px 420px !important; }}
{S} h1, {S} .dashboard-widget-header {{ text-transform: uppercase; letter-spacing: .12em; font-weight: 800; }}
{S} #app-header [class*="_top-nav_"] * {{ font-family: {head}; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; font-size: 11.5px; }}
/* holo readout corners on every panel */
{S} .dashboard-widget {{ position: relative; }}
{S} .dashboard-widget::after {{
  content: ""; position: absolute; inset: -1px; pointer-events: none;
  background: linear-gradient(#59c3ff, #59c3ff) 0 0 / 14px 2px, linear-gradient(#59c3ff, #59c3ff) 0 0 / 2px 14px,
              linear-gradient(#59c3ff, #59c3ff) 100% 100% / 14px 2px, linear-gradient(#59c3ff, #59c3ff) 100% 100% / 2px 14px;
  background-repeat: no-repeat;
}}
{captions(S, [
    ("*", "Bridge console · standing by"),
    ('="instances/index"', "The fleet · all ships reporting"),
    ('="serverGroups/index"', "Squadrons"),
    ('^="backups/"', "Escape pods · fuelled and ready"),
    ('^="networks/"', "Hyperspace lanes"),
    ('^="storage"', "Cargo holds"),
    ('^="provisioning/catalog"', "Shipyard · choose a hull"),
    ('^="workflows/"', "Flight plans"),
    ('^="tasks/"', "Flight plans"),
    ('^="policies"', "Fleet regulations"),
    ('^="logs"', "Ship's log"),
    ('^="users"', "Crew manifest"),
], ("SECTOR 9 · HYPERDRIVES NOMINAL · SHIELDS AT 100% · THE FLEET AWAITS YOUR ORDERS, COMMANDER",
    'padding: 10px 14px; border: 1px solid rgba(232,176,74,.6); background: rgba(232,176,74,.08); color: #e8b04a; font: 600 12px/1.4 "MT Orbitron", Arial, sans-serif; letter-spacing: .14em;'),
   ("No contacts on scanners. Just the hum of the void.", "#8fa3c7"),
   'padding: 2px 10px; border: 1px solid rgba(89,195,255,.5); color: #59c3ff; font: 600 10.5px/1.7 "MT Orbitron", Arial, sans-serif; letter-spacing: .14em; text-transform: uppercase;')}
"""
    meta = dict(code=code, name="Space Opera", base="hpedark", dark=True,
                description="Starship bridge: deep navy, holo-blue readouts and gold trim, wide-set display type, and along the bottom a starfield with a ringed planet, invented starships and a hyperspace jump now and then",
                neutrals=DARK_NEUTRALS("#060914", "#0f1730", "#e8ecf8"), accents=accents("#e8b04a", "#59c3ff"),
                vars={"--mt-accent": "#e8b04a", "--mt-bg": "#060914", "--mt-fg": "#e8ecf8", "--mt-holo": "#59c3ff", "--mt-gold": "#e8b04a"})
    write(code, meta, css, effects(code, "Space Opera", "Along the bottom: a starfield, a ringed planet, invented starships crossing, and every 97 s a hyperspace jump.",
                                   "scene.svg", 30, 1600, 360, 1200))


# ------------------------------------------------------------------------------------------------ Dungeon Delve
def dungeon_delve():
    code, S = "dungeon-delve", 'html[data-theme="dungeon-delve"]'
    ff = fonts(code, [("inter", (400, 600, 700)), ("cinzel", (600, 800))])
    v = dict(bg="#efe3c4", head="#3a2a1a", head_shadow="inset 0 -4px 0 #c9a227", head_fg="#f4e6c4",
             nav="#5a3a22", nav_shadow="inset 0 -2px 0 #2a1d12", nav_fg="#f4e6c4", nav_hover="rgba(201,162,39,.25)",
             input_bg="#f8efd8", input_fg="#2a1d12", panel="#f8efd8", panel_border="1px solid #c9b182", radius="3px",
             panel_shadow="0 2px 6px rgba(58,42,26,.18)", wh="#8c0e22", wh_shadow="inset 0 -3px 0 #5e0916", wh_fg="#f8efd8",
             btn="#8c0e22", btn_fg="#f8efd8", btn_shadow="inset 0 -3px 0 #5e0916", link="#8c0e22", footer="3px double #c9a227")
    body, head = '"MT Inter", "Segoe UI", Arial, sans-serif', '"MT Cinzel", Georgia, serif'
    css = f"""/* Dungeon Delve — theme.css (v{VER}). Tabletop adventure: parchment pages, a dark wood header with brass trim,
   crimson banners, carved-capital headings. Original artwork and captions; no game names, logos or quotes. */
{ff}
{common(S, body, head, v)}
/* parchment: soft blotches and a darker edge */
{S} body {{ background-image: radial-gradient(ellipse at 20% 10%, rgba(255,255,255,.35), transparent 40%),
  radial-gradient(ellipse at 80% 60%, rgba(160,120,60,.12), transparent 45%), radial-gradient(ellipse at 50% 50%, transparent 60%, rgba(120,80,30,.18)) !important;
  background-attachment: fixed !important; }}
{S} body, {S} .dashboard-widget {{ color: #2a1d12; }}
{S} h1, {S} .dashboard-widget-header {{ font-weight: 800; letter-spacing: .05em; }}
{S} #app-header [class*="_top-nav_"] * {{ font-family: {head}; font-weight: 600; letter-spacing: .06em; }}
/* panel titles are crimson banners with a swallowtail end */
{S} .dashboard-widget-header {{ margin-right: 14px !important; }}
{S} .dashboard-widget-header::after {{
  content: ""; position: absolute; right: -14px; top: 0; bottom: 3px; width: 14px; background: #8c0e22;
  clip-path: polygon(0 0, 100% 0, 45% 50%, 100% 100%, 0 100%);
}}
{captions(S, [
    ("*", "Chapter one · the adventure begins"),
    ('="instances/index"', "Your party · all at full health"),
    ('="serverGroups/index"', "Guilds"),
    ('^="backups/"', "Resurrection scrolls"),
    ('^="networks/"', "Secret passages"),
    ('^="storage"', "Treasure vault"),
    ('^="provisioning/catalog"', "Spellbook · choose a spell"),
    ('^="workflows/"', "Quests"),
    ('^="tasks/"', "Side quests"),
    ('^="policies"', "House rules · the referee is always right"),
    ('^="logs"', "Adventurer's journal"),
    ('^="users"', "Character sheets"),
], ("ROLL FOR INITIATIVE · THE PARTY IS AT FULL HEALTH · NO MIMICS DETECTED (PROBABLY)",
    'padding: 10px 14px; border: 1px solid #c9a227; border-radius: 3px; background: #3a2a1a; color: #f4e6c4; font: 800 12.5px/1.4 "MT Cinzel", Georgia, serif; letter-spacing: .08em;'),
   ("The room is empty. Suspiciously empty.", "#6b5a44"),
   'padding: 2px 10px; border-radius: 2px; background: #3a2a1a; color: #c9a227; font: 600 11px/1.7 "MT Cinzel", Georgia, serif; letter-spacing: .08em;')}
"""
    meta = dict(code=code, name="Dungeon Delve", base="hpe", dark=False,
                description="Tabletop adventure: parchment pages, a dark wood header with brass trim, crimson banners and carved-capital headings, and along the bottom a torchlit dungeon where a d20 rolls now and then",
                neutrals=LIGHT_NEUTRALS, accents=accents("#8c0e22", "#5a3a22"),
                vars={"--mt-accent": "#8c0e22", "--mt-bg": "#efe3c4", "--mt-fg": "#2a1d12", "--mt-gold": "#c9a227", "--mt-wood": "#3a2a1a"})
    write(code, meta, css, effects(code, "Dungeon Delve", "Along the bottom: a stone dungeon with flickering torches, a treasure chest, and a d20 that rolls now and then (sometimes a critical hit).",
                                   "scene.svg", 26, 1600, 300, 760))


# ------------------------------------------------------------------------------------------------ 8-Bit Arcade
def arcade():
    code, S = "arcade-8bit", 'html[data-theme="arcade-8bit"]'
    ff = fonts(code, [("inter", (400, 600, 700)), ("pixel", (400,))])
    v = dict(bg="#0b0b1a", head="#16163a", head_shadow="0 4px 0 #ff5a8a", head_fg="#ffffff",
             nav="#0b0b1a", nav_shadow="inset 0 -4px 0 #3ee0ff", nav_fg="#3ee0ff", nav_hover="rgba(62,224,255,.18)",
             input_bg="#0b0b1a", input_fg="#ffffff", panel="#141432", panel_border="4px solid #2c2c6a", radius="0",
             panel_shadow="6px 6px 0 #000", wh="#2c2c6a", wh_shadow="none", wh_fg="#ffd34a",
             btn="#ff5a8a", btn_fg="#0b0b1a", btn_shadow="4px 4px 0 #000", link="#3ee0ff", footer="4px solid #ffd34a")
    body, head = '"MT Inter", "Segoe UI", Arial, sans-serif', '"MT Pixel", "Courier New", monospace'
    css = f"""/* 8-Bit Arcade — theme.css (v{VER}). Arcade cabinet: hard pixel edges and drop shadows, pixel-font headings,
   neon pink, cyan and coin gold, faint scanlines. Original artwork, sprite and captions; no game names or characters. */
{ff}
{common(S, body, head, v)}
{S} * {{ border-radius: 0 !important; }}
/* scanlines over the page background */
{S} body {{ background-image: repeating-linear-gradient(0deg, rgba(255,255,255,.025) 0 1px, transparent 1px 3px) !important; }}
{S} h1, {S} .dashboard-widget-header {{ font-size: 12px !important; line-height: 2 !important; letter-spacing: .04em; text-transform: uppercase; }}
{S} h1.title {{ font-size: 16px !important; color: #ffd34a; text-shadow: 3px 3px 0 #ff5a8a; }}
{S} #app-header [class*="_top-nav_"] * {{ font-family: {head}; font-size: 10px !important; text-transform: uppercase; }}
{S} .btn-primary {{ font-family: {head}; font-size: 10px !important; text-transform: uppercase; }}
{S} .btn-primary:active {{ box-shadow: 1px 1px 0 #000 !important; transform: translate(3px, 3px); }}
/* a blinking cursor after each panel title */
{S} .dashboard-widget-header::after {{ content: "▮"; margin-left: 6px; color: #3ee0ff; animation: mt-blink 1s steps(1, end) infinite; }}
@keyframes mt-blink {{ 50% {{ opacity: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ {S} .dashboard-widget-header::after {{ animation: none; }} }}
{captions(S, [
    ("*", "Level select"),
    ('="instances/index"', "Player select · all players ready"),
    ('="serverGroups/index"', "Teams"),
    ('^="backups/"', "Save points"),
    ('^="networks/"', "Link cables"),
    ('^="storage"', "Memory card · 15 blocks free"),
    ('^="provisioning/catalog"', "Choose your character"),
    ('^="workflows/"', "Combos"),
    ('^="tasks/"', "Combos"),
    ('^="policies"', "How to play"),
    ('^="logs"', "High scores"),
    ('^="users"', "Player 1 · Player 2"),
], ("PLAYER 1 READY · 3 LIVES · HIGH SCORE 999,990 · INSERT COIN TO CONTINUE",
    'padding: 12px 14px; background: #000; border: 4px solid #ff5a8a; box-shadow: 6px 6px 0 #3ee0ff; color: #ffd34a; font: 400 10.5px/1.8 "MT Pixel", monospace;'),
   ("GAME OVER. CONTINUE? 9... 8... 7...", "#ff5a8a"),
   'padding: 4px 10px; background: #ff5a8a; color: #0b0b1a; font: 400 9px/1.8 "MT Pixel", monospace; text-transform: uppercase; box-shadow: 3px 3px 0 #000;')}
"""
    meta = dict(code=code, name="8-Bit Arcade", base="hpedark", dark=True,
                description="Arcade cabinet: hard pixel edges and drop shadows, pixel-font headings, neon pink, cyan and coin gold, and along the bottom an invented pixel hero running a platformer level",
                neutrals=DARK_NEUTRALS("#0b0b1a", "#16163a", "#ffffff"), accents=accents("#ff5a8a", "#3ee0ff"),
                vars={"--mt-accent": "#ff5a8a", "--mt-bg": "#0b0b1a", "--mt-fg": "#ffffff", "--mt-cyan": "#3ee0ff", "--mt-gold": "#ffd34a"})
    write(code, meta, css, effects(code, "8-Bit Arcade", "Along the bottom: an invented pixel hero running and hopping a platformer level, spinning coins, a HUD with INSERT COIN blinking.",
                                   "scene.svg", 26, 1600, 300, 30))


# ------------------------------------------------------------------------------------------------ Brick Space
def brick_space():
    code, S = "brick-space", 'html[data-theme="brick-space"]'
    ff = fonts(code, [("nunito", (700, 800, 900))])
    v = dict(bg="#0a0f1e", head="#0b5ed7", head_shadow="inset 0 -5px 0 #08479f", head_fg="#ffffff",
             nav="#a0a5a9", nav_shadow="inset 0 -5px 0 #7d8286", nav_fg="#15171a", nav_hover="rgba(255,255,255,.3)",
             input_bg="#e9eaec", input_fg="#15171a", panel="#141b2e", panel_border="0", radius="6px",
             panel_shadow="inset 0 -5px 0 #0c1222, 0 2px 0 rgba(0,0,0,.3)", wh="#0b5ed7", wh_shadow="inset 0 -4px 0 #08479f", wh_fg="#ffffff",
             btn="#f7d117", btn_fg="#15171a", btn_shadow="inset 0 -4px 0 #c9a80f", link="#7fb4ff", footer="5px solid #a0a5a9")
    body = '"MT Nunito", Nunito, "Segoe UI", Arial, sans-serif'
    css = f"""/* Brick Space — theme.css (v{VER}). Brick-built moon base: blue and light-grey studded bricks, trans-yellow
   canopies, a starry sky. Original artwork, shuttle and captions; generic bricks only, no brand names, logos or set designs. */
{ff}
{common(S, body, body, v)}
{S} body, {S} input, {S} select, {S} textarea, {S} button {{ font-weight: 700; }}
{S} body {{ background-image: radial-gradient(1px 1px at 15% 20%, #fff 50%, transparent 51%), radial-gradient(1px 1px at 72% 12%, #fff 50%, transparent 51%),
  radial-gradient(1.5px 1.5px at 44% 38%, #dfe8ff 50%, transparent 51%), radial-gradient(1px 1px at 86% 47%, #fff 50%, transparent 51%) !important;
  background-size: 560px 380px !important; }}
/* studs along the top of the header, and on every panel title (blue and grey alternating) */
{S} #app-header::before {{
  content: ""; position: absolute; left: 0; right: 0; top: 0; height: 6px; pointer-events: none; z-index: 1;
  background: radial-gradient(ellipse 7px 3px at 12px 3px, rgba(255,255,255,.35) 0 100%, transparent 101%) 0 0 / 24px 6px repeat-x;
}}
{S} .dashboard-widget {{ overflow: visible !important; margin-top: 8px; }}
{S} .dashboard-widget-header {{ --b: #0b5ed7; --bd: #08479f; background: var(--b) !important; box-shadow: inset 0 -4px 0 var(--bd) !important; font-weight: 900; }}
{S} .dashboard-widget-header::before {{
  content: ""; position: absolute; left: 0; right: 0; top: -6px; height: 7px; pointer-events: none;
  background: radial-gradient(ellipse 7px 3.5px at 12px 4px, var(--b) 0 100%, transparent 101%) 0 0 / 24px 7px repeat-x;
}}
{S} .dashboard-widget:nth-of-type(2n) .dashboard-widget-header {{ --b: #a0a5a9; --bd: #7d8286; }}
{S} .dashboard-widget:nth-of-type(2n) .dashboard-widget-header, {S} .dashboard-widget:nth-of-type(2n) .dashboard-widget-header * {{ color: #15171a !important; }}
{S} #app-header [class*="_top-nav_"] * {{ font-weight: 800; }}
{captions(S, [
    ("*", "Mission control · all systems go"),
    ('="instances/index"', "Base modules · all pressurised"),
    ('="serverGroups/index"', "Outposts"),
    ('^="backups/"', "Spare parts crater"),
    ('^="networks/"', "Comms relays"),
    ('^="storage"', "Cargo bays"),
    ('^="provisioning/catalog"', "Launch manifest · pick a payload"),
    ('^="workflows/"', "Mission plans"),
    ('^="tasks/"', "Mission plans"),
    ('^="policies"', "Base rules · helmets on past the airlock"),
    ('^="logs"', "Mission log"),
    ('^="users"', "Crew"),
], ("MOON BASE ONLINE · SHUTTLE ON SCHEDULE · ROVER CHARGED · ALL STUDS ACCOUNTED FOR",
    'padding: 9px 14px; border-radius: 6px; background: #f7d117; box-shadow: inset 0 -5px 0 #c9a80f; color: #15171a; font: 900 12.5px/1.4 "MT Nunito", Arial, sans-serif; letter-spacing: .08em;'),
   ("Nothing here but moon dust.", "#8d9195"),
   'padding: 2px 10px; border-radius: 4px; background: #a0a5a9; color: #15171a; box-shadow: inset 0 -3px 0 #7d8286; font: 900 11px/1.6 "MT Nunito", Arial, sans-serif; letter-spacing: .06em; text-transform: uppercase;')}
"""
    meta = dict(code=code, name="Brick Space", base="hpedark", dark=True,
                description="Brick-built moon base: blue and light-grey studded bricks with trans-yellow canopies on a starry sky, and along the bottom a grey moon baseplate where a shuttle lands and lifts off and a rover trundles past",
                neutrals=DARK_NEUTRALS("#0a0f1e", "#141b2e", "#e9eaec"), accents=accents("#0b5ed7", "#f7d117"),
                vars={"--mt-accent": "#0b5ed7", "--mt-bg": "#0a0f1e", "--mt-fg": "#e9eaec", "--mt-grey": "#a0a5a9", "--mt-tyellow": "#f7d117"})
    write(code, meta, css, effects(code, "Brick Space", "Along the bottom: a grey moon baseplate with craters, a blue-and-grey base with a turning radar dish, a shuttle that lifts off and lands again every 96 s, and a rover.",
                                   "scene.svg", 26, 1600, 320, 870))


for f in (gear_works, space_opera, dungeon_delve, arcade, brick_space):
    f()
print("nerd pack written")
