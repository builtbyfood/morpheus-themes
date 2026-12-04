# Releasing

1. Bump the version everywhere (`VERSION`, `themectl.py`, `plugin/gradle.properties`, plugin Groovy files,
   `mt-builder.js`) and add a `CHANGELOG.md` entry.
2. Commit, tag `v<version>`, push the tag.
3. `.github/workflows/release.yml` builds the plugin (Java 25, Gradle wrapper), makes one `.mtheme.json` per
   theme with `tools/make-packs.py`, and attaches the jar, the packs and a source tarball to the release.

Users then upload the jar and run `themectl.py fetch --release` (or unpack the tarball and `install --all`).
