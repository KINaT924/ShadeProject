"""Pixel font -> TrueType (.ttf), pure stdlib. 5x7 glyphs (digits fixed width, others proportional),
uppercase only (lowercase maps to the same glyphs). Korean is NOT included (use a TMP fallback font for that).
1 pixel = 128 units, em = 8 px (1024). In a 1080-wide canvas with 4 units per art pixel: font size 32 = 1x, 64 = 2x.
Outputs out/GraveKeeperPixel.ttf and out/preview_Font_x4.png"""
import os, struct
from draw_keeper import write_png, OUT

G = {
 "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#", "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
 "C": ".###.|#...#|#....|#....|#....|#...#|.###.", "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
 "E": "#####|#....|#....|####.|#....|#....|#####", "F": "#####|#....|#....|####.|#....|#....|#....",
 "G": ".###.|#...#|#....|#.###|#...#|#...#|.####", "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
 "I": "###|.#.|.#.|.#.|.#.|.#.|###",             "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
 "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#", "L": "#....|#....|#....|#....|#....|#....|#####",
 "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#", "N": "#...#|#...#|##..#|#.#.#|#..##|#...#|#...#",
 "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.", "P": "####.|#...#|#...#|####.|#....|#....|#....",
 "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#", "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
 "S": ".####|#....|#....|.###.|....#|....#|####.", "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
 "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.", "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
 "W": "#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.", "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
 "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..", "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
 "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.", "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
 "2": ".###.|#...#|....#|...#.|..#..|.#...|#####", "3": "#####|...#.|..#..|...#.|....#|#...#|.###.",
 "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.", "5": "#####|#....|####.|....#|....#|#...#|.###.",
 "6": "..##.|.#...|#....|####.|#...#|#...#|.###.", "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
 "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.", "9": ".###.|#...#|#...#|.####|....#|...#.|.##..",
 ".": ".|.|.|.|.|.|#", ",": "..|..|..|..|..|.#|.#|#.", ":": ".|.|#|.|.|#|.", "!": "#|#|#|#|#|.|#",
 "'": "#|#|.|.|.|.|.", "-": "....|....|....|####|....|....|....",
 "/": "....#|....#|...#.|..#..|.#...|#....|#....", "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
 "=": ".....|.....|#####|.....|#####|.....|.....", "%": "##..#|##..#|...#.|..#..|.#...|#..##|#..##",
 "?": ".###.|#...#|....#|...#.|..#..|.....|..#..", "(": "..#|.#.|#..|#..|#..|.#.|..#",
 ")": "#..|.#.|..#|..#|..#|.#.|#..", "×": ".....|#...#|.#.#.|..#..|.#.#.|#...#|.....",
}
PX, EM, ASC, DESC = 128, 1024, 7 * 128, 128
order = [" "] + list(G)
rows = {ch: g.split("|") for ch, g in G.items()}
assert all(len(set(map(len, r))) == 1 for r in rows.values()), "ragged glyph"

def rects(r):
    # merge horizontal runs -> fewer contours; row 0 is the top, row 6 sits on the baseline, row 7 = descender
    out = []
    for y, line in enumerate(r):
        x = 0
        while x < len(line):
            if line[x] == "#":
                x0 = x
                while x < len(line) and line[x] == "#": x += 1
                out.append((x0 * PX, (6 - y) * PX, x * PX, (7 - y) * PX))
            else: x += 1
    return out

def glyph(rs):
    if not rs: return b""
    ends, xs, ys, n = [], [], [], 0
    for x0, y0, x1, y1 in rs:   # clockwise (y-up): left side up, top, right side down
        for px, py in ((x0, y0), (x0, y1), (x1, y1), (x1, y0)): xs.append(px); ys.append(py)
        n += 4; ends.append(n - 1)
    d = struct.pack(">hhhhh", len(rs), min(xs), min(ys), max(xs), max(ys)) + struct.pack(f">{len(ends)}H", *ends) + struct.pack(">H", 0)
    d += bytes([1]) * len(xs)
    px = py = 0
    for v in xs: d += struct.pack(">h", v - px); px = v
    for v in ys: d += struct.pack(">h", v - py); py = v
    return d + b"\0" * (-len(d) % 4)

glyphs, adv = [b""], [4 * PX]            # glyph 0 = .notdef (blank)
for ch in order:
    r = rows.get(ch, [])
    w = len(r[0]) if r else 3
    glyphs.append(glyph(rects(r))); adv.append((w + 1) * PX)
allr = [rc for ch in G for rc in rects(rows[ch])]
bx0, by0, bx1, by1 = min(r[0] for r in allr), min(r[1] for r in allr), max(r[2] for r in allr), max(r[3] for r in allr)
maxpts = max(len(rects(rows[c])) * 4 for c in G)

cmapmap = {ord(ch): i + 1 for i, ch in enumerate(order)}
for ch in G:
    if ch.isalpha() and ch.isupper(): cmapmap[ord(ch.lower())] = cmapmap[ord(ch)]
