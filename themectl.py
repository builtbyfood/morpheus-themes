#!/usr/bin/env python3
# morpheus-themes / themectl.py
# Version: 0.12.1
# Builds and registers custom UI themes on an HPE Morpheus 9.1+ appliance.
#
# How it works (verified on Morpheus 9.1.0):
#   * nginx serves /assets/ straight from /var/opt/morpheus/nginx/storage/assets
#   * the page links  /assets/themes/<ui_theme.css_folder>/app.css  for the user's theme
#   * the user's choice is user.active_theme (a ui_theme.code)
#   * <html data-theme="<code>"> is set from the theme code, so design-system tokens
#     scoped to [data-theme="hpe"] in style.css must be re-emitted for every custom theme
#
# This tool copies a built-in base theme folder, recolours every CSS colour through
# the theme's palette rules, re-emits the design-system tokens for the new code,
# appends the theme's own CSS (effects, fonts), and registers the ui_theme row.
#
# Run as root on the Morpheus appliance.  Python 3.6+, standard library only.

import argparse
import colorsys
import gzip
import json
import os
import re
import shutil
import subprocess
import sys

VERSION = "0.12.1"

STORAGE = "/var/opt/morpheus/nginx/storage/assets"
MANIFESTS = [
    "/opt/morpheus/lib/tomcat/webapps/ROOT/assets/manifest.properties",
]
SECRETS = "/etc/morpheus/morpheus-secrets.json"
MYSQL = "/opt/morpheus/embedded/bin/mysql"
OWNER = "morpheus-app"
HERE = os.path.dirname(os.path.abspath(__file__))
THEMES_DIR = os.path.join(HERE, "themes")
MARK = "morpheus-themes"          # written into ui_theme.description so we only touch our rows
PLUGINS_DIR = "/var/opt/morpheus/morpheus-ui/plugins"
CODE_RE = re.compile(r"^[a-z][a-z0-9-]{1,40}$")
BUILTIN = {"hpe", "hpedark", "default", "darkmode", "dark"}


# --------------------------------------------------------------------------- colours

HEX_RE = re.compile(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])")
RGB_RE = re.compile(r"rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*(?:,\s*([\d.]+)(%?)\s*)?\)")
URL_RE = re.compile(r"url\([^)]*\)")


def hex_to_rgba(h):
    h = h.lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    a = int(h[6:8], 16) / 255.0 if len(h) == 8 else 1.0
    return r, g, b, a


def fmt(r, g, b, a):
    r, g, b = [max(0, min(255, int(round(v)))) for v in (r, g, b)]
    if a >= 0.999:
        return "#%02x%02x%02x" % (r, g, b)
    return "rgba(%d,%d,%d,%s)" % (r, g, b, ("%.3f" % a).rstrip("0").rstrip("."))


def hls(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    return h * 360.0, l, s


def from_hls(h, l, s):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return r * 255, g * 255, b * 255


def mix(c1, c2, t):
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(3))


