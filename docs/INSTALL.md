# Install, step by step

## Folder layout at a glance

### 1. Before building — files YOU place on your PC

```text
trails-in-the-sky-1st-android-port-asia/
├── launch.bat                     <-- Windows: double-click to start GUI
├── launch.sh                      <-- macOS / Linux: run to start GUI
├── put-game-files-here/           <-- Put YOUR dumped files here (any file names work)
│   ├── <base_game>.nsp/.xci       (Asia 01001E9023920000 v0  OR  Global 01002C9022770000 v0)
│   ├── <update>.nsp/.xci          (Asia 1.0.6.1 v393216      OR  Global 1.0.7 v393216)
│   ├── prod.keys                  (from your own Switch)
│   └── <dlc>.nsp/.nsz             (optional: one file per DLC)
└── drivers/                       <-- Snapdragon / Adreno only
    └── turnip.zip (or libvulkan_freedreno.so)
```

### 2. After clicking "Build Port" — generated output → Android

```text
[PC] output/  (created automatically after "Build Port")
├── TrailsInTheSky1stChapterAsia.apk        (Global: TrailsInTheSky1stChapter.apk)
└── TrailsInTheSky1stChapterAsia-data.tar   (Global: TrailsInTheSky1stChapter-data.tar)
        │
        ▼  Copy both files to your phone
[Android] Internal Storage/Download/
├── TrailsInTheSky1stChapterAsia.apk        <-- Tap to install
└── TrailsInTheSky1stChapterAsia-data.tar   <-- Auto-unpacked & deleted on first launch
```

---

## Recommended: Desktop GUI + Zero-ADB (Windows / macOS / Linux)

### Before you start

- **Computer**: Windows, macOS, or Linux, Python 3.11 or newer, git, about **25 GB free**.
- **Device**: arm64 Android, about **9 GB free** (with RomFS `zstd`, default) or **14 GB free** (uncompressed). No USB
  debugging or ADB required for the default Offline Bundle mode.
- **Your files** (placed in `put-game-files-here/`, any file names work):
  - **Asia (CLE)**: base game (`01001E9023920000`), update `1.0.6.1` (`01001E9023920800`, `v393216`), and `prod.keys`.
  - **Global (GungHo)**: base game (`01002C9022770000`), update `1.0.7` (`01002C9022770800`, `v393216`), and `prod.keys`.
  - Optional: DLC `.nsp` / `.nsz` files (same-region or cross-region US DLC on Asia with **Allow cross-region DLC**).
- **Vulkan driver** (for Snapdragon / Adreno): use the **latest Mesa Turnip driver** (`.zip` or extracted
  `libvulkan_freedreno.so`) built for your Adreno GPU family and place it into `drivers/`
  ([details](../drivers/README.md)). As a reference example, testing on Snapdragon 8 Elite / Adreno 830 used
  [Mesa Turnip v27.0.0-20261114-r4 (A8xx)](https://github.com/The412Banner/Banners-Turnip/releases/tag/v27.0.0-20261114-r4).

### Steps

1. Copy your game files and `prod.keys` into `put-game-files-here/`.
2. Copy your Turnip driver (`.so` or `.zip`) into `drivers/`.
3. Launch the GUI:
   - **Windows**: Double-click `launch.bat` (or run `python porter_gui.py`).
   - **macOS / Linux**: Run `./launch.sh` (or `python3 porter_gui.py`).
4. Click **Check Setup** once on a new machine. It clones `G0zsilva/nx2android@41cef539`, applies
   `patches/nx2android.patch` and `profiles/01001E9023920000/`, creates the Python `.venv`, repairs missing Windows
   NuGet `nuget.org` sources if needed, and downloads Android NDK / .NET SDK when required.
5. Pick your **Game Language** (automatically filtered to the detected ROM: `ko` / `zh-Hant` / `zh-Hans` for Asia;
   `en-US` / `fr` / `de` / `es` for Global) and review options:
   - **Install Mode**: **Offline Bundle (`.apk` + `.tar`, Zero-ADB)** *(default)* or **Direct ADB Install**.
   - **Compress RomFS with zstd**: ON by default (~8.7 GB instead of 14.3 GB).
   - **Multithread Vulkan Replay**: ON by default (includes PR `#568` thermal fix).
   - **Allow cross-region DLC**: ON by default (tested with 29 US DLCs on Asia).
6. Click **Build Port**. All **6,600 / 6,600 shaders** translate in a **single pass** (no second pass or runtime shader
   recapture needed). Output files appear in `output/`:
   - Asia: `TrailsInTheSky1stChapterAsia.apk` + `TrailsInTheSky1stChapterAsia-data.tar`
   - Global: `TrailsInTheSky1stChapter.apk` + `TrailsInTheSky1stChapter-data.tar`
7. Copy both files from `output/` into your Android device's `Download/` folder.
8. Tap the `.apk` on your phone to install it, then launch the app.
9. On first launch, Android opens **All files access** — toggle it **ON** and reopen the app. Keep the screen on for
   1–2 minutes while the app unpacks the `.tar` on a background thread, deletes the `.tar`, and launches the game.
10. Open the in-game pause menu (**Game** & **Mods** tabs) to configure Resolution, Upscaling (`FSR 1` / `RCAS`),
    Aspect ratio (`16:9` / `Full`), 16x AF, or built-in visual mods. Any boot-time change switches the bottom button to
    **Apply & Restart**.

### Where things are (GUI / Zero-ADB)

- **On the computer**:
  - Build outputs: `output/` (`.apk` and `-data.tar`).
  - Intermediate build cache: `put-game-files-here/<title_id>_build/` (including `logs/`).
  - Engine checkout: `../nx2android` or `work/nx2android`.
- **On the device**:
  - Asia: `Android/data/org.nx2a.t01001e9023920000/files/`
  - Global: `Android/data/org.nx2a.t01002c9022770000/files/`
  - Inside `files/`: `log.txt` (current run), `log.prev.txt` (previous run), `settings.txt` (pause menu choices),
    `env.txt` (runtime switches), `runtime_mods.tsv` (built-in visual mods), and `saves/` (exported saves).

---

## Adding DLC

1. Copy your DLC files (`.nsp` or `.nsz`, one file per DLC, any names) into `put-game-files-here/` beside the base game
   and update.
2. Rebuild with **Build Port** (keep **Allow cross-region DLC** checked if using US DLC `01002C9022771xxx` on Asia
   `01001E9023920000`).
3. Reinstall/update the data bundle on the device (your saves stay intact).
4. In the game: open the camp menu, **Items**, **DLC** tab (`L` / `R`). Use each item to receive its costumes/items,
   then equip costumes in **Costume**.

Note: `nx2android`'s host (`dm/host/hle_misc.c`) currently caps owned DLC entries at `g_aoc[64]` (tested with 29 US DLC
unlockers on both Asia and Global).

