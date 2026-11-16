// Restores the translucency the PT-BR pack's BC7 textures lost. The pack's textures have almost no partial alpha: the game's translucent dark
// panels (HUD bars, action wheel, quest label) became opaque black. Per 4x4 block: where the translated block shows the same picture as the game's
// own texture (same colours once the original's alpha is applied), the original's compressed block is taken as it is; blocks the translation changed
// (its text) and their neighbours stay translated. The output has one level, like the game's own textures.
// alpha_restore <translated.xtx> <original.xtx> <out.xtx> [<preview.ppm>]
#define BCDEC_IMPLEMENTATION
#include "bcdec.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { uint8_t *b; long n; uint32_t w, h, fmt, mips, bhl; uint64_t size0; long info, blk, data; uint64_t ds; } xtx;
static int load(const char *p, xtx *x) { FILE *f = fopen(p, "rb"); if (!f) return 0; fseek(f, 0, SEEK_END); x->n = ftell(f); fseek(f, 0, SEEK_SET); x->b = malloc(x->n); fread(x->b, 1, x->n, f); fclose(f);
    if (memcmp(x->b, "DFvN", 4)) return 0; long o = *(uint32_t *)(x->b + 4); x->info = x->data = 0;
    while (o + 0x24 <= x->n && !memcmp(x->b + o, "HBvN", 4)) { uint32_t hs = *(uint32_t *)(x->b + o + 4); uint64_t ds = *(uint64_t *)(x->b + o + 8), doff = *(uint64_t *)(x->b + o + 16); uint32_t bt = *(uint32_t *)(x->b + o + 24);
        if (bt == 2) x->info = o + hs; if (bt == 3) { x->blk = o; x->data = o + doff; x->ds = ds; break; } o += hs + ds; }
    if (!x->info || !x->data) return 0; uint8_t *i = x->b + x->info; x->size0 = *(uint64_t *)i; x->w = *(uint32_t *)(i + 12); x->h = *(uint32_t *)(i + 16); x->fmt = *(uint32_t *)(i + 28); x->mips = *(uint32_t *)(i + 32); x->bhl = *(uint32_t *)(i + 0x6c);
    return 1; }
static long addr(uint32_t bx, uint32_t by, uint32_t wb, uint32_t bhl) {   // Tegra block-linear: byte offset of BC block (bx, by), 16 bytes a block
    uint32_t x = bx * 16, y = by, pitch = (wb * 16 + 63) / 64, bh = 1u << bhl;
    long gob = (long)(y / (8 * bh)) * 512 * bh * pitch + (long)(x / 64) * 512 * bh + (y % (8 * bh) / 8) * 512;
    return gob + ((x % 64) / 32) * 256 + ((y % 8) / 2) * 64 + ((x % 32) / 16) * 32 + (y % 2) * 16 + (x % 16); }
static int ad(int a, int b) { return a > b ? a - b : b - a; }
int main(int c, char **v) { xtx t, o; if (c < 4 || !load(v[1], &t) || !load(v[2], &o)) { fprintf(stderr, "cannot read the textures\n"); return 2; }
    if (t.w != o.w || t.h != o.h || t.fmt != 0x4d || o.fmt != 0x4d || t.bhl != o.bhl || t.size0 != o.size0) { printf("diferente do original (%ux%u fmt %#x / %ux%u fmt %#x): sem restauro\n", t.w, t.h, t.fmt, o.w, o.h, o.fmt); return 3; }
    uint32_t wb = (t.w + 3) / 4, hb = (t.h + 3) / 4; uint8_t *cls = calloc(wb, hb), *td = t.b + t.data, *od = o.b + o.data; long same = 0, rest = 0, kept = 0, guard = 0;
    for (uint32_t y = 0; y < hb; y++) for (uint32_t x = 0; x < wb; x++) { long a = addr(x, y, wb, t.bhl); if ((uint64_t)a + 16 > t.size0) { fprintf(stderr, "layout out of range\n"); return 2; }
        if (!memcmp(td + a, od + a, 16)) { cls[y * wb + x] = 0; continue; }
        uint8_t p[64], q[64]; bcdec_bc7(td + a, p, 16); bcdec_bc7(od + a, q, 16); int ok = 1;
        for (int i = 0; i < 16 && ok; i++) { uint8_t *T = p + i * 4, *O = q + i * 4;
            if (T[3] < 16) { if (O[3] >= 224) ok = 0; continue; }
            int pm = 0, st = 0; for (int k = 0; k < 3; k++) { int d = ad(T[k], O[k] * O[3] / 255); if (d > pm) pm = d; d = ad(T[k], O[k]); if (d > st) st = d; }
            if (!(pm <= 48 || (O[3] >= 128 && st <= 48))) ok = 0; }
        cls[y * wb + x] = ok ? 1 : 2; }
    uint8_t *out = malloc(t.size0); memcpy(out, td, t.size0);
    for (uint32_t y = 0; y < hb; y++) for (uint32_t x = 0; x < wb; x++) { int k = cls[y * wb + x]; if (k == 0) { same++; continue; } if (k == 2) { kept++; continue; }
        int near = 0; for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) { int xx = (int)x + dx, yy = (int)y + dy; if (xx >= 0 && yy >= 0 && xx < (int)wb && yy < (int)hb && cls[yy * wb + xx] == 2) near = 1; }
        if (near) { guard++; continue; } long a = addr(x, y, wb, t.bhl); memcpy(out + a, od + a, 16); rest++; }
    FILE *f = fopen(v[3], "wb"); fwrite(o.b, 1, o.data, f); fwrite(out, 1, t.size0, f); fwrite(o.b + o.data + o.ds, 1, o.n - (o.data + o.ds), f); fclose(f);   // the original's one-level header
    printf("%ux%u: blocos iguais %ld, restaurados %ld, da tradução %ld (+%ld vizinhos)\n", t.w, t.h, same, rest, kept, guard);
    if (c > 4) { f = fopen(v[4], "wb"); fprintf(f, "P6 %u %u 255\n", t.w, t.h); uint8_t *row = malloc(t.w * 3 * 4);
        for (uint32_t y = 0; y < hb; y++) { for (uint32_t x = 0; x < wb; x++) { uint8_t p[64]; bcdec_bc7(out + addr(x, y, wb, t.bhl), p, 16);
                for (int i = 0; i < 16; i++) { uint32_t px = x * 4 + i % 4, py = i / 4; if (px >= t.w) continue; int bg = ((px / 16 + (y * 4 + py) / 16) & 1) ? 200 : 120; uint8_t *T = p + i * 4;
                    row[(py * t.w + px) * 3 + 0] = (T[0] * T[3] + bg * (255 - T[3])) / 255; row[(py * t.w + px) * 3 + 1] = (T[1] * T[3] + (bg - 60) * (255 - T[3])) / 255; row[(py * t.w + px) * 3 + 2] = (T[2] * T[3] + bg * (255 - T[3])) / 255; } }
            fwrite(row, 1, t.w * 3 * 4, f); } fclose(f); }
    return 0; }
