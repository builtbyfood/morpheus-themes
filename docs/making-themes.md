# Making themes

A theme is a folder `themes/<code>/`:

```
themes/my-theme/
  theme.json      required: name, base, palette rules
  theme.css       optional: extra styling
  effects.css     optional: animated / decorative layers (switchable per user)
  assets/         optional: artwork, referenced as url("mt/<file>")
```

Codes are lowercase letters, digits and hyphens, starting with a letter.

## theme.json

```json
{
  "code": "my-theme",
  "name": "My Theme",
  "description": "One line for the README",
  "base": "hpedark",
  "dark": true,
  "neutrals": [[0,"#000000"],[0.11,"#101418"],[0.133,"#151a20"],[0.22,"#262d36"],[0.5,"#7a8592"],[1,"#f2f4f7"]],
  "accents":  [{"hues":[140,195],"minSat":0.3,"color":"#ff7a1a","ref":"#01a982"}],
  "exact":    {"#1ed8ae":"#ffb347"},
  "vars":     {"--mt-accent":"#ff7a1a","--mt-bg":"#101418","--mt-fg":"#f2f4f7"}
}
```

| Key | Meaning |
|---|---|
| `base` | `hpedark` or `hpe`: the built-in theme whose stylesheets are recoloured |
| `neutrals` | greys are placed by lightness (0–1) on this ramp. On `hpedark`: 0.11 page, 0.133 panels, 0.22 raised, 1.0 text. On `hpe`: 1.0 page, ~0.95 panels, ~0.91 borders, ~0.3 text |
| `neutralSaturation` | colours below this saturation count as grey (default 0.16) |
| `accents` | colours whose hue is in `hues` (and saturation ≥ `minSat`) take on `color`, keeping their lightness offset from `ref` (the base's brand green is `#01a982`; HPE light's link blue is `#146e97`) |
| `exact` | one-to-one swaps, applied first |
| `hueShift`, `satScale` | applied to every other colour |
| `vars` | CSS custom properties for your own CSS, scoped to the theme |

Status colours (OK / warning / critical) are kept as they are so health stays readable.

## Styling

Scope every rule with `html[data-theme="<code>"]`. Useful hooks (Morpheus 9.1):

| Hook | What |
|---|---|
| `body[data-page="dashboard/index"]` | per-page rules; others include `instances/index`, `serverGroups/index`, `backups/jobs/index`, `inventory/index`, `blueprints/index`, `reports/activity`, `cypher/index`, `provisioning/catalog/index`, `jobTemplates/index`, `users/index`, `policies/index`, `logs/index` |
| `h1.title` | classic page headings (captions via `::after`) |
| `.main.container::before` | a banner above the page content |
| `.dashboard-widget`, `.dashboard-widget-header` | dashboard panels and their titles |
| `tr.empty-table-tableRow td` | "No Data Available" rows (set `font-size:0`, add `::after`) |
| `#app-header`, `#app-header > header` | the top bar (the colour sits on the inner `header`) |
| `#app-header [class*="_top-nav_"]`, `[class*="_sub-nav_"]` | nav and sub-nav; scope under `#app-header` so you beat header rules |
| `footer.footer` | the footer |

The newer React pages (User Settings, Administration…) get your `theme.css` too, through `newui.css`.

## Effects

Put anything decorative in `effects.css`. `themectl.py` wraps it so it switches off when a user turns
effects off, and announces `--mt-fx` so the switch appears. Rules:

- `pointer-events: none` on overlays, fixed position, a high `z-index`.
- Animations inside `@media (prefers-reduced-motion: no-preference) { … }`.
- Prefer `html[data-theme="<code>"]::before / ::after` and `body::before / ::after` as layers.
- Background scenes (`z-index: -1`) can run on every page; lower their opacity with
  `body:not([data-page="dashboard/index"])` so tables stay readable. Keep anything drawn in front of content to
  the dashboard or a corner.

## Artwork

Files in `assets/` are installed to `/assets/themes/<code>/mt/`; reference them relatively as
`url("mt/<file>")`. SVG is ideal (small, sharp, can animate itself with `<style>`). The page's CSP allows
same-origin images, `data:` and inline styles; scripts and remote fonts are not allowed.

## Test and ship

```bash
themectl.py install my-theme && themectl.py use my-theme --user <you>
```

Then rebuild the plugin so the dropdown names it. `python3 tools/make-packs.py` turns every theme folder into
a `.mtheme.json` pack.
