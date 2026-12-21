# Publishing

Releases are built and uploaded by GitHub Actions. The builds make sixteen files:

| File | Listed for Minecraft | Listed for | Requires |
| --- | --- | --- | --- |
| `improved_berries-fabric-26.4.1-<version>.jar` | 26.4, 26.4.1 | Fabric | Balm, Fabric API |
| `improved_berries-forge-26.4.1-<version>.jar` | 26.4, 26.4.1 | Forge | Balm |
| `improved_berries-neoforge-26.4.1-<version>.jar` | 26.4, 26.4.1 | NeoForge | Balm |
| `improved_berries-fabric-26.3-<version>.jar` | 26.3 | Fabric | Balm, Fabric API |
| `improved_berries-forge-26.3-<version>.jar` | 26.3 | Forge | Balm |
| `improved_berries-neoforge-26.3-<version>.jar` | 26.3 | NeoForge | Balm |
| `improved_berries-fabric-26.2-<version>.jar` | 26.2 | Fabric | Balm, Fabric API |
| `improved_berries-neoforge-26.2-<version>.jar` | 26.2 | NeoForge | Balm |
| `improved_berries-fabric-26.1-<version>.jar` | 26.1, 26.1.1, 26.1.2 | Fabric | Balm, Fabric API |
| `improved_berries-forge-26.1-<version>.jar` | 26.1.1, 26.1.2 | Forge | Balm |
| `improved_berries-neoforge-26.1-<version>.jar` | 26.1, 26.1.1, 26.1.2 | NeoForge | Balm |
| `improved_berries-fabric-1.21.1-<version>.jar` | 1.21.1 | Fabric | Balm, Fabric API |
| `improved_berries-forge-1.21.1-<version>.jar` | 1.21.1 | Forge | Balm |
| `improved_berries-neoforge-1.21.1-<version>.jar` | 1.21.1 | NeoForge | Balm |
| `improved_berries-fabric-1.20.1-<version>.jar` | 1.20.1 | Fabric | Balm, Fabric API |
| `improved_berries-forge-1.20.1-<version>.jar` | 1.20.1 | Forge and NeoForge | Balm |

There is no Forge file for 26.2, because Balm has no Forge build for it. The Forge 26.1 file is listed only for 26.1.1
and 26.1.2, because Balm needs Forge 63 or later on 26.1. The 26.4.1 files are built against 26.4.1 and also listed
for 26.4, because the mod compiles to the same classes on both.

A release only uploads the files whose `mod_version` matches the release. Each Gradle build (`1.20.1/`, `1.21.1/` and
`26.x/`) has its own `mod_version` in its `gradle.properties`, so you can release a new version for some Minecraft
versions and leave the others alone. For example, 1.6.0 added 26.x while 1.20.1 and 1.21.1 stayed on 1.5.0.

The workflows are:

- **`build.yml`** builds every Minecraft version on every push and pull request, and keeps the jars as run artifacts.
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
2. Create a personal access token at <https://modrinth.com/settings/pats> with the **Create versions** and
   **Write projects** scopes. Add it as a **secret** named `MODRINTH_TOKEN`.
3. Copy the project ID (the 8-character ID on the project's settings page) into a **variable** named
   `MODRINTH_PROJECT_ID`. Modrinth uploads and the description sync stay off until this variable is set.
4. Run *Actions → Sync Modrinth description → Run workflow* once to fill in the page.

The store pages load their images from the `master` branch, so merge any artwork changes before syncing.

## Releasing a new version

1. Bump `mod_version` in the `gradle.properties` of each build you want to release: `1.20.1/`, `1.21.1/` and `26.x/`.
2. Add a `## [x.y.z] - date` section at the top of [`CHANGELOG.md`](../CHANGELOG.md), or rename the
   `## [Unreleased]` section if there is one. That section becomes the release notes on both sites.
3. Commit and push to `master`, then wait for the **Build** workflow to pass.
4. Create a GitHub release with the tag `vx.y.z`. Mark it as a pre-release to publish it as a **beta**.

The workflow refuses to publish if no build has the tag's version as its `mod_version`, or if the changelog has no
section for that version. It checks both before building anything, so a mistake fails within seconds. Builds on
another `mod_version` are skipped. Once the uploads finish, the released jars are also attached to the GitHub release.

### Manual runs

*Actions → Publish → Run workflow* asks for the mod version to publish (for example `1.6.0`) and lets you choose the
release channel (release, beta or alpha). Use **dry run** to
build everything and print what would be uploaded, without uploading anything. A manual run publishes whatever is
on the branch you pick, so run it from `master`.

### Version numbers

Each file is uploaded as `<version>+<minecraft>-<loader>`, for example `1.5.0+1.21.1-fabric`. Both sites need a
unique version number for every file, and this format keeps them apart.
