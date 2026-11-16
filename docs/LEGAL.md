# Legal use and what this repository holds

This project lets people who own Trails in the Sky 1st Chapter for Nintendo Switch play their copy on an Android
device. It is unofficial and not affiliated with or endorsed by Nihon Falcom, GungHo Online Entertainment or Nintendo.

## What is here

- Scripts that drive nx2android on your computer (`setup.sh`, `tools/apply_translation.sh`).
- Two small tools for repairing the textures of a fan translation (`tools/alpha_restore.c`, `tools/strip_mips.py`).
- Documentation and two screenshots taken on the author's device.

## What is never here

- The game: its program, data, shaders, text, art, music or icon.
- Encryption keys, firmware, or instructions for getting them or for bypassing protections.
- A built APK or data folder. Both are made from your own files on your own computer and should stay with you: the APK
  carries the game's icon, and the data folder is the game.
- Links to copies of the game, keys or firmware.
- Fan translations.

## Your part

- Use only a copy of the game and keys that you obtained lawfully, from a console you own.
- Keep what `setup.sh` builds to yourself.
- Do not post game files, keys, or links to them in issues or discussions. Such posts will be removed.

## What the port knows about the game

The fixes are tied to one build of the game (update 1.0.7): they name addresses in the game's program and the ids of
its shaders. Those descriptions live in nx2android's game profile, not here, and contain no game code.
