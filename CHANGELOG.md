# Changelog

## 0.12.1 — 2026-12-11
- Kilobit: panel title bars no longer draw their gold stripes through the title. The bar is now a row: stripes,
  the title (plain text, icon + text, or several parts), stripes ending in the three window buttons. Seen on
  Morpheus panels whose titles carry an icon (Environment, System Status, Favorites, Alarms…).

## 0.12.0 — 2026-12-11
- New theme: **Kilobit**, a classic 90s desktop media-player skin built from scratch. Gunmetal chrome with
  bevels, ridged title bars on every panel, green-on-black LCD tables, LCD page titles with scrolling captions.
  Scripted features: a draggable player, playlist (your instances when readable) and equalizer; a live mini
  analyzer and oscilloscope; a full-width analyzer behind the page that follows play / pause / stop; Z X C V B
  transport keys; "OK:" / "SKIPPED:" reactions to Morpheus notifications; three cheats. No sound is played.
  VT323 and Silkscreen (OFL). Backdrop: `tools/kilobit_scene.py`.
- Plugin: names the new theme; upload the new jar.

## 0.11.1 — 2026-12-09
- Docs: Neon Coast screenshots (dusk and night) in the catalogue and the README. No theme, plugin or tool changes.

## 0.11.0 — 2026-12-09
- New: **scripted features**. A theme can ship `assets/features.js`; `themectl.py` marks it in the theme's CSS
  (`--mt-features`, a hash of the script) and the plugin loads a shared runtime (`mt-runtime.js`) and the
  theme's script with the page's CSP nonce. The runtime gives themes layers behind and above the page,
  random scheduling that pauses when the tab is hidden, Morpheus notification hooks, real counts, cheat codes
  and day/dusk/night from the user's clock. Everything stays per user, obeys the Effects switch and reduced
  motion. Guide: `docs/features.md`.
- New theme: **Neon Coast**, an open-world crime-caper homage on a neon beach coast (original art, names and
  jokes). Backdrop in three lights by the user's clock (`tools/neon_coast_scene.py`); traffic and police chases
  on the coast road, a speedboat, banner planes, a night helicopter; a HUD with a minimap (a blip per
  cluster), cash and heat stars from real counts; JOB DONE on success, HEAT RISING with sirens on errors; a
  text radio with four invented stations; seven cheat codes. Bebas Neue and Poppins (OFL).
- Plugin: upload the new jar (it carries the features loader and the runtime).

## 0.10.1 — 2026-12-06
- Docs: install and upgrade steps now `chmod 755 themectl.py` after unpacking (a tarball unpacked or repacked
  on Windows can lose the execute bit, and `themectl.py` then fails with *Permission denied*), and every
  appliance command carries its own `sudo`. README quick start updated to match. No theme or plugin changes.

## 0.10.0 — 2026-12-06
- New: the **Nerd Pack**, five themes with their own scenes along the bottom of every page (left margin,
  fainter away from the dashboard). All artwork and captions are original; no franchise names, logos,
  characters or quotes.
  - **Gear Works** (dark): Technic-style grey beams with pin holes and coloured pins; a gear train, crank and
    piston, and conveyor. Mona Sans (OFL).
  - **Space Opera** (dark): starship bridge in navy, holo blue and gold with Orbitron (OFL); starfield, ringed
    planet, invented ships and a hyperspace jump.
  - **Dungeon Delve** (light): parchment, dark wood and crimson banners with Cinzel (OFL); torchlit dungeon and
    a rolling d20.
  - **8-Bit Arcade** (dark): pixel edges, Press Start 2P (OFL), neon; an invented pixel hero runs a level.
  - **Brick Space** (dark): blue and light-grey studded bricks on a starry sky; a moon base where a shuttle
    lifts off and lands and a rover trundles past.
- `tools/nerd_scenes.py` and `tools/brick_space_scene.py` draw the scenes; `tools/nerd_pack.py` writes the
  theme files and copies the fonts.
- Plugin names the new themes: upload the new jar.

## 0.9.0 — 2026-12-06
- New theme: Brick Builder (light). Toy-brick look: a red studded header and yellow nav, panels whose title strips
  are studded bricks cycling red, blue, green and yellow, brick-shaped buttons that press in, Nunito (SIL OFL),
  a faint baseplate of studs behind everything, instruction-booklet captions. Along the bottom of every page a
  little house is built brick by brick, holds, tumbles and rebuilds (72 s), with a stray brick skidding past
  now and then; the house sits in the empty left margin. Generic bricks only: no brand names, logos or figures.
  `tools/brick_scene.py` draws it.
- Plugin names the new theme: upload the new jar.

## 0.8.4 — 2026-12-03
- Plugin: the reload after saving a new theme now works. 0.8.3 watched the save request, but User Settings
  sends it in a way the plugin couldn't see, so it fell back to a small button. Now, when Save is clicked with
  a different theme picked, the plugin re-reads the page from the server (a plain read, nothing changed) and
  reloads as soon as the server draws it with the new theme, usually within a second. If the server hasn't
  caught up after ~8 s, a clear "Theme saved: click to reload" banner appears at the top instead.
  Upload the new plugin jar.

