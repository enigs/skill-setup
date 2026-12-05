import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

SOURCE = Path(__file__).resolve().parents[3]
NAMES = ['language', 'veyrenth-dev-stack', 'ponytail', 'caveman', 'graphify', 'omniroute']
MARKER = '## Always-on language and setup'
DIRECTIVE = '''## Always-on language and setup

Before every response, read `_skills/language.md` first and apply it. It is the project's single source for communication and response rules. User task instructions and higher-priority requirements retain their normal precedence.

At session start and before project work, run `python3 _skills/veyrenth-dev-stack/scripts/install.py --project-root .`. Check the shared Ponytail, Caveman, Graphify and OmniRoute setup and install missing components. Read `_skills/veyrenth-dev-stack/SKILL.md` and apply the tools relevant to the task without requiring manual invocation.
'''


def status(root):
    files = {'language_rules': (root / '_skills/language.md').is_file()}
    files.update({name: (root / '_skills' / name / 'SKILL.md').is_file() for name in NAMES})
    links = {f'{host}/{name}': (root / folder / name).is_symlink() and
             (root / folder / name).resolve() == (root / '_skills' / name).resolve()
             for host, folder in [('codex', '.agents/skills'), ('claude', '.claude/skills')]
             for name in NAMES}
    runtime = {'graphify': (root / '_skills/.runtime/graphify/bin/graphify').is_file(),
               'omniroute': (root / '_skills/.runtime/omniroute/node_modules/.bin/omniroute').is_file()}
    instructions = {name: (root / name).is_file() and MARKER in (root / name).read_text()
                    for name in ['AGENTS.md', 'CLAUDE.md']}
    return {'project': str(root), 'installed': all(files.values()) and all(links.values()) and
            all(runtime.values()) and all(instructions.values()),
            'files': files, 'discovery': links, 'runtime': runtime, 'always_on': instructions}


def copy_missing(source, target):
    if source.resolve() == target.resolve():
        return
    for path in source.rglob('*'):
        if not path.is_file() or '__pycache__' in path.parts or path.name.startswith('verification'):
            continue
        dest = target / path.relative_to(source)
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest)


def wire(root):
    for folder in ['.agents/skills', '.claude/skills']:
        parent = root / folder
        parent.mkdir(parents=True, exist_ok=True)
        for name in NAMES:
            dest = parent / name
            target = root / '_skills' / name
            if dest.is_symlink() and dest.resolve() == target.resolve():
                continue
            if dest.exists() or dest.is_symlink():
                raise RuntimeError(f'Existing skill entry needs a merge: {dest}')
            dest.symlink_to(os.path.relpath(target, parent), target_is_directory=True)


def instructions(root):
    for name in ['AGENTS.md', 'CLAUDE.md']:
        path = root / name
        body = path.read_text() if path.exists() else '# Project instructions\n'
        if MARKER not in body:
            path.write_text(body.rstrip() + '\n\n' + DIRECTIVE)
    ignores = root / '.gitignore'
    body = ignores.read_text() if ignores.exists() else ''
    for value in ['_skills/.runtime/', '_skills/.state/']:
        if value not in body.splitlines():
            body = body.rstrip() + '\n' + value + '\n'
    if not ignores.exists() or ignores.read_text() != body:
        ignores.write_text(body)


def install(root, run=subprocess.run):
    if root == Path(root.anchor) or root == Path.home():
        raise RuntimeError('Choose a project directory, not the home or filesystem root.')
    root.mkdir(parents=True, exist_ok=True)
    source_skills = SOURCE / '_skills'
    destination = root / '_skills'
    destination.mkdir(exist_ok=True)
    language = destination / 'language.md'
    if not language.exists():
        shutil.copyfile(source_skills / 'language.md', language)
    for name in NAMES:
        copy_missing(source_skills / name, destination / name)
        if not (destination / name / 'SKILL.md').is_file():
            raise RuntimeError(f'Missing shared skill source: {name}')
    wire(root)
    instructions(root)
    runtime = destination / '.runtime'
    environment = {**os.environ, 'UV_CACHE_DIR': str(destination / '.state/install-cache/uv'),
                   'UV_PYTHON_INSTALL_DIR': str(runtime / 'python'), 'UV_LINK_MODE': 'copy'}
    python = runtime / 'graphify/bin/python'
    if not (runtime / 'graphify/bin/graphify').is_file():
        if not shutil.which('uv'):
            raise RuntimeError('Graphify installation requires uv on PATH.')
        if not python.is_file():
            run(['uv', 'venv', '--python', '3.12', str(runtime / 'graphify')], check=True, env=environment)
        requirements = destination / 'veyrenth-dev-stack/references/graphify-requirements.txt'
        run(['uv', 'pip', 'install', '--python', str(python), '-r', str(requirements)], check=True, env=environment)
    if not (runtime / 'omniroute/node_modules/.bin/omniroute').is_file():
        if not shutil.which('npm') or not shutil.which('node'):
            raise RuntimeError('OmniRoute installation requires a supported Node.js runtime and npm on PATH.')
        pins = json.loads((destination / 'veyrenth-dev-stack/references/runtime-packages.json').read_text())
        run(['npm', 'install', '--prefix', str(runtime / 'omniroute'), '--save-exact', '--omit=dev',
             '--no-audit', '--no-fund', '--cache', str(destination / '.state/install-cache/npm'),
             'omniroute@' + pins['omniroute']], check=True)
        media = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.mp4', '.webm', '.mp3', '.wav', '.m4a', '.ogg', '.flac', '.pdf', '.heic', '.tif', '.tiff'}
        for file in (runtime / 'omniroute').rglob('*'):
            if file.is_file() and file.suffix.lower() in media:
                run(['mdr', str(file)], check=True)
    return status(root)


def main():
    parser = argparse.ArgumentParser(description='Check the shared AI skills and install missing project components.')
    parser.add_argument('--project-root', type=Path, default=Path.cwd())
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    root = args.project_root.resolve()
    try:
        result = status(root) if args.check else install(root)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f'Setup incomplete: {exc}', file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result['installed'] else 1


if __name__ == '__main__':
    sys.exit(main())
