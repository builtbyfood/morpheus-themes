# Scripted features (theme authors)

Version: 0.11.1

A theme is normally CSS plus artwork. From 0.11.0 a theme can also ship **`assets/features.js`**: a script
that runs on every page for users who picked that theme. Neon Coast is the worked example
(`themes/neon-coast/assets/features.js`).

## How it loads

1. `themectl.py install` sees `assets/features.js` and adds a marker to the theme's CSS:
   `--mt-features:"<10-char hash of the script>"`. A changed script changes the hash, so `app.css` gets a new
   versioned folder and browsers fetch the new script straight away.
2. The plugin's small inline script (already on every page, carrying the page's CSP nonce) reads the marker,
   loads the shared runtime **`mt-runtime.js`** from the plugin, then **`mt/features.js?v=<hash>`** from the
   theme's own folder. Both get the nonce, so Morpheus's Content-Security-Policy allows them; nothing is
   loaded from anywhere else.
3. React pages (User Settings, Administration…) add their theme CSS a moment after load; the loader waits up
   to ~6 s for the marker.

Themes without `features.js` load no script at all.

## Rules every features.js should keep

- **Per user, in this browser only.** Nothing is written to the server.
- **The Effects switch turns it off** without a reload (`MT.onFx`). The runtime's layers hide themselves.
- **Reduced motion:** `MT.every` doesn't run moving events; keep anything else still.
- **Never block the page.** Draw in the runtime's layers: `scene` sits behind the content, `hud` floats above
  it with `pointer-events:none`. Only opt a child in to clicks if it's meant to be clicked (Neon Coast's radio).
- **Margins, not the middle.** Wide screens have empty margins beside the ~1180 px content column; put
  persistent HUD bits there and hide them on narrow screens.
- **Read only.** Same-origin GETs the user's own session can already make, or what's printed on the page.
- **No outside assets.** Fonts, images and scripts come from the theme folder (`mt/…`) or inline SVG.

## The runtime (`window.MT`)

| Member | What it gives you |
|---|---|
| `MT.theme`, `MT.page` | The theme code (`<html data-theme>`) and the page (`<body data-page>`, e.g. `dashboard/index`). |
| `MT.fxOn()`, `MT.live()` | Effects on? Effects on **and** the tab visible? |
| `MT.onFx(cb)` | `cb(on)` whenever the user flips the Effects switch. |
| `MT.reduced` | The OS asks for reduced motion. |
| `MT.layer('scene' \| 'hud')` | The two full-window layers (created on first use). |
| `MT.every(min, max, fn, {first})` | Run `fn` at random intervals (ms); skipped while hidden, effects off or reduced motion. |
| `MT.once(parent, html, css, keyframes, opts)` | Add an element, animate it (Web Animations), remove it at the end. |
| `MT.onToast(cb)` | `cb(kind, text, node)` for each new Morpheus notification; `kind` is `success`, `error`, `warning` or `info`. |
| `MT.counts()` | Promise of `{instances, clusters, alarms, hosts, …}` from same-origin JSON or the dashboard; any value may be missing. Cached 60 s. |
| `MT.cheat(keys, fn)` | A key sequence (`'PATCHNOW'` or an array of `KeyboardEvent.key` values); ignored while typing in a field. |
| `MT.tod()` | Sets `<html data-mt-tod="day\|dusk\|night">` from the user's clock (also done every 5 min), so CSS can swap artwork. |
| `MT.el`, `MT.pick`, `MT.rand` | Small helpers. |

## Minimal example

```js
(function () {
  var MT = window.MT;
  if (!MT || MT.theme !== 'my-theme') return;
  var scene = MT.layer('scene');
  MT.every(20000, 60000, function () {
    MT.once(scene, '🦩', 'left:0;bottom:4vh;font-size:40px',
      [{ transform: 'translateX(-60px)' }, { transform: 'translateX(' + (innerWidth + 60) + 'px)' }],
      { duration: 12000, easing: 'linear' });
  });
  MT.onToast(function (kind) { if (kind === 'success') console.log('nice'); });
})();
```

Put it at `themes/my-theme/assets/features.js`, run `sudo /opt/morpheus-themes/themectl.py install my-theme`,
and reload. The plugin must be 0.11.0 or later.
