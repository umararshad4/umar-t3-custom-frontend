"""All fixtures use temporary project roots and a temporary installation."""

import subprocess
import tempfile
import unittest
from pathlib import Path

import layout


class SetupTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name).resolve()
        self.repo = folder / "example project"
        self.state = folder / "projects.json"
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.config = self.repo / "t3.json"
        self.exclude = self.repo / ".git/info/exclude"

    def test_enable_repeat_disable(self):
        old = self.exclude.read_bytes()
        layout.configure(self.state, self.repo, [], True)
        self.assertIn("t3-sap", self.config.read_text())
        self.assertEqual(
            subprocess.check_output(["git", "-C", self.repo, "status", "--porcelain"]),
            b"",
        )
        layout.configure(self.state, self.repo, [], True)
        layout.configure(self.state, self.repo, [], False)
        self.assertFalse(self.config.exists())
        self.assertEqual(old, self.exclude.read_bytes())

    def test_preserves_existing_config(self):
        self.config.write_text('{"scripts":[]}')
        with self.assertRaises(ValueError):
            layout.configure(self.state, self.repo, [], True)
        self.assertEqual(self.config.read_text(), '{"scripts":[]}')

    def test_preserves_changed_config(self):
        layout.configure(self.state, self.repo, [], True)
        self.config.write_text('{"scripts":[]}')
        with self.assertRaises(ValueError):
            layout.configure(self.state, self.repo, [], False)
        self.assertTrue(self.config.exists())

    def test_no_external_repo(self):
        with self.assertRaises(ValueError):
            layout.configure(
                self.state, self.repo.parent, [self.repo.parent.parent], True
            )
