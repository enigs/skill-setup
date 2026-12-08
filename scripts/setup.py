#!/usr/bin/env python3
"""Install the shared project skills and a local Obsidian knowledge namespace."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

SOURCE = Path(__file__).resolve().parents[1]
STACK = SOURCE / 'assets/stack/_skills'
BASE_SKILLS = ['language', 'ponytail', 'caveman', 'graphify', 'omniroute', 'veyrenth-dev-stack']
OBS_SKILLS = sorted(p.name for p in (SOURCE / 'assets/obsidian/skills').iterdir() if p.is_dir())
OWN_SKILLS = ['shared-memory', 'prd-workflow', 'ralph-loop']
SKILLS = BASE_SKILLS + OBS_SKILLS + OWN_SKILLS + ['skill-setup']
DISCOVERY = ['.agents/skills', '.claude/skills', '.gemini/skills']
START = '<!-- skill-setup:start -->'
END = '<!-- skill-setup:end -->'


def config_for(root, vault=None, project_id=None):
    path = root / '.skill-setup.local.json'
    if path.is_file():
        config = json.loads(path.read_text())
        if vault and str(vault) != config['vault']:
            raise ValueError('Existing vault differs; migrate its notes before changing local configuration.')
        if project_id and project_id != config['project_id']:
            raise ValueError('Existing project id differs; preserve its knowledge namespace.')
        return config
    ident = project_id or re.sub(r'[^a-z0-9]+', '-', root.name.lower()).strip('-')
    if not ident or not re.fullmatch(r'[a-z0-9][a-z0-9-]*', ident):
        raise ValueError('Project id must contain lowercase letters, digits and hyphens.')
    vault = vault or Path(os.environ.get('AGENT_MEMORY_VAULT', Path.home() / 'Documents/AI-Knowledge'))
    return {'version': 1, 'project_id': ident, 'vault': str(vault),
            'knowledge': f'02-Projects/auto/{ident}', 'graph': '_skills/.state/project/graphify-out/graph.json'}


def skill_target(root, name):
    if name == 'skill-setup' and (root == SOURCE or any(
            (root / folder / name).resolve() == SOURCE for folder in DISCOVERY)):
        return SOURCE
    return root / '_skills' / name


def conflicts(root):
    result = []
    for folder in DISCOVERY:
        for name in SKILLS:
            link = root / folder / name
            if (link.exists() or link.is_symlink()) and link.resolve() != skill_target(root, name).resolve():
                result.append(str(link))
    return result


def copy_missing(source, target, backup=None):
    """Copy files that are absent. With a backup folder, also replace differing files after saving them."""
    if source.resolve() == target.resolve():
        return
    for base, dirs, files in os.walk(source):
        dirs[:] = [d for d in dirs if d not in {'.git', '.cache', '__pycache__',
                   '.agents', '.claude', '.gemini', '_bmad', '_bmad-output',
                   '.skill-setup-backups', '.skill-setup-state'}]
        if Path(base) == SOURCE:
            dirs[:] = [d for d in dirs if d != '_skills']
        for name in files:
            if name.endswith('.pyc') or name == '.skill-setup.local.json':
                continue
            if Path(base) == SOURCE and name in {'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'skills-lock.json'}:
                continue
            src = Path(base) / name
            dest = target / src.relative_to(source)
            if not dest.exists() and not dest.is_symlink():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
            elif backup and dest.is_file() and not dest.is_symlink() and dest.read_bytes() != src.read_bytes():
                saved = backup / dest.relative_to(backup.parent.parent)
                saved.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dest, saved)
                shutil.copy2(src, dest)


def create(path, text):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')


def instructions(root, config):
    block = f'''{START}
## Shared AI knowledge and setup

Before responding, read `_skills/language.md`. At project start, apply `_skills/shared-memory/SKILL.md` and read the project knowledge index selected in `.skill-setup.local.json`. Search saved findings before repeating work. Query Graphify for code relationships and verify results against source files.

Use `_skills/skill-setup/SKILL.md` for onboarding or repairing this setup. Run `python3 _skills/veyrenth-dev-stack/scripts/install.py --project-root .` to check and install missing baseline components. Preserve project-specific instructions, existing work, curated notes and BMAD artifacts. Keep native assistant logins. Account connections and optional gateway routing require their own explicit selection.

For every PRD request, apply `_skills/prd-workflow/SKILL.md`: clarify first, validate the PRD in party mode to 100/100, document and interview the system, create architecture/ERD/function Markdown, document the design system to 100/100, complete and validate epics and detailed stories, embed annotated wireframe images in UI stories with explicit control actions and conditional visibility, and polish and validate the complete story/wireframe flow to 100/100 before implementing screens. Then build and independently validate rendered screens against that accepted specification. Use `_skills/ralph-loop/SKILL.md` at each gate for independent review, corrections, and evidence-backed acceptance; `_skills/skill-setup/references/loops.md` describes how loops run in every project. New BMAD setups and upgrades use the latest verified stable release.

Project knowledge namespace: `{config['knowledge']}` in the locally configured Obsidian vault. Save verified decisions and bounded handoffs there. Read relevant notes at startup and update the wiki index and log after meaningful changes. Use the official Obsidian file-format skills when editing notes, Bases or Canvas files.
{END}'''
    for name in ['AGENTS.md', 'CLAUDE.md', 'GEMINI.md']:
        path = root / name
        body = path.read_text() if path.exists() else '# Project instructions\n'
        if START in body:
            before, tail = body.split(START, 1)
            if END not in tail:
                raise ValueError(f'Incomplete managed instruction section: {path}')
            after = tail.split(END, 1)[1]
            updated = before + block + after
        else:
            updated = body.rstrip() + '\n\n' + block + '\n'
        if updated != body:
            path.write_text(updated)
    path = root / '.gitignore'
    body = path.read_text() if path.exists() else ''
    additions = ['.skill-setup.local.json', '.skill-setup-backups/', '_skills/.runtime/', '_skills/.state/']
    missing = [line for line in additions if line not in body.splitlines()]
    if missing:
        path.write_text(body.rstrip() + '\n' + '\n'.join(missing) + '\n')


def knowledge(config):
    folder = Path(config['vault']) / config['knowledge']
    ident = config['project_id']
    for sub in ['raw', 'wiki', 'handoffs']:
        (folder / sub).mkdir(parents=True, exist_ok=True)
    create(folder / 'index.md', f'''---
title: {ident} project knowledge
project: {ident}
status: generated
---
# {ident}

- [[{config['knowledge']}/wiki/index|Wiki]]
- [[{config['knowledge']}/handoffs/index|Handoffs]]
- [[{config['knowledge']}/log|Knowledge log]]

Original sources belong in `raw/`. Preserve them unchanged. Cite them from linked wiki pages.
''')
    create(folder / 'wiki/index.md', f'# {ident} wiki\n\nAdd source-linked decisions, concepts, and verified findings here.\n')
    create(folder / 'handoffs/index.md', f'# {ident} handoffs\n\nLink bounded checkpoints with evidence and next actions here.\n')
    create(folder / 'log.md', f'# {ident} knowledge log\n\nAppend meaningful ingests and wiki updates here.\n')


def check(root, config):
    links = {f'{folder}/{name}': (root / folder / name / 'SKILL.md').is_file()
             and (root / folder / name).resolve() == skill_target(root, name).resolve()
             for folder in DISCOVERY for name in SKILLS}
    runtime = {name: (root / f'_skills/.runtime/{relative}').is_file() for name, relative in
               [('graphify', 'graphify/bin/graphify'), ('omniroute', 'omniroute/node_modules/.bin/omniroute')]}
    notes = Path(config['vault']) / config['knowledge']
    result = {'project': str(root), 'project_id': config['project_id'], 'vault': config['vault'],
              'knowledge': str(notes), 'skills': len(SKILLS), 'discovery': links,
              'runtime': runtime, 'local_config': (root / '.skill-setup.local.json').is_file(),
              'local_skill_entrypoint': (root / '_skills/skill-setup/SKILL.md').is_file(),
              'instructions': {n: (root / n).is_file() and START in (root / n).read_text()
                               for n in ['AGENTS.md', 'CLAUDE.md', 'GEMINI.md']},
              'knowledge_ready': all((notes / n).is_file() for n in
                                     ['index.md', 'wiki/index.md', 'handoffs/index.md', 'log.md']),
              'executables': {n: shutil.which(n) for n in ['codex', 'claude', 'gemini', 'agy', 'obsidian']}}
    result['installed'] = (all(links.values()) and all(runtime.values()) and result['local_config']
                           and result['local_skill_entrypoint']
                           and all(result['instructions'].values()) and result['knowledge_ready'])
    return result


def apply(root, config, runtime_source=None, refresh=False):
    collisions = conflicts(root)
    if collisions:
        raise ValueError('Existing discovery entries need a merge: ' + ', '.join(collisions))
    root.mkdir(parents=True, exist_ok=True)
    for name in BASE_SKILLS:
        copy_missing(STACK / name, root / '_skills' / name)
    if skill_target(root, 'skill-setup').resolve() == SOURCE:
        local = root / '_skills/skill-setup'
        if not local.exists() and not local.is_symlink():
            local.symlink_to(os.path.relpath(SOURCE, local.parent), target_is_directory=True)
        elif local.resolve() != SOURCE:
            raise ValueError('The project has a conflicting local setup skill entrypoint.')
    create(root / '_skills/language.md', (STACK / 'language.md').read_text())
    for name in OBS_SKILLS:
        copy_missing(SOURCE / 'assets/obsidian/skills' / name, root / '_skills' / name)
    backup = root / '.skill-setup-backups' / time.strftime('%Y%m%dT%H%M%S') if refresh else None
    for name in OWN_SKILLS:
        copy_missing(SOURCE / 'skills' / name, root / '_skills' / name, backup)
    copy_missing(SOURCE, skill_target(root, 'skill-setup'), backup)
    candidates = [runtime_source, SOURCE / '_skills/.runtime', SOURCE.parent / '.runtime']
    for name, binary in [('graphify', 'bin/graphify'), ('omniroute', 'node_modules/.bin/omniroute')]:
        dest = root / '_skills/.runtime' / name
        if (dest / binary).is_file():
            continue
        for candidate in candidates:
            if candidate and (candidate / name / binary).is_file() and (candidate / name).resolve() != dest.resolve():
                dest.parent.mkdir(parents=True, exist_ok=True)
                if dest.exists() or dest.is_symlink():
                    raise ValueError(f'Incomplete runtime needs repair: {dest}')
                dest.symlink_to((candidate / name).resolve(), target_is_directory=True)
                break
    subprocess.run([sys.executable, str(root / '_skills/veyrenth-dev-stack/scripts/install.py'),
                    '--project-root', str(root)], cwd=root, check=True, stdout=subprocess.PIPE, text=True)
    for folder in DISCOVERY:
        parent = root / folder
        parent.mkdir(parents=True, exist_ok=True)
        for name in SKILLS:
            link = parent / name
            if not link.exists() and not link.is_symlink():
                link.symlink_to(os.path.relpath(skill_target(root, name), parent), target_is_directory=True)
    knowledge(config)
    create(root / '.skill-setup.local.json', json.dumps(config, indent=2) + '\n')
    instructions(root, config)
    return check(root, config)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path, required=True)
    parser.add_argument('--vault', type=Path)
    parser.add_argument('--project-id')
    parser.add_argument('--runtime-source', type=Path)
    parser.add_argument('--refresh', action='store_true',
                        help='With --apply, replace this project\'s copies of the owned skills with the current versions, saving the old files first.')
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--plan', action='store_true')
    modes.add_argument('--apply', action='store_true')
    modes.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.refresh and not args.apply:
        parser.error('--refresh needs --apply.')
    root = args.project_root.expanduser().resolve()
    if root in {Path.home(), Path(root.anchor)}:
        parser.error('Choose an explicit project folder, not the home or filesystem root.')
    try:
        vault = args.vault.expanduser().resolve() if args.vault else None
        config = config_for(root, vault, args.project_id)
        if args.plan:
            result = {'project': str(root), 'skills': SKILLS, 'vault': config['vault'],
                      'knowledge': config['knowledge'], 'conflicts': conflicts(root),
                      'changes': ['missing skills and runtimes', 'assistant discovery links',
                                  'managed instructions', 'local vault configuration', 'knowledge scaffold'],
                      'bmad': 'separate official installation and setup; see references/bmad.md'}
        else:
            result = apply(root, config, args.runtime_source, args.refresh) if args.apply else check(root, config)
        print(json.dumps(result, indent=2))
        return 0 if args.plan or result['installed'] else 1
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f'Setup incomplete: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
