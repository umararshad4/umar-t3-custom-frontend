import os
import subprocess as sp
import tempfile
import unittest
from pathlib import Path

import layout
from bench import allocation, environment


class LayoutTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.area = Path(folder.name).resolve()
        self.project = self.area / "path with spaces"
        self.project.mkdir()
        self.root = self.area / "worktrees"
        self.target = self.root / "project" / "thread"
        self.target.mkdir(parents=True)
        self.env = dict(
            environment(),
            T3_PROJECT_ROOT=str(self.project),
            T3_WORKTREE_ROOT=str(self.target),
            T3_WORKTREE_BRANCH="agent/example",
            T3_WORKTREE_BASE="main",
            T3_WORKTREE_PROJECT_PATH=str(self.target),
            T3_WORKTREE_REPOSITORIES="",
        )
        self.env["PATH"] = "/usr/bin:/bin"
        self.projects = {str(self.project): []}

    def git(self, cwd, *args):
        return sp.check_output(
            ["git", *args], cwd=cwd, env=self.env, stderr=sp.PIPE, text=True
        ).strip()

    def repo(self, path):
        path.mkdir(exist_ok=True, parents=True)
        self.git(path, "init", "-qb", "main")
        (path / "shared").write_bytes(b"abc" * 100000)
        (path / "file").write_text("original")
        self.git(path, "add", ".")
        self.git(path, "commit", "-qm", "seed")
        return path

    def launch(self):
        from unittest import mock

        with mock.patch.dict(os.environ, self.env, clear=True):
            layout.create(self.projects, self.root)

    def test_clean_copy_and_reopen(self):
        repo = self.repo(self.project)
        (repo / "file").write_text("unsaved")
        (repo / "private").write_text("untracked")
        self.launch()
        self.assertEqual(
            self.git(self.target, "branch", "--show-current"), "agent/example"
        )
        self.assertEqual((self.target / "file").read_text(), "original")
        self.assertFalse((self.target / "private").exists())
        clone = allocation(self.target / "shared")[1]
        self.assertTrue(clone)
        self.assertEqual(clone, allocation(repo / "shared")[1])
        self.assertFalse((self.target / "shared").samefile(repo / "shared"))
        self.launch()
        self.git(repo, "worktree", "remove", str(self.target))
        self.target.mkdir()
        self.launch()
        self.assertEqual(
            self.git(self.target, "branch", "--show-current"), "agent/example"
        )
        self.assertEqual(self.git(self.target, "status", "--porcelain"), "")

    def test_other_revision(self):
        repo = self.repo(self.project)
        self.git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
        (repo / "file").write_text("new")
        self.git(repo, "commit", "-qam", "ahead")
        self.env["T3_WORKTREE_BASE"] = "origin/main"
        self.launch()
        self.assertEqual(
            self.git(self.target, "rev-parse", "HEAD"),
            self.git(repo, "rev-parse", "origin/main"),
        )

    def test_invalid_base(self):
        repo = self.repo(self.project)
        self.env["T3_WORKTREE_BASE"] = "missing"
        with self.assertRaises(ValueError):
            self.launch()
        self.assertEqual(self.git(repo, "branch", "--list", "agent/example"), "")

    def test_refuse_overwrite(self):
        self.repo(self.project)
        (self.target / "keep").write_text("mine")
        with self.assertRaises(ValueError):
            self.launch()
        self.assertEqual((self.target / "keep").read_text(), "mine")

    def test_no_escape(self):
        self.repo(self.project)
        self.target.rmdir()
        outside = self.area / "outside"
        outside.mkdir()
        self.target.symlink_to(outside)
        with self.assertRaises(ValueError):
            self.launch()
        self.assertEqual(list(outside.iterdir()), [])

    def test_multiple(self):
        api = self.repo(self.project / "folder" / "api")
        ui = self.repo(self.project / "web")
        self.projects[str(self.project)] = [str(api), str(ui)]
        (self.project / "readme").write_text("hello")
        self.env["T3_WORKTREE_REPOSITORIES"] = str(api)
        self.launch()
        self.assertTrue((self.target / "readme").is_symlink())
        self.assertFalse((self.target / "web").exists())
        self.assertEqual(
            self.git(self.target / "folder/api", "branch", "--show-current"),
            "agent/example",
        )

    def test_git_fallback(self):
        repo = self.repo(self.project)
        hook = repo / ".git/hooks/post-checkout"
        hook.write_text("#!/bin/sh\ntouch hook-ran\n")
        hook.chmod(0o700)
        self.launch()
        self.assertTrue((self.target / "hook-ran").exists())