codes = sorted(cmapmap) + [0xFFFF]
seg = len(codes); sr = 2 * (1 << (seg.bit_length() - 1)); es = (sr // 2).bit_length() - 1
f4 = struct.pack(">HHHHHHH", 4, 16 + 8 * seg, 0, 2 * seg, sr, es, 2 * seg - sr)
f4 += struct.pack(f">{seg}H", *codes) + b"\0\0" + struct.pack(f">{seg}H", *codes)
f4 += struct.pack(f">{seg}H", *[((cmapmap.get(c, 0) - c) % 65536) if c != 0xFFFF else 1 for c in codes]) + b"\0\0" * seg
cmap = struct.pack(">HHHHI", 0, 1, 3, 1, 12) + f4

loca, off = [], 0
for g in glyphs: loca.append(off); off += len(g)
loca.append(off)
ng = len(glyphs)
NAME = "GraveKeeper Pixel"
names = {1: NAME, 2: "Regular", 3: NAME + " Regular", 4: NAME, 6: "GraveKeeperPixel-Regular"}
recs, strs = b"", b""
for nid, s in names.items():
    e = s.encode("utf-16-be"); recs += struct.pack(">HHHHHH", 3, 1, 0x409, nid, len(e), len(strs)); strs += e
tables = {
 b"head": struct.pack(">IIIIHHqqhhhhHHhhh", 0x10000, 0x10000, 0, 0x5F0F3CF5, 0x000B, EM, 0, 0, bx0, by0, bx1, by1, 0, 8, 2, 1, 0),
 b"hhea": struct.pack(">IhhhHhhhhhhhhhhhH", 0x10000, ASC, -DESC, PX, max(adv), 0, 0, bx1, 1, 0, 0, 0, 0, 0, 0, 0, ng),
 b"maxp": struct.pack(">IHHHHHHHHHHHHHH", 0x10000, ng, maxpts, maxpts // 4, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0),
 b"OS/2": struct.pack(">HhHHH10hh10s4I4sHHHhhhHHIIhhHHH", 4, 5 * PX, 400, 5, 0, *([PX * 3] * 10), 0, b"\0" * 10, 1, 0, 0, 0, b"GKPX",
                      0x40, min(cmapmap), max(cmapmap), ASC, -DESC, PX, ASC, DESC, 1, 0, 5 * PX, 7 * PX, 0, 0x20, 1),
 b"hmtx": b"".join(struct.pack(">Hh", a, 0) for a in adv),
 b"cmap": cmap,
 b"loca": struct.pack(f">{len(loca)}I", *loca),
 b"glyf": b"".join(glyphs),
 b"name": struct.pack(">HHH", 0, len(names), 6 + len(recs)) + recs + strs,
 b"post": struct.pack(">IIhhIIIII", 0x30000, 0, -PX, PX, 0, 0, 0, 0, 0),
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
adj = (0xB1B0AFBA - csum(font)) & 0xFFFFFFFF
hoff = offset + sum(len(tables[t]) + (-len(tables[t]) % 4) for t in tags[:tags.index(b"head")])
font = font[:hoff + 8] + struct.pack(">I", adj) + font[hoff + 12:]
open(os.path.join(OUT, "GraveKeeperPixel.ttf"), "wb").write(font)

# self-check: parse cmap back and confirm every char maps to its glyph
def lookup(cp):
    for i, end in enumerate(codes):
        if cp <= end:
            return (cp + struct.unpack(">h", struct.pack(">H", (cmapmap.get(codes[i], 0) - codes[i]) % 65536))[0]) % 65536 if codes[i] == cp else 0
for ch in G: assert lookup(ord(ch)) == order.index(ch) + 1, ch
assert lookup(ord("v")) == order.index("V") + 1

# preview: render sample lines with the same bitmaps
lines = ["0123456789 12,480 1-2 12/20", "LV 12  X2.5  +15%  1.2K 3.4M", "ABCDEFGHIJKLM NOPQRSTUVWXYZ", "SOUL ATK SPD CRI ?! (X) =×'"]
W = max(sum((len(rows[c][0]) if c in rows else 3) + 1 for c in l) for l in lines) + 4
img = [[(34, 30, 44, 255)] * W for _ in range(len(lines) * 10 + 4)]
for li, l in enumerate(lines):
    x = 2
    for c in l:
        r = rows.get(c)
        if r:
            for y, line in enumerate(r):
                for i, b in enumerate(line):
                    if b == "#": img[2 + li * 10 + y][x + i] = (217, 207, 176, 255)
        x += (len(r[0]) if r else 3) + 1
from draw_keeper import preview
write_png(os.path.join(OUT, "preview_Font_x4.png"), preview(img, 4, bg=False))
print("font ok", len(font), "bytes,", ng, "glyphs")
