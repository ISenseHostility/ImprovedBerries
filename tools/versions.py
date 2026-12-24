#!/usr/bin/env python3
"""The Minecraft versions Improved Berries is built for, read from the Gradle builds.

Each build lists its own versions, next to the rest of its settings:
  1.20.1/gradle.properties and 1.21.1/gradle.properties   game_versions and loaders
  26.x/versions/<minecraft>.properties                    game_versions and loaders, one file per jar

game_versions is every Minecraft version a jar is listed for, and loaders is the loader projects the build makes.
From those, this script makes the GitHub Actions build and publish matrices, and writes the version lists in the
README, the store pages, docs/PUBLISHING.md and docs/update.json. Adding a Minecraft version means adding or editing
those properties and running this script.

  python3 tools/versions.py                         update the docs and the Minecraft badge
  python3 tools/versions.py --check                 fail if the docs are out of date (CI runs this)
  python3 tools/versions.py matrix build|publish    print a GitHub Actions matrix as JSON

Needs Python 3.8 or later and nothing else. Redrawing the badge also needs Pillow.
"""
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LOADERS = {'fabric': 'Fabric', 'forge': 'Forge', 'neoforge': 'NeoForge'}
# The Java version Gradle runs on when a build doesn't pick one in gradle/gradle-daemon-jvm.properties.
DEFAULT_GRADLE_JAVA = 21


def read_properties(path):
    props = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line[0] in '#!':
            continue
        key, _, value = line.partition('=')
        props[key.strip()] = value.strip()
    return props


def version_key(version):
    return tuple(int(part) for part in version.split('.'))


class Target:
    """One Gradle build of one Minecraft version: it makes one jar per loader."""

    def __init__(self, build, props, source, args):
        def need(key):
            if key not in props:
                sys.exit(f'{source.relative_to(REPO)}: {key} is missing')
            return props[key]

        self.dir = build.name
        self.minecraft = need('minecraft_version')
        self.game_versions = sorted({v.strip() for v in need('game_versions').split(',') if v.strip()},
                                    key=version_key)
        self.loaders = [loader.strip() for loader in need('loaders').split(',') if loader.strip()]
        self.java = int(need('java_version'))
        self.mod_version = need('mod_version')
        self.neoforge_uses_forge_jar = props.get('neoforge_uses_forge_jar') == 'true'
        self.args = args
        daemon_jvm = build / 'gradle' / 'gradle-daemon-jvm.properties'
        self.gradle_java = int(read_properties(daemon_jvm)['toolchainVersion']) if daemon_jvm.is_file() \
            else DEFAULT_GRADLE_JAVA

        where = source.relative_to(REPO)
        if self.minecraft not in self.game_versions:
            sys.exit(f'{where}: game_versions must include minecraft_version ({self.minecraft})')
        unknown = [loader for loader in self.loaders if loader not in LOADERS]
        if unknown:
            sys.exit(f'{where}: unknown loaders {unknown}; use {", ".join(LOADERS)}')

    def listed_loaders(self, loader):
        """The loaders a jar is listed for on Modrinth and CurseForge."""
        if loader == 'forge' and self.neoforge_uses_forge_jar:
            return ['forge', 'neoforge']
        return [loader]

    def runs_on(self, loader):
        """How the compatibility tables show a loader: a jar of its own, the Forge jar, or none."""
        if loader in self.loaders:
            return '✅'
        if loader == 'neoforge' and self.neoforge_uses_forge_jar:
            return '✅ (uses the Forge file)'
        return '❌'


def targets():
    """Every target, newest Minecraft version first."""
    found = []
    for gradle_properties in sorted(REPO.glob('*/gradle.properties')):
        build = gradle_properties.parent
        props = read_properties(gradle_properties)
        versions = build / 'versions'
        if versions.is_dir():
            for file in sorted(versions.glob('*.properties')):
                target = Target(build, {**props, **read_properties(file)}, file, f'-Pmc={file.stem}')
                if target.minecraft != file.stem:
                    sys.exit(f'{file.relative_to(REPO)}: minecraft_version must match the file name')
                found.append(target)
        else:
            found.append(Target(build, props, gradle_properties, ''))
    return sorted(found, key=lambda t: version_key(t.minecraft), reverse=True)