---

## Legacy Global-Only CLI (`./setup.sh`, macOS / Linux + ADB)

The original upstream script `./setup.sh` is preserved intact for Global (`01002C9022770000`, v1.0.7) builds over USB
ADB without `patches/nx2android.patch`:

- **Requirements**: macOS or Linux, Python 3.11+, git, ~30 GB free, USB debugging enabled on Android, extracted
  `libvulkan_freedreno.so` in `drivers/`, optional fan translation folder in `translation/`
  ([details](../translation/README.md)).
- `./setup.sh check`: show what was found and what is missing without changing anything.
- `./setup.sh`: fetch `G0zsilva/nx2android@41cef539` into `work/nx2android`, build, and push over ADB. *(Note: the
  unpatched upstream script requires a Pass 2 `./setup.sh` run after playing 1 minute to capture 2 runtime shaders.)*
- `./setup.sh build`: build without installing.
- `./setup.sh install`: install a previous build (e.g., on a second device).
- `NX2A_DIR=/path/to/nx2android ./setup.sh`: reuse an existing checkout.
- `SETUP_YES=1 ./setup.sh`: skip tool download confirmation prompts.

---

## When something goes wrong

- **A black screen right after opening**: seen when the game is started while the device is asleep. Wake the device,
  close the game, and open it again.
- **Offline `.tar` bootstrap asks for permission or cannot find the `.tar`**: confirm both `<App>.apk` and
  `<App>-data.tar` are in `/sdcard/Download/` (or `/sdcard/`), *All files access* is granted for the app, and the
  package name inside the `.tar` matches the installed APK.
- **`the profile's SPIR-V patch was not applied`** in the build output: the engine checkout or patch is out of sync.
  Click **Check Setup** in the GUI (or delete `work/nx2android` and rerun).
- **Scenery missing or flickering, or tree crowns blinking out**: verify the Turnip driver from `drivers/` was packed.
  `log.txt` should contain `[dm] [vk] Vulkan driver libvulkan_freedreno.so through adrenotools`.
- **Immediate startup crash on Samsung devices using Good Lock Game Booster+ (`libVkLayer_GPU_Control.so`)**: Adding
  the app to Samsung **Game Booster+** injects Samsung's GPU Control Vulkan layer with **Multisample anti-aliasing
  (MSAA)** set to **`4x`** by default (and removing the app from the Game category without resetting GPU settings can
  leave that override active). To force 4x MSAA, `libVkLayer_GPU_Control.so` hooks `vkCreateFramebuffer`
  (`overrideCreateFramebuffer`) and reads `pAttachments` without checking `VK_FRAMEBUFFER_CREATE_IMAGELESS_BIT`,
  causing a null-pointer crash (`SIGSEGV`) on `nx2android`'s Vulkan 1.2 imageless framebuffers.
  - **Fix (preserves your other games' Game Booster+ settings)**: Open **Game Booster+ → GPU Settings** for this app
    and set **Multisample anti-aliasing (MSAA)** from `4x` to **`0x`** (no app data wipe or reboot required).
  - **Tested scope**: A/B testing on Galaxy S25 confirmed **AP clock limitation** (CPU/GPU), **PreTransform**, and
    **Texture Filter** (`Default`/`Performance`/`Quality`) did not trigger the crash, while forcing **MSAA `0x`**
    avoided crashes through launch and the title screen (extended in-game gameplay under Game Booster+ has not yet
    been fully verified). As an alternative engine-side workaround, adding `DM_VK_RP=0` to `env.txt` switches passes
    to Vulkan Dynamic Rendering.
- **Reporting a problem**: name the device, Android version, ROM region (`Asia 1.0.6.1` or `Global 1.0.7`), and Turnip
  driver version, and attach `log.txt` and `log.prev.txt`. Never attach game files or keys.
