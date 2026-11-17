# Trails in the Sky 1st Chapter on Android

**Trails in the Sky 1st Chapter (Nintendo Switch) running natively on Android**, built from your own copy of the game with
[nx2android](https://github.com/shirai91/nx2android). The game's own program runs directly on the device's CPU (the
Switch and Android devices share the same CPU architecture); nx2android provides the Switch's system services and
replays its graphics on Vulkan.

> [!IMPORTANT]
> **No game files are included.** This repository holds no game program, data, shader, art or key, and it ships no APK
> (a built APK carries the game's icon, so it is made on your computer instead). You need your own dump of the base game
> and of update 1.0.7, and the `prod.keys` of your own console. How to dump them is not covered here. Please do not ask
> for game files or keys.

| | |
|---|---|
| ![The bridge near Rolent](docs/images/bridge.jpg) | ![The road to Rolent](docs/images/road.jpg) |

Captured on an AYN Odin 3 at 1920x1080. The text is Brazilian Portuguese because of a fan translation used on that
device; it is optional and not part of this repository (see [translation/](translation/README.md)).

## Status

Tested on **one device: AYN Odin 3 (Snapdragon 8 Elite, Adreno 830, Android 15) with a Mesa Turnip driver**.

- 60 fps at 1920x1080 in docked mode (GPU about 13 ms a frame on a town street).
- Played for many hours from a save: towns, interiors, roads, sound and the game's own saves work, and it has been stable.
- The pause menu has two rows made for this game: **Resolution** (1280x720, the game's own 1600x900, 1920x1080) and
  **Detail distance** (1x, 1.5x, 2x: trees and small objects keep their detailed version from farther away).

Not tested: any other device, Mali or other GPUs, the movies and the later chapters one by one. On the device's stock
Qualcomm driver only one street was run. Treat it as experimental and expect problems elsewhere.

## What you need

- A computer with macOS or Linux, about **30 GB of free disk space**, Python 3.11 or newer and git. (The setup script
  is a bash script and was run on macOS only. On Windows, nx2android itself works; use its own instructions with the
  branch named below.)
- An arm64 Android device with USB debugging turned on, and about **14 GB free** on it.
- Your own game files:
  - the base game, title `01002C9022770000`, v0;
  - update 1.0.7, title `01002C9022770800`, v393216;
  - your `prod.keys`.
- For a Snapdragon device, a Turnip Vulkan driver (see [drivers/](drivers/README.md)).

## Install

1. Put the base game, the update and `prod.keys` into [`put-game-files-here/`](put-game-files-here/README.txt).
2. Put the Turnip driver's `.so` file into [`drivers/`](drivers/README.md).
3. Connect the device and run:

   ```sh
   ./setup.sh
   ```

   It fetches nx2android at the tested commit, the tools nx2android needs (it asks before downloading the Android NDK,
   the .NET SDK and adb), builds the app and its data from your files and installs both. The first run takes several
   minutes on the computer, and the first install copies about 14 GB to the device.
4. Open **Trails in the Sky 1st Chapter** on the device, play for a minute, close it and run `./setup.sh` once more.
   Two of the game's shaders exist only while it runs: the app saves them on the first run and the second build includes
   them. Until then one effect is skipped. This second run takes a few minutes.

`./setup.sh check` shows what was found and what is missing without changing anything. More detail, and what to do
when something goes wrong: [docs/INSTALL.md](docs/INSTALL.md).

## DLC

The game's DLC (costumes, item sets) works. Put your own DLC files, one NSP or NSZ for each DLC, into
[`put-game-files-here/`](put-game-files-here/README.txt) beside the base game and the update, and run `./setup.sh`
again. If the game is already installed this takes a few minutes: the app is built again with the DLC in it and only
what changed is copied to the device. Your save is kept.

In the game, open the camp menu, **Items**, and go to the **DLC** tab with L / R: each DLC is an item there, and using
it hands out its costumes or items.

- The DLC has to be for the same title as the game, `01002C9022770000` (its files carry IDs `01002C9022771xxx`). A
  DLC of another region's release belongs to another title. `./setup.sh check` says how many game files it found.
- Tested with 29 DLC files (the US set) on the AYN Odin 3 on 2026-11-17: all 29 were listed in the DLC tab. More in
  [docs/INSTALL.md](docs/INSTALL.md#adding-dlc).

## In the game

The button at the bottom left opens nx2android's pause menu. On the **Game** tab:

- **Resolution**: High is 1920x1080. A change applies the next time the game starts.
- **Detail distance**: applies at once.
- **Mode**: Docked is what was tested.

A controller works; the on-screen gamepad can be shown, moved or hidden from the **Gamepad** tab.

## How this relates to nx2android

All the code is nx2android's. The changes this game needed (the missing graphics calls, the fixes to the game's
translated shaders, the two pause menu rows and the game's profile) were sent to nx2android as pull requests
[#403](https://github.com/shirai91/nx2android/pull/403), [#415](https://github.com/shirai91/nx2android/pull/415),
[#411](https://github.com/shirai91/nx2android/pull/411) and [#423](https://github.com/shirai91/nx2android/pull/423).
Until they are merged, `setup.sh` fetches the branch that holds them. What was wrong and how it was fixed, in plain
words: [docs/WHAT_WAS_FIXED.md](docs/WHAT_WAS_FIXED.md).

## Legal

This is an unofficial fan project for people who own the game. It is not affiliated with or endorsed by Nihon Falcom,
GungHo Online Entertainment or Nintendo. Trails in the Sky is © Nihon Falcom. See [docs/LEGAL.md](docs/LEGAL.md) and
[THIRD_PARTY.md](THIRD_PARTY.md). The scripts in this repository are under the [MIT license](LICENSE).
