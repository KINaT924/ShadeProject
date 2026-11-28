"""Hangul dot-matrix font (TMP fallback for 'Electronic Highway Sign'), pure stdlib.
Source shapes: Windows' NotoSansKR-VF.ttf (SIL OFL 1.1). Its default VF instance is Thin, so the outlines act as a stroke
skeleton: each glyph is sampled on a 12x12 grid (10 samples per cell) and a cell lights when the skeleton crosses its
central region (2-sample margin left/right, 1 top/bottom: Noto's horizontal strokes are thinner) -> 1-dot-wide strokes.
Each lit cell becomes a separate square dot, same look as Electronic Highway Sign (upem 1400, dot 91% of pitch).
Charset: KS X 1001 Hangul (2,350 syllables) + compatibility jamo (51).
Outputs out/GraveKeeperHangulDot.ttf and out/preview_HangulDot_x1.png"""
import os, sys, struct, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ttf_read import TTF
from draw_keeper import write_png, OUT

N, S, MGX, MGY = 12, 10, 2, 1
SRC = "C:/Windows/Fonts/NotoSansKR-VF.ttf"
f = TTF(SRC)
codes = list(range(0x3131, 0x3164)) + sorted(ord(bytes([a, b]).decode("cp949")) for a in range(0xB0, 0xC9) for b in range(0xA1, 0xFF))

def polys(cp):
    # quadratic TrueType contours -> flattened polygons (4 segments per curve)
    out = []
    for c in f.contours(f.cmap[cp]):
        start = next((i for i in range(len(c)) if c[i][2]), None)
        if start is None: c = [((c[0][0] + c[-1][0]) / 2, (c[0][1] + c[-1][1]) / 2, 1)] + c; start = 0
        seq = c[start:] + c[:start] + [c[start]]
        prev, ctrl, pts = seq[0], None, [seq[0][:2]]
        def curve(a, k, b):
            for t in (0.25, 0.5, 0.75, 1.0):
                u = 1 - t; pts.append((u * u * a[0] + 2 * u * t * k[0] + t * t * b[0], u * u * a[1] + 2 * u * t * k[1] + t * t * b[1]))
        for p in seq[1:]:
            if p[2]:
                if ctrl is None: pts.append(p[:2])
                else: curve(prev, ctrl, p); ctrl = None
                prev = p
            else:
                if ctrl is not None:
                    mid = ((ctrl[0] + p[0]) / 2, (ctrl[1] + p[1]) / 2, 1); curve(prev, ctrl, mid); prev = mid
                ctrl = p
        out.append(pts)
    return out

P = {c: polys(c) for c in codes}
allp = [p for c in codes if c >= 0xAC00 for poly in P[c] for p in poly]   # one shared box -> shared baseline/scale
x0, x1 = min(p[0] for p in allp), max(p[0] for p in allp); y0, y1 = min(p[1] for p in allp), max(p[1] for p in allp)
side = max(x1 - x0, y1 - y0); gx, gy, step, M = (x0 + x1 - side) / 2, (y0 + y1 + side) / 2, side / (N * S), N * S

def raster(pl):
    # nonzero scanline fill at sample centres -> one int bitmask per sample row
    edges = [(a, b) for poly in pl for a, b in zip(poly, poly[1:] + poly[:1]) if a[1] != b[1]]
    rows = []
    for r in range(M):
        y = gy - (r + 0.5) * step
        xs = sorted((ax + (y - ay) * (bx - ax) / (by - ay), 1 if by > ay else -1)
                    for (ax, ay), (bx, by) in edges if (ay <= y < by) or (by <= y < ay))
        m = w = 0
        for x, d in xs:
            nw = w + d
            if w == 0 and nw != 0: xa = x
            elif w != 0 and nw == 0:
                ca, cb = max(0, int((xa - gx) / step - 0.5) + 1), min(M - 1, int((x - gx) / step - 0.5))
                if cb >= ca: m |= ((1 << (cb - ca + 1)) - 1) << ca
            w = nw
        rows.append(m)
    return rows

