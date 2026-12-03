# Legal use and what this repository holds

This project lets people who own Trails in the Sky 1st Chapter for Nintendo Switch play their copy on an Android
device. It is unofficial and not affiliated with or endorsed by Nihon Falcom, Clouded Leopard Entertainment, GungHo
Online Entertainment, or Nintendo.

## What is here

- Cross-platform GUI and launcher scripts that drive nx2android on your computer (`porter_gui.py`, `launch.bat`,
  `launch.sh`, `setup.sh`, `tools/apply_translation.sh`).
- A unified engine patch (`patches/nx2android.patch`) applied on top of `G0zsilva/nx2android@41cef539` (including
  official MIT-licensed AMD FidelityFX Super Resolution 1 shader headers; see `THIRD_PARTY.md`).
- The Asian (`01001E9023920000`, v1.0.6.1) nx2android profile metadata (`profiles/01001E9023920000/`).
- Small text-only community `.pchtxt` visual patches (`mods/pchtxt/`), containing only offset/byte patch tables and no
  game code.
- Two small tools for repairing the textures of a fan translation (`tools/alpha_restore.c`, `tools/strip_mips.py`).
- Documentation, two screenshots from the original repository author (AYN Odin 3), and three UI/HUD screenshots from
  Galaxy S25.

## What is never here

- The game: its program, data, shaders, text, art, music, or icon.
- Encryption keys, firmware, or instructions for getting them or for bypassing protections.
- A built APK, `-data.tar` bundle, or unpacked data folder. All are made from your own files on your own computer and
  should stay with you: the APK carries the game's icon, and the data bundle is the game.
- Links to copies of the game, keys, or firmware.
- Fan translations or Vulkan driver binaries.

## Your part

- Use only a copy of the game and keys that you obtained lawfully, from a console you own.
- Keep what `porter_gui.py` or `setup.sh` builds (`.apk`, `-data.tar`, data folder) to yourself.
- Do not post game files, keys, or links to them in issues or discussions. Such posts will be removed.

## What the port knows about the game

The binary and shader fixes target specific game updates — Asia update `1.0.6.1` (`01001E9023920000`, `v393216`) and
Global update `1.0.7` (`01002C9022770000`, `v393216`). They record only code/data offsets, shader hash IDs, and tiny
ARM64/SPIR-V transformation descriptions in the game profiles (`profiles/01001E9023920000/` and nx2android's Global
profile) and text-only `.pchtxt` files (`mods/pchtxt/`). They contain no game code or assets.
