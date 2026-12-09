#!/usr/bin/env python3
# morpheus-themes / tools/make-packs.py
# Version: 0.11.0
# Turns every theme folder under themes/ into a single <code>.mtheme.json pack (theme.json, theme.css,
# effects.css and assets/ in one file; binary assets as base64) for publishing with a release.
# Usage: python3 tools/make-packs.py [output-dir]      (default: dist/packs)
import base64, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = os.path.join(HERE, "themes")
TEXT = (".css", ".svg", ".json", ".txt", ".md")


def version():
    with open(os.path.join(HERE, "VERSION")) as f:
        return f.read().strip()


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "dist", "packs")
    os.makedirs(out, exist_ok=True)
    n = 0
    for code in sorted(os.listdir(THEMES)):
        d = os.path.join(THEMES, code)
        if not os.path.exists(os.path.join(d, "theme.json")):
            continue
        with open(os.path.join(d, "theme.json"), encoding="utf-8") as f:
            spec = json.load(f)
        files = {}
        for root, _, names in os.walk(d):
            for name in sorted(names):
                full = os.path.join(root, name)
                rel = os.path.relpath(full, d).replace(os.sep, "/")
                if rel == "theme.json":
                    continue
                if name.lower().endswith(TEXT):
                    with open(full, encoding="utf-8") as f:
                        files[rel] = f.read()
                else:
                    with open(full, "rb") as f:
                        files[rel] = "base64:" + base64.b64encode(f.read()).decode("ascii")
        pack = {"format": "morpheus-themes-pack", "formatVersion": 1, "release": version(),
                "theme": spec, "files": files}
        with open(os.path.join(out, spec["code"] + ".mtheme.json"), "w", encoding="utf-8") as f:
            json.dump(pack, f, indent=1, sort_keys=False)
            f.write("\n")
        n += 1
    print("%d packs written to %s" % (n, out))


if __name__ == "__main__":
    main()