# ---------------------------------------------------------------------------------------------
# CI matrices
# ---------------------------------------------------------------------------------------------

def build_matrix(all_targets):
    return {'include': [{'minecraft': t.minecraft, 'dir': t.dir, 'args': t.args, 'gradle-java': t.gradle_java}
                        for t in all_targets]}


def publish_matrix(all_targets):
    return {'include': [{
        'minecraft': t.minecraft,
        'dir': t.dir,
        'loader': loader,
        'loader-name': LOADERS[loader],
        'loaders': '\n'.join(t.listed_loaders(loader)),
        'game-versions': '\n'.join(t.game_versions),
        'java': t.java,
    } for t in all_targets for loader in t.loaders]}


# ---------------------------------------------------------------------------------------------
# Text for the docs
# ---------------------------------------------------------------------------------------------

def and_join(items):
    items = list(items)
    if len(items) < 3:
        return ' and '.join(items)
    return ', '.join(items[:-1]) + ' and ' + items[-1]


def version_groups(all_targets):
    """The versions of each build, oldest build first: one version, or the first and last release (26.1, 26.4)."""
    groups = []
    for build in sorted({t.dir for t in all_targets}, key=lambda d: min(version_key(t.minecraft)
                                                                         for t in all_targets if t.dir == d)):
        versions = sorted({v for t in all_targets if t.dir == build for v in t.game_versions}, key=version_key)
        releases = sorted({'.'.join(v.split('.')[:2]) for v in versions}, key=version_key)
        if len(releases) == 1:
            groups.append((versions[0],) if len(versions) == 1 else (releases[0],))
        else:
            groups.append((releases[0], releases[-1]))
    return groups


def summary(all_targets):
    """For example "1.20.1, 1.21.1 and 26.1 to 26.4"."""
    return and_join(' to '.join(g) for g in version_groups(all_targets))


def badge_label(all_targets):
    """The text on the Minecraft badge, for example "1.20.1 · 1.21.1 · 26.1-26.4"."""
    return ' · '.join('-'.join(g) for g in version_groups(all_targets))


def also_covers(all_targets):
    """For example "The 26.1 files also cover 26.1.1 and 26.1.2, and the 26.4.1 files also cover 26.4."."""
    clauses = [f'the {t.minecraft} files also cover {and_join(v for v in t.game_versions if v != t.minecraft)}'
               for t in reversed(all_targets) if len(t.game_versions) > 1]
    if not clauses:
        return ''
    # The clauses have an "and" of their own, so a comma goes before the last one.
    text = clauses[0] if len(clauses) == 1 else ', '.join(clauses[:-1]) + ', and ' + clauses[-1]
    return text[0].upper() + text[1:] + '.'


def markdown_table(all_targets):
    rows = ['| Minecraft | Fabric | Forge | NeoForge |', '| --- | :---: | :---: | :---: |']
    rows += [f'| {", ".join(t.game_versions)} | ' + ' | '.join(t.runs_on(loader) for loader in LOADERS) + ' |'
             for t in all_targets]
    return '\n'.join(rows)


def html_table(all_targets):
    cell = '<td style="text-align: center;">{}</td>'
    rows = ['<table>', '<thead>', '<tr><th>Minecraft</th><th>Fabric</th><th>Forge</th><th>NeoForge</th></tr>',
            '</thead>', '<tbody>']
    rows += [f'<tr><td>{", ".join(t.game_versions)}</td>' + ''.join(cell.format(t.runs_on(loader))
                                                                    for loader in LOADERS) + '</tr>'
             for t in all_targets]
    rows += ['</tbody>', '</table>']
    return '\n'.join(rows)


def files_table(all_targets):
    rows = ['| File | Listed for Minecraft | Listed for | Requires |', '| --- | --- | --- | --- |']
    for t in all_targets:
        for loader in t.loaders:
            listed = and_join(LOADERS[name] for name in t.listed_loaders(loader))
            requires = ' Fabric API |' if loader == 'fabric' else ' |'
            rows.append(f'| `improved_berries-{loader}-{t.minecraft}-<version>.jar` | {", ".join(t.game_versions)} '
                        f'| {listed} |{requires}')
    return '\n'.join(rows)


# ---------------------------------------------------------------------------------------------
# Updating the files
# ---------------------------------------------------------------------------------------------

