# Publishing

Releases are built and uploaded by GitHub Actions. The builds make these files:

<!-- versions:files -->
| File | Listed for Minecraft | Listed for | Requires |
| --- | --- | --- | --- |
| `improved_berries-fabric-26.4.1-<version>.jar` | 26.4, 26.4.1 | Fabric | Fabric API |
| `improved_berries-forge-26.4.1-<version>.jar` | 26.4, 26.4.1 | Forge | |
| `improved_berries-neoforge-26.4.1-<version>.jar` | 26.4, 26.4.1 | NeoForge | |
| `improved_berries-fabric-26.3-<version>.jar` | 26.3 | Fabric | Fabric API |
| `improved_berries-forge-26.3-<version>.jar` | 26.3 | Forge | |
| `improved_berries-neoforge-26.3-<version>.jar` | 26.3 | NeoForge | |
| `improved_berries-fabric-26.2-<version>.jar` | 26.2 | Fabric | Fabric API |
| `improved_berries-forge-26.2-<version>.jar` | 26.2 | Forge | |
| `improved_berries-neoforge-26.2-<version>.jar` | 26.2 | NeoForge | |
| `improved_berries-fabric-26.1-<version>.jar` | 26.1, 26.1.1, 26.1.2 | Fabric | Fabric API |
| `improved_berries-forge-26.1-<version>.jar` | 26.1, 26.1.1, 26.1.2 | Forge | |
| `improved_berries-neoforge-26.1-<version>.jar` | 26.1, 26.1.1, 26.1.2 | NeoForge | |
| `improved_berries-fabric-1.21.1-<version>.jar` | 1.21.1 | Fabric | Fabric API |
| `improved_berries-forge-1.21.1-<version>.jar` | 1.21.1 | Forge | |
| `improved_berries-neoforge-1.21.1-<version>.jar` | 1.21.1 | NeoForge | |
| `improved_berries-fabric-1.20.1-<version>.jar` | 1.20.1 | Fabric | Fabric API |
| `improved_berries-forge-1.20.1-<version>.jar` | 1.20.1 | Forge and NeoForge | |

The 26.1 files also cover 26.1.1 and 26.1.2, and the 26.4.1 files also cover 26.4.
<!-- /versions:files -->

Each `26.x/versions/<version>.properties` file says which version its jars are built against and why they
also run on the others.

A release only uploads the files whose `mod_version` matches the release. Each Gradle build (`1.20.1/`, `1.21.1/` and
`26.x/`) has its own `mod_version` in its `gradle.properties`, so you can release a new version for some Minecraft
versions and leave the others alone. For example, 1.6.0 added 26.x while 1.20.1 and 1.21.1 stayed on 1.5.0.

The workflows are:

- **`build.yml`** builds every Minecraft version on every push and pull request, and keeps the jars as run artifacts.
  It also fails if a list of Minecraft versions in the docs is out of date (see below).
- **`publish.yml`** builds everything, then uploads the jars of one mod version to Modrinth and CurseForge. It runs
  when you publish a GitHub release, or when you start it by hand from the Actions tab.
- **`sync-modrinth-description.yml`** copies `docs/modrinth.md` to the Modrinth project page when that file
  changes on `master`.

## One-time setup

### CurseForge