## 0.8.3 — 2026-12-03
- Plugin: after you save a different theme in User Settings, the page reloads by itself into the new theme
  (User Settings saves in the background, so before this you had to reload by hand). It only reloads when the
  server accepted the save and the theme actually changed; saving other settings doesn't reload. If a save
  can't be seen, a "Reload to apply your new theme" button appears instead. Upload the new plugin jar.
- Docs: no more "then reload" in the steps.

## 0.8.2 — 2026-12-03
- Screenshots: every theme captured on Morpheus 9.1 (`docs/images/`), a catalogue grid for the README, each
  theme in the catalogue links to its shot. Private details blurred.
- Holiday Heist: the tower is now centred in the empty margin left of the content, so it (and the police,
  helicopter and limo) stays visible on wide screens instead of sitting behind the widgets.
- Main Street Mischief: the garland leaves a gap over the HPE logo.
- README: 17 themes. `tools/avi.py` comment no longer names a private pack.
- Plugin: version only.

## 0.8.1 — 2026-12-03
Fixes from checking every new theme live on Morpheus 9.1:
- Concourse: widget titles (links) were dark on the charcoal sign strip; now sign-yellow. The top-right toolbar
  (Support, activity, user menu) was dark on the charcoal header; now white.
- Holiday Heist: the red/blue glow around the police light bars turned into solid discs while flashing, and
  dim office windows flashed to full brightness. The dimming now lives in fill-opacity, which the animation
  doesn't override.
- Plugin: version only (no need to re-upload the jar).

## 0.8.0 — 2026-12-03
- Flight Deck is now the captain's seat: behind every page, the view from the left seat (windscreen, glareshield,
  live glass displays) with the view outside cycling from sunset cruise to night over the city to a dusk approach
  with sequenced runway lights, the horizon banking gently. Captain's captions and a cruise banner.
- New theme: Concourse (airport terminal), with the view through the terminal glass: a jet at the gate, another
  taxiing, a takeoff now and then, a baggage tug; a split-flap departures banner.
- `tools/avi.py`: shared generic aircraft and cockpit artwork; `tools/flightdeck_scene.py` and
  `tools/concourse_scene.py` build the two scenes. All aircraft are generic originals.

## 0.7.2 — 2026-12-03
- Background scenes now show on every page, not just the dashboard: Holiday Heist skyline (with its police,
  helicopter, news van, limo and blackout), Main Street Mischief's Main Street, Wasteland Run's dunes. Away
  from the dashboard they are fainter so tables and forms stay calm. Things that pop out in front (the vent)
  stay on the dashboard so they never cover data.

## 0.7.1 — 2026-12-03
- Holiday Heist: the helicopter was near-black and vanished against the night sky. It now has a steel-blue body
  with a white stripe, a lit cockpit, red and green navigation lights, a white strobe and a visible rotor.

## 0.7.0 — 2026-12-03
- New theme: Robot Lab (1980s robotics lab) with Ohm, an original robot who turns up now and then.
- New theme: Main Street Mischief (small-town Christmas) with frost imps, original characters, causing trouble.
- Holiday Heist: tower moved left of centre so it clears the dashboard widgets. Now and then: police cruisers
  with light bars and spotlights at the base, a helicopter landing on the roof deck, a news van, a limo, a
  blackout. Each runs on its own long cycle so they seem random; none run with "reduce motion".
  Crane jib shortened and the roof mast moved so the helicopter has the deck.
- themectl.py: the "INACTIVE" message no longer assumes the morpheus-themes plugin is the one that names a theme.
- Release tarball keeps themectl.py executable.

## 0.6.1 — 2026-12-03
- Holiday Heist: the plain tower in the middle of the dashboard skyline is now a landmark high-rise (original
  artwork): angled faces and ribbon windows, the 30th-floor party lit warm with trees in the windows and an
  occasional flash, unfinished top floors with work lamps, a tower crane, a roof deck and blinking beacons.
  The skyline is a little taller and its fade only softens the top, so the crown and crane stay visible.
  The party flash stays off under "reduce motion".
- Version bump only for the plugin and tools.

## 0.6.0 — 2026-12-03
- Docs: README rewritten; `docs/` (install, catalogue, choosing, builder, making themes, how it works, releasing,
  troubleshooting), `SECURITY.md`, `CONTRIBUTING.md`, `ACKNOWLEDGEMENTS.md`, screenshot shot list.
- Cache busting: each build is also written to `<code>.v<hash>/` and `ui_theme.css_folder` points there, so browsers
  never keep a stale theme (nginx sends no Cache-Control for theme files). Plugin: `newui.css` URL changes every
  10 minutes for the same reason.
- Builder re-opens on the next page only while a preview is on (it used to re-open until the tab was closed).
- Text Mode and Dial-Up 98: nav and sub-nav text readable (scoped under `#app-header`); Text Mode function-key
  numbers visible. Wasteland Run: calmer background behind content.
