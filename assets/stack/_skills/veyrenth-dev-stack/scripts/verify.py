import asyncio
from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

PATH = Path(__file__).with_name('stack.py')
spec = importlib.util.spec_from_file_location('veyrenth_stack', PATH)
stack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stack)


class StackTests(unittest.TestCase):
    def test_missing_language_rules_make_readiness_fail(self):
        original = Path.is_file
        def missing_language(path):
            return False if path == stack.ROOT / '_skills/language.md' else original(path)
        with patch.object(Path, 'is_file', missing_language), redirect_stdout(io.StringIO()):
            self.assertEqual(stack.doctor(), 1)

    def test_native_launch_keeps_subscription_login_and_activates_skill(self):
        self.assertEqual(stack.launch_command('codex'), ['codex', '$veyrenth-dev-stack'])
        self.assertEqual(stack.launch_command('claude'), ['claude', '/veyrenth-dev-stack'])
        self.assertEqual(stack.launch_command('codex', extra=['--help']), ['codex', '--help'])

    def test_gateway_requires_explicit_model_and_keeps_key_off_argv(self):
        with self.assertRaises(ValueError):
            stack.launch_command('codex', gateway=True)
        command = stack.launch_command('codex', gateway=True, model='chosen/model', extra=['-p', 'text'])
        self.assertIn('http://127.0.0.1:20128', command)
        self.assertIn('VEYRENTH_OMNIROUTE_KEY', command)
        self.assertEqual(command[-3:], ['--', '-p', 'text'])

    def test_gateway_secrets_are_private_stable_and_skip_package_defaults(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(stack, 'STATE', Path(folder)):
            environment = stack.gateway_environment()
            secret_file = Path(folder) / 'omniroute/.env'
            before = secret_file.read_bytes()
            self.assertNotIn(b'CHANGEME', before)
            self.assertEqual(secret_file.stat().st_mode & 0o777, 0o600)
            self.assertEqual(stack.gateway_environment(), environment)
            self.assertEqual(secret_file.read_bytes(), before)
            self.assertEqual(environment['OMNIROUTE_SERVER_HOST'], '127.0.0.1')
            self.assertEqual(environment['OMNIROUTE_CLI_SKIP_REPO_ENV'], '1')
            self.assertEqual(environment['CLI_ALLOW_CONFIG_WRITES'], 'false')

    def test_graph_build_cannot_accidentally_call_semantic_models(self):
        command = stack.graph_command('graph-build')
        self.assertIn('--code-only', command)
        self.assertIn('--no-cluster', command)
        self.assertIn('--no-dedup', command)
        self.assertNotIn('--dedup-llm', command)
        self.assertNotIn('--global', command)

    def test_both_hosts_load_the_same_shared_files(self):
        for name in stack.NAMES:
            for folder in ['.agents/skills', '.claude/skills']:
                link = stack.ROOT / folder / name
                self.assertTrue(link.is_symlink())
                self.assertEqual(link.resolve(), (stack.ROOT / '_skills' / name).resolve())

    def test_graph_contains_project_code_and_excludes_vendor_docs_and_secrets(self):
        graph = json.loads(stack.GRAPH.read_text())
        self.assertGreater(len(graph['nodes']), 0)
        sources = {node.get('source_file', '') for node in graph['nodes']}
        self.assertIn('tools/research/settlement_lab.py', sources)
        self.assertFalse(any(source.startswith(('_skills/_vendor/', '_skills/.runtime/', '_skills/.state/', '_docs/', 'deploy/secrets/')) for source in sources))
        self.assertEqual(graph.get('input_tokens', 0), 0)
        self.assertEqual(graph.get('output_tokens', 0), 0)


async def check_mcp():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    params = StdioServerParameters(command=sys.executable, args=[str(PATH), 'graph-serve'])
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            result = await session.list_tools()
            names = [tool.name for tool in result.tools]
            assert 'graph_stats' in names and 'query_graph' in names
            stats = await session.call_tool('graph_stats', {})
            assert not stats.model_dump(by_alias=True).get('isError', False)
            query = await session.call_tool('query_graph', {'question': 'SettlementLab', 'depth': 1, 'token_budget': 600})
            result = query.model_dump(by_alias=True)
            assert not result.get('isError', False)
            assert 'SettlementLab' in json.dumps(result)
            print(json.dumps({'mcp': 'handshake, tool discovery, graph_stats and project query passed', 'tools': names}))


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(StackTests)
    result = unittest.TextTestRunner().run(suite)
    if not result.wasSuccessful():
        sys.exit(1)
    asyncio.run(asyncio.wait_for(check_mcp(), timeout=30))