1. Create an API token on CurseForge under *Account settings → API Tokens*
   (<https://legacy.curseforge.com/account/api-tokens>).
2. In the GitHub repository, open *Settings → Secrets and variables → Actions* and add a **secret** named
   `CURSEFORGE_TOKEN` that holds the token.
3. The CurseForge project ID (`521877`) is already built into the workflow. To publish to a different project, add a
   **variable** named `CURSEFORGE_PROJECT_ID`.
4. CurseForge has no API for project descriptions. To update the page, open the project's description editor,
   switch it to HTML/source mode and paste the contents of [`curseforge.html`](curseforge.html).

### Modrinth

1. Create the project on Modrinth, for example with the slug `improved-berries`. Use
   [`branding/icon.png`](../branding/icon.png) as its icon and set the license to match `LICENSE`. A project can
   receive versions while it is still a draft. Submit it for review once the first versions are up.
2. Create a personal access token at <https://modrinth.com/settings/pats> with the **Read projects**, **Write
   projects**, **Read versions**, **Create versions** and **Write versions** scopes. Add it as a **secret** named
   `MODRINTH_TOKEN`. Uploads need **Write versions** too: each new file takes the "featured" mark from the older
   file for the same loader and Minecraft version, which edits that older version.
3. Copy the project ID (the 8-character ID on the project's settings page) into a **variable** named
   `MODRINTH_PROJECT_ID`. Modrinth uploads and the description sync stay off until this variable is set.
4. Run *Actions → Sync Modrinth description → Run workflow* once to fill in the page.

The store pages load their images from the `master` branch, so merge any artwork changes before syncing.

## Adding a Minecraft version

Every list of Minecraft versions comes from the builds' own settings: `game_versions` and `loaders` in
`1.20.1/gradle.properties` and `1.21.1/gradle.properties`, and one `26.x/versions/<version>.properties` file per 26.x
jar. The build and publish workflows read them directly, so their jobs need no edits.

- **A new 26.x version:** copy the newest file in `26.x/versions/`, name it after the new version and update it.
  Its `variants` line lists the folders with code that only some Minecraft versions need (`src/<variant>/java` and
  `src/<variant>/resources` in each 26.x project). Keep it unless the new version changes one of those APIs again.
- **A hotfix the existing jar already runs on:** add it to that file's `game_versions`.

Then run `python3 tools/versions.py`. It updates the version lists in the README, the store pages, this file and
[`update.json`](update.json), and redraws the Minecraft badge if the version range changed (that part needs
[Pillow](https://pypi.org/project/pillow/)). Commit the result: the **Build** workflow fails while any of them is out
of date.

## Releasing a new version

1. Bump `mod_version` in the `gradle.properties` of each build you want to release: `1.20.1/`, `1.21.1/` and `26.x/`.
2. Add a `## [x.y.z] - date` section at the top of [`CHANGELOG.md`](../CHANGELOG.md), or rename the
   `## [Unreleased]` section if there is one. That section becomes the release notes on both sites.
3. In [`update.json`](update.json), set the new version for every Minecraft version the release covers: the
   `<minecraft>-latest` entry always, and the `<minecraft>-recommended` entry too unless the release is a beta.
4. Commit and push to `master`, then wait for the **Build** workflow to pass.
5. Create a GitHub release with the tag `vx.y.z`. Mark it as a pre-release to publish it as a **beta**.

The workflow refuses to publish if no build has the tag's version as its `mod_version`, if the changelog has no
section for that version, or if `update.json` doesn't list it. It checks all three before building anything, so a
mistake fails within seconds. Builds on another `mod_version` are skipped. Once the uploads finish, the released jars
are also attached to the GitHub release.

### Update notices

Since 1.7.0, the Forge and NeoForge files tell players when a newer version is out: the mod list marks the mod and
links to the CurseForge page. They read [`update.json`](update.json) from the `master` branch, in the format
Forge and NeoForge expect: for each Minecraft version (each hotfix has its own entry), the newest version
(`-latest`) and the newest non-beta version (`-recommended`). A player sees a notice when the entry for their
Minecraft version is newer than the version they run. Fabric has no built-in update check. The file has to be on
`master` before a release goes out: if it's missing there, the check fails and the game log shows a harmless
warning about it.

### Manual runs

*Actions → Publish → Run workflow* asks for the mod version to publish (for example `1.6.0`) and lets you choose the
release channel (release, beta or alpha). Use **dry run** to build everything and print what would be uploaded,
without uploading anything. A manual run publishes whatever is on the branch you pick, so run it from `master`.

**Platforms** picks where the files go: both sites (the default), or only Modrinth or only CurseForge. Use one site
to finish a release that failed halfway, for example when one site rejected its token after the other had already
taken the files. Uploading the same version to a site twice would list every file twice.

### Version numbers

Each file is uploaded as `<version>+<minecraft>-<loader>`, for example `1.5.0+1.21.1-fabric`. Both sites need a
unique version number for every file, and this format keeps them apart.
