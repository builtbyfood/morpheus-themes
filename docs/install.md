# Install, upgrade, remove

Version: 0.11.1 · Tested on HPE Morpheus 9.1.0 (single appliance). Appliance commands need root: each one below
carries its own `sudo`.

## What gets installed where

| Piece | Where | Who installs it |
|---|---|---|
| Morpheus Themes plugin (`morpheus-themes-plugin-<v>-all.jar`) | Administration → Integrations → Plugins | an administrator, in the UI |
| `themectl.py` and the theme packs | `/opt/morpheus-themes/` on the appliance | root, from the release tarball |
| Built themes | `/var/opt/morpheus/nginx/storage/assets/themes/<code>/` and `<code>.v<hash>/` | `themectl.py` |
| Theme records | `ui_theme` rows (one per theme) | `themectl.py` |

## 1. The plugin

From a release, download `morpheus-themes-plugin-<version>-all.jar` and upload it under
**Administration → Integrations → Plugins → Add**. Or build it yourself:

### Build the plugin

Java 25 and the included Gradle 9.1 wrapper (same toolchain as HPE's 9.1 plugins):

```bash
cd plugin
./gradlew clean shadowJar --no-daemon        # Windows: .\gradlew.bat clean shadowJar --no-daemon
# -> plugin/build/libs/morpheus-themes-plugin-<version>-all.jar
```

The build reads `../themes/` to name every theme for the dropdown, so build it from a full checkout.

## 2. The themes

Unpack the tarball, make `themectl.py` executable, then install:

```bash
sudo tar -xzf morpheus-themes-<version>.tgz -C /opt
sudo chown -R root:root /opt/morpheus-themes
sudo chmod 755 /opt/morpheus-themes/themectl.py
sudo /opt/morpheus-themes/themectl.py install --all
sudo /opt/morpheus-themes/themectl.py doctor       # every row has its folder?
sudo /opt/morpheus-themes/themectl.py list         # themes and how many users each has
```

The `chmod` matters: a tarball unpacked on Windows, or repacked by some tools, loses the execute bit, and
`themectl.py` then fails with *Permission denied*. (Running it as `sudo python3 /opt/morpheus-themes/themectl.py …`
also works without it.)

`install` marks a theme **active** (listed in User Settings → Theme) only when the installed plugin can
name it. Anything else is installed **inactive** and reported — upload the matching plugin and run
`install` again.

Or straight from a GitHub release:

```bash
sudo /opt/morpheus-themes/themectl.py fetch --release            # every pack in the latest release
sudo /opt/morpheus-themes/themectl.py fetch --release v0.11.1     # a given release
```

## 3. Choose

Each user: **User Settings → Theme → Save**; the page reloads into the new theme. An administrator can also set it
(the user sees it on their next page load):

```bash
sudo /opt/morpheus-themes/themectl.py use holiday-heist --user <username>
```

## Upgrading Morpheus

Themes are built from the installed Morpheus's own stylesheets, so after every Morpheus upgrade:

```bash
sudo /opt/morpheus-themes/themectl.py install --all
```

Built themes live outside the Morpheus package and survive upgrades; rebuilding picks up any change HPE made
to the base stylesheets. If HPE renames page elements in a release, some decoration (captions, title bars) may
stop matching until a theme update; colours keep working.

## Upgrading morpheus-themes

Upload the new plugin, then replace `/opt/morpheus-themes` with the new tarball and reinstall:

```bash
sudo rm -rf /opt/morpheus-themes
sudo tar -xzf morpheus-themes-<version>.tgz -C /opt
sudo chown -R root:root /opt/morpheus-themes
sudo chmod 755 /opt/morpheus-themes/themectl.py
sudo /opt/morpheus-themes/themectl.py install --all
```

Each build goes to a new `<code>.v<hash>` folder, so browsers pick up the change immediately.

## Removing

Order matters. **Remove the themes before the plugin**: Morpheus fails the whole Theme dropdown (even HPE /
HPE dark) if an active theme has no name, and the names come from the plugin.

```bash
sudo /opt/morpheus-themes/themectl.py remove <code> [<code>...]   # users on it fall back to HPE / HPE dark
```

Then delete the plugin under Administration → Integrations → Plugins, and remove the files:

```bash
sudo rm -rf /opt/morpheus-themes
```
