# Contributing

Themes are the easiest place to start.

1. Design one in the [builder](docs/builder.md) or by hand ([making themes](docs/making-themes.md)).
2. Keep it original: no logos, characters, film stills, product marks or quoted lines.
3. Put effects in `effects.css` (click-through, reduce-motion aware).
4. Test on a dashboard, a list page (Instances), a React page (User Settings) and with effects off.
5. Open a pull request with the folder under `themes/` and a screenshot.

Code changes: keep `themectl.py` standard-library only (it runs on the appliance's Python 3), and keep
`mt-builder.js` in step with `themectl.py`'s colour engine (same input, same output).
Bump versions and add a `CHANGELOG.md` entry with every change.
