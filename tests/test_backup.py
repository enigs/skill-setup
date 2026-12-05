import importlib.util
from pathlib import Path
import tarfile
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('backup', Path(__file__).resolve().parents[1] / 'scripts/backup.py')
backup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backup)


class BackupTest(unittest.TestCase):
    def test_verified_archive_preserves_documents_and_links(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / 'project'
            (root / '_bmad').mkdir(parents=True)
            config = root / '_bmad/config.toml'
            config.write_bytes(b'[core]\r\nproject_name = "test"\r\n')
            (root / '_bmad/custom-link').symlink_to('config.toml')
            worktree = root / '_bmad-output/helpers/temporary-worktree'
            worktree.mkdir(parents=True)
            (worktree / 'code.py').write_text('never back up helper repositories')
            document = root / '_bmad-output/approved-plan.md'
            document.write_text('Approved original plan')
            result = backup.backup(root, base / 'backup')
            self.assertTrue(result['verified'])
            with tarfile.open(result['archive']) as archive:
                self.assertEqual(archive.extractfile('_bmad/config.toml').read(), config.read_bytes())
                self.assertEqual(archive.extractfile('_bmad-output/approved-plan.md').read(), document.read_bytes())
                self.assertEqual(archive.getmember('_bmad/custom-link').linkname, 'config.toml')
                self.assertFalse(any('temporary-worktree' in p for p in archive.getnames()))
            self.assertEqual(result['excluded'], ['_bmad-output/helpers'])
