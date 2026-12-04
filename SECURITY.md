# Security

## What this project touches

- **Database**: rows in `ui_theme` (only rows whose description carries `[morpheus-themes …]`; `remove` refuses
  others unless forced) and `user.active_theme` (only when you run `use`, or when `remove` moves users off a
  removed theme). `themectl.py` reads the database password from `/etc/morpheus/morpheus-secrets.json` and passes
  it to the MySQL client through its environment; it is never printed or logged.
- **Files**: `/var/opt/morpheus/nginx/storage/assets/themes/<code>/` and `<code>.v<hash>/`, owned by
  `morpheus-app`.
- **Network**: only `themectl.py fetch`, and only the URLs you give it or the GitHub releases API of
  `builtbyfood/morpheus-themes`.

## What it doesn't do

- No changes to the Morpheus package, war, nginx configuration or other users' settings.
- The plugin adds no server routes and no permissions. Its page script stores the effects choice and builder
  drafts in the user's own browser storage.
- The builder reads the appliance's stylesheets with the user's own session and changes nothing on the server.
- Themes are CSS and SVG only; the page's Content Security Policy is respected (no inline scripts outside the
  plugin's nonce, no remote fonts or scripts).

## Theme packs from others

A `.mtheme.json` contains CSS and artwork. CSS can't run code here, but it can change how pages look, so treat
packs like any other configuration: install only from sources you trust. `themectl.py` rejects packs with
unsafe file paths.

## Reporting

Open a GitHub issue, or for anything sensitive use GitHub's private vulnerability reporting on this repository.
