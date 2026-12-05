#!/usr/bin/env python3
"""Back up and verify configuration and documents before a BMAD upgrade."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import tarfile

PATHS = ['_bmad', '_bmad-output', '.agents/skills', '.claude/skills', '.claude/commands',
         '.gemini/skills', '.gemini/commands', '.agent/skills', '.agent/workflows',
         'skills-lock.json', 'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', '.gitignore', '.skill-setup.local.json']


def digest(file):
    value = hashlib.sha256()
    while chunk := file.read(1024 * 1024):
        value.update(chunk)
    return value.hexdigest()


def backup(root, destination):
    root = root.resolve()
    destination.mkdir(parents=True, exist_ok=False, mode=0o700)
    archive = destination / 'before.tar.gz'
    excluded = []
    with tarfile.open(archive, 'w:gz', dereference=False) as output:
        def include(info):
            parts = Path(info.name).parts
            if any(p in {'.git', 'node_modules', '__pycache__', '.runtime', '.state'} for p in parts):
                excluded.append(info.name)
                return None
            if parts[:2] == ('_bmad-output', 'helpers'):
                excluded.append(info.name)
                return None
            return info
        for relative in PATHS:
            source = root / relative
            if source.exists() or source.is_symlink():
                output.add(source, arcname=relative, filter=include)
    archive.chmod(0o600)
    manifest = []
    with tarfile.open(archive, 'r:gz') as saved:
        for entry in saved.getmembers():
            original = root / entry.name
            row = {'path': entry.name, 'kind': 'directory' if entry.isdir() else 'symlink' if entry.issym() else 'file'}
            if entry.isfile():
                with original.open('rb') as source:
                    expected = digest(source)
                with saved.extractfile(entry) as source:
                    actual = digest(source)
                if actual != expected:
                    raise ValueError(f'Backup verification failed: {entry.name}')
                row.update(sha256=actual, size=entry.size)
            elif entry.issym():
                if str(original.readlink()) != entry.linkname:
                    raise ValueError(f'Backup symlink verification failed: {entry.name}')
                row['target'] = entry.linkname
            elif not entry.isdir():
                raise ValueError(f'Unsupported backup entry: {entry.name}')
            manifest.append(row)
    result = {'project': str(root), 'archive': str(archive), 'verified': True,
              'entries': manifest, 'excluded': excluded,
              'note': 'No planning documents were migrated; helper worktrees and tool caches are excluded.'}
    (destination / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path, required=True)
    parser.add_argument('--destination', type=Path)
    args = parser.parse_args()
    root = args.project_root.resolve()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    destination = args.destination or root / '.skill-setup-backups' / stamp
    result = backup(root, destination)
    print(json.dumps({k: v if k != 'entries' else len(v) for k, v in result.items()}, indent=2))


if __name__ == '__main__':
    main()
