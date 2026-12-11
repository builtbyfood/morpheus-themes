# morpheus-themes

Custom UI themes for **HPE Morpheus 9.1+** (tested on 9.1.0), each user picks their own.

Version: 0.12.1 · MIT licence · community project, not affiliated with or supported by HPE.

![Theme catalogue](docs/images/00-catalogue.png)

## What you get

- **25 themes**, from calm (Glacier, Ember) to loud (Holiday Heist, Web 1996, Wasteland Run), plus a **Nerd Pack** (Gear Works, Space Opera, Dungeon Delve, 8-Bit Arcade, Brick Space) and two with scripted features: **Neon Coast** and **Kilobit** — see the
  [catalogue](docs/themes.md).

  ![Neon Coast at dusk](docs/images/neon-coast-dusk.png)
- **Per-user choice** in the built-in **User Settings → Theme** dropdown. One user's theme never changes
  anyone else's view.
- **Effects** (snow, scanlines, starfields, dust storms, a vent that opens now and then…) in pure CSS:
  click-through, off for users with *reduce motion*, and an **Effects on/off** switch per user.
- **Scripted features** (0.11.0): a theme can ship a `features.js` that the plugin loads with the page's
  security nonce — random events, a HUD fed by your real Morpheus numbers, reactions to successful and failed
  actions, cheat codes. Same rules: per user, off with the Effects switch, quiet with *reduce motion*. See
  [docs/features.md](docs/features.md).
- A **theme builder** inside Morpheus: pick colours and an effect, preview live on real pages, save a
  `.mtheme.json` pack.
- **`themectl.py`** to install, update and remove themes, and to fetch released theme packs.

## How it works, in one paragraph

Morpheus 9.1 already has a theme system: a `ui_theme` table, `user.active_theme`, and a stylesheet folder
per theme under `/assets/themes/`. `themectl.py` builds each custom theme on the appliance from the
appliance's **own** stylesheets (copy a built-in theme, recolour every colour, re-scope the design-system
tokens, add the theme's CSS and artwork) and registers it. The small **Morpheus Themes plugin** names each
theme for the dropdown, themes the newer React pages, and adds the effects switch and the builder.
Nothing in the Morpheus install is modified. Details: [how it works](docs/how-it-works.md).

## Quick start

1. **Plugin** — upload `morpheus-themes-plugin-<version>-all.jar` (from a release, or
   [build it](docs/install.md#build-the-plugin)) under **Administration → Integrations → Plugins**.
2. **Themes** — on the appliance:
   ```bash
   sudo tar -xzf morpheus-themes-<version>.tgz -C /opt
   sudo chmod 755 /opt/morpheus-themes/themectl.py
   sudo /opt/morpheus-themes/themectl.py install --all
   ```
3. **Pick one** — every user: **User Settings → Theme**, save. The page reloads into the new theme.

Full steps, upgrades and removal: [install](docs/install.md).

## Documentation

| | |
|---|---|
| [Install, upgrade, remove](docs/install.md) | plugin, themes, Morpheus upgrades, uninstalling safely |
| [Theme catalogue](docs/themes.md) | every theme, what it does, its effects |
| [Choosing a theme](docs/choosing-a-theme.md) | for users: the dropdown, the effects switch |
| [Theme builder](docs/builder.md) | design and preview a theme in the browser, save a pack |
| [Making themes](docs/making-themes.md) | `theme.json`, palette rules, selectors, artwork, effects, packs |
| [How it works](docs/how-it-works.md) | what Morpheus does, what this project adds |
| [Releasing](docs/releasing.md) | tags, the release workflow, theme packs |
| [Troubleshooting](docs/troubleshooting.md) | empty dropdown, stale CSS, after an upgrade |
| [Security](SECURITY.md) | what it touches, what it doesn't |

## Acknowledgements

The spark for this was Tomas Travnicek's
[VME Winter Edition](https://github.com/tomastravnicek/VME_winter_edition) — a festive snow overlay for
VM Essentials that made a lot of people smile. No code or assets from it are used here; it just made it
obvious that Morpheus deserved some fun. Thank you, Tomas. See [ACKNOWLEDGEMENTS](ACKNOWLEDGEMENTS.md).

All theme artwork and captions are original. Theme names and styles are homages to genres and eras,
not to any product, film or brand.
