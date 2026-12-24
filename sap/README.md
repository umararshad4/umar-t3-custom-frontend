# Sap worktrees for T3 Code

[Sap](https://github.com/rtzll/sap) is an experimental Git extension for Apple silicon Macs. It can create a linked worktree whose unchanged files share APFS storage with the original checkout. Editing a shared file writes the changed blocks separately. A worktree starts from committed content, even when the source has local edits.

This optional helper runs on the Mac hosting your project. **Installing the frontend alone leaves your worktree settings unchanged.** The frontend's **Settings → Worktrees → Set up Sap** section points here.

## Before you install

- Use a trusted local repository on macOS 15 or later, on the same APFS volume as the default T3 worktree location, `~/.t3/worktrees`.
- Install Git, Xcode Command Line Tools, Python 3.11 or later, and [Blood 0.0.22](https://github.com/anomalyco/blood/releases/tag/v0.0.22). Run `blood --version` to confirm the compiler.
- Review [the installer](install.sh), [the adapter](layout.py), and [the patch](t3.patch). The helper runs with your account’s permissions. It requires T3 Code's custom worktree layout feature.

## Install once

From the root of a local clone of [this frontend](https://github.com/umararshad4/umar-t3-custom-frontend), run

```sh
./sap/install.sh
```

This builds [Sap at dab6719](https://github.com/rtzll/sap/tree/dab6719ee2660440ba595b019be737c54fed593c), tests it in temporary repositories, and installs a private binary in `~/.local/share/umar-t3-sap` and a launcher at `~/.local/bin/t3-sap`. It won't replace a previous installation. It does not change your system Git, register hooks, or enable prewarming.

## Enable a project

In the top-level Git checkout you want T3 Code to use, run

```sh
"$HOME/.local/bin/t3-sap" enable .
```

For a plain project folder containing repositories, run this from the parent instead. List each child repository that T3 can select, using its relative path.

```sh
"$HOME/.local/bin/t3-sap" enable . --repo services/api --repo web
```

The helper writes a local `t3.json`, adds a local Git exclude rule for single repositories, and records your selected paths on this machine. It refuses to overwrite an existing `t3.json`. Projects with other custom layouts, submodules requiring setup, or external sibling repositories should keep their existing setup. Files outside repositories in a plain project folder are shared through links. Changes to those files affect the original folder.

In **Settings → Projects**, select your project and open **Worktree layout**. Review and approve the create command only if it matches the following.

```sh
"$HOME/.local/bin/t3-sap" create
```

T3 requires approval per project. Until approved, the custom command can block worktree creation by agents and scheduled tasks. Start a **New worktree** thread to use it. T3 still owns worktree removal.

## Check what happens

New branches at the checked-out commit can use APFS sharing. A checkout from another commit, a reopened branch, or a checkout requiring filters or hooks can use ordinary Git. Dependencies and build outputs created later still use space.

**Choose the base explicitly when local and remote branches differ.** T3 passes the base name to a custom layout, but does not pass the separate start-from-remote preference. The helper resolves a plain branch name locally first. Fetch and choose `origin/main` or another explicit remote-tracking ref when needed. The helper does not fetch.

The [local patch](t3.patch) matches the Blood compiler and test dependency versions and lets Sap use the empty folder T3 reserves. Upstream Sap normally falls back to Git for a pre-existing directory. The adapter checks the target, branch, and resulting commit, and never retries a partially registered checkout.

## Undo

List enabled projects with `"$HOME/.local/bin/t3-sap" status`. Revoke the command in the project's **Worktree layout** settings, then run this at that project’s root.

```sh
"$HOME/.local/bin/t3-sap" disable .
```

The helper removes its matching configuration and marked Git exclude entry. It refuses to delete an edited config. Existing worktrees stay in place. After disabling all projects, you can remove the launcher and the private installation directory listed above.

## Credits

Sap is by Christian Rotzoll. See the [Sap license](SAP-LICENSE), [upstream notices](THIRD_PARTY_NOTICES.txt), and [Blood 0.0.22 dependency notices](https://github.com/anomalyco/blood/blob/v0.0.22/THIRD-PARTY-NOTICES.md).
