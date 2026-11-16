#!/bin/bash
# Lays a fan translation over the built data folder (called by setup.sh).   apply_translation.sh <nx2android> <game work folder> <translation romfs>
# The known packs replace the game's Spanish files, so the game is then started in Spanish. Their interface textures lost the translucency of the
# game's dark panels (they show as opaque black boxes): alpha_restore puts it back from the game's own texture where the picture is the same, and
# a texture with no counterpart only loses its reduced levels (strip_mips.py).
set -eu
NX="$1"; GAME="$2"; T="$3"
D="$GAME/TrailsInTheSky1stChapter-data"; X="$GAME/01002C9022770000_build/extract"; HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
[ -d "$D/RomFS" ] || { echo "apply_translation: no data folder at $D" >&2; exit 1; }
# A pack is other people's files: one that holds links is refused, so nothing can be written or read outside the data folder through it.
if [ -n "$(find "$T" -type l -print 2> /dev/null | head -1)" ]; then echo "apply_translation: the translation holds symbolic links: refused" >&2; exit 1; fi
if command -v rsync > /dev/null 2>&1; then rsync -a --no-links "$T/" "$D/RomFS/"; else cp -R -P "$T/." "$D/RomFS/"; fi
I=asset_es/nx/image; n=0
if [ -d "$T/$I" ] && command -v cc > /dev/null 2>&1; then
  BIN="$GAME/alpha_restore"; [ -x "$BIN" ] || cc -O2 -w -I "$NX/nxnative/dm/third_party/bcdec" -o "$BIN" "$HERE/alpha_restore.c"
  for t in "$T/$I"/*.xtx; do f=$(basename "$t"); o=""
    for c in v1/RomFS/asset_es v0/RomFS/asset_es v1/RomFS/asset v0/RomFS/asset; do [ -f "$X/$c/nx/image/$f" ] && { o="$X/$c/nx/image/$f"; break; }; done
    if [ -n "$o" ] && "$BIN" "$t" "$o" "$D/RomFS/$I/$f.tmp" > /dev/null; then mv "$D/RomFS/$I/$f.tmp" "$D/RomFS/$I/$f"; n=$((n + 1))
    else rm -f "$D/RomFS/$I/$f.tmp"; python3 "$HERE/strip_mips.py" "$D/RomFS/$I/$f" > /dev/null || true; fi
  done
  echo "interface textures with their translucency restored: $n"
elif [ -d "$T/$I" ]; then echo "no C compiler (cc): the translation's interface textures keep their opaque black panels"; fi
if grep -q '^DM_LANG=' "$D/env.txt"; then sed 's/^DM_LANG=.*/DM_LANG=es/' "$D/env.txt" > "$D/env.txt.tmp" && mv "$D/env.txt.tmp" "$D/env.txt"; else echo 'DM_LANG=es' >> "$D/env.txt"; fi
echo "game language set to Spanish (the files the translation replaces)"
