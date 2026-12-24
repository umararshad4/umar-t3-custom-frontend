# Umar’s custom frontend

An unofficial desktop frontend for [T3 Code](https://t3.codes), built on [Refurnish](https://github.com/maria-rcks/refurnish). This independent project is not affiliated with or endorsed by T3 Tools, Inc. or the Refurnish maintainers.

The **Fluid Motion** theme adds three sidebar indicators and animates prompts as they leave the composer. A small prompt bubble travels up, expands, and settles into place. Only locally sent prompts animate, including queued prompts. Opening an existing conversation leaves its history still.

| Indicator | When it appears |
| --- | --- |
| Sunset Bloom | A thread is working |
| Radar | A thread is waiting or connecting |
| Mint Check | A finished thread has an unread result |

The waiting pill uses the selected sidebar row, so a standalone pop-out can still show its usual spinner. The animations respect the system’s reduced motion setting.

## Build and install

Use Git, Bash, [Vite+](https://viteplus.dev/guide/), and a T3 Code desktop build with **View → Use Custom Frontend…**. The pinned workspace specifies Node 26.14.0. This setup was tested on macOS with Nightly.

> [!WARNING]
> Custom frontends run with your desktop app’s permissions. Review the build script, pinned source, and changes before trusting a build.

```sh
git clone https://github.com/umararshad4/umar-t3-custom-frontend.git
cd umar-t3-custom-frontend
./build.sh
```

1. In T3 Code, choose **View → Use Custom Frontend…** and select the `dist` folder printed by the build.
2. In **Settings → Appearance → Create theme**, import [fluid-motion.json](theme/fluid-motion.json), save it, and select **Fluid Motion**. This step supplies the animations and icons.
3. For the same panel timing, set **Panel animations** to **150 ms**.

To switch back, choose **View → Restore Bundled Frontend** and select your previous theme in **Settings → Appearance**.

## Optional Sap worktrees

On Apple silicon Macs, open **Settings → Worktrees → Set up Sap** to get started. [Install the helper](sap/README.md) on the Mac hosting the project, enable each trusted repository, and approve its create command in T3. Eligible worktrees share unchanged files on APFS. Other users keep the standard worktree flow.

## How it works

[build.sh](build.sh) fetches [Refurnish at 121103fd](https://github.com/maria-rcks/refurnish/tree/121103fdb09f1065995f0f7fc9e53e7369c20656) into a temporary directory. It applies [the chat and settings changes](src/chat.patch), copies in [the prompt animation helper](src/promptEntrance.ts), installs dependencies using the upstream lockfile, and builds the web client. The desktop app, server, and conversations stay separate.

The helper tracks a sent message by ID and measures the composer when the new bubble enters the viewport. The [theme CSS](theme/fluid-motion.css) controls the timing, motion, and inline SVG icons.

## Customize and update

- **Theme edits** — Edit `theme/fluid-motion.css`, run `node theme/sync.mjs`, and import the updated JSON. Run `node theme/sync.mjs --check` to verify the two files agree.
- **Frontend edits** — Edit the files in `src/` and run `./build.sh` again. Keep the selected `dist` folder in place.
- **Updates** — Run `git pull --ff-only` and rebuild to pick up this repository’s changes. Desktop updates and Refurnish releases do not automatically replace the pinned source. To adopt a newer Refurnish version, change the revision in `build.sh` and verify that the patch still applies and the theme selectors still match.

## Credits

Based on [Refurnish](https://github.com/maria-rcks/refurnish) by maria-rcks and [T3 Code](https://github.com/pingdotgg/t3code) by T3 Tools, Inc. Source code is distributed under the [MIT license](LICENSE). See the upstream [trademark policy](https://github.com/maria-rcks/refurnish/blob/121103fdb09f1065995f0f7fc9e53e7369c20656/TRADEMARK.md) and [third-party notices](https://github.com/maria-rcks/refurnish/blob/121103fdb09f1065995f0f7fc9e53e7369c20656/THIRD-PARTY.md).
