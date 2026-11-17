# Install, step by step

## Before you start

- **Computer**: macOS or Linux, Python 3.11 or newer, git, about 30 GB free. A C compiler (`cc`) only if you use a
  translation.
- **Device**: arm64 Android, about 14 GB free. Turn on *Developer options* and *USB debugging*, connect it by USB and
  accept the "Allow USB debugging?" question on its screen.
- **Your files**: the base game (`01002C9022770000`), update 1.0.7 (`01002C9022770800`, v393216) and `prod.keys`.

## Steps

1. Copy the two game files and `prod.keys` into `put-game-files-here/`. Any file names work. If they are on the same
   drive as this folder they are linked, not copied.
2. Copy the Turnip driver's `libvulkan_freedreno.so` into `drivers/` ([which one](../drivers/README.md)).
3. Optional: put a fan translation's folder into `translation/` ([details](../translation/README.md)).
4. Run `./setup.sh check`. Every line should show something found, except the ones you chose to leave out.
5. Run `./setup.sh`. In order, it:
   - fetches nx2android at the tested commit into `work/nx2android` (about 320 MB);
   - makes a private Python environment in `work/venv`;
   - asks before letting nx2android download the Android NDK, the .NET SDK and adb (about 2 GB, kept in nx2android's
     own tools folder in your user profile, not in this folder);
   - extracts the game (about 10 GB), rewrites its program, translates its shaders, builds the app;
   - applies the translation, if there is one;
   - installs the app and copies its data to the device (about 14 GB the first time).
6. Open the game on the device. Play for a minute in a 3D scene, close it.
7. Run `./setup.sh` again. This time it takes the two shaders the app saved on the device and rebuilds only the shader
   bundle, then updates the device. A few minutes.
8. In the pause menu's Game tab set Resolution to High if your device can hold it, and restart the game.

## Adding DLC

1. Copy your DLC files into `put-game-files-here/`, beside the base game and the update: one NSP or NSZ for each DLC,
   any file names. The 29 files tested were about 120 KB each.
2. Run `./setup.sh check`. The "game files" line counts the base game, the update and every DLC file.
3. Connect the device, close the game on it and run `./setup.sh`. The build has an `extract DLC` step, and
   `work/nx2android/.gamedump/TrailsInTheSky1stChapter/TrailsInTheSky1stChapter-data/nx2a-data.json` lists the DLC
   it took under `dlc`. On a device that already has the game, only the changed files are copied (seconds to a few
   minutes), and the save stays.
4. In the game: camp menu, **Items**, **DLC** tab. Use an item to receive what it holds.

Notes:

- The DLC has to be of title `01002C9022770000` (IDs `01002C9022771xxx`). A DLC of another region's release belongs
  to another title; if a DLC does not show up, compare its title ID first (`porter inspect` prints each file's).
- To remove DLC, take its files out of `put-game-files-here/` and delete `work/nx2android/.gamedump/` before running
  `./setup.sh` again: the files of an earlier run stay linked in the work folder otherwise.
- Tested on 2026-11-17 with 29 DLC files (the US set) on an AYN Odin 3, over an install that already had a save: all
  29 appeared in the DLC tab and the save loaded as before. Not every costume was put on one by one.

## Other commands

- `./setup.sh build`: everything but the install.
- `./setup.sh install`: install what was built, for example on a second device.
- `NX2A_DIR=/path/to/nx2android ./setup.sh`: use an nx2android checkout you already have (it must contain the changes
  of pull requests 403, 415, 411 and 423).
- `SETUP_YES=1 ./setup.sh`: do not ask before downloading the tools.

## Where things are

- On the computer: `work/nx2android/.gamedump/TrailsInTheSky1stChapter/` holds the extracted game, the build logs
  (`01002C9022770000_build/logs/`), the APK and the data folder. Delete `work/` to free the space; your files in
  `put-game-files-here/` are not touched.
- On the device: `Android/data/org.nx2a.t01002c9022770000/files/`. `log.txt` is the current run's log, `log.prev.txt`
  the previous one, `saves/` the game's saves, `settings.txt` the pause menu's choices.

## When something goes wrong

- **A black screen right after opening**: seen when the game is started while the device is asleep. Wake the device,
  close the game and open it again.
- **`[RED]` lines about a shader "not in the bundle"** in `log.txt` on the first run: expected. Do steps 6 and 7.
- **`the profile's SPIR-V patch was not applied`** in the build output: the engine commit is not the tested one.
  Without `NX2A_DIR`, delete `work/nx2android` and run again.
- **Scenery missing or flickering, or tree crowns blinking out**: the build did not include the fixes (see the line
  above), or the Vulkan driver lacks a feature. Check that the driver from `drivers/` was packed: `log.txt` has a
  line starting with `[dm] [vk] driver:` that should say Turnip.
- **Reporting a problem**: name the device, its Android version and the driver, and attach `log.txt` and
  `log.prev.txt`. Never attach game files.