class Palette(object):
    """Maps a base-theme colour to the theme's colour."""

    def __init__(self, spec, protected):
        self.exact = {}
        for k, v in (spec.get("exact") or {}).items():
            self.exact[fmt(*hex_to_rgba(k)[:3] + (1.0,))] = hex_to_rgba(v)[:3]
        stops = spec.get("neutrals") or [[0, "#000000"], [1, "#ffffff"]]
        self.stops = sorted([(float(p), hex_to_rgba(c)[:3]) for p, c in stops])
        self.neutral_sat = float(spec.get("neutralSaturation", 0.16))
        self.accents = []
        for a in spec.get("accents") or []:
            ref = hex_to_rgba(a.get("ref", "#01a982"))
            rh, rl, rs = hls(*ref[:3])
            col = hex_to_rgba(a["color"])
            ch, cl, cs = hls(*col[:3])
            self.accents.append({
                "lo": float(a["hues"][0]), "hi": float(a["hues"][1]),
                "minSat": float(a.get("minSat", 0.25)),
                "rl": rl, "rs": max(rs, 0.01), "ch": ch, "cl": cl, "cs": cs,
            })
        self.hue_shift = float(spec.get("hueShift", 0))
        self.sat_scale = float(spec.get("satScale", 1.0))
        self.protected = set(protected)
        self.cache = {}

    def neutral(self, l):
        st = self.stops
        if l <= st[0][0]:
            return st[0][1]
        for i in range(1, len(st)):
            if l <= st[i][0]:
                p0, c0 = st[i - 1]
                p1, c1 = st[i]
                t = (l - p0) / (p1 - p0) if p1 > p0 else 0
                return mix(c0, c1, t)
        return st[-1][1]

    def map(self, r, g, b, a):
        key = (r, g, b)
        if key not in self.cache:
            self.cache[key] = self._map(r, g, b)
        nr, ng, nb = self.cache[key]
        return fmt(nr, ng, nb, a)

    def _map(self, r, g, b):
        solid = fmt(r, g, b, 1.0)
        if solid in self.exact:
            return self.exact[solid]
        if solid in self.protected:
            return (r, g, b)
        h, l, s = hls(r, g, b)
        if s < self.neutral_sat or l < 0.03 or l > 0.985:
            return self.neutral(l)
        for ac in self.accents:
            lo, hi = ac["lo"], ac["hi"]
            inside = (lo <= h <= hi) if lo <= hi else (h >= lo or h <= hi)
            if inside and s >= ac["minSat"]:
                nl = ac["cl"] + (l - ac["rl"])
                ns = ac["cs"] * min(1.6, s / ac["rs"])
                return from_hls(ac["ch"], nl, ns)
        return from_hls(h + self.hue_shift, l, s * self.sat_scale)


def recolour_value(value, pal):
    """Recolour colours in one CSS value, leaving url(...) untouched."""
    out, last = [], 0
    for m in URL_RE.finditer(value):
        out.append(_recolour_plain(value[last:m.start()], pal))
        out.append(m.group(0))
        last = m.end()
    out.append(_recolour_plain(value[last:], pal))
    return "".join(out)


def _recolour_plain(text, pal):
    def hx(m):
        return pal.map(*hex_to_rgba(m.group(0)))

    def rgb(m):
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        a = 1.0
        if m.group(4) is not None:
            a = float(m.group(4)) / (100.0 if m.group(5) else 1.0)
        return pal.map(r, g, b, a)

    return RGB_RE.sub(rgb, HEX_RE.sub(hx, text))


DECL_RE = re.compile(r"([;{]\s*)(--[\w-]+|[a-zA-Z-]+)(\s*:\s*)([^;{}]+)")


def recolour_css(css, pal):
    """Recolour declaration values only (selectors such as #add or #cafe are left alone)."""
    return DECL_RE.sub(lambda m: m.group(1) + m.group(2) + m.group(3) + recolour_value(m.group(4), pal), css)


# --------------------------------------------------------------------------- css parsing

def strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def parse_rules(css):
    """Tiny brace parser: returns [(prelude, body, children_or_None)]."""
    rules, i, n = [], 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j < 0:
            break
        semi = css.find(";", i)
        if 0 <= semi < j:          # @import / @charset style statement
            i = semi + 1
            continue
        prelude = css[i:j].strip()
        depth, k, quote = 1, j + 1, None
        while k < n and depth:
            c = css[k]
            if quote:
                if c == "\\":
                    k += 1
                elif c == quote:
                    quote = None
            elif c in "\"'":
                quote = c
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            k += 1
        body = css[j + 1:k - 1]
        kids = parse_rules(body) if prelude.startswith("@") and "{" in body else None
        rules.append((prelude, body, kids))
        i = k
    return rules


def canon(sel):
    """Selector without quotes or whitespace: minified and browser forms compare equal."""
    return re.sub(r"[\s\"']", "", sel)


