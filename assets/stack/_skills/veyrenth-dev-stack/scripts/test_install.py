import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('project_setup', Path(__file__).with_name('install.py'))
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'project'
        self.calls = []

    def fake_run(self, args, **kwargs):
        self.calls.append(args)
        if args[:2] == ['uv', 'venv']:
            target = Path(args[-1]) / 'bin/python'
        elif args[:3] == ['uv', 'pip', 'install']:
            target = Path(args[args.index('--python') + 1]).with_name('graphify')
        elif args[:2] == ['npm', 'install']:
            target = Path(args[args.index('--prefix') + 1]) / 'node_modules/.bin/omniroute'
        else:
            raise AssertionError('Unexpected command: ' + repr(args))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text('synthetic executable fixture\n')

    def test_fresh_project_installs_shared_skills_and_only_pinned_local_runtimes(self):
        result = setup.install(self.root, run=self.fake_run)
        self.assertTrue(result['installed'])
        self.assertEqual(len(self.calls), 3)
        self.assertIn('omniroute@3.8.51', self.calls[-1])
        self.assertFalse(any('serve' in cmd or 'auth' in cmd or 'login' in cmd for cmd in self.calls))
        self.assertEqual((self.root / '_skills/language.md').read_bytes(), (setup.SOURCE / '_skills/language.md').read_bytes())

    def test_second_run_preserves_custom_language_skills_and_existing_instructions(self):
        setup.install(self.root, run=self.fake_run)
        language = self.root / '_skills/language.md'
        language.write_text('Owner-customized language policy\n')
        skill = self.root / '_skills/ponytail/SKILL.md'
        skill.write_text('Owner-customized implementation policy\n')
        policy = self.root / 'AGENTS.md'
        policy.write_text(policy.read_text() + '\nExisting project rule.\n')
        self.calls.clear()
        self.assertTrue(setup.install(self.root, run=self.fake_run)['installed'])
        self.assertFalse(self.calls)
        self.assertEqual(language.read_text(), 'Owner-customized language policy\n')
        self.assertEqual(skill.read_text(), 'Owner-customized implementation policy\n')
        self.assertEqual(policy.read_text().count(setup.MARKER), 1)
        self.assertIn('Existing project rule.', policy.read_text())

    def test_missing_discovery_link_is_repaired_without_reinstalling_runtime(self):
        setup.install(self.root, run=self.fake_run)
        missing = self.root / '.agents/skills/caveman'
        missing.unlink()
        self.calls.clear()
        self.assertTrue(setup.install(self.root, run=self.fake_run)['installed'])
        self.assertTrue(missing.is_symlink())
        self.assertFalse(self.calls)

    def test_existing_foreign_skill_entry_is_not_overwritten(self):
        existing = self.root / '.claude/skills/ponytail'
        existing.mkdir(parents=True)
        custom = existing / 'SKILL.md'
        custom.write_text('Existing skill owned by user.\n')
        with self.assertRaises(RuntimeError):
            setup.install(self.root, run=self.fake_run)
        self.assertEqual(custom.read_text(), 'Existing skill owned by user.\n')
        self.assertFalse(self.calls)

    def test_read_only_check_does_not_create_project_files(self):
        self.assertFalse(setup.status(self.root)['installed'])
        self.assertFalse(self.root.exists())

    def test_failed_runtime_install_is_not_reported_as_ready_and_can_resume(self):
        def failed(args, **kwargs):
            if args[:3] == ['uv', 'pip', 'install']:
                raise subprocess.CalledProcessError(1, args)
            self.fake_run(args, **kwargs)
        with self.assertRaises(subprocess.CalledProcessError):
            setup.install(self.root, run=failed)
        self.assertFalse(setup.status(self.root)['installed'])
        self.calls.clear()
        self.assertTrue(setup.install(self.root, run=self.fake_run)['installed'])
        self.assertFalse(any(cmd[:2] == ['uv', 'venv'] for cmd in self.calls))

    def test_home_and_filesystem_root_are_rejected(self):
        for path in [Path.home(), Path('/')]:
            with self.assertRaises(RuntimeError):
                setup.install(path, run=self.fake_run)


if __name__ == '__main__':
    unittest.main()
