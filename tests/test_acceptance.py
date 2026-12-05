import importlib.util
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, REPO / path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


latest = module('bmad_latest', 'scripts/bmad_latest.py')
ralph = module('ralph_codex', 'skills/ralph-loop/scripts/ralph-codex.py')


class AcceptanceTest(unittest.TestCase):
    def test_supervisor_repairs_then_accepts_and_honors_pause(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fake = root / 'fake-codex'
            fake.write_text('''#!/usr/bin/python3
import hashlib,json,pathlib,sys
args=sys.argv
output=pathlib.Path(args[args.index('--output-last-message')+1])
root=pathlib.Path(args[args.index('--cd')+1])
artifact=root/'result.txt'
if args[args.index('--sandbox')+1]=='workspace-write':
    count=root/'count.txt'
    n=int(count.read_text())+1 if count.exists() else 1
    count.write_text(str(n));artifact.write_text('revision '+str(n))
    result={'summary':'Updated result','blocker':''}
else:
    passed=(root/'count.txt').read_text()=='2'
    evidence=[{'path':str(artifact),'sha256':hashlib.sha256(artifact.read_bytes()).hexdigest()}] if passed else []
    result={'score':100 if passed else 0,'blocker':'','criteria':[{'id':'done','passed':passed,'details':'Inspected result','evidence':evidence}]}
output.write_text(json.dumps(result))
''')
            fake.chmod(0o755)
            task = root / 'task.md'
            task.write_text('Complete the isolated fixture result.')
            criteria = root / 'criteria.json'
            criteria.write_text(json.dumps([{'id': 'done', 'description': 'Verified fixture result'}]))
            run = root / 'run'
            argv = [sys.executable, str(REPO / 'skills/ralph-loop/scripts/ralph-codex.py'),
                    '--prompt-file', str(task), '--criteria-file', str(criteria), '--run-dir', str(run),
                    '--cwd', str(root), '--codex', str(fake), '--model', 'isolated-test-model',
                    '--max-iterations', '2', '--timeout', '10', '--off-file', str(root / 'OFF')]
            result = subprocess.run(argv, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            state = json.loads((run / 'state.json').read_text())
            self.assertEqual((state['status'], state['iteration']), ('complete', 2))
            self.assertEqual([h['status'] for h in state['history']], ['needs_work', 'complete'])
            self.assertIn('Evidence-gated completion loop', next((run / 'iterations').glob('*/worker-prompt.md')).read_text())
            (root / 'OFF').touch()
            paused = subprocess.run([*argv, '--run-dir', str(root / 'paused-run')], capture_output=True, text=True)
            self.assertEqual(paused.returncode, 3)
            self.assertEqual((root / 'count.txt').read_text(), '2')

    def test_stable_release_metadata_rejects_preview_and_wrong_package(self):
        self.assertEqual(latest.stable_release({'name': 'bmad-method', 'version': '7.2.0'}), '7.2.0')
        for data in [{'name': 'bmad-method', 'version': '7.3.0-next.1'},
                     {'name': 'other-package', 'version': '7.2.0'}, {}]:
            with self.assertRaises(ValueError):
                latest.stable_release(data)

    def test_acceptance_rejects_stale_evidence_missing_checks_and_inflated_score(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / 'actual-result.txt'
            evidence.write_text('Verified result')
            criteria = [{'id': 'required', 'description': 'A required actual check'}]
            report = {'score': 100, 'blocker': '', 'criteria': [
                {'id': 'required', 'passed': True, 'details': 'Inspected actual result',
                 'evidence': [{'path': str(evidence), 'sha256': ralph.digest(evidence)}]}]}
            self.assertTrue(ralph.validate_report(report, criteria, [root]))
            evidence.write_text('Changed after acceptance')
            with self.assertRaisesRegex(ValueError, 'changed evidence'):
                ralph.validate_report(report, criteria, [root])
            with self.assertRaisesRegex(ValueError, 'omitted'):
                ralph.validate_report({'score': 100, 'blocker': '', 'criteria': []}, criteria, [root])
            report['criteria'][0].update(passed=False, evidence=[])
            with self.assertRaisesRegex(ValueError, 'Score'):
                ralph.validate_report(report, criteria, [root])
            report['score'] = 0
            self.assertFalse(ralph.validate_report(report, criteria, [root]))
