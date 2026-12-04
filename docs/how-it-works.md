# How it works

Verified against HPE Morpheus 9.1.0.

## What Morpheus already does

- **Themes are rows** in `ui_theme` (`code`, `name`, `css_folder`, `dark`, `icon_theme`, `active`, …).
  9.1 ships `hpe` and `hpedark`.
- **Each user's choice** is `user.active_theme` (a theme code), set from User Settings → Theme.
- **Classic pages** link `/assets/themes/<css_folder>/app.css` and set `<html data-theme="<code>">`.
- **nginx serves `/assets/`** straight from `/var/opt/morpheus/nginx/storage/assets` (no Cache-Control).
- **React pages** (User Settings, Administration…) load only the design-system `style.css`, whose ~3,000
  `--hpe-*` variables are keyed on `:root[data-theme=hpe][data-mode=…]`.
- **The dropdown** lists active themes and labels each with the message `gomorpheus.label.theme.<code>`; a
  missing message fails the whole list.
- **Plugins** can ship `i18n/messages.properties` (listed in `i18n/i18n.manifest`), which Morpheus merges into
  its messages; and a `GlobalUIComponentProvider` can add a nonced script to every page.
- **CSP**: `script-src 'nonce-…' 'strict-dynamic'`, `style-src 'self' 'unsafe-inline'`, images self/data/blob.

## What this project adds

**`themectl.py`** (Python 3, standard library):

1. copies the base theme folder (`hpedark` or `hpe`);
2. recolours every colour in its stylesheets with the theme's palette rules (declaration values only;
   `url(...)` and status colours untouched);
3. re-emits every `[data-theme=hpe]` design-system rule for the new code, plus the mode block's colour tokens;
4. appends `theme.css`, then `effects.css` wrapped in `html:not(.mt-fx-off)`;
5. writes `newui.css` (the same theme layer without the legacy stylesheet) for React pages;
6. copies the build to `<code>.v<hash>/` and points `css_folder` there, so browsers never use a stale copy;
7. inserts or updates the `ui_theme` row, active only if the installed plugin names the theme.

**The plugin** (`plugin/`):

- `i18n/messages.properties` with a name for every theme (generated at build time from `themes/`);
- a small nonced script on every page that applies the user's effects choice, loads `newui.css` on pages
  without a theme stylesheet, shows the effects switch, and loads the theme builder on request;
- the theme builder (`mt-builder.js`), a JavaScript port of `themectl.py`'s engine.

Nothing in the Morpheus installation is modified; everything is in Morpheus's own extension points (plugin,
asset storage, theme rows).
