import importlib.util
import json
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('setup_skill', REPO / 'scripts/setup.py')
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class SetupTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.project = self.base / 'project with spaces'
        self.vault = self.base / 'vault'
        self.runtime = self.base / 'runtime'
        for relative in ['graphify/bin/graphify', 'omniroute/node_modules/.bin/omniroute']:
            path = self.runtime / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()

    def config(self):
        return setup.config_for(self.project, self.vault)

    def install(self):
        return setup.apply(self.project, self.config(), self.runtime)

    def files(self):
        return {str(p.relative_to(self.base)): p.read_bytes() for p in self.base.rglob('*')
                if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts}

    def test_plan_writes_nothing(self):
        before = self.files()
        result = subprocess.run([sys.executable, str(REPO / 'scripts/setup.py'), '--project-root',
                                 str(self.project), '--vault', str(self.vault), '--plan'],
                                check=True, text=True, capture_output=True)
        self.assertFalse(json.loads(result.stdout)['conflicts'])
        self.assertEqual(before, self.files())

    def test_install_preserves_custom_rules_and_is_idempotent(self):
        self.project.mkdir()
        custom = 'Owner project rule: keep this exact text.\n'
        (self.project / 'AGENTS.md').write_text(custom)
        self.assertTrue(self.install()['installed'])
        self.assertTrue((self.project / 'AGENTS.md').read_text().startswith(custom))
        embedded = self.project / '_skills/skill-setup/assets/stack/_skills/veyrenth-dev-stack/scripts/install.py'
        self.assertTrue(embedded.is_file())
        note = self.vault / self.config()['knowledge'] / 'wiki/custom.md'
        note.write_text('A curated existing finding.\n')
        before = self.files()
        self.assertTrue(self.install()['installed'])
        self.assertEqual(before, self.files())

    def test_refresh_replaces_stale_owned_skills_after_saving_them(self):
        self.project.mkdir()
        self.assertTrue(self.install()['installed'])
        stale = self.project / '_skills/prd-workflow/SKILL.md'
        stale.write_text('stale copy\n')
        custom = self.project / '_skills/prd-workflow/notes.md'
        custom.write_text('project note\n')
        self.assertTrue(self.install()['installed'])
        self.assertEqual('stale copy\n', stale.read_text())
        self.assertTrue(setup.apply(self.project, self.config(), self.runtime, refresh=True)['installed'])
        self.assertEqual((REPO / 'skills/prd-workflow/SKILL.md').read_text(), stale.read_text())
        self.assertEqual('project note\n', custom.read_text())
        saved = list((self.project / '.skill-setup-backups').rglob('prd-workflow/SKILL.md'))
        self.assertEqual(['stale copy\n'], [p.read_text() for p in saved])
        self.assertTrue((self.project / '_skills/skill-setup/references/loops.md').is_file())

    def test_story_first_workflow_and_template_reach_all_assistants(self):
        self.project.mkdir()
        for name in ['AGENTS.md', 'CLAUDE.md', 'GEMINI.md']:
            (self.project / name).write_text('Keep this project rule.\n')
        self.install()
        template = Path('references/story-spec-template.md')
        for folder in setup.DISCOVERY:
            installed = self.project / folder / 'prd-workflow'
            self.assertEqual((REPO / 'skills/prd-workflow' / template).read_bytes(),
                             (installed / template).read_bytes())
        for name in ['AGENTS.md', 'CLAUDE.md', 'GEMINI.md']:
            text = (self.project / name).read_text()
            self.assertTrue(text.startswith('Keep this project rule.\n'))
            managed = text.split(setup.START, 1)[1].split(setup.END, 1)[0]
            self.assertLess(managed.index('complete and validate epics and detailed stories'),
                            managed.index('embed annotated wireframe images'))
            self.assertIn('conditional visibility', managed)
            self.assertIn('before implementing screens', managed)

    def test_conflict_stops_before_installation(self):
        path = self.project / '.agents/skills/graphify'
        path.mkdir(parents=True)
        (path / 'SKILL.md').write_text('Existing custom Graphify skill')
        before = self.files()
        with self.assertRaisesRegex(ValueError, 'merge'):
            self.install()
        self.assertEqual(before, self.files())

    def test_namespace_change_is_refused(self):
        self.install()
        with self.assertRaisesRegex(ValueError, 'namespace'):
            setup.config_for(self.project, self.vault, 'other-project')

    def test_existing_skills_client_install_can_bootstrap_project(self):
        installed = self.project / '.agents/skills/skill-setup'
        shutil.copytree(REPO, installed, ignore=lambda folder, names: [n for n in names
                        if n in {'__pycache__', '.git', '.agents', '.claude', '.gemini', '_bmad',
                                 '_bmad-output', '.skill-setup-backups', '.skill-setup-state'}
                        or n.endswith('.pyc') or (Path(folder) == REPO and n in
                            {'_skills', '.skill-setup.local.json', 'skills-lock.json'})])
        result = subprocess.run([sys.executable, str(installed / 'scripts/setup.py'), '--project-root',
                                 str(self.project), '--vault', str(self.vault), '--runtime-source',
                                 str(self.runtime), '--apply'], text=True, capture_output=True, check=True)
        self.assertTrue(json.loads(result.stdout)['installed'])
        self.assertEqual((self.project / '_skills/skill-setup').resolve(), installed)

    def test_source_checkout_can_bootstrap_itself(self):
        checkout = self.base / 'skill-setup-checkout'
        def ignore(folder, names):
            result = [n for n in names if n in {'__pycache__', '.git', '.agents', '.claude', '.gemini',
                       '_bmad', '_bmad-output', '.skill-setup-backups', '.skill-setup-state'} or n.endswith('.pyc')]
            if Path(folder) == REPO:
                result += [n for n in names if n in {'_skills', '.skill-setup.local.json', 'skills-lock.json'}]
            return result
        shutil.copytree(REPO, checkout, ignore=ignore)
        result = subprocess.run([sys.executable, str(checkout / 'scripts/setup.py'), '--project-root',
                                 str(checkout), '--vault', str(self.vault), '--runtime-source',
                                 str(self.runtime), '--apply'], text=True, capture_output=True, check=True)
        self.assertTrue(json.loads(result.stdout)['installed'])
        self.assertEqual((checkout / '_skills/skill-setup/scripts/memory.py').resolve(), checkout / 'scripts/memory.py')

    def test_shared_note_can_be_saved_and_found_from_another_project(self):
        self.install()
        helper = self.project / '_skills/skill-setup/scripts/memory.py'
        command = [sys.executable, str(helper), '--project-root', str(self.project)]
        subprocess.run([*command, 'save', '--title', 'Useful quokka finding', '--folder',
                        '08-Reusable-Solutions', '--project', self.config()['project_id'], '--generated'],
                       input='Verified quokka setup finding.', text=True, capture_output=True, check=True)
        other = self.base / 'another-project'
        config = setup.config_for(other, self.vault)
        setup.apply(other, config, self.runtime)
        result = subprocess.run([sys.executable, str(other / '_skills/skill-setup/scripts/memory.py'),
                                 '--project-root', str(other), 'search', 'quokka'],
                                text=True, capture_output=True, check=True)
        self.assertIn('Useful quokka finding', result.stdout)
        rejected = subprocess.run([*command, 'save', '--title', 'Refused secret', '--folder',
                                   '08-Reusable-Solutions', '--generated'],
                                  input='api_key=' + 'x' * 40, text=True, capture_output=True)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertFalse(any(self.vault.rglob('refused-secret.md')))


if __name__ == '__main__':
    unittest.main()