CM = ((1 << (S - 2 * MGX)) - 1) << MGX
def grid(cp, cm=CM):
    rows = raster(P[cp])
    g = [[any((rows[cy * S + k] >> (cx * S)) & cm for k in range(MGY, S - MGY)) for cx in range(N)] for cy in range(N)]
    return g if any(map(any, g)) or cm != CM else grid(cp, ((1 << (S - 2)) - 1) << 1)   # lone stroke in the gap (e.g. ㅣ): widen
G = {c: grid(c) for c in codes}
empty = [chr(c) for c in codes if not any(map(any, G[c]))]; assert not empty, empty

# ---------- TrueType writer (same table layout as make_font.py) ----------
EM, ASC, DESC = 1400, 1200, 225               # = Electronic Highway Sign metrics so the fallback lines up
PITCH, DOT, LEFT, BOTTOM = 108, 98, 54, -60    # 12 rows: -60 .. 1236
ADV = N * PITCH + 2 * LEFT

def glyph(g):
    xs, ys, ends = [], [], []
    for r in range(N):
        for c in range(N):
            if not g[r][c]: continue
            ax = LEFT + c * PITCH + (PITCH - DOT) // 2; ay = BOTTOM + (N - 1 - r) * PITCH + (PITCH - DOT) // 2
            for px, py in ((ax, ay), (ax, ay + DOT), (ax + DOT, ay + DOT), (ax + DOT, ay)): xs.append(px); ys.append(py)
            ends.append(len(xs) - 1)
    d = struct.pack(">hhhhh", len(ends), min(xs), min(ys), max(xs), max(ys)) + struct.pack(f">{len(ends)}H", *ends) + struct.pack(">H", 0)
    d += bytes([1]) * len(xs)
    px = py = 0
    for v in xs: d += struct.pack(">h", v - px); px = v
    for v in ys: d += struct.pack(">h", v - py); py = v
    return d + b"\0" * (-len(d) % 4), len(xs), len(ends)