- Removed the test pack from earlier testing (`test-pumpkin.mtheme.json`).
- Tested live on Morpheus 9.1.0: all 14 themes on the dashboard, several on list and React pages, the Theme dropdown,
  the effects switch (and that effects don't block clicks), the builder (preview, save, install via `fetch`).

## 0.5.2 — 2026-12-03
- Holiday Heist: caption selectors now use Morpheus 9.1's real page names (`jobTemplates`, `load-balancers`,
  `virtual-images`). Plugin unchanged (0.5.0).

## 0.5.1 — 2026-12-03
- Holiday Heist: when the vent grate drops away there is nobody in sight, only a lighter flame flickering deep in
  the duct and lighting its walls. More original captions on page headings (catalog, key cabinet, wiki, jobs,
  users, roles, policies, logs, monitoring, reports and more), per-page empty-table jokes, tinsel progress bars.
- Plugin unchanged (0.5.0).

## 0.5.0 — 2026-12-03
- New theme: Motif Workstation (90s UNIX workstation look; original artwork).
- `themectl.py fetch`: install packs from a GitHub release (`--release [tag]`), files or URLs. Packs may carry
  binary artwork as base64.
- `tools/make-packs.py` and `.github/workflows/release.yml`: every `v*` tag builds the plugin and one pack per
  theme and attaches them to the release.
- Includes 0.4.2 (builder preview fixes, Test Pumpkin pack).

## 0.4.2 — 2026-12-03
- Builder: turned off the favicon instead of the theme stylesheet (first `/assets/themes/` link on the page);
  now matches stylesheet links only. Keeps its `data-theme` / `data-mode` while previewing (the React shell
  rewrites them), so design-system colours and effects preview too.
- `themes/test-pumpkin.mtheme.json`: a pack exported from the builder during testing (round-trip check; delete
  it if you don't want it).

## 0.4.1 — 2026-12-03
- Fix: themes only applied to the classic pages. Morpheus 9.1's React pages (User Settings, Administration >
  Settings, Users, ...) never link the theme's app.css. themectl now also writes `<theme>/newui.css` (tokens,
  vars, theme.css, effects; no legacy layer) and plugin 0.4.1 loads it on pages without a theme stylesheet.
- Fix: header colour in Dial-Up 98, Text Mode, Flight Deck and Wasteland Run (the colour sits on an inner `<header>`).

## 0.4.0 — 2026-12-03
- Theme builder (plugin 0.4.0): opens from User Settings or `#theme-builder`; previews live on real pages using
  a JavaScript port of themectl's engine (byte-identical output); saves/opens `.mtheme.json` packs.
- `themectl.py` installs packs from `themes/*.mtheme.json`; new `import` command; the plugin names packs too.
- New themes: Web 1996, Text Mode, Wasteland Run. Dial-Up 98 rebuilt with window chrome, bevels,
  scrollbars, taskbar (Start button and tray) and a tip of the day.
- Holiday Heist: now and then the vent grate drops away to show a crawler with a flashlight.

## 0.3.1 — 2026-12-03
- Plugin 0.3.1: also generates `i18n/i18n.manifest` (Morpheus only loads plugin i18n files listed there);
  without it the theme names were ignored and the Theme dropdown failed again. Adds `src/assets/` (the
  asset-pipeline Gradle plugin requires it). Verified on Morpheus 9.1.0: User Settings > Theme lists all 12 themes.

## 0.3.0 — 2026-12-03
- New `plugin/` (Morpheus Themes plugin 0.3.0): names every theme for the built-in **User Settings → Theme**
  dropdown, so each user picks their own; adds a per-user Effects on/off switch.
- Fix: registering themes broke the Theme dropdown (HPE / HPE dark vanished). Morpheus labels each active
  theme with `gomorpheus.label.theme.<code>` and fails the whole list when one is missing. `themectl.py`
  now only activates themes the installed plugin names, and warns about the rest.
- Effects CSS is wrapped so it switches off when `<html>` has `.mt-fx-off`; themes with effects declare `--mt-fx`.

## 0.2.1 — 2026-12-03
- Holiday Heist: the vent shows on the dashboard only (it covered table columns and footer links elsewhere);
  footer sign-off centred on its own line; error-page styling dropped (Morpheus renders error pages in the
  stock theme, not the user's).
- Tested live on Morpheus 9.1.0: dashboard, Instances, Clusters.

## 0.2.0 — 2026-12-03
- Theme packs can ship artwork: files in `themes/<code>/assets/` are installed to `/assets/themes/<code>/mt/`.
- Holiday Heist 0.2: drooping string lights with twinkle and a blown fuse, a lit skyline behind the dashboard,
  an air vent with a sweeping flashlight (and something looking back), candy-cane widget headers with ornaments,
  floor-directory captions on page headings, banners, empty-table and error-page jokes, footer sign-off.

## 0.1.2 — 2026-12-03
- Fix: `remove` falls back to `hpedark` for dark themes, and `list` shows `active` as 0/1 (MySQL BIT columns came back as raw bytes).

## 0.1.1 — 2026-12-03
- Fix: match minified selectors (`[data-theme=hpe]`, `:root[data-mode=dark]`) so design-system tokens are re-emitted.

## 0.1.0 — 2026-12-03
- First release: `themectl.py` (install, use, list, remove, doctor) and ten theme packs.
