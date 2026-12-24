"""T3 Code worktreeLayout.create for local, explicitly configured projects."""

import argparse
import fcntl
import json
import os
import subprocess as sp
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAP = HERE / "git-sap"
WORKTREES = Path.home() / ".t3/worktrees"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(path, *args, optional=False):
    result = sp.run(
        ["git", *args],
        cwd=path,
        text=True,
        stdout=sp.PIPE,
        stderr=sp.DEVNULL if optional else None,
        check=not optional,
    )
    return result.stdout.rstrip("\n") if not result.returncode else None


def resolve(repo, ref):
    return git(
        repo,
        "rev-parse",
        "--verify",
        "--quiet",
        "--end-of-options",
        ref + "^{commit}",
        optional=True,
    )


def start(repo, base, multi):
    if base and not (multi and base == "HEAD"):
        sha = resolve(repo, base)
        if sha:
            return sha
        if not base.startswith(("refs/", "origin/")):
            sha = resolve(repo, "refs/remotes/origin/" + base)
            if sha:
                return sha
        require(multi, "Unresolved T3 base: " + base)
    if multi:
        default = git(
            repo, "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD", optional=True
        )
        for ref in (default, "refs/heads/main", "refs/heads/master"):
            if ref and (sha := resolve(repo, ref)):
                return sha
    return resolve(repo, "HEAD")