built = [glyph(G[c]) for c in codes]
glyphs = [b""] + [b[0] for b in built]; ng = len(glyphs)
maxpts, maxcont = max(b[1] for b in built), max(b[2] for b in built)
cmapmap = {c: i + 1 for i, c in enumerate(codes)}
cs = sorted(cmapmap) + [0xFFFF]; seg = len(cs); sr = 2 * (1 << (seg.bit_length() - 1)); es = (sr // 2).bit_length() - 1
f4 = struct.pack(">HHHHHHH", 4, 16 + 8 * seg, 0, 2 * seg, sr, es, 2 * seg - sr)
f4 += struct.pack(f">{seg}H", *cs) + b"\0\0" + struct.pack(f">{seg}H", *cs)
f4 += struct.pack(f">{seg}H", *[((cmapmap[c] - c) % 65536) if c != 0xFFFF else 1 for c in cs]) + b"\0\0" * seg
loca, off = [], 0
for g in glyphs: loca.append(off); off += len(g)
loca.append(off)
NAME = "GraveKeeper Hangul Dot"
names = {0: "Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'. Dot-matrix derivative for 망령모으지기.",
         1: NAME, 2: "Regular", 3: NAME + " Regular", 4: NAME, 6: "GraveKeeperHangulDot-Regular",
         13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.", 14: "https://openfontlicense.org"}
recs, strs = b"", b""
for nid, s in names.items():
    e = s.encode("utf-16-be"); recs += struct.pack(">HHHHHH", 3, 1, 0x409, nid, len(e), len(strs)); strs += e
bx1 = LEFT + N * PITCH; by1 = BOTTOM + N * PITCH
tables = {
 b"head": struct.pack(">IIIIHHqqhhhhHHhhh", 0x10000, 0x10000, 0, 0x5F0F3CF5, 0x000B, EM, 0, 0, 0, BOTTOM, bx1, by1, 0, 8, 2, 1, 0),
 b"hhea": struct.pack(">IhhhHhhhhhhhhhhhH", 0x10000, ASC, -DESC, 0, ADV, 0, 0, bx1, 1, 0, 0, 0, 0, 0, 0, 0, ng),
 b"maxp": struct.pack(">IHHHHHHHHHHHHHH", 0x10000, ng, maxpts, maxcont, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0),
 b"OS/2": struct.pack(">HhHHH10hh10s4I4sHHHhhhHHIIhhHHH", 4, ADV, 400, 5, 0, *([PITCH * 3] * 10), 0, b"\0" * 10, 0, 0, 0x01000000, 0, b"GKPX",
                      0x40, min(cmapmap), max(cmapmap), ASC, -DESC, 0, ASC, DESC, 1 << 19, 0, 7 * PITCH, 11 * PITCH, 0, 0x20, 1),
 b"hmtx": b"".join(struct.pack(">Hh", ADV, LEFT) for _ in range(ng)),
 b"cmap": struct.pack(">HHHHI", 0, 1, 3, 1, 12) + f4,
 b"loca": struct.pack(f">{len(loca)}I", *loca),
 b"glyf": b"".join(glyphs),
 b"name": struct.pack(">HHH", 0, len(names), 6 + len(recs)) + recs + strs,
 b"post": struct.pack(">IIhhIIIII", 0x30000, 0, -PITCH, PITCH, 1, 0, 0, 0, 0),
}
assert len(tables[b"head"]) == 54 and len(tables[b"hhea"]) == 36 and len(tables[b"maxp"]) == 32 and len(tables[b"OS/2"]) == 96

def csum(b):
    b += b"\0" * (-len(b) % 4); return sum(struct.unpack(f">{len(b) // 4}I", b)) & 0xFFFFFFFF
tags = sorted(tables); nt = len(tags); sr2 = 16 * (1 << (nt.bit_length() - 1)); es2 = (sr2 // 16).bit_length() - 1
font = struct.pack(">IHHHH", 0x10000, nt, sr2, es2, nt * 16 - sr2)
offset = 12 + 16 * nt; body = b""
for t in tags:
    d = tables[t]; font += struct.pack(">4sIII", t, csum(d), offset + len(body), len(d)); body += d + b"\0" * (-len(d) % 4)
font += body
hoff = offset + sum(len(tables[t]) + (-len(tables[t]) % 4) for t in tags[:tags.index(b"head")])
font = font[:hoff + 8] + struct.pack(">I", (0xB1B0AFBA - csum(font)) & 0xFFFFFFFF) + font[hoff + 12:]
dst = os.path.join(OUT, "GraveKeeperHangulDot.ttf")
open(dst, "wb").write(font)

# self-check: read the file back with the reader and compare cmap + dot counts
r = TTF(dst)
for c in (0x3131, 0xAC00, ord("환"), ord("힝")):
    gid = r.cmap[c]; assert gid == cmapmap[c], hex(c)
    assert len(r.contours(gid)) == sum(map(sum, G[c])), hex(c)

# preview (1 px per dot + 1 px gap)
lines = ["환생 조건 도달 시 가능", "캐릭터 무기 보유 획득", "공격력 공속 치명타 추가보상", "혼불 망령모으지기 ㅋㅋ"]
cw = N * 2 + 2; W = max(map(len, lines)) * cw + 4; H = len(lines) * (N * 2 + 4) + 4
img = [[(34, 30, 44, 255)] * W for _ in range(H)]
for li, s in enumerate(lines):
    for i, ch in enumerate(s):
        if ch == " ": continue
        for y in range(N):
            for x in range(N):
                if G[ord(ch)][y][x]: img[2 + li * (N * 2 + 4) + y * 2][2 + i * cw + x * 2] = (217, 207, 176, 255)
write_png(os.path.join(OUT, "preview_HangulDot_x1.png"), img)
print("hangul font ok", len(font), "bytes,", ng, "glyphs, max dots", maxcont)
