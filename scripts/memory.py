#!/usr/bin/env python3
"""Use the shared vault with a rebuildable project-local search index."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--project-root', type=Path, default=Path.cwd())
    args, command = parser.parse_known_args()
    if not command:
        parser.error('Pass an agent-memory command such as search, read, save, or reindex.')
    root = args.project_root.resolve()
    config = json.loads((root / '.skill-setup.local.json').read_text())
    env = {**os.environ, 'AGENT_MEMORY_VAULT': config['vault'],
           'AGENT_MEMORY_HOME': str(root / '_skills/.state/memory-index')}
    helper = Path(__file__).resolve().parents[1] / 'bin/agent-memory'
    argv = [sys.executable, str(helper)]
    if command[0] != 'reindex' and not (Path(env['AGENT_MEMORY_HOME']) / 'memory.db').exists():
        subprocess.run([*argv, 'reindex'], env=env, stdout=subprocess.DEVNULL, check=True)
    os.execvpe(sys.executable, [*argv, *command], env)


if __name__ == '__main__':
    main()
