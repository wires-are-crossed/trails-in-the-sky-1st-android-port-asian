"""Make the translation's XTX textures single-level, like the game's own.

The PT-BR pack's textures carry a full mip chain (8 to 12 levels) while every texture of the game has one level and the
header still declares only level 0's size. The interface is drawn smaller than the atlas, so the sampler reads the
smaller levels, where the translucent dark panels are opaque black (HUD bars, action wheel, the quest label).
Usage: strip_mips.py <file.xtx>...   (rewrites through a new file, so a hard-linked original is never touched)
"""
import os, struct, sys

def strip(path):
    b = bytearray(open(path, 'rb').read())
    if b[:4] != b'DFvN': return False
    o = struct.unpack_from('<I', b, 4)[0]; info = data = None
    while o + 0x24 <= len(b) and b[o:o + 4] == b'HBvN':
        hs, ds, doff, bt = struct.unpack_from('<IQQI', b, o + 4)
        if bt == 2: info = o + hs
        if bt == 3: data = (o, o + doff, ds)
        o += hs + ds if bt != 3 else doff + ds
    if info is None or data is None: raise SystemExit(f'{path}: no texture block')
    size0 = struct.unpack_from('<Q', b, info)[0]; mips = struct.unpack_from('<I', b, info + 0x20)[0]
    if mips <= 1: return False
    blk, start, ds = data
    if size0 > ds: raise SystemExit(f'{path}: level 0 larger than the data')
    struct.pack_into('<I', b, info + 0x20, 1)
    b[info + 0x28:info + 0x28 + 17 * 4] = bytes(17 * 4)          # the per-level table: one level at offset 0
    struct.pack_into('<Q', b, blk + 8, size0)
    out = bytes(b[:start + size0]) + bytes(b[start + ds:])
    tmp = path + '.tmp'; open(tmp, 'wb').write(out); os.replace(tmp, path); return True

n = 0
for f in sys.argv[1:]:
    if strip(f): n += 1
print(f'texturas reduzidas a um nível: {n}')