THEME_HPE_RE = re.compile(r"\[data-theme=[\"']?hpe[\"']?\]")
MODE_BLOCKS = {
    True: {"[data-mode=dark]", ":root[data-mode=dark]"},
    False: {":root,[data-mode=auto],[data-mode=light]", ":root[data-mode=light]", "[data-mode=light]"},
}


def theme_token_css(style_css, code, dark, pal):
    """Re-emit design-system tokens from style.css for data-theme=<code>."""
    rules = parse_rules(strip_comments(style_css))
    out = []

    # 1) colour tokens of the mode block, scoped to our theme (so they can be recoloured)
    want = MODE_BLOCKS[bool(dark)]
    for pre, body, kids in rules:
        if kids is None and canon(pre) in want:
            decls = []
            for d in body.split(";"):
                if ":" not in d:
                    continue
                name, val = d.split(":", 1)
                name = name.strip()
                if name.startswith("--") and (HEX_RE.search(val) or RGB_RE.search(val)):
                    decls.append("%s:%s" % (name, recolour_value(val.strip(), pal)))
            if decls:
                out.append(':root[data-theme="%s"]{%s}' % (code, ";".join(decls)))
            break

    # 2) every rule scoped to [data-theme="hpe"] (incl. inside @media/@supports/@layer)
    def walk(rs, wrappers):
        for pre, body, kids in rs:
            if kids is not None:
                walk(kids, wrappers + [pre])
            elif THEME_HPE_RE.search(pre):
                sel = THEME_HPE_RE.sub('[data-theme="%s"]' % code, pre)
                block = "%s{%s}" % (sel, recolour_css("{" + body, pal)[1:])
                for w in reversed(wrappers):
                    block = "%s{%s}" % (w, block)
                out.append(block)

    walk(rules, [])
    return "\n".join(out)


# --------------------------------------------------------------------------- appliance helpers

def read_manifest():
    for path in MANIFESTS:
        if os.path.exists(path):
            m = {}
            with open(path, encoding="utf-8", errors="replace") as f:
                for line in f:
                    if "=" in line and not line.startswith("#"):
                        k, v = line.rstrip("\n").split("=", 1)
                        m[k.replace("\\", "")] = v.replace("\\", "")
            return m
    sys.exit("asset manifest not found (looked in %s)" % ", ".join(MANIFESTS))


def asset_path(manifest, logical):
    digested = manifest.get(logical)
    for cand in ([digested] if digested else []) + [logical]:
        p = os.path.join(STORAGE, cand)
        if os.path.exists(p):
            return p
    return None


def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def write_asset(path, text):
    data = text.encode("utf-8")
    with open(path, "wb") as f:
        f.write(data)
    with gzip.open(path + ".gz", "wb", compresslevel=9) as f:
        f.write(data)


def chown_tree(path):
    try:
        subprocess.check_call(["chown", "-R", "%s:%s" % (OWNER, OWNER), path])
    except Exception as e:  # pragma: no cover
        print("  warning: chown failed: %s" % e)


def status_colours(theme_vars_text):
    keep = set()
    for line in theme_vars_text.splitlines():
        if "status" in line.lower():
            for m in HEX_RE.finditer(line):
                r, g, b, _ = hex_to_rgba(m.group(0))
                keep.add(fmt(r, g, b, 1.0))
    return keep


def sql_str(s):
    return "'" + str(s).replace("\\", "\\\\").replace("'", "''") + "'"


def mysql(sql, table=False):
    with open(SECRETS) as f:
        pw = json.load(f)["mysql"]["morpheus_password"]
    env = dict(os.environ, MYSQL_PWD=pw)
    args = [MYSQL, "-h", "127.0.0.1", "-u", "morpheus", "morpheus", "-e", sql]
    args.insert(1, "-t" if table else "-N")
    return subprocess.check_output(args, env=env).decode("utf-8", "replace")


