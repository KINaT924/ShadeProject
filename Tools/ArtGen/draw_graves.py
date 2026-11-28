"""Graves (32x32, PPU 32, pivot Bottom) for 3 regions x (normal, special) + dark seamless ground tile.
Reuses Canvas / write_png / preview from draw_keeper (importing it re-renders the keeper, which is harmless)."""
import os, random
from draw_keeper import Canvas, write_png, preview, sheet, hexc, frames as keeper_frames, OUT, P as KP

C = {k: hexc(v) for k, v in {
    "ol": "0b1114",
    "w0": "3b2a1c", "w1": "5e4129", "w2": "80603c", "rope": "8f7a52",
    "d0": "2a2019", "d1": "3e2f22", "d2": "574230",
    "g0": "24382c", "g1": "34503a", "g2": "4a6b4a",
    "b0": "5f6b5c", "b1": "8e9a84", "b2": "c2cbb0",
    "s0": "343a48", "s1": "4f5667", "s2": "6c7487", "s3": "9098a8",
    "m0": "3e5a3a", "m1": "5a7d4a",
    "n0": "221e2c", "n1": "3c3549", "n2": "574e69", "n3": "7a7090",
    "au0": "8a6a2a", "au1": "c79e44", "au2": "f0d27a",
    "f0": "138a78", "f1": "2fd1b5", "f2": "9effea", "void": "071014",
}.items()}
GHOST = (C["f2"][0], C["f2"][1], C["f2"][2], 210)

def mound(c, x0=6, x1=25):
    c.rows(x0, 25, [(4, x1 - x0 - 4), (2, x1 - x0 - 2), (1, x1 - x0 - 1), (0, x1 - x0), (0, x1 - x0), (1, x1 - x0 - 1)], C["d1"])
    c.rect(x0 + 5, 25, x1 - 6, 25, C["d2"]); c.rect(x0 + 3, 26, x0 + 8, 26, C["d2"])
    c.rect(x0 + 2, 29, x1 - 2, 30, C["d0"])
    for x, y in ((x0 + 1, 27), (x0 + 2, 26), (x1 - 2, 27), (x1 - 1, 28), (x0 + 10, 24)): c.set(x, y, C["g1"])
    c.set(x0 + 10, 23, C["g2"]); c.set(x0 + 1, 26, C["g2"])

def cross(c):
    c.rect(15, 6, 17, 26, C["w1"]); c.rect(17, 6, 17, 26, C["w0"]); c.rect(15, 6, 15, 24, C["w2"])
    c.rect(10, 11, 22, 13, C["w1"]); c.rect(10, 13, 22, 13, C["w0"]); c.rect(10, 11, 22, 11, C["w2"])
    c.rect(15, 11, 17, 13, C["rope"]); c.set(16, 14, C["rope"])
    c.set(12, 12, C["w0"]); c.set(20, 12, C["w0"]); c.set(16, 18, C["w0"]); c.set(16, 21, C["w0"])  # nail / grain

def village(special_frame=None):
    c = Canvas(32, 32)
    mound(c); cross(c)
    if special_frame is not None:
        # undead arm pushing out of the mound and groping the ground (3 frames)
        # forearm rises out of the mound, hand bends down and claws at the ground
        c.line(18, 27, 22, 20, C["b1"], 2); c.line(18, 26, 22, 19, C["b2"])
        c.rect(22, 19, 25, 22, C["b1"]); c.rect(22, 19, 24, 19, C["b2"])
        tips = [[(23, 27), (25, 28), (27, 27)], [(24, 28), (26, 28), (28, 26)], [(22, 27), (24, 28), (26, 28)]][special_frame]
        for i, (tx, ty) in enumerate(tips):
            c.line(23 + i, 22, tx, ty, C["b0"]); c.set(tx, ty, C["b2"])
        c.set(17, 28, C["d0"]); c.set(19, 28, C["d0"]); c.set(20, 27, C["d2"]); c.set(16, 27, C["d2"])  # disturbed dirt
    c.outline(C["ol"]); c.outline(KP["ol2"]); return c

