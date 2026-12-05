# Trails in the Sky 1st Chapter on Android (Asia & Global Edition)

**Trails in the Sky 1st Chapter (Nintendo Switch) running natively on Android**, built from your own copy of the game with [nx2android](https://github.com/shirai91/nx2android). This repository supports **both Asian (`01001E9023920000`, v1.0.6.1) and Global (`01002C9022770000`, v1.0.7)** releases in a single self-contained project. The game's own program runs directly on the device's CPU (the Switch and Android devices share the same arm64 architecture); nx2android provides the Switch's system services and replays its graphics on Vulkan.

> [!NOTE]
> **Original Project & Upstream Reference**: This fork builds on **[G0zsilva/trails-in-the-sky-1st-android-port](https://github.com/G0zsilva/trails-in-the-sky-1st-android-port)** (powered by **[shirai91/nx2android](https://github.com/shirai91/nx2android)**). Feel free to visit the original repository first for the foundational port background, original Global-edition write-ups, and CLI workflow — then use this repository if you want **Asia & Global dual-region support**, a **one-click Desktop GUI + Zero-ADB `.tar` installer**, **1-pass shader translation**, **MIT AMD FSR 1**, and the **expanded 3-tab pause menu**.

| | |
|---|---|
| ![The bridge near Rolent](docs/images/bridge.jpg) | ![The road to Rolent](docs/images/road.jpg) |

*Test screenshots from the original repository author ([G0zsilva](https://github.com/G0zsilva/trails-in-the-sky-1st-android-port)), captured on an AYN Odin 3 at 1920x1080. The text is Brazilian Portuguese from an optional community translation used on that device; it is not part of this repository (see [translation/](translation/README.md)).*

> [!IMPORTANT]
> **No game files are included.** This repository holds no game program, RomFS data, shaders, art, keys, drivers, or prebuilt APKs (a built APK carries the game's icon, so it is built on your computer instead). You need your own legally dumped base game, update (`v393216`), and `prod.keys` from a Nintendo Switch you own. How to dump them is not covered here. Please do not ask for game files or keys.

---

## Status

Tested on **Snapdragon 8 Elite (Adreno 830)** devices with **Mesa Turnip v27.0.0-20261114-r4 (A8xx)** ([The412Banner/Banners-Turnip](https://github.com/The412Banner/Banners-Turnip/releases/tag/v27.0.0-20261114-r4)):

- **Samsung Galaxy S25 (`SM-S931N`, Asia `01001E9023920000` v1.0.6.1)**: Tested from the title screen through roughly 1 hour of early gameplay — covering Zero-ADB `.tar` installation, 6,600 / 6,600 single-pass shaders, the 3-tab pause menu + `Apply & Restart`, MIT AMD FSR 1 + top HUD bar, `Full` camera aspect ratio, 16x AF, and 29 cross-region US DLC unlockers.
- **AYN Odin 3 (Android 15, Global `01002C9022770000` v1.0.7)**: As reported in the original repository, ran at 60 fps at 1920x1080 docked (GPU ~13 ms a frame on a town street) across towns, interiors, roads, audio, saves, and 29 US DLCs.

**Not tested**: Mali or other non-Adreno GPUs, every chapter and movie end-to-end, and extended runs on the stock Qualcomm driver (only one street was run upstream on stock Qualcomm). Treat this port as experimental and expect issues on untested hardware.

**Samsung Galaxy (Good Lock Game Booster+)**: If you register this app in **Game Booster+**, set **GPU Settings → Multisample anti-aliasing (MSAA)** from `4x` (default) to **`0x`** to avoid a startup crash in Samsung's `libVkLayer_GPU_Control.so` Vulkan layer (see [docs/INSTALL.md](docs/INSTALL.md#when-something-goes-wrong)).

---

## What's New in This Fork

- **Dual-Region Support (Single Repo)**: Registers **Asia / CLE `01001E9023920000` (`v393216` / `1.0.6.1`)** alongside **Global / GungHo `01002C9022770000` (`v393216` / `1.0.7`)**.
- **True 1-Pass Shader Build (No Pass 2 Recapture)**: Fixes a GLSLC compute section offset bug in `shader_split.py`, translating **6,600 / 6,600 shaders (0 failures)** in a single PC pass without booting on-device to capture runtime shaders and rebuilding.
- **Zero-ADB Offline Installer (`.apk` + `.tar`) + Optional Direct ADB**:
  - **Default Offline Mode**: Builds `<App>.apk` (~14 MB) + `<App>-data.tar` (~8.7 GB with RomFS `zstd`). Copy both to your phone's `Download/` folder, install the APK, grant *All files access* once, and the app unpacks on a background thread (zero ANR), deletes the `.tar` to free storage, and launches the game.
  - **Direct ADB Mode**: Selectable in the desktop GUI (or via the preserved upstream Global-only `./setup.sh` script).
- **Cross-Platform Desktop GUI (`launch.bat` / `launch.sh`)**: Standard-library `tkinter` app (`porter_gui.py`) that auto-bootstraps `nx2android`, applies `patches/nx2android.patch` & `profiles/01001E9023920000/`, repairs missing Windows NuGet `nuget.org` sources, accepts **Turnip `.so` or `.zip`** files directly, filters **Game Language** to the detected ROM (`ko` / `zh-Hant` / `zh-Hans` for Asia; `en-US` / `fr` / `de` / `es` for Global), automatically bundles built-in runtime visual mods (`--runtime-mods-dir`), and provides build options:
  - `Compress RomFS with zstd (~8.7 GB instead of 14.3 GB)`
  - `Multithread Vulkan Replay (with PR #568 thermal fix)`
  - `Allow cross-region DLC (experimental — e.g., US DLC on Asia ROM)`
- **3-Tab In-Game Pause Menu (`Gamepad` | `Game` | `Mods`) + `Apply & Restart`**: Adds live MIT AMD FSR 1 upscaling (`Off` / `RCAS` / `FSR 1`), MangoHud-style top HUD bar, live `30 / 60 fps` ceiling, `0.7x–2x` detail distance, dynamic `16:9` / `Full` camera aspect ratio, 16x AF (default ON), and 5 toggleable runtime visual mods (all default OFF).
- **RomFS `zstd` Compression**: Shrinks on-device storage from **14.3 GB → ~8.7 GB** (~39% smaller).
- **Upstream Backports**:
  - **PR `#568`**: 128-byte cache-line separation + 50 us spin/sleep in `gfx_vk_dq.c` (major CPU/thermal reduction with multithread Vulkan replay).
  - **PR `#255`**: True `IMMERSIVE_STICKY` fullscreen hiding both status and navigation bars.
  - **Commit `#674`**: Explicit UTF-8 stage log I/O for Korean/Chinese Windows locales.

---

## What you need

- A computer running **Windows, macOS, or Linux** with **Python 3.11+**, **git**, and about **25 GB of free disk space**.
- An **arm64 Android device** with about **9 GB free** (with RomFS `zstd` compression, default) or **14 GB free** (uncompressed).
- Your own game files placed in [`put-game-files-here/`](put-game-files-here/README.txt):
  - **Asia (CLE)**: base game `01001E9023920000` (v0) + update `1.0.6.1` `01001E9023920800` (`v393216`) + `prod.keys`
  - **Global (GungHo)**: base game `01002C9022770000` (v0) + update `1.0.7` `01002C9022770800` (`v393216`) + `prod.keys`
  - Optional: DLC `.nsp` / `.nsz` files
- For Snapdragon / Adreno devices: the **latest Mesa Turnip Vulkan driver** (`.so` or `.zip`) for your Adreno GPU family — place it in [`drivers/`](drivers/README.md) (for example, tested on Snapdragon 8 Elite / Adreno 830 with [Mesa Turnip v27.0.0-20261114-r4 (A8xx)](https://github.com/The412Banner/Banners-Turnip/releases/tag/v27.0.0-20261114-r4)).

---

## Install

### Folder layout at a glance

```text
[1. Before building — files YOU place on your PC]
trails-in-the-sky-1st-android-port-asia/
├── launch.bat / launch.sh         <-- Start the desktop GUI
├── put-game-files-here/           <-- Your base game, update (v393216), prod.keys (+ optional DLC)
└── drivers/                       <-- Latest Mesa Turnip driver (.zip or libvulkan_freedreno.so)

[2. After clicking "Build Port" — generated output → Android]
[PC] output/
├── TrailsInTheSky1stChapterAsia.apk        (Global: TrailsInTheSky1stChapter.apk)
└── TrailsInTheSky1stChapterAsia-data.tar   (Global: TrailsInTheSky1stChapter-data.tar)
        │
        ▼  Copy both files to your phone
[Android] Internal Storage/Download/
├── TrailsInTheSky1stChapterAsia.apk        <-- Tap to install
└── TrailsInTheSky1stChapterAsia-data.tar   <-- Auto-unpacked & deleted on first launch
```

### Recommended — Desktop GUI + Zero-ADB (Windows / macOS / Linux)

1. Put your base game, update (`v393216`), and `prod.keys` into [`put-game-files-here/`](put-game-files-here/README.txt).
2. Put your Turnip driver (`.so` or `.zip`) into [`drivers/`](drivers/README.md).
3. Launch the desktop GUI:
   - **Windows**: Double-click **`launch.bat`** (or run `python porter_gui.py`).
   - **macOS / Linux**: Run `./launch.sh` (or `python3 porter_gui.py`).
4. Click **Check Setup** once on a new machine (auto-fetches `nx2android`, Android NDK, and .NET SDK if needed), select your **Game Language**, and click **Build Port**.
5. Copy the two files from `output/` into your Android device's **`Download/`** folder:
   - `TrailsInTheSky1stChapterAsia.apk` + `TrailsInTheSky1stChapterAsia-data.tar` *(for Asia)*, or
   - `TrailsInTheSky1stChapter.apk` + `TrailsInTheSky1stChapter-data.tar` *(for Global)*.
6. Tap the `.apk` on your phone to install it, then open the game.
7. On first launch, Android opens **All files access** — toggle it **ON** and reopen the game. Keep the screen on for 1–2 minutes while the app unpacks the `.tar` into fast native storage, deletes the `.tar` automatically, and starts the game.

### Direct ADB / Legacy CLI

- In the GUI, switch the install mode radio button to **Direct ADB Install** (requires USB debugging).
- The original upstream Global-only (`01002C9022770000`) bash script `./setup.sh` is preserved intact for macOS/Linux ADB workflows (`./setup.sh check`, `./setup.sh`).
- Full walkthrough and troubleshooting: [docs/INSTALL.md](docs/INSTALL.md).

---

## DLC

The game's DLC (costumes, item sets) works. Put your own DLC files (one `.nsp` or `.nsz` per DLC) into [`put-game-files-here/`](put-game-files-here/README.txt) beside the base game and update, then rebuild. Your saves are kept when updating an existing install.

In-game, open the camp menu, go to **Items**, and switch to the **DLC** tab with `L` / `R`: use each DLC box to claim its items, then equip outfits in **Costume**.

- **Cross-Region DLC (`--allow-foreign-dlc`, default ON in GUI)**: Tested on the Asian ROM (`01001E9023920000`) with **29 US DLC unlockers** (`01002C9022771xxx`) on Galaxy S25, and reported working on the Global edition (`01002C9022770000`) on AYN Odin 3 in the original repository. All DLC models and Korean/Chinese strings already exist in the Asian RomFS.
- **Known DLC count limit (>64 DLCs)**: `nx2android`'s host (`dm/host/hle_misc.c`) currently sizes its owned-DLC array as `g_aoc[64]`, whereas *Trails in the Sky 1st Chapter*'s `t_dlc.tbl` defines 75 entries. Installing 65 or more DLC packages simultaneously requires expanding `g_aoc[64]` in `hle_misc.c`.

---

## In the game

The on-screen menu button opens the **3-Tab Pause Menu (`Gamepad` | `Game` | `Mods`)**, supporting direct touch selection on segmented pills as well as controller D-pad navigation. Whenever a restart-required setting changes, the bottom button automatically switches from `Resume` to **`Apply & Restart`** and relaunches the app:

![MangoHud-style top status bar](docs/images/MangoHud_counter.jpg)
*Redesigned top HUD status bar (`FPS`, 48-frame sparkline, frame time, GPU, SoC temperature, RAM, battery, `FSR` status, resolution `<in>><out>`, and clock).*

| **Game** Tab (`FSR 1`, `Resolution`, `Detail distance`, `Mode`) | **Mods** Tab (`Aspect ratio`, `16x AF`, Visual Mods & `Apply & Restart`) |
|---|---|
| ![Game options tab](docs/images/NewOptions.jpg) | ![Mods options tab](docs/images/Mods.jpg) |

- **Gamepad tab**: Show/hide on-screen touch controls, Opacity slider, Edit layout, Rumble, and controller Face buttons (`Position` / `Label`).
- **Game tab**:
  - **Show FPS** *(ON by default)*: MangoHud-style continuous top HUD bar (`FPS | [48-frame sparkline] | ms | GPU | SOC | RAM | BAT | FSR/RCAS | RES <in>><out>` on the left, `HH:MM` clock on the right).
  - **Frame rate** *(live)*: `30 fps` / `60 fps` (default, via `DM_MENU_RATE=ceiling`; runs at 100% normal speed at 30 fps).
  - **Resolution** *(restart)*: `720p` (`1280x720`) / `900p` (`1600x900`, default) / `1080p` (`1920x1080`) on both Asia and Global (`--no-render-scale` CLI opt-out preserved).
  - **Detail distance** *(live)*: `0.7x` / `1x` (default) / `1.5x` / `2x` — controls how far away trees and scenery stay at full detail.
  - **Upscaling** *(live)*: `Off` (default) / `RCAS` / `FSR 1` — built-in MIT AMD FidelityFX Super Resolution 1 compute pipeline.
  - **Mode** *(live)*: `Docked` (default, 1080p UI & `800x450` dynamic-res floor) / `Handheld` (low-spec, 720p UI & `640x360` dynamic-res floor).
  - **Export / Import save** & **Audio**.
- **Mods tab**:
  - **Aspect ratio** *(restart)*: `16:9` (default) / `Full` — patches the main camera projection at boot + fullscreen present to match your device's exact landscape aspect ratio with zero pillarbox bars.
  - **16x AF** *(default ON, restart)*: Forces 16x Anisotropic Filtering on linear mipmapped textures.
  - **Built-in Visual Mods** *(all 5 bundled into `runtime_mods.tsv`, all default OFF, restart)*: `Disable DOF`, `Disable Bloom`, `Disable Shadow Blur`, `Disable FXAA`, `Remove Outlines` — adapted from [Kenji-NX/switch-pchtxt-mods](https://github.com/Kenji-NX/switch-pchtxt-mods/tree/main/Trails%20in%20the%20Sky%201st%20Chapter/01002C9022770000) ([@KeatonTheBot](https://linktr.ee/keatonthebot)) with ported Asia `1.0.6.1` offsets. *Note: These load and apply cleanly at startup on the Asian edition, though their visual effect in-game is subtle and has not been thoroughly verified yet.*

### Upscaling (`FSR 1` / `RCAS`) Overview

- **`FSR 1`** runs AMD FidelityFX Super Resolution 1 (`EASU + RCAS`). In **Docked** mode (`720p`/`900p`), it upscales the 3D scene while keeping 2D UI at native `1080p`; when upscaling further to the final display (`Handheld` or `Full` ultrawide), `RCAS` sharpening is applied only once at the final output stage.
- **`RCAS`** runs standalone sharpening without spatial upscaling (also shown in amber when already rendering 1:1 at native resolution).
- **Top HUD**: Displays `FSR` *(green = active, grey = off)* or `RCAS` *(amber)* alongside `RES <render>><output>`.
- In testing on Galaxy S25, even **`720p` + `Handheld` + `FSR 1`** delivered clean image quality and smooth, comfortable gameplay.

---

## Repository Layout

- `porter_gui.py`, `launch.bat`, `launch.sh` — Cross-platform desktop GUI & launchers.
- `patches/nx2android.patch` — Unified diff applied automatically onto `G0zsilva/nx2android@41cef539`.
- `profiles/01001E9023920000/` — Registered Asian (`v393216`) game profile, shader tables, and `patches.py`.
- `mods/pchtxt/` — Text-only visual `.pchtxt` patches (USA `1.0.4–1.0.8` & Asia `1.0.6.1`), packaged into `runtime_mods.tsv` for in-game toggling (OFF by default).
- `docs/` — Step-by-step installation guide ([INSTALL.md](docs/INSTALL.md)), technical fix write-up ([WHAT_WAS_FIXED.md](docs/WHAT_WAS_FIXED.md)), and legal notice ([LEGAL.md](docs/LEGAL.md)).
- `setup.sh`, `translation/`, `tools/` — Preserved upstream Global-only CLI script and optional fan-translation texture helpers.

## How this relates to nx2android

All engine code belongs to [shirai91/nx2android](https://github.com/shirai91/nx2android). The original *Trails in the Sky 1st Chapter* fixes by [G0zsilva/trails-in-the-sky-1st-android-port](https://github.com/G0zsilva/trails-in-the-sky-1st-android-port) were submitted upstream as pull requests [#403](https://github.com/shirai91/nx2android/pull/403), [#415](https://github.com/shirai91/nx2android/pull/415), [#411](https://github.com/shirai91/nx2android/pull/411), and [#423](https://github.com/shirai91/nx2android/pull/423). This fork builds on `G0zsilva/nx2android@41cef539` with `patches/nx2android.patch` (adding the 1-pass shader fix, Zero-ADB `.tar`, 3-tab menu, MIT AMD FSR 1, aspect ratio, 16x AF, runtime visual mods, cross-region DLC, and upstream backports PR `#568`, PR `#255`, and Commit `#674`). What was wrong and how it was fixed, in plain words: [docs/WHAT_WAS_FIXED.md](docs/WHAT_WAS_FIXED.md).

## Legal

This is an unofficial fan project for people who own the game. It is not affiliated with or endorsed by Nihon Falcom, Clouded Leopard Entertainment, GungHo Online Entertainment, or Nintendo. Trails in the Sky is © Nihon Falcom. See [docs/LEGAL.md](docs/LEGAL.md) and [THIRD_PARTY.md](THIRD_PARTY.md). The scripts and patches original to this repository are under the [MIT license](LICENSE).
