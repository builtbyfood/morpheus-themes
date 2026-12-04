# Theme builder

A theme designer that runs in your browser, inside Morpheus. It previews on the real pages you browse and
saves a `.mtheme.json` pack. Nothing is saved on the server; nobody else sees your preview.

## Open it

- **User Settings** → **✎ Theme builder** (bottom left), or
- add `#theme-builder` to any Morpheus address, e.g. `https://<appliance>/dashboard#theme-builder`.

## Use it

| Control | What it does |
|---|---|
| Name / Code | Display name; the code (lowercase, hyphens) is used everywhere else |
| Base | Dark (built on HPE dark) or Light (built on HPE) |
| Surfaces | page background, panels, raised surfaces / borders, muted text, text |
| Colour | accent (buttons, nav), links, a second accent for your CSS |
| Effect | none, falling snow, CRT scanlines, starfield, neon horizon grid, hazard stripe |
| Extra CSS | anything else, scoped with `html[data-theme="<code>"]` |

The preview recolours the appliance's own stylesheet with the same engine `themectl.py` uses (the two give
byte-identical output), so what you see is what gets installed. Browse to other pages to check them; the
builder follows you while a preview is on. **Stop preview** returns to your own theme.

## Save and install

**Save pack…** downloads `<code>.mtheme.json`. **Open pack…** loads one back in.

To install a pack:

1. Put it in `themes/` in a checkout of this repo and rebuild the plugin (so the dropdown can name it);
   upload the new plugin.
2. On the appliance: `themectl.py fetch /path/to/<code>.mtheme.json` (or copy it into
   `/opt/morpheus-themes/themes/` and run `themectl.py install <code>`).

To keep editing by hand (artwork, more CSS): `themectl.py import <code>.mtheme.json` unpacks it into
`themes/<code>/`.