def tombstone(c, cracked=False):
    c.rows(10, 7, [(2, 9), (1, 10), (0, 11)] + [(0, 11)] * 16, C["s2"])
    c.rect(10, 9, 10, 25, C["s3"]); c.rect(12, 7, 19, 7, C["s3"])
    c.rect(20, 9, 21, 25, C["s1"])
    c.rect(15, 11, 16, 17, C["s1"]); c.rect(13, 13, 18, 14, C["s1"])     # engraved cross
    c.rect(13, 20, 18, 20, C["s1"]); c.rect(13, 22, 17, 22, C["s1"])     # engraved lines
    c.rect(8, 26, 23, 28, C["s1"]); c.rect(8, 26, 23, 26, C["s2"]); c.rect(7, 29, 24, 30, C["d0"])
    for x, y in ((10, 24), (11, 25), (10, 25), (20, 8), (19, 8), (21, 10), (12, 26), (22, 27)): c.set(x, y, C["m0"])
    for x, y in ((11, 24), (20, 9)): c.set(x, y, C["m1"])
    if cracked:
        for x, y in ((17, 7), (17, 8), (18, 9), (17, 10), (18, 11), (19, 12), (18, 13), (19, 14)): c.set(x, y, C["s0"])

def city(special_frame=None):
    c = Canvas(32, 32)
    if special_frame is not None:
        # ghost peeking from behind the stone (2-frame bob)
        b = special_frame
        c.rows(3, 2 + b, [(3, 7), (1, 9), (0, 10), (0, 10), (0, 10), (0, 10), (0, 10), (1, 9)], GHOST)
        c.set(5, 6 + b, C["void"]); c.set(8, 6 + b, C["void"]); c.rect(6, 8 + b, 7, 8 + b, C["void"])
        c.set(2, 10 + b, GHOST); c.set(1, 12 + b, GHOST)
    tombstone(c, cracked=special_frame is not None)
    c.outline(C["ol"]); c.outline(KP["ol2"]); return c

def sarcophagus(c, open_frame=None):
    c.rect(3, 27, 28, 30, C["n0"])                          # plinth
    c.rect(4, 20, 27, 27, C["n1"])                          # front face
    c.rect(4, 20, 27, 20, C["au1"]); c.rect(4, 27, 27, 27, C["au0"])   # gold trims
    c.rect(15, 22, 16, 25, C["au1"]); c.rect(14, 23, 17, 24, C["au1"]); c.set(15, 22, C["au2"])  # crest
    for x in (6, 25): c.rect(x, 21, x, 26, C["n2"])
    lx = 0 if open_frame is None else 6
    if open_frame is not None:
        c.rect(4, 14, 27, 19, C["void"])                    # dark gap where the lid slid away
        glow = [C["f2"], C["f1"]][open_frame]
        c.rect(5, 15, 11, 18, C["f0"]); c.rect(6, 16, 10, 17, C["f1"]); c.rect(7, 16, 9, 16, glow)
        for x, y in ((6, 11 - open_frame), (8, 8 + open_frame), (10, 11 - open_frame), (5, 7), (9, 5 + open_frame)): c.set(x, y, glow)
        c.line(7, 14, 7, 12, C["f1"]); c.line(9, 14, 9, 10, C["f0"])
    c.rect(4 + lx, 13, 27 + lx, 19, C["n2"])                # lid top
    c.rect(5 + lx, 13, 26 + lx, 13, C["n3"]); c.rect(4 + lx, 19, 27 + lx, 19, C["n1"])
    c.rect(6 + lx, 15, 25 + lx, 17, C["n3"]); c.rect(7 + lx, 16, 24 + lx, 16, C["n2"])   # carved panel
    c.set(4 + lx, 13, C["au1"]); c.set(27 + lx, 13, C["au1"]); c.set(15 + lx, 16, C["au2"]); c.set(16 + lx, 16, C["au1"])

def capital(special_frame=None):
    c = Canvas(32, 32)
    sarcophagus(c, special_frame)
    if special_frame is not None:
        for x, y in ((27, 26), (28, 25)): c.set(x, y, C["au2"])  # spilled gold glint
    c.outline(C["ol"]); c.outline(KP["ol2"]); return c

