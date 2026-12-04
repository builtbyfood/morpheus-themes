# Troubleshooting

**User Settings → Theme is empty / says "No options available" (even HPE is gone)**
An active theme has no name. Usually the plugin was removed or is older than the themes. Upload the matching
plugin and run `themectl.py install --all`; or, to recover at once, mark the custom themes inactive:
`themectl.py remove <code>` for each (users fall back to HPE / HPE dark).

**A theme looks half-applied after an update**
Reload. Builds go to a new `<code>.v<hash>` folder, so classic pages always fetch the new file; React pages
pick up `newui.css` within about 10 minutes.

**After a Morpheus upgrade a theme looks off**
`themectl.py install --all` rebuilds from the new base stylesheets.

**`install` says a theme is INACTIVE**
The installed plugin can't name it. Rebuild the plugin from a checkout that contains the theme and upload it,
then `install` again.

**A theme shows the default HPE look**
The theme row is inactive or its folder is missing: `themectl.py doctor`.

**The login and error pages aren't themed**
Morpheus draws those in the stock theme for everyone.

**Effects are distracting**
Each user can switch them off (bottom-left). To build a theme without them: `install --no-effects <code>`.