BADGE_ALT = re.compile(r'(<img\b[^>]*?branding/badges/minecraft\.png"[^>]*?\balt=")([^"]*)(")')


def fill_markers(text, path, sections):
    """Replaces the text between <!-- versions:NAME --> and <!-- /versions:NAME --> for each section."""
    for name, (content, block) in sections.items():
        pattern = re.compile(rf'(<!-- versions:{name} -->)(.*?)(<!-- /versions:{name} -->)', re.S)
        if not pattern.search(text):
            sys.exit(f'{path}: the <!-- versions:{name} --> ... <!-- /versions:{name} --> markers are missing')
        inner = f'\n{content}\n' if block else content
        text = pattern.sub(lambda m: m.group(1) + inner + m.group(3), text)
    return text


def updated_docs(all_targets):
    """Maps each doc to the content it should have, and returns the badge alt text found in the README."""
    text = summary(all_targets)
    covers = also_covers(all_targets)
    store = {
        'summary': (text, False),
        'table': (markdown_table(all_targets) + (f'\n\n{covers}' if covers else ''), True),
    }
    pages = {
        'README.md': store,
        'docs/modrinth.md': store,
        'docs/curseforge.html': {
            'summary': (text, False),
            'table': (html_table(all_targets) + (f'\n\n<p>{covers}</p>' if covers else ''), True),
        },
        'docs/PUBLISHING.md': {'files': (files_table(all_targets) + (f'\n\n{covers}' if covers else ''), True)},
    }
    result = {}
    old_alt = None
    for name, sections in pages.items():
        path = REPO / name
        content = fill_markers(path.read_text(encoding='utf-8'), name, sections)
        if name != 'docs/PUBLISHING.md':
            match = BADGE_ALT.search(content)
            if not match:
                sys.exit(f'{name}: no <img> for branding/badges/minecraft.png with an alt text')
            if name == 'README.md':
                old_alt = match.group(2)
            content = BADGE_ALT.sub(lambda m: m.group(1) + f'Minecraft {text}' + m.group(3), content)
        result[path] = content

    # Forge and NeoForge look up their exact Minecraft version in update.json. Versions that are no longer built
    # keep their entries, so players still on them see the last version for them.
    path = REPO / 'docs' / 'update.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    promos = dict(data.get('promos', {}))
    for t in all_targets:
        for version in t.game_versions:
            for kind in ('latest', 'recommended'):
                promos.setdefault(f'{version}-{kind}', t.mod_version)
    order = {'latest': 0, 'recommended': 1}
    data['promos'] = {key: promos[key] for key in sorted(
        promos, key=lambda k: (version_key(k.rsplit('-', 1)[0]), order.get(k.rsplit('-', 1)[1], 2)))}
    result[path] = json.dumps(data, indent=2, ensure_ascii=False) + '\n'
    return result, old_alt


def redraw_badge():
    if importlib.util.find_spec('PIL') is None:
        print('The Minecraft badge needs redrawing: install Pillow, then run '
              'python3 branding/src/generate.py badges/minecraft.png')
        return
    subprocess.run([sys.executable, str(REPO / 'branding' / 'src' / 'generate.py'), 'badges/minecraft.png'],
                   check=True)


def main(argv):
    all_targets = targets()
    if argv[:1] == ['matrix'] and len(argv) == 2 and argv[1] in ('build', 'publish'):
        matrix = build_matrix(all_targets) if argv[1] == 'build' else publish_matrix(all_targets)
        print(json.dumps(matrix, separators=(',', ':')))
        return 0
    if argv not in ([], ['--check']):
        print(__doc__)
        return 2

    docs, old_alt = updated_docs(all_targets)
    stale = [path for path, content in docs.items() if path.read_text(encoding='utf-8') != content]
    badge_stale = old_alt != f'Minecraft {summary(all_targets)}'
    if argv == ['--check']:
        for path in stale:
            print(f'::error file={path.relative_to(REPO)}::{path.relative_to(REPO)} has an out-of-date version '
                  f'list. Run python3 tools/versions.py and commit the result.')
        return 1 if stale else 0
    for path in stale:
        path.write_text(docs[path], encoding='utf-8')
        print(f'Updated {path.relative_to(REPO)}')
    if badge_stale:
        redraw_badge()
    if not stale:
        print('The version lists are up to date.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