graves = {
    "Grave_Village.png": [village()],
    "Grave_Village_Special.png": [village(i) for i in range(3)],
    "Grave_City.png": [city()],
    "Grave_City_Special.png": [city(i) for i in range(2)],
    "Grave_Capital.png": [capital()],
    "Grave_Capital_Special.png": [capital(i) for i in range(2)],
}
for name, cs in graves.items(): write_png(os.path.join(OUT, name), sheet(cs))

# ---------------- ground: 64x64 seamless dark graveyard grass ----------------
G = {k: hexc(v) for k, v in {
    "base": "5a4632", "dark": "4a3928", "mid": "66513a", "lite": "735d43", "tip": "6f7046",
    "dirt0": "2f2820", "dirt1": "3b3227", "flower": "8ea3bd", "flower2": "c9d3e0", "pebble": "857a68",
}.items()}

def ground(size=64, seed=7):
    rnd = random.Random(seed)
    px = [[G["base"]] * size for _ in range(size)]
    def put(x, y, col): px[y % size][x % size] = col          # wrap -> seamless edges
    def blob(cx, cy, r, col):
        for y in range(-r, r + 1):
            for x in range(-r, r + 1):
                if x * x + y * y <= r * r + rnd.randint(-1, 1): put(cx + x, cy + y, col)
    for _ in range(8): blob(rnd.randrange(size), rnd.randrange(size), rnd.randint(3, 6), G["dark"])
    for _ in range(8): blob(rnd.randrange(size), rnd.randrange(size), rnd.randint(2, 4), G["mid"])
    for _ in range(180):                                        # grass strokes: dark root, lighter tip
        x, y = rnd.randrange(size), rnd.randrange(size)
        put(x, y, G["dark"]); put(x, y - 1, G["mid"] if rnd.random() < .6 else G["lite"])
        if rnd.random() < .3: put(x + 1, y - 1, G["lite"]); put(x + 1, y - 2, G["tip"])
    for _ in range(2):                                          # pale night flowers
        x, y = rnd.randrange(size), rnd.randrange(size)
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)): put(x + dx, y + dy, G["flower"])
        put(x, y, G["flower2"])
    for _ in range(6):                                          # pebbles
        x, y = rnd.randrange(size), rnd.randrange(size); put(x, y, G["pebble"]); put(x + 1, y, G["dark"])
    return px

tile = ground()
write_png(os.path.join(OUT, "Ground_Graveyard.png"), tile)

# ---------------- scene preview: ground 3x3 + keeper + graves ----------------
S = 192
scene = [[tile[y % 64][x % 64] for x in range(S)] for y in range(S)]
def paste(src_rows, x0, y0):
    for y, row in enumerate(src_rows):
        for x, p in enumerate(row):
            if p and 0 <= x0 + x < S and 0 <= y0 + y < S:
                if len(p) == 4 and p[3] < 255:   # simple alpha blend for the ghost
                    q = scene[y0 + y][x0 + x]; a = p[3] / 255
                    scene[y0 + y][x0 + x] = tuple(round(p[i] * a + q[i] * (1 - a)) for i in range(3)) + (255,)
                else:
                    scene[y0 + y][x0 + x] = p
placements = [("Grave_Village.png", 0, 20, 30), ("Grave_Village_Special.png", 0, 70, 22),
              ("Grave_City.png", 0, 130, 34), ("Grave_City_Special.png", 0, 150, 90),
              ("Grave_Capital.png", 0, 24, 120), ("Grave_Capital_Special.png", 0, 120, 140)]
for name, f, x, y in placements: paste(graves[name][f].px, x, y)
paste(keeper_frames[8].px, 66, 70)        # keeper mid-swing (48x48 frame)
write_png(os.path.join(OUT, "preview_Scene_x4.png"), preview(scene, 4, bg=False))
write_png(os.path.join(OUT, "preview_Graves_x8.png"),
          preview(sheet([graves[n][i] for n in graves for i in range(len(graves[n]))]), 8))
print("ok")