def checkout(repo, dest, branch, base, multi):
    require(
        repo.resolve() == repo
        and (repo / ".git").is_dir()
        and git(repo, "rev-parse", "--show-toplevel") == str(repo),
        "Invalid source repository",
    )
    require(
        dest.resolve() == dest and not dest.is_symlink(), "Linked worktree destination"
    )
    if (dest / ".git").is_file():
        require(
            not (dest / ".git").is_symlink()
            and git(dest, "rev-parse", "--show-toplevel") == str(dest)
            and git(dest, "rev-parse", "--path-format=absolute", "--git-common-dir")
            == git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
            and git(dest, "symbolic-ref", "--quiet", "HEAD", optional=True)
            == "refs/heads/" + branch,
            "Existing checkout does not match this thread",
        )
        return
    require(
        not dest.exists() or (dest.is_dir() and not any(dest.iterdir())),
        "Destination occupied",
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    existing = resolve(repo, "refs/heads/" + branch)
    expected = existing or start(repo, base, multi)
    require(expected, "No commit available")
    if existing:
        sp.run(
            ["git", "worktree", "add", "--", str(dest), branch], cwd=repo, check=True
        )
    elif expected == resolve(repo, "HEAD") and os.access(SAP, os.X_OK):
        env = dict(
            os.environ, T3_SAP_EMPTY_ROOT=str(dest), SAP_NO_POOL="1", SAP_TRACE="1"
        )
        sp.run(
            [str(SAP), "new", "-b", branch, str(dest), "HEAD"],
            cwd=repo,
            env=env,
            check=True,
        )
    else:
        sp.run(
            ["git", "worktree", "add", "-b", branch, "--", str(dest), expected],
            cwd=repo,
            check=True,
        )
    require(
        resolve(dest, "HEAD") == expected
        and git(dest, "symbolic-ref", "HEAD") == "refs/heads/" + branch,
        "Checkout moved during creation, refusing to start the thread",
    )


def link_folder(source, target, known):
    # Mirror T3's non-repository layout. Never link an unselected repository.
    require(
        target.resolve() == target and not target.is_symlink(),
        "Linked parent directory",
    )
    target.mkdir(parents=True, exist_ok=True)
    for entry in source.iterdir():
        if entry.name == ".git" or entry in known or (entry / ".git").exists():
            continue
        dest = target / entry.name
        if any(entry in repo.parents for repo in known):
            require(not entry.is_symlink(), "Linked source parent")
            link_folder(entry, dest, known)
        elif not os.path.lexists(dest):
            dest.symlink_to(entry)


def create(projects, worktrees):
    project = Path(os.environ["T3_PROJECT_ROOT"])
    target = Path(os.environ["T3_WORKTREE_PROJECT_PATH"])
    root = Path(os.environ["T3_WORKTREE_ROOT"])
    branch = os.environ["T3_WORKTREE_BRANCH"]
    base = os.environ.get("T3_WORKTREE_BASE", "")
    selected = [
        Path(p) for p in os.environ.get("T3_WORKTREE_REPOSITORIES", "").split("\n") if p
    ]
    require(
        str(project) in projects and project.resolve() == project,
        "Project is not enabled",
    )
    require(
        root == target
        and root.is_dir()
        and root.resolve() == root
        and root.is_relative_to(worktrees)
        and len(root.relative_to(worktrees).parts) >= 2
        and not root.is_relative_to(project),
        "Expected a T3-reserved directory under the local worktree root",
    )
    require(
        branch
        and not branch.startswith("-")
        and git(project, "check-ref-format", "--branch", branch, optional=True)
        == branch,
        "Invalid thread branch",
    )
    known = [Path(p) for p in projects[str(project)]]
    require(
        all(
            p in known and p.is_relative_to(project) and p.resolve() == p
            for p in selected
        ),
        "Unrecognized repository selection",
    )
    if known:
        require(not (project / ".git").exists(), "Project layout changed")
        link_folder(project, target, known)
        for repo in selected:
            checkout(repo, target / repo.relative_to(project), branch, base, True)
    else:
        checkout(project, target, branch, base, False)


COMMAND = '"$HOME/.local/bin/t3-sap" create'
CONFIG = (json.dumps({"worktreeLayout": {"create": COMMAND}}, indent=2) + "\n").encode()
MARK = b"\n# Local T3 Sap integration\n/t3.json\n"


def write_state(state, projects):
    with tempfile.NamedTemporaryFile(dir=state.parent, delete=False, mode="w") as tmp:
        json.dump(projects, tmp, indent=2)
    os.replace(tmp.name, state)


def configure(state, root, children, enable):
    root = root.resolve(strict=True)
    key = str(root)
    config = root / "t3.json"
    require(not config.is_symlink(), "Refusing a linked t3.json")
    with (state.parent / "setup.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        projects = json.loads(state.read_text()) if state.exists() else {}
        owned = key in projects
        if config.exists():
            require(
                owned and config.is_file() and config.read_bytes() == CONFIG,
                "Existing or edited t3.json. No changes made.",
            )
        if enable:
            repos = [p.resolve(strict=True) for p in children]
            if repos:
                require(
                    not (root / ".git").exists(),
                    "Use a plain folder for a multi-repo project",
                )
                require(
                    all(r != root and r.is_relative_to(root) for r in repos),
                    "Repositories must be inside the project folder",
                )
                require(
                    all(
                        a == b or not a.is_relative_to(b) for a in repos for b in repos
                    ),
                    "Nested repositories are unsupported",
                )
            for repo in repos or [root]:
                require(
                    (repo / ".git").is_dir()
                    and not (repo / ".git").is_symlink()
                    and git(repo, "rev-parse", "--show-toplevel") == str(repo),
                    "Choose the root of a regular Git repository",
                )
            projects[key] = [str(r) for r in repos]
        else:
            require(owned, "This project is not enabled")
        exclude = root / ".git/info/exclude"
        if not projects[key]:
            require(
                exclude.resolve() == exclude and (root / ".git").is_dir(),
                "Unexpected Git metadata path",
            )
            require(
                not git(root, "ls-files", "--", "t3.json"),
                "Tracked t3.json. No changes made.",
            )
        if enable:
            if not repos:
                exclude.parent.mkdir(exist_ok=True)
                if not exclude.exists() or MARK not in exclude.read_bytes():
                    with exclude.open("ab") as out:
                        out.write(MARK)
            write_state(state, projects)
            if not config.exists():
                with config.open("xb") as out:
                    out.write(CONFIG)
        else:
            if config.exists():
                config.unlink()
            if not projects[key] and exclude.exists():
                old = exclude.read_bytes()
                if MARK in old:
                    exclude.write_bytes(old.replace(MARK, b"", 1))
            del projects[key]
            write_state(state, projects)


def main():
    os.umask(0o077)
    state = HERE / "projects.json"
    parser = argparse.ArgumentParser(
        description="Opt in a trusted T3 Code project to Sap."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("enable")
    add.add_argument("project", type=Path)
    add.add_argument(
        "--repo",
        action="append",
        type=Path,
        default=[],
        help="Child repository relative to a plain project folder. Repeat for each repository.",
    )
    commands.add_parser("disable").add_argument("project", type=Path)
    commands.add_parser("status")
    commands.add_parser("create", help="Called by T3 Code")
    args = parser.parse_args()
    if args.command in ("enable", "disable"):
        adding = args.command == "enable"
        children = [args.project / p for p in args.repo] if adding else []
        configure(state, args.project, children, adding)
        print(
            "Approve the create command in T3 Code under Settings → Projects → Worktree layout."
            if adding
            else "Removed the local Sap layout."
        )
    elif args.command == "status":
        print(state.read_text() if state.exists() else "{}")
    else:
        create(json.loads(state.read_text()), WORKTREES)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, sp.CalledProcessError) as error:
        sys.exit("t3-sap: " + str(error))
