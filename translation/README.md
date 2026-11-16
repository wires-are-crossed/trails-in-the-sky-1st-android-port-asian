# Optional: a fan translation

The game runs in English without anything in this folder.

If you use a fan translation made as a Switch mod (a folder that ends in `.../romfs/` with the replacement files),
put that mod's folder here. `setup.sh` finds the `romfs` folder inside it and, after building:

- copies its files over the game's data;
- starts the game in Spanish, because the known Brazilian Portuguese pack replaces the Spanish files;
- repairs the pack's interface textures. In that pack the game's translucent dark panels became opaque black boxes;
  `tools/alpha_restore.c` puts the translucency back from the game's own textures, and `tools/strip_mips.py` handles
  the textures that have no counterpart.

This was made for and tested with one pack only (the PT-BR pack, version "Fix Tex 1.3"). A pack that replaces another
language's files needs the language line in `tools/apply_translation.sh` changed.

Translations are other people's work and contain game text: none is included, and everything in this folder except
this README is ignored by Git.
