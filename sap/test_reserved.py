import unittest

from bench import allocation
from test_sap import Worktrees as Base


class Reserved(unittest.TestCase):
    setUp = Base.setUp
    seed = Base.seed
    commit = Base.commit
    git = Base.git
    native = Base.native

    def test_reserved(self):
        dest = self.base / "reserved"
        dest.mkdir()
        self.env["T3_WORKTREE_ROOT"] = self.env["T3_SAP_EMPTY_ROOT"] = str(dest)
        self.native("-b", "t3/branch", str(dest), "HEAD")
        self.assertTrue(allocation(dest / "keep")[1])
        self.assertEqual(
            allocation(dest / "keep")[1], allocation(self.repo / "keep")[1]
        )
        self.assertFalse(self.git("status", "--porcelain", cwd=dest).stdout)

    def test_unrelated_empty_still_delegates(self):
        dest = self.base / "other"
        dest.mkdir()
        self.env["T3_WORKTREE_ROOT"] = str(dest)
        self.env["T3_SAP_EMPTY_ROOT"] = str(dest) + "2"
        self.assertIn(
            b"git worktree add",
            self.git("sap", "new", "-b", "feature", str(dest), "HEAD").stderr,
        )
