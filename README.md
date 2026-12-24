<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: no-preference)" srcset="assets/fluid-motion.svg#motion">
    <img src="assets/fluid-motion.svg" width="100%" alt="Fluid Motion by Umar, a custom frontend for T3 Code">
  </picture>
</p>

<p align="center">
  <a href="#install"><b>Install</b></a> &nbsp; · &nbsp;
  <a href="theme/fluid-motion.json">Theme</a> &nbsp; · &nbsp;
  <a href="sap/README.md">Sap worktrees</a>
</p>

**Know which thread to open next.** A bloom turns while your agent works. A radar sweeps while it waits. A mint check marks a reply you haven't read.

Press **Enter** and your prompt lifts from the composer, unfolds, and settles into place. It makes that trip just once. Reopen the thread and your history stays still.

## Install

Use [T3 Code Nightly](https://t3.codes/download), [Vite+](https://viteplus.dev/guide/), Node 26.14.0, Git, and Bash. Tested on macOS.

> Custom frontends run with your permissions. Review [the build script](build.sh), [Refurnish](https://github.com/maria-rcks/refurnish/tree/121103fdb09f1065995f0f7fc9e53e7369c20656), and [the changes](src/) first.

```sh
git clone https://github.com/umararshad4/umar-t3-custom-frontend.git
cd umar-t3-custom-frontend
./build.sh
```

1. In T3 Code, choose **View → Use Custom Frontend…** and select the `dist` folder.
2. In **Settings → Appearance → Create theme**, import [fluid-motion.json](theme/fluid-motion.json). Save and select **Fluid Motion**.
3. For a quick glide, set **Panel animations** to **150 ms**. Fluid Motion respects **Reduce Motion**.

<details>
<summary><strong>Update, customize, or switch back</strong></summary>

- **Update** with `git pull --ff-only && ./build.sh`. Reimport the theme if it changed. T3 desktop updates leave the pinned Refurnish version in place.
- **Tune the motion** in [the CSS](theme/fluid-motion.css). Run `node theme/sync.mjs` and reimport the JSON.
- **Save disk space** on Apple silicon with [Sap worktrees](sap/README.md). Open **Settings → Worktrees → Set up Sap**.
- **Switch back** with **View → Restore Bundled Frontend**, then select your previous theme.

</details>

---

An unofficial frontend by [Umar](https://github.com/umararshad4), built on [Refurnish](https://github.com/maria-rcks/refurnish) for [T3 Code](https://github.com/pingdotgg/t3code). Independent of T3 Tools and the Refurnish maintainers.

[MIT license](LICENSE) · [Trademarks](https://github.com/maria-rcks/refurnish/blob/121103fdb09f1065995f0f7fc9e53e7369c20656/TRADEMARK.md) · [Third-party notices](https://github.com/maria-rcks/refurnish/blob/121103fdb09f1065995f0f7fc9e53e7369c20656/THIRD-PARTY.md)
