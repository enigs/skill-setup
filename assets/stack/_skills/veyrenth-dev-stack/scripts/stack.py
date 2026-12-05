import argparse
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
RUNTIME = ROOT / '_skills/.runtime'
STATE = ROOT / '_skills/.state'
GRAPH = STATE / 'project/graphify-out/graph.json'
GRAPHIFY = RUNTIME / 'graphify/bin/graphify'
OMNIROUTE = RUNTIME / 'omniroute/node_modules/.bin/omniroute'
NAMES = ['language', 'veyrenth-dev-stack', 'ponytail', 'caveman', 'graphify', 'omniroute']


def graph_environment():
    return {**os.environ, 'GRAPHIFY_OUT': 'graphify-out', 'PYTHONHASHSEED': '0'}


def gateway_environment():
    data = STATE / 'omniroute'
    data.mkdir(parents=True, exist_ok=True, mode=0o700)
    env_file = data / '.env'
    if not env_file.exists():
        values = {'JWT_SECRET': secrets.token_hex(48), 'API_KEY_SECRET': secrets.token_hex(32),
                  'INITIAL_PASSWORD': '', 'REQUIRE_API_KEY': 'true'}
        try:
            with open(env_file, 'x', opener=lambda p, flags: os.open(p, flags, 0o600)) as file:
                file.write(''.join(f'{key}={value}\n' for key, value in values.items()))
        except FileExistsError:
            pass
    return {**os.environ, 'DATA_DIR': str(data), 'OMNIROUTE_DATA_DIR': str(data),
            'OMNIROUTE_SERVER_HOST': '127.0.0.1', 'APP_BIND_HOST': '127.0.0.1',
            'OMNIROUTE_NO_UPDATE_NOTIFIER': '1', 'NO_UPDATE_NOTIFIER': '1',
            'OMNIROUTE_CLI_SKIP_REPO_ENV': '1',
            'NEXT_TELEMETRY_DISABLED': '1', 'CLI_ALLOW_CONFIG_WRITES': 'false',
            'OMNIROUTE_AUTO_SYNC_CODEX_PROFILES': 'false',
            'OMNIROUTE_AUTO_SYNC_CLAUDE_PROFILES': 'false'}


def graph_command(action, question=None):
    if action == 'graph-build':
        return [str(GRAPHIFY), 'extract', str(ROOT), '--code-only', '--no-cluster',
                '--no-dedup', '--max-workers', '2', '--out', str(STATE / 'project')]
    if action == 'graph-query':
        return [str(GRAPHIFY), 'query', question, '--graph', str(GRAPH), '--budget', '1500']
    return [str(RUNTIME / 'graphify/bin/python'), '-m', 'graphify.serve', str(GRAPH)]


def launch_command(assistant, gateway=False, model=None, extra=()):
    if gateway:
        if not model or not model.strip():
            raise ValueError('Select an explicit gateway model ID with --model.')
        return [str(OMNIROUTE), 'run', assistant, '--remote', 'http://127.0.0.1:20128',
                '--api-key-env', 'VEYRENTH_OMNIROUTE_KEY', '--model', model, '--', *extra]
    prompt = '$veyrenth-dev-stack' if assistant == 'codex' else '/veyrenth-dev-stack'
    return [assistant, *extra] if extra else [assistant, prompt]


def doctor():
    discovery = {}
    for host, folder in [('codex', '.agents/skills'), ('claude', '.claude/skills')]:
        discovery[host] = {name: (ROOT / folder / name / 'SKILL.md').is_file() for name in NAMES}
    result = {'project': str(ROOT), 'tools': {'codex': shutil.which('codex'),
              'claude': shutil.which('claude'), 'node': shutil.which('node'),
              'graphify': GRAPHIFY.is_file(), 'omniroute': OMNIROUTE.is_file()},
              'skills': discovery, 'graph': {'path': str(GRAPH), 'exists': GRAPH.is_file(),
              'scope': 'local code AST; research prose and media excluded'},
              'connection': 'native subscription sign-ins by default',
              'language_rules': {'path': str(ROOT / '_skills/language.md'), 'exists': (ROOT / '_skills/language.md').is_file(), 'activation': 'always-on project instructions, before every response'},
              'gateway_provider': 'requires owner-selected provider/model and authentication; not verified'}
    if GRAPH.is_file():
        graph = json.loads(GRAPH.read_text())
        result['graph'].update(nodes=len(graph.get('nodes', [])), edges=len(graph.get('links', graph.get('edges', []))))
    print(json.dumps(result, indent=2))
    return 0 if result['language_rules']['exists'] and all(result['tools'].values()) and all(all(v.values()) for v in discovery.values()) else 1


def main():
    parser = argparse.ArgumentParser(description='Veyrenth shared AI tooling')
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('doctor')
    commands.add_parser('graph-build')
    query = commands.add_parser('graph-query')
    query.add_argument('question')
    commands.add_parser('graph-serve')
    gateway = commands.add_parser('gateway')
    gateway.add_argument('--daemon', action='store_true')
    launch = commands.add_parser('launch')
    launch.add_argument('assistant', choices=['codex', 'claude'])
    launch.add_argument('--gateway', action='store_true')
    launch.add_argument('--model')
    launch.add_argument('--dry-run', action='store_true')
    argv = sys.argv[1:]
    divider = argv.index('--') if '--' in argv else len(argv)
    args = parser.parse_args(argv[:divider])
    extra = argv[divider + 1:]
    os.chdir(ROOT)
    if args.action == 'doctor':
        return doctor()
    if args.action.startswith('graph-'):
        if not GRAPHIFY.is_file():
            parser.error('Graphify is not installed in the project environment.')
        if args.action != 'graph-build' and not GRAPH.is_file():
            parser.error('Build the local code graph with graph-build first.')
        return subprocess.call(graph_command(args.action, getattr(args, 'question', None)), env=graph_environment())
    if args.action == 'gateway':
        if not OMNIROUTE.is_file():
            parser.error('OmniRoute is not installed in the project environment.')
        try:
            with socket.socket() as probe:
                probe.bind(('127.0.0.1', 20128))
        except OSError:
            parser.error('Cannot bind 127.0.0.1:20128. Check the existing listener or host permissions.')
        cmd = [str(OMNIROUTE), 'serve', '--port', '20128', '--no-open']
        if args.daemon:
            cmd.append('--daemon')
        return subprocess.call(cmd, env=gateway_environment())
    try:
        cmd = launch_command(args.assistant, args.gateway, args.model, extra)
    except ValueError as exc:
        parser.error(str(exc))
    if args.dry_run:
        print(json.dumps({'argv': cmd, 'native_subscription_connection': not args.gateway,
                          'gateway_auth_env': 'VEYRENTH_OMNIROUTE_KEY' if args.gateway else None}, indent=2))
        return 0
    if args.gateway and not os.environ.get('VEYRENTH_OMNIROUTE_KEY'):
        parser.error('Set VEYRENTH_OMNIROUTE_KEY locally after gateway onboarding. Do not paste it into chat.')
    if not shutil.which(args.assistant):
        parser.error(f'{args.assistant} is not available on PATH.')
    os.execvpe(cmd[0], cmd, gateway_environment() if args.gateway else os.environ.copy())


if __name__ == '__main__':
    sys.exit(main())