# --------------------------------------------------------------------------- theme packs

PACK_FORMAT = "morpheus-themes-pack"
PACK_SUFFIX = ".mtheme.json"


def read_pack(path):
    """A theme pack made by the theme builder: theme.json plus its CSS files in one JSON file."""
    with open(path, encoding="utf-8") as f:
        pack = json.load(f)
    if pack.get("format") != PACK_FORMAT:
        sys.exit("%s is not a theme pack" % path)
    spec = pack["theme"]
    if not CODE_RE.match(spec.get("code", "")) or spec["code"] in BUILTIN:
        sys.exit("bad theme code %r in %s" % (spec.get("code"), path))
    return pack


def unpack(pack, dest):
    """Write a pack out as a normal theme folder (theme.json, theme.css, effects.css, assets/)."""
    os.makedirs(dest, exist_ok=True)
    spec = dict(pack["theme"])
    spec.pop("_dir", None)
    with open(os.path.join(dest, "theme.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2)
        f.write("\n")
    for name, text in (pack.get("files") or {}).items():
        name = name.replace("\\", "/")
        if name.startswith("/") or ".." in name.split("/") or not re.match(r"^[\w./-]+$", name):
            sys.exit("refusing pack file name %r" % name)
        if not text:
            continue
        out = os.path.join(dest, name)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if text.startswith("base64:"):            # binary artwork (png, woff2...)
            import base64
            with open(out, "wb") as f:
                f.write(base64.b64decode(text[7:]))
        else:
            with open(out, "w", encoding="utf-8") as f:
                f.write(text)


def pack_files():
    return sorted(os.path.join(THEMES_DIR, n) for n in os.listdir(THEMES_DIR) if n.endswith(PACK_SUFFIX))


def load_theme(code_or_dir):
    d = code_or_dir if os.path.isdir(code_or_dir) else os.path.join(THEMES_DIR, code_or_dir)
    if not os.path.exists(os.path.join(d, "theme.json")):
        # not a folder: look for a pack with that code (themes/<anything>.mtheme.json)
        for pf in pack_files():
            pack = read_pack(pf)
            if pack["theme"]["code"] == code_or_dir:
                d = os.path.join("/tmp", "mt-pack-" + code_or_dir)
                shutil.rmtree(d, ignore_errors=True)
                unpack(pack, d)
                break
        else:
            sys.exit("no theme folder or pack named %s" % code_or_dir)
    with open(os.path.join(d, "theme.json")) as f:
        spec = json.load(f)
    spec["_dir"] = d
    if not CODE_RE.match(spec["code"]) or spec["code"] in BUILTIN:
        sys.exit("bad theme code %r" % spec["code"])
    return spec


def all_theme_codes():
    codes = set(c for c in os.listdir(THEMES_DIR) if os.path.exists(os.path.join(THEMES_DIR, c, "theme.json")))
    for pf in pack_files():
        codes.add(read_pack(pf)["theme"]["code"])
    return sorted(codes)


def build(spec, effects=True):
    code, base = spec["code"], spec.get("base", "hpedark")
    dark = bool(spec.get("dark", base == "hpedark"))
    manifest = read_manifest()
    src = os.path.join(STORAGE, "themes", base)
    dst = os.path.join(STORAGE, "themes", code)
    if not os.path.isdir(src):
        sys.exit("base theme folder missing: %s" % src)
    print("[%s] building from %s" % (code, base))

    tmp = dst + ".building"
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(src, tmp, ignore=shutil.ignore_patterns("*.css", "*.css.gz"))
    pack_assets = os.path.join(spec["_dir"], "assets")
    if os.path.isdir(pack_assets):           # theme artwork, referenced from CSS as url("mt/<file>")
        shutil.copytree(pack_assets, os.path.join(tmp, "mt"))
        print("  assets: %s" % ", ".join(sorted(os.listdir(pack_assets))))

    tv = asset_path(manifest, "themes/%s/theme-vars.css" % base)
    protected = status_colours(read_text(tv)) if tv else set()
    pal = Palette(spec, protected)

    names = sorted(set(k.split("/")[-1][:-4] for k in manifest
                       if k.startswith("themes/%s/" % base) and k.endswith(".css")))
    for name in names:
        p = asset_path(manifest, "themes/%s/%s.css" % (base, name))
        if not p:
            continue
        css = read_text(p)
        if name != "theme-vars":
            css = recolour_css(css, pal)
        if name == "app":
            style = asset_path(manifest, "style.css")
            layer = "\n/* ---- %s %s: design-system tokens for data-theme=%s ---- */\n" % (MARK, VERSION, code)
            layer += theme_token_css(read_text(style), code, dark, pal) if style else ""
            layer += "\n" + theme_vars_block(spec, code)
            extra = os.path.join(spec["_dir"], "theme.css")
            if os.path.exists(extra):
                layer += "\n/* ---- theme.css ---- */\n" + read_text(extra)
            fx = os.path.join(spec["_dir"], "effects.css")
            if effects and os.path.exists(fx):
                # every effect rule only applies while the user has not switched effects off
                fx_css = read_text(fx).replace('html[data-theme="', 'html:not(.mt-fx-off)[data-theme="')
                layer += "\n/* ---- effects.css (off when <html> has .mt-fx-off) ---- */\n"
                layer += ':root[data-theme="%s"]{--mt-fx:1}\n' % code + fx_css
            # 0.12.1: a theme may ship assets/features.js (scripted effects). Mark it in the CSS with a short
            # hash of the script: the plugin sees the marker, loads the runtime and mt/features.js?v=<hash>, and
            # a changed script also changes app.css, so the page gets a fresh versioned folder.
            feat = os.path.join(spec["_dir"], "assets", "features.js")
            if effects and os.path.exists(feat):
                import hashlib
                with open(feat, "rb") as f:
                    fh = hashlib.sha1(f.read()).hexdigest()[:10]
                layer += '\n/* ---- features.js %s ---- */\n:root[data-theme="%s"]{--mt-features:"%s"}\n' % (fh, code, fh)
                print("  features.js      %s" % fh)
            css += layer
            # The newer React pages (User Settings, Administration...) never link the theme's app.css;
            # the plugin loads this lighter file there instead (no 1 MB legacy layer, same theme layer).
            write_asset(os.path.join(tmp, "newui.css"), "/* %s %s: theme layer for React pages */\n" % (MARK, VERSION) + layer)
            print("  %-16s %8d bytes" % ("newui.css", len(layer)))
        write_asset(os.path.join(tmp, name + ".css"), css)
        print("  %-16s %8d bytes" % (name + ".css", len(css)))

    shutil.rmtree(dst, ignore_errors=True)
    os.rename(tmp, dst)
    # Cache busting: nginx sends no Cache-Control for /assets/themes, so browsers keep app.css for hours.
    # Each build also goes to <code>.v<hash>/ and ui_theme.css_folder points there, so the page links a URL
    # the browser has never seen. <code>/ stays as the stable copy (newui.css, artwork).
    import hashlib
    with open(os.path.join(dst, "app.css"), "rb") as f:
        digest = hashlib.sha1(f.read()).hexdigest()[:8]
    spec["_folder"] = "%s.v%s" % (code, digest)
    versioned = os.path.join(STORAGE, "themes", spec["_folder"])
    for old in os.listdir(os.path.join(STORAGE, "themes")):
        if old.startswith(code + ".v") and old != spec["_folder"]:
            shutil.rmtree(os.path.join(STORAGE, "themes", old), ignore_errors=True)
    if not os.path.isdir(versioned):
        shutil.copytree(dst, versioned)
    chown_tree(dst)
    chown_tree(versioned)
    return dark


def theme_vars_block(spec, code):
    v = dict(spec.get("vars") or {})
    if not v:
        return ""
    return ':root[data-theme="%s"]{%s}' % (code, ";".join("%s:%s" % kv for kv in sorted(v.items())))


def plugin_labels():
    """Theme codes that have a gomorpheus.label.theme.<code> message in an installed plugin jar.

    Morpheus labels every ACTIVE ui_theme row with that message for the User Settings > Theme
    dropdown; one missing label makes /options/themes fail and the dropdown shows nothing (not even
    HPE / HPE dark). So a theme row is only made active when the morpheus-themes plugin names it.
    """
    import zipfile
    codes = set()
    if not os.path.isdir(PLUGINS_DIR):
        return codes
    for name in os.listdir(PLUGINS_DIR):
        if not name.endswith(".jar"):
            continue
        try:
            with zipfile.ZipFile(os.path.join(PLUGINS_DIR, name)) as z:
                for entry in z.namelist():
                    if entry.startswith("i18n/") and entry.endswith(".properties"):
                        for line in z.read(entry).decode("utf-8", "replace").splitlines():
                            m = re.match(r"\s*gomorpheus\.label\.theme\.([a-z0-9-]+)\s*[=:]", line)
                            if m:
                                codes.add(m.group(1))
        except Exception:
            continue
    return codes


def register(spec, dark, labelled=None):
    code = spec["code"]
    desc = "%s [%s %s]" % (spec.get("description", spec["name"]), MARK, VERSION)
    icon = spec.get("iconTheme", "dark" if dark else "default")
    folder = spec.get("_folder", code)
    if labelled is None:
        labelled = plugin_labels()
    active = 1 if code in labelled else 0
    exists = mysql("SELECT COUNT(*) FROM ui_theme WHERE code=%s" % sql_str(code)).strip()
    if exists != "0":
        mysql("UPDATE ui_theme SET name=%s, description=%s, icon_theme=%s, dark=%d, css_folder=%s, active=%d WHERE code=%s"
              % (sql_str(spec["name"]), sql_str(desc), sql_str(icon), 1 if dark else 0, sql_str(folder), active, sql_str(code)))
    else:
        mysql("INSERT INTO ui_theme (icon_theme, code, name, active, css_folder, dark, description) "
              "VALUES (%s,%s,%s,%d,%s,%d,%s)"
              % (sql_str(icon), sql_str(code), sql_str(spec["name"]), active, sql_str(folder), 1 if dark else 0, sql_str(desc)))
    if active:
        print("[%s] registered (%s) - listed in User Settings > Theme" % (code, "dark" if dark else "light"))
    else:
        print("[%s] registered (%s) but INACTIVE: no installed plugin names it yet "
              "(upload the plugin that carries it, e.g. morpheus-themes or your own pack plugin, then run install again)" % (code, "dark" if dark else "light"))


# --------------------------------------------------------------------------- commands

def cmd_install(a):
    codes = all_theme_codes() if a.all else a.themes
    if not codes:
        sys.exit("name themes or use --all")
    labelled = plugin_labels()
    for c in codes:
        spec = load_theme(c)
        dark = build(spec, effects=not a.no_effects)
        register(spec, dark, labelled)


def cmd_use(a):
    code = a.theme
    if mysql("SELECT COUNT(*) FROM ui_theme WHERE code=%s" % sql_str(code)).strip() == "0":
        sys.exit("theme %s is not registered" % code)
    where = "username=%s" % sql_str(a.user)
    n = mysql("SELECT COUNT(*) FROM user WHERE %s" % where).strip()
    if n == "0":
        sys.exit("no user %s" % a.user)
    mysql("UPDATE user SET active_theme=%s WHERE %s" % (sql_str(code), where))
    if code not in BUILTIN and mysql("SELECT active+0 FROM ui_theme WHERE code=%s" % sql_str(code)).strip() != "1":
        print("warning: %s is inactive (no plugin name), so Morpheus will show the default theme" % code)
    print("%s -> %s (reload the page)" % (a.user, code))


def cmd_list(a):
    print(mysql("SELECT code, name, IF(dark=1,'dark','light') AS mode, css_folder, active+0 AS active FROM ui_theme ORDER BY id", table=True))
    print(mysql("SELECT active_theme AS theme, COUNT(*) AS users FROM user GROUP BY active_theme", table=True))
    print("theme packs available here: %s" % ", ".join(all_theme_codes()))


def cmd_remove(a):
    for code in a.themes:
        if code in BUILTIN:
            sys.exit("refusing to remove built-in theme %s" % code)
        row = mysql("SELECT dark+0, description FROM ui_theme WHERE code=%s" % sql_str(code)).strip()
        if row and MARK not in row and not a.force:
            sys.exit("%s was not created by %s (use --force)" % (code, MARK))
        fallback = "hpedark" if row.startswith("1") else "hpe"
        mysql("UPDATE user SET active_theme=%s WHERE active_theme=%s" % (sql_str(fallback), sql_str(code)))
        mysql("DELETE FROM ui_theme WHERE code=%s" % sql_str(code))
        shutil.rmtree(os.path.join(STORAGE, "themes", code), ignore_errors=True)
        for old in os.listdir(os.path.join(STORAGE, "themes")):
            if old.startswith(code + ".v"):
                shutil.rmtree(os.path.join(STORAGE, "themes", old), ignore_errors=True)
        print("[%s] removed (its users moved to %s)" % (code, fallback))


def cmd_doctor(a):
    rows = mysql("SELECT code, css_folder, description FROM ui_theme").strip().splitlines()
    ok = True
    for r in rows:
        code, folder, desc = (r.split("\t") + ["", ""])[:3]
        app = os.path.join(STORAGE, "themes", folder, "app.css")
        state = "ok" if os.path.exists(app) else "MISSING app.css"
        ok &= state == "ok"
        print("%-18s %-18s %-16s %s" % (code, folder, state, "(ours)" if MARK in desc else ""))
    for c in all_theme_codes():
        if not any(r.split("\t")[0] == c for r in rows):
            print("%-18s not installed" % c)
    if not ok:
        print("\nrun: themectl.py install --all   to rebuild missing folders")


def cmd_import(a):
    """Turn a builder pack into an editable theme folder under themes/ (then: install <code>)."""
    pack = read_pack(a.pack)
    code = pack["theme"]["code"]
    dest = os.path.join(THEMES_DIR, code)
    if os.path.exists(dest) and not a.force:
        sys.exit("themes/%s already exists (use --force to replace it)" % code)
    shutil.rmtree(dest, ignore_errors=True)
    unpack(pack, dest)
    print("[%s] imported to %s" % (code, dest))
    print("next: rebuild the plugin with this themes folder (so the dropdown can name it), then")
    print("      themectl.py install %s" % code)


RELEASES_API = "https://api.github.com/repos/builtbyfood/morpheus-themes/releases"


def http_get(url, accept=None):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "themectl/" + VERSION, "Accept": accept or "*/*"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save_pack(data, origin):
    """Validate a downloaded/copied pack and keep it in themes/ as <code>.mtheme.json. Returns the code."""
    try:
        pack = json.loads(data.decode("utf-8"))
    except Exception:
        sys.exit("%s is not valid JSON" % origin)
    if pack.get("format") != PACK_FORMAT:
        sys.exit("%s is not a theme pack" % origin)
    code = pack.get("theme", {}).get("code", "")
    if not CODE_RE.match(code) or code in BUILTIN:
        sys.exit("bad theme code %r in %s" % (code, origin))
    with open(os.path.join(THEMES_DIR, code + PACK_SUFFIX), "wb") as f:
        f.write(data)
    print("[%s] pack saved from %s" % (code, origin))
    return code


def cmd_fetch(a):
    """Get theme packs from a release (or files/URLs) into themes/, then install them."""
    codes = []
    if a.release is not None:
        tag = a.release or "latest"
        url = RELEASES_API + ("/latest" if tag == "latest" else "/tags/" + tag)
        rel = json.loads(http_get(url, "application/vnd.github+json").decode("utf-8"))
        assets = [x for x in rel.get("assets", []) if x.get("name", "").endswith(PACK_SUFFIX)]
        if not assets:
            sys.exit("release %s has no %s files" % (rel.get("tag_name", tag), PACK_SUFFIX))
        print("release %s: %d theme packs" % (rel.get("tag_name"), len(assets)))
        jars = [x["name"] for x in rel.get("assets", []) if x.get("name", "").endswith(".jar")]
        if jars:
            print("  plugin in this release: %s (upload it so the new themes can be listed)" % ", ".join(jars))
        for x in assets:
            codes.append(save_pack(http_get(x["browser_download_url"]), x["name"]))
    for src in a.sources:
        if re.match(r"^https?://", src):
            codes.append(save_pack(http_get(src), src))
        else:
            with open(src, "rb") as f:
                codes.append(save_pack(f.read(), src))
    if not codes:
        sys.exit("give --release [tag] and/or pack files or URLs")
    if a.no_install:
        return
    labelled = plugin_labels()
    for c in codes:
        spec = load_theme(c)
        dark = build(spec, effects=not a.no_effects)
        register(spec, dark, labelled)


def cmd_version(a):
    print("themectl %s" % VERSION)


def main():
    p = argparse.ArgumentParser(prog="themectl.py", description="Custom UI themes for HPE Morpheus 9.1+ (v%s)" % VERSION)
    sp = p.add_subparsers(dest="cmd")
    i = sp.add_parser("install", help="build + register theme packs (re-run after Morpheus upgrades)")
    i.add_argument("themes", nargs="*")
    i.add_argument("--all", action="store_true")
    i.add_argument("--no-effects", action="store_true", help="skip effects.css (snow, scanlines, ...)")
    i.set_defaults(fn=cmd_install)
    u = sp.add_parser("use", help="set a user's theme")
    u.add_argument("theme")
    u.add_argument("--user", required=True)
    u.set_defaults(fn=cmd_use)
    sp.add_parser("list", help="show registered themes and who uses them").set_defaults(fn=cmd_list)
    r = sp.add_parser("remove", help="unregister and delete themes (users fall back to hpe/hpedark)")
    r.add_argument("themes", nargs="+")
    r.add_argument("--force", action="store_true")
    r.set_defaults(fn=cmd_remove)
    sp.add_parser("doctor", help="check every theme row has its folder").set_defaults(fn=cmd_doctor)
    fe = sp.add_parser("fetch", help="get theme packs from a GitHub release, files or URLs, and install them")
    fe.add_argument("sources", nargs="*", help=".mtheme.json files or https URLs")
    fe.add_argument("--release", nargs="?", const="latest", default=None, metavar="TAG",
                    help="download every pack attached to a release of builtbyfood/morpheus-themes (default: latest)")
    fe.add_argument("--no-install", action="store_true", help="only save the packs in themes/")
    fe.add_argument("--no-effects", action="store_true")
    fe.set_defaults(fn=cmd_fetch)
    im = sp.add_parser("import", help="unpack a theme builder pack (.mtheme.json) into themes/<code>/")
    im.add_argument("pack")
    im.add_argument("--force", action="store_true")
    im.set_defaults(fn=cmd_import)
    sp.add_parser("version").set_defaults(fn=cmd_version)
    a = p.parse_args()
    if not getattr(a, "fn", None):
        p.print_help()
        sys.exit(1)
    if a.cmd not in ("import", "version") and hasattr(os, "geteuid") and os.geteuid() != 0:
        sys.exit("run as root on the Morpheus appliance")
    a.fn(a)


if __name__ == "__main__":
    main()
