"""Region maps: 3 seamless 64x64 ground tiles + fantasy props per region, and a side-by-side scene preview.
Village = rural night grass, City = cobblestone + iron/lamps, Capital = marble flagstones + hedges/banners."""
import os, random
from draw_keeper import Canvas, write_png, preview, hexc, frames as keeper_frames, OUT
from draw_graves import C, graves, tile as village_tile

K = {k: hexc(v) for k, v in {
    "i0": "1f232c", "i1": "3a4150", "i2": "5d6678",                    # wrought iron
    "t0": "221c18", "t1": "3a3029", "t2": "54463a", "hollow": "120e0c",  # dead bark
    "v0": "6b4c9a", "v1": "9b7fd0", "v2": "d9c8ff",                    # violet magic (mushroom, crystal)
    "h0": "16291e", "h1": "1f3a2a", "h2": "2c5239", "h3": "3f6b48",      # trimmed hedge
    "r0": "4a1620", "r1": "6e2330", "r2": "93324a",                    # royal banner
}.items()}

# ---------------- ground tiles (all wrap -> seamless) ----------------
def cobble(size=64, seed=3):
    # staggered 16x8 stones, mortar gaps, moss in some joints
    rnd = random.Random(seed)
    T = {k: hexc(v) for k, v in {"mortar": "1a1d24", "a": "3a3f4c", "b": "434957", "c": "4c5363",
                                  "hi": "5d6577", "sh": "2c3039", "moss": "2f4a33", "crack": "262a33"}.items()}
    px = [[T["mortar"]] * size for _ in range(size)]
    def put(x, y, col): px[y % size][x % size] = col
    for r in range(size // 8):
        # irregular widths per row (sum 64) + rounded corners -> reads as street paving, not a brick wall
        x0, off = rnd.randrange(16), 0
        while off < size:
            w = min(rnd.choice((8, 10, 12)), size - off)
            if size - off - w < 8: w = size - off
            y0, col = r * 8, T[rnd.choice("abc")]
            for y in range(7):
                for x in range(w - 1):
                    if (x in (0, w - 2)) and (y in (0, 6)): continue
                    put(x0 + off + x, y0 + y, col)
            for x in range(1, w - 2): put(x0 + off + x, y0, T["hi"]); put(x0 + off + x, y0 + 6, T["sh"])
            if rnd.random() < .3: put(x0 + off + w - 1, y0 + 3, T["moss"]); put(x0 + off + w - 1, y0 + 4, T["moss"])
            off += w
    return px

def marble(size=64, seed=5):
    # 32x32 checkered slabs with dim gold seams and a gold diamond at every corner
    rnd = random.Random(seed)
    T = {k: hexc(v) for k, v in {"a": "2b2f3d", "b": "333848", "vein": "3d4356", "vein2": "262a36",
                                  "seam": "51472f", "gem": "a0823e", "hi": "3a4052"}.items()}
    px = [[T["a"] if ((x // 32) + (y // 32)) % 2 == 0 else T["b"] for x in range(size)] for y in range(size)]
    def put(x, y, col): px[y % size][x % size] = col
    for _ in range(6):                                       # soft veins
        x, y, col = rnd.randrange(size), rnd.randrange(size), T[rnd.choice(["vein", "vein2"])]
        for _ in range(rnd.randint(8, 16)): put(x, y, col); x += rnd.choice((1, 1, 0)); y += rnd.choice((1, 0, -1))
    for s in range(0, size, 32):
        for t in range(size): put(s, t, T["seam"]); put(t, s, T["seam"]); put(s + 1, t, T["hi"]); put(t, s + 1, T["hi"])
    for s in range(0, size, 32):
        for t in range(0, size, 32):
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)): put(s + dx, t + dy, T["gem"])
    return px

# ---------------- props (pivot Bottom, outlined) ----------------
def wood_fence():
    c = Canvas(32, 20)
    c.rect(0, 7, 31, 8, C["w1"]); c.rect(0, 8, 31, 8, C["w0"]); c.rect(0, 13, 31, 14, C["w1"]); c.rect(0, 14, 31, 14, C["w0"])
    for i, x in enumerate((1, 7, 13, 19, 25)):
        top = 8 if i == 3 else 3                             # one broken picket = neglected country graveyard
        c.rect(x, top, x + 2, 18, C["w1"]); c.rect(x, top, x, 18, C["w2"]); c.rect(x + 2, top, x + 2, 18, C["w0"])
        if i != 3: c.set(x + 1, top - 1, C["w1"])
    c.outline(C["ol"]); return c

def dead_tree():
    c = Canvas(32, 48)
    c.rect(12, 44, 19, 45, K["t1"]); c.line(13, 45, 10, 46, K["t1"]); c.line(18, 45, 21, 46, K["t1"])
    c.rect(14, 24, 17, 45, K["t1"]); c.rect(17, 24, 17, 45, K["t0"]); c.rect(14, 26, 14, 44, K["t2"])
    c.rect(15, 32, 16, 34, K["hollow"])
    c.line(15, 25, 8, 14, K["t1"], 2); c.line(16, 24, 22, 12, K["t1"], 2); c.line(15, 24, 15, 10, K["t1"])
    c.line(9, 15, 4, 10, K["t1"]); c.line(8, 14, 9, 7, K["t1"]); c.line(21, 13, 26, 8, K["t1"])
    c.line(22, 12, 20, 5, K["t1"]); c.line(15, 10, 13, 4, K["t1"])
    c.line(26, 9, 26, 12, C["rope"]); c.set(26, 13, C["f1"]); c.set(26, 14, C["f0"])   # hanging soul charm
    c.outline(C["ol"]); return c

def mushrooms():
    c = Canvas(16, 16)
    for cx, top, r, sh in ((5, 5, 3, 6), (11, 8, 2, 4), (2, 11, 1, 2)):
        c.rect(cx - 1 + (r == 1), top + 2, cx, top + 2 + sh, C["b2"])
        spans = [(1, 2 * r - 1), (0, 2 * r)] + ([(0, 2 * r)] if r > 1 else [])
        c.rows(cx - r, top, spans, K["v1"]); c.rect(cx - r, top + len(spans) - 1, cx + r, top + len(spans) - 1, K["v0"])
        c.set(cx - r + 1, top, K["v2"])
    c.outline(C["ol"]); return c

def iron_fence():
    c = Canvas(32, 24)
    c.rect(0, 20, 31, 22, C["s1"]); c.rect(0, 20, 31, 20, C["s2"])
    for x in range(1, 32, 4):
        c.rect(x, 5, x, 19, K["i1"]); c.set(x, 3, K["i2"]); c.rect(x - 1, 4, x + 1, 4, K["i1"]); c.set(x, 4, K["i2"])
    c.rect(0, 7, 31, 7, K["i1"]); c.rect(0, 8, 31, 8, K["i0"]); c.rect(0, 17, 31, 17, K["i1"])
    for x in range(3, 32, 8): c.set(x, 10, K["i2"]); c.set(x, 11, K["i1"]); c.set(x, 12, K["i2"])  # scroll ornaments
    c.outline(C["ol"]); return c

def street_lamp():
    c = Canvas(16, 48)
    c.rect(4, 42, 11, 46, C["s1"]); c.rect(4, 42, 11, 42, C["s2"]); c.rect(5, 40, 10, 41, K["i1"])
    c.rect(7, 12, 8, 40, K["i1"]); c.rect(8, 12, 8, 40, K["i0"]); c.rect(6, 24, 9, 25, K["i2"])
    c.rows(4, 2, [(3, 4), (2, 5), (1, 6), (0, 7)], K["i1"]); c.rect(7, 1, 8, 1, K["i2"])
    c.rect(4, 6, 11, 11, K["i0"]); c.rect(5, 6, 10, 11, C["f0"]); c.rect(6, 7, 9, 10, C["f1"]); c.rect(7, 8, 8, 9, C["f2"])  # soul-fire glass
    c.rect(5, 12, 10, 12, K["i1"])
    c.outline(C["ol"]); return c

def hedge():
    c = Canvas(32, 24)
    rnd = random.Random(11)
    c.rect(2, 18, 29, 22, C["n1"]); c.rect(2, 18, 29, 18, C["au0"]); c.rect(2, 22, 29, 22, C["n0"])   # marble planter
    c.rows(3, 3, [(2, 23), (1, 24)] + [(0, 25)] * 11 + [(1, 24)], K["h1"])
    c.rect(4, 13, 27, 16, K["h0"]); c.rect(5, 4, 26, 5, K["h2"]); c.rect(7, 4, 24, 4, K["h3"])
    for _ in range(26): c.set(rnd.randint(5, 26), rnd.randint(6, 12), K[rnd.choice(["h2", "h2", "h0"])])
    c.outline(C["ol"]); return c

def obelisk():
    c = Canvas(16, 48)
    c.rect(2, 42, 13, 46, C["n1"]); c.rect(2, 42, 13, 42, C["au1"]); c.rect(3, 40, 12, 41, C["n2"])
    c.rows(6, 11, [(1, 2), (0, 3), (0, 3)], C["n3"])
    for y in range(14, 40):
        half = 2 + (y - 14) // 9
        c.rect(8 - half, y, 7 + half, y, C["n2"]); c.set(8 - half, y, C["n3"]); c.set(7 + half, y, C["n1"])
    for x, y in ((7, 20), (8, 21), (7, 22), (8, 23), (7, 29), (8, 29), (7, 30)): c.set(x, y, C["au2"])   # glowing rune
    c.rows(6, 1, [(1, 2), (0, 3), (0, 3), (0, 3), (1, 2)], K["v1"]); c.set(7, 2, K["v2"]); c.rect(6, 4, 9, 4, K["v0"])  # floating crystal
    c.set(3, 3, K["v2"]); c.set(12, 6, K["v2"])
    c.outline(C["ol"]); return c

def banner():
    c = Canvas(16, 48)
    c.rect(0, 44, 5, 46, C["n1"]); c.rect(0, 44, 5, 44, C["n2"])
    c.rect(2, 3, 3, 43, K["i1"]); c.rect(3, 3, 3, 43, K["i0"]); c.rect(1, 1, 4, 2, C["au1"]); c.set(2, 1, C["au2"])
    c.rect(3, 5, 13, 5, C["au0"])
    c.rect(5, 6, 13, 30, K["r1"]); c.rect(13, 6, 13, 30, K["r0"]); c.rect(5, 6, 5, 30, K["r2"])
    c.rows(5, 31, [(0, 3), (0, 2), (0, 1), (0, 0)], K["r1"]); c.rows(10, 31, [(0, 3), (1, 3), (2, 3), (3, 3)], K["r1"])  # swallowtail
    c.rect(6, 7, 12, 7, C["au1"]); c.rect(6, 29, 12, 29, C["au1"])
    c.rect(8, 15, 10, 19, C["au1"]); c.set(7, 14, C["au1"]); c.set(9, 13, C["au2"]); c.set(11, 14, C["au1"]); c.rect(7, 20, 11, 20, C["au0"])  # crown crest
    c.outline(C["ol"]); return c

grounds = {"Ground_Village.png": village_tile, "Ground_City.png": cobble(), "Ground_Capital.png": marble()}
props = {
    "Prop_Village_Fence.png": wood_fence(), "Prop_Village_DeadTree.png": dead_tree(), "Prop_Village_Mushroom.png": mushrooms(),
    "Prop_City_IronFence.png": iron_fence(), "Prop_City_StreetLamp.png": street_lamp(),
    "Prop_Capital_Hedge.png": hedge(), "Prop_Capital_Obelisk.png": obelisk(), "Prop_Capital_Banner.png": banner(),
}
for n, px in grounds.items(): write_png(os.path.join(OUT, n), px)
for n, c in props.items(): write_png(os.path.join(OUT, n), c.px)

# ---------------- scene previews: 192x256 per region, y-sorted like Custom Axis (0,1,0) ----------------
W, H = 192, 256
def scene(ground, items):
    img = [[ground[y % 64][x % 64] for x in range(W)] for y in range(H)]
    for px, x0, y0 in sorted(items, key=lambda it: it[2] + len(it[0])):
        for y, row in enumerate(px):
            for x, p in enumerate(row):
                if p and 0 <= x0 + x < W and 0 <= y0 + y < H:
                    q = img[y0 + y][x0 + x]; a = p[3] / 255
                    img[y0 + y][x0 + x] = tuple(round(p[i] * a + q[i] * (1 - a)) for i in range(3)) + (255,)
    return img

P_ = lambda n: props[n].px
G_ = lambda n, f=0: graves[n][f].px
keeper = keeper_frames[8].px
village = scene(grounds["Ground_Village.png"],
    [(P_("Prop_Village_Fence.png"), x, 4) for x in range(0, W, 32)] +
    [(P_("Prop_Village_DeadTree.png"), 2, 40), (P_("Prop_Village_DeadTree.png"), 156, 180),
     (P_("Prop_Village_Mushroom.png"), 92, 60), (P_("Prop_Village_Mushroom.png"), 20, 214), (P_("Prop_Village_Mushroom.png"), 150, 120),
     (G_("Grave_Village.png"), 44, 50), (G_("Grave_Village.png"), 130, 70), (G_("Grave_Village.png"), 36, 160),
     (G_("Grave_Village.png"), 110, 196), (G_("Grave_Village_Special.png"), 120, 130), (keeper, 64, 96)])
city = scene(grounds["Ground_City.png"],
    [(P_("Prop_City_IronFence.png"), x, 2) for x in range(0, W, 32)] +
    [(P_("Prop_City_StreetLamp.png"), 8, 60), (P_("Prop_City_StreetLamp.png"), 168, 150), (P_("Prop_City_StreetLamp.png"), 88, 200),
     (G_("Grave_City.png"), 40, 44), (G_("Grave_City.png"), 120, 48), (G_("Grave_City.png"), 30, 150),
     (G_("Grave_City.png"), 130, 200), (G_("Grave_City_Special.png"), 124, 120), (keeper, 64, 96)])
capital = scene(grounds["Ground_Capital.png"],
    [(P_("Prop_Capital_Hedge.png"), x, 2) for x in (0, 40, 120, 160)] +
    [(P_("Prop_Capital_Banner.png"), 84, 0), (P_("Prop_Capital_Obelisk.png"), 8, 110), (P_("Prop_Capital_Obelisk.png"), 168, 110),
     (P_("Prop_Capital_Hedge.png"), 0, 220), (P_("Prop_Capital_Hedge.png"), 160, 220),
     (G_("Grave_Capital.png"), 36, 50), (G_("Grave_Capital.png"), 124, 50), (G_("Grave_Capital.png"), 40, 170),
     (G_("Grave_Capital.png"), 120, 180), (G_("Grave_Capital_Special.png"), 118, 116), (keeper, 64, 96)])

gap = [hexc("0b1114")] * 6
combo = [village[y] + gap + city[y] + gap + capital[y] for y in range(H)]
write_png(os.path.join(OUT, "preview_Regions_x3.png"), preview(combo, 3, bg=False))
write_png(os.path.join(OUT, "preview_Props_x8.png"),
          preview([[p for c in props.values() for p in (c.px[y - 48 + c.h] if y >= 48 - c.h else [None] * c.w)] for y in range(48)], 6))
print("maps ok")
