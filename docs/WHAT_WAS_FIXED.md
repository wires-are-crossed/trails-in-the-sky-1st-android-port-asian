# What was wrong and how it was fixed

A plain-words account. The technical version of the original Global bring-up, with the evidence, is in nx2android's pull
request [#411](https://github.com/shirai91/nx2android/pull/411).

## 1. The 3D scene was black

The menus drew, the world did not. Two causes:

- The game builds its fog out of small 3D textures that one part of the renderer writes and another reads. It asks the
  graphics library where a texture's memory is, to make the second view of it. nx2android did not answer that
  question, so the reading side looked at empty memory.
- The game's renderer keeps part of its picture information as whole numbers. The translated shaders were writing
  decimal numbers into those buffers, which Vulkan does not define; on the Turnip driver the result was zeros.

## 2. Furniture, grass and cliff walls missing or flickering

Before drawing, the game runs a small program on the GPU that decides which copies of each object are visible. Three
things were wrong with its translated version:

- It threw away every object after the "is something in front of it?" test, whatever the test found. Rooms had no
  furniture.
- It asks for more shared working memory than an Adreno GPU has (44 KB against 32 KB). Outdoors, with many objects,
  what did not fit was corrupted, and pieces of the scenery came and went from frame to frame. The Eden emulator
  project had already named this cause for this game (PR 4587).
- When the camera walked into an object's bounding box, a calculation produced a "not a number" value and the object
  vanished for a few frames.

## 3. Tree crowns disappearing for a moment

When an object switches between its near and far versions, the game fades one into the other by skipping pixels in a
dither pattern. On the Switch a skipped pixel still helps its neighbours pick the right texture detail level. In the
translated shaders it did not, the neighbours read the leaves' smallest and almost transparent texture level, and the
whole crown was gone for about a third of a second at every switch.

## 4. Extras

- **Resolution row**: the game draws its 3D scene at 1600x900 even docked. The row lets it draw at 1920x1080 (or
  1280x720 for weaker devices).
- **Detail distance row**: the visibility program above also decides at what distance an object switches to its simpler
  version. The row multiplies those distances.

## 5. Objects blown out by the glow (2026-11-17)

Trees, fences, walls, signs or a whole street turned white with a strong glow, on other objects after every change of
area or of save, and came back to normal after a restart
([issue 1](https://github.com/G0zsilva/trails-in-the-sky-1st-android-port/issues/1)).

The game gives every material a number and keeps a table with each number's settings, the strength of its glow among
them. To find a free number it tries one and, if that one is taken, goes on to the next. nx2android rewrites that piece
of the game's code for Android, and its copy had one branch wrong: "this number is taken" went where "this number is now
yours" goes. Two materials then shared one number, and an object was drawn with the other one's settings, glow included.
The fix is one line in nx2android's rewriter (pull request
[#423](https://github.com/shirai91/nx2android/pull/423)); it is not specific to this game.

## 6. The 3D scene almost black on the stock Qualcomm driver (2026-11-16)

With the device's own driver instead of Turnip the world was almost black and the menus were right. The game's automatic
exposure reads back the brightness it kept from the frame before, as whole numbers out of a texture that holds decimal
ones. Turnip handed over the bits as they are; Qualcomm's driver did not, and the exposure stayed far too low. The
game's profile now asks nx2android for a view of that texture in the right kind. Only one street was run on that driver.

## 7. Fork Fixes & Enhancements

Applied automatically on top of `G0zsilva/nx2android@41cef539` via `patches/nx2android.patch` and
`profiles/01001E9023920000/`:

- **True 1-pass shader translation (6,600 / 6,600 shaders, 0 failures)**: Fixed a GLSLC compute section offset fallback
  in `shader_split.py`, eliminating the missing runtime compute shaders and removing the Pass 2 recapture step.
- **Asia (`01001E9023920000`, v1.0.6.1) bring-up**: Added full Asian shader tables, SPIR-V culling patches, and the
  `render_size_asia` (`main+0x8780`) NSO hook for `720p / 900p / 1080p` resolution selection.
- **Dynamic Aspect Ratio (`16:9` / `Full`)**: Added `aspect_ratio_stub` in `Camera::Camera()` (Asia `main+0x50e72c`,
  Global `main+0x5073bc`) reading the device's exact landscape aspect ratio from the host state page (`+0x40`), paired
  with fullscreen presentation so ultrawide phones render without pillarbox bars or stretched geometry.
- **MIT AMD FSR 1 (Stage 1 + Stage 2) & Top HUD Bar**: Implemented AMD FidelityFX Super Resolution 1 (`EASU + RCAS`)
  using official MIT headers (`ffx_a.h`, `ffx_fsr1.h`). Stage 2 intercepts only the opaque fullscreen 3D scene copy
  shader (`5da03adbc76c2e27`, `B10G11R11_UFLOAT`) on the replay thread — excluding alpha-preserving `RGBA8` UI/character
  layers such as Equip and Costume previews — so Docked `720p/900p` upscales 3D to `1080p` while keeping 2D UI native
  `1080p`; whenever final display width or height exceeds Stage 2 output (`Handheld` or `Full` ultrawide), Stage 2 runs
  `EASU`-only chained into Stage 1 `EASU + RCAS` to guarantee a single RCAS pass with zero double-sharpening.
- **3-Tab Pause Menu, `Apply & Restart`, 16x AF & Runtime Visual Mods**: Reorganized the menu into `Gamepad | Game |
  Mods` with direct segmented-control touch and controller left/right selection, automatic JNI app relaunch for
  boot-time settings, forced 16x anisotropic filtering on linear mipmapped samplers (default ON), and runtime `.rodata`
  patching from `runtime_mods.tsv` for 5 visual mods adapted from `Kenji-NX/switch-pchtxt-mods` (all default OFF;
  offsets apply cleanly on Asia `1.0.6.1`, though subtle in-game visual differences remain only lightly verified).
- **Zero-ADB Offline Installer, RomFS `zstd`, Cross-Region DLC & Upstream Backports**: Added `.tar` offline unpacking on
  a background thread, RomFS `zstd` compression (`14.3 GB -> ~8.7 GB`), `--allow-foreign-dlc`, and upstream backports
  PR `#568` (multithread replay thermal/CPU reduction), PR `#255` (`IMMERSIVE_STICKY`), and Commit `#674` (UTF-8 logs).

## What is still open

- The SPIR-V fix for the instance culling compute shader (`43c2b838b11bc19c`) is tied to the exact output of
  nx2android's shader translator. If the translator changes, the fix refuses to apply and reports it in the build log.
- `nx2android`'s host owned-DLC array is currently `g_aoc[64]` (`dm/host/hle_misc.c`) versus 75 entries in `t_dlc.tbl`
  (29 US DLC unlockers verified working).
- Mali GPUs and extended play on stock Qualcomm drivers remain largely untested.
- **Samsung Good Lock Game Booster+ (`libVkLayer_GPU_Control.so`)**: Enabling Game Booster+ injects a system Vulkan
  layer whose default **MSAA `4x`** setting dereferences `pAttachments == NULL` in `overrideCreateFramebuffer` on
  Vulkan 1.2 imageless framebuffers (`SIGSEGV` at startup). Setting **MSAA to `0x`** in Game Booster+ GPU Settings
  (or `DM_VK_RP=0` in `env.txt`) avoids the startup/title-screen crash (verified on Galaxy S25; full in-game soak
  testing with Game Booster+ active is still pending).
