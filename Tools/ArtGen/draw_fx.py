"""Lantern weapons, projectiles, hit FX and skill/weapon UI (pixel, same palette as draw_keeper / draw_ui).
World sheets (PPU 32): Lantern_{Wisp,Poison,Moon} (16x16 x2), FX_Wisp (16x16 x4), FX_Poison (64x64 x4), FX_MoonBeam (32x16 x2,
tileable, pivot left), FX_MoonBeam_Start (16x16 x2), FX_Hit (16x16 x3), FX_Crit (24x24 x4), FX_Break (32x32 x5), FX_SoulOrb (8x8 x2).
UI (PPU 25, single): Icon_{Wisp,Poison,Moon,Lock,Energy}, Skill_{Dash,Frenzy,Focus,Harvest}, UI_SkillSlot{,_Disabled}, UI_Circle.
SHEETS below is the single source for frame sizes (install_fx.py reads it). Outputs in out/ + preview_FX_x6.png"""
import os, math, random
from draw_keeper import Canvas, write_png, preview, hexc, OUT, P

C = {k: hexc(v) for k, v in {
    "ol": "0b1114", "bone": "d9cfb0", "bone0": "a39a80", "dirt0": "4a3826", "dirt1": "6e553a",
    "t0": "138a78", "t1": "2fd1b5", "t2": "9effea", "wh": "ffffff",
    "p0": "3a1d4a", "p1": "6b2f8a", "p2": "a457d1", "p3": "e0a8ff",
    "n0": "4a5a7a", "n1": "9fb4d9", "n2": "dbe6ff",
    "au0": "8a6a2a", "au1": "c79e44", "au2": "f0d27a", "r0": "7a2620", "r1": "c0453a", "r2": "ff8a5c",
    "f0": "221e2c", "f1": "2c2838", "f2": "3c3549", "g0": "2a2c33", "g1": "3d4049", "g2": "565a64",
}.items()}
A = lambda k, a: C[k][:3] + (a,)          # same colour, new alpha

def disk(c, cx, cy, r, col, ring=None):
    # filled circle (pixel centres); ring=(r_in) draws only r_in < d <= r
    for y in range(c.h):
        for x in range(c.w):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d <= r and (ring is None or d > ring): c.px[y][x] = col

# ---------------- lanterns (same body as draw_keeper.lantern, glass recoloured) ----------------
def lantern(g0, g1, g2, i):
    c = Canvas(16, 16)
    glow = g2 if i == 0 else g1
    c.rect(7, 0, 8, 0, P["brass"]); c.set(6, 1, P["brass"]); c.set(9, 1, P["brass"])
    c.rows(4, 2, [(2, 5), (1, 6), (0, 7)], P["l1"]); c.rect(5, 2, 10, 2, P["l2"])
    c.rect(4, 5, 11, 11, P["l0"])
    c.rect(5, 5, 10, 10, g0); c.rect(6, 6, 9, 9, g1); c.rect(7, 7, 8, 8, glow)
    c.rect(7, 5, 8, 10, P["l1"]); c.set(7, 7, glow)
    c.rect(4, 11, 11, 11, P["brass"])
    c.rows(5, 12, [(0, 5), (1, 4), (2, 3)], P["l1"])
    c.outline(C["ol"]); return c

LANTERN = {"Wisp": ("t0", "t1", "t2"), "Poison": ("p1", "p2", "p3"), "Moon": ("n1", "n2", "wh")}

# ---------------- projectiles ----------------
def wisp(i):     # homing fireball facing right; trail flickers (code rotates it toward its velocity)
    c = Canvas(16, 16)
    tail = [(1, 8), (2, 7), (3, 9), (4, 8), (5, 7), (5, 9), (6, 8)] if i % 2 == 0 else [(1, 7), (2, 9), (3, 8), (4, 7), (4, 9), (6, 8), (5, 8)]
    for k, (x, y) in enumerate(tail): c.set(x, y, A("t1", 90 + 25 * k))
    disk(c, 10.5, 8.5, 4.2, C["t0"]); disk(c, 10.8, 8.3, 3.2, C["t1"]); disk(c, 11.2, 8.0, 1.8 + 0.3 * (i % 2), C["t2"])
    c.set(11, 7, C["wh"])
    if i >= 2: c.set(9, 4 if i == 2 else 12, A("t2", 200))   # loose spark
    return c

def poison(i):   # thin translucent round puddle, bubbles move per frame (64x64 = 2 unit diameter)
    c = Canvas(64, 64); rnd = random.Random(7)
    disk(c, 32, 32, 30.5, A("p1", 85)); disk(c, 32, 32, 30.5, A("p2", 190), ring=28.5)
    disk(c, 32, 32, 31.5, A("p0", 200), ring=30.5)
    for k in range(6):                    # darker blotches, fixed
        bx, by = 32 + rnd.uniform(-18, 18), 32 + rnd.uniform(-18, 18)
        disk_c = Canvas(64, 64); disk(disk_c, bx, by, rnd.uniform(1.5, 3), A("p2", 70))
        for y in range(64):
            for x in range(64):
                if disk_c.px[y][x] and c.px[y][x]: c.px[y][x] = disk_c.px[y][x]
    rb = random.Random(11)
    bubbles = [(32 + rb.uniform(-20, 20), 32 + rb.uniform(-20, 20), rb.randrange(4)) for _ in range(10)]
    for bx, by, ph in bubbles:           # bubble life: small -> big -> pop ring -> gone
        s = (i + ph) % 4
        x, y = int(bx), int(by)
        if s == 0: c.set(x, y, C["p3"])
        elif s == 1: c.rect(x, y, x + 1, y + 1, C["p3"]); c.set(x, y, C["wh"])
        elif s == 2:
            for dx, dy in ((-1, 0), (2, 0), (0, -1), (1, -1), (0, 2), (1, 2)): c.set(x + dx, y + dy, A("p3", 200))
    return c

def beam(i):     # tileable horizontal moon beam (32 wide), soft edges, drifting sparkles
    c = Canvas(32, 16)
    for x in range(32):
        for y, col in ((3, A("n0", 110)), (4, A("n1", 170)), (5, C["n2"]), (6, C["wh"]), (7, C["wh"]), (8, C["wh"]), (9, C["wh"]),
                       (10, C["n2"]), (11, A("n1", 170)), (12, A("n0", 110))):
            c.set(x, y, col)
    for x in range(0, 32, 8):            # ripple stripes on the core, shifted by frame (period 8 -> seamless tile)
        c.set((x + i * 4) % 32, 6, C["n2"]); c.set((x + 2 + i * 4) % 32, 9, C["n2"])
    for x, y in ((3, 2), (13, 13), (21, 1), (28, 14)):
        c.set((x + i * 5) % 32, y, A("n2", 220))
    return c

def beam_start(i):  # muzzle glow at the lantern end of the beam
    c = Canvas(16, 16)
    disk(c, 8, 8, 7.5 - i, A("n1", 120)); disk(c, 8, 8, 5.2 - i * 0.5, C["n2"]); disk(c, 8, 8, 3, C["wh"])
    for k in range(4):
        a = math.radians(45 + 90 * k + i * 22)
        c.set(int(8 + math.cos(a) * 7), int(8 + math.sin(a) * 7), C["wh"])
    return c

# ---------------- hit feedback ----------------
def hit(i):      # small spark: flash -> rays -> fading dots
    c = Canvas(16, 16); r = [2, 5, 7][i]
    if i == 0: disk(c, 8, 8, 3, C["wh"]); disk(c, 8, 8, 1.5, C["t2"])
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        for t in range(max(0, r - 3), r):
            col = C["wh"] if i < 2 and t >= r - 1 else C["t1"]
            if i == 2 and t < r - 1: continue
            c.set(int(8 + math.cos(a) * t), int(8 + math.sin(a) * t), col)
    if i == 1: disk(c, 8, 8, 2, C["t2"])
    return c

def crit(i):     # bigger gold/red star burst
    c = Canvas(24, 24); r = [4, 8, 10, 11][i]
    if i < 2: disk(c, 12, 12, 5 - i * 2, C["wh"]); disk(c, 12, 12, 3 - i, C["au2"])
    for k in range(8):
        a = math.radians(45 * k); L = r if k % 2 == 0 else r - 3
        for t in range(max(1, L - 5), L):
            col = [C["wh"], C["au2"], C["au1"], C["r1"]][min(3, i + (t < L - 3))]
            if i == 3 and t < L - 2: continue
            c.set(int(12 + math.cos(a) * t), int(12 + math.sin(a) * t), col)
    if i == 2:
        for k in range(8): c.set(int(12 + math.cos(math.radians(22.5 + 45 * k)) * 6), int(12 + math.sin(math.radians(22.5 + 45 * k)) * 6), C["r2"])
    return c

def brk(i):      # grave break: dust puff ring + flying chunks, 5 frames
    c = Canvas(32, 32); rnd = random.Random(3)
    puff = [3, 6, 9, 11, 12][i]; a_d = [230, 200, 160, 110, 60][i]
    for k in range(10):
        ang = math.radians(k * 36 + rnd.uniform(-10, 10))
        disk_r = [2.5, 3.5, 4, 4, 3.5][i]
        cx, cy = 16 + math.cos(ang) * puff, 20 + math.sin(ang) * puff * 0.55
        tmp = Canvas(32, 32); disk(tmp, cx, cy, disk_r, A("bone0", a_d))
        for y in range(32):
            for x in range(32):
                if tmp.px[y][x] and c.px[y][x] is None: c.px[y][x] = tmp.px[y][x]
    rc = random.Random(5)
    for k in range(7):                   # chunks: arc up then fall
        ang = math.radians(rc.uniform(200, 340)); v = rc.uniform(3, 4.5)
        x = 16 + math.cos(ang) * v * (i + 1); y = 20 + math.sin(ang) * v * (i + 1) + 0.9 * (i + 1) ** 2
        if 0 <= y < 32 and i < 4:
            col = C["dirt1"] if k % 2 else C["bone"]
            c.rect(int(x), int(y), int(x) + (1 if k % 3 == 0 else 0), int(y), col)
    if i == 0: disk(c, 16, 20, 4, C["wh"])
    return c

def soul_orb(i):  # small soul that flies to the HUD
    c = Canvas(8, 8)
    disk(c, 4, 4, 3.6, A("t1", 150)); disk(c, 4, 4, 2.4 + 0.4 * i, C["t1"]); disk(c, 4, 4, 1.3, C["t2"]); c.set(3, 3, C["wh"])
    return c

# ---------------- UI icons (16x16) ----------------
def ui(fn):
    c = Canvas(16, 16); fn(c); c.outline(C["ol"]); return c

def ic_wisp(c):
    disk(c, 8.5, 9.5, 5, C["t0"]); disk(c, 8.5, 9.8, 3.8, C["t1"]); disk(c, 8.6, 10.2, 2, C["t2"])
    c.rows(7, 1, [(1, 2), (0, 2), (0, 3), (-1, 3)], C["t1"]); c.set(8, 3, C["t2"])
    c.set(7, 10, C["ol"]); c.set(10, 10, C["ol"])

def ic_poison(c):   # flask with purple liquid and bubble
    c.rect(6, 1, 9, 1, C["bone0"]); c.rect(6, 2, 9, 4, A("n1", 255))
    disk(c, 8, 10, 5.5, C["n1"]); disk(c, 8, 10, 4.5, C["p1"])
    c.rect(4, 8, 12, 8, C["p2"]); c.set(6, 11, C["p3"]); c.rect(9, 12, 10, 13, C["p3"]); c.set(5, 7, C["n2"])

def ic_moon(c):     # crescent moon + beam
    disk(c, 7, 7, 5.5, C["n2"])
    tmp = Canvas(16, 16); disk(tmp, 9.3, 5.6, 4.6, 1)
    for y in range(16):
        for x in range(16):
            if tmp.px[y][x]: c.px[y][x] = None
    c.rect(3, 13, 14, 14, C["n1"]); c.rect(3, 13, 14, 13, C["wh"]); c.set(4, 5, C["wh"])

def ic_lock(c):
    c.rect(5, 2, 10, 2, C["g2"]); c.rect(4, 3, 4, 7, C["g2"]); c.rect(11, 3, 11, 7, C["g2"])
    c.rect(3, 7, 12, 14, C["au1"]); c.rect(3, 7, 12, 7, C["au2"]); c.rect(3, 14, 12, 14, C["au0"])
    c.rect(7, 9, 8, 12, C["ol"])

def ic_energy(c):   # action point: soul bolt
    pts = [(9, 1), (8, 2), (7, 3), (6, 4), (5, 5), (4, 6), (4, 7), (7, 7), (6, 8), (5, 9), (5, 10), (4, 11), (4, 12), (3, 14)]
    for x, y in pts: c.rect(x, y, x + 2, y, C["t1"])
    c.rect(4, 7, 10, 7, C["t1"]); c.rect(9, 6, 11, 6, C["t1"])
    for x, y in ((9, 2), (8, 3), (7, 4), (6, 5), (8, 8), (7, 9), (6, 10), (5, 12)): c.set(x, y, C["t2"])

def sk_dash(c):     # winged boot = move speed
    c.rect(5, 4, 8, 11, C["dirt1"]); c.rect(5, 11, 12, 13, C["dirt1"]); c.rect(5, 13, 12, 13, C["dirt0"]); c.rect(5, 4, 8, 4, C["au1"])
    for k, y in enumerate((3, 5, 7)): c.rect(1 + k, y, 4, y, C["bone"])
    c.rect(9, 5, 12, 5, C["wh"]); c.rect(10, 7, 13, 7, C["bone"])

def sk_frenzy(c):   # red flaming shovel = attack speed
    c.line(3, 13, 9, 7, C["r1"], 2); c.rows(9, 2, [(2, 3), (1, 4), (0, 5), (0, 5), (1, 4)], C["r2"])
    for x, y in ((3, 4), (2, 6), (5, 2), (13, 9), (12, 11)): c.set(x, y, C["au2"])
    c.set(11, 2, C["wh"])

def sk_focus(c):    # eye = crit
    c.rows(2, 5, [(3, 9), (1, 11), (0, 12), (0, 12), (1, 11), (3, 9)], C["bone"])
    disk(c, 8, 8, 3, C["au1"]); disk(c, 8, 8, 1.6, C["ol"]); c.set(7, 7, C["wh"])
    c.rect(7, 1, 8, 3, C["au2"]); c.rect(7, 13, 8, 14, C["au2"])

def sk_harvest(c):  # pile of souls + x2 sparkle = soul reward
    for cx, cy in ((5, 11), (11, 11), (8, 7)):
        disk(c, cx, cy, 3.2, C["t1"]); disk(c, cx - 0.3, cy - 0.3, 1.6, C["t2"])
    c.rect(1, 14, 14, 14, C["au1"]); c.set(13, 3, C["au2"]); c.set(12, 2, C["au2"]); c.set(14, 2, C["au2"]); c.set(13, 1, C["au2"]); c.set(13, 4, C["au2"])

def skill_slot(disabled):   # round button frame 24x24 (used as Simple, not sliced)
    c = Canvas(24, 24)
    fill, hi, lo = (C["g1"], C["g2"], C["g0"]) if disabled else (C["f1"], C["bone0"], C["f0"])
    disk(c, 12, 12, 11.5, C["ol"]); disk(c, 12, 12, 10.5, lo)
    tmp = Canvas(24, 24); disk(tmp, 11.5, 11.5, 10.5, 1)
    for y in range(24):
        for x in range(24):
            if tmp.px[y][x] and c.px[y][x] == lo and x + y < 22: c.px[y][x] = hi   # light top-left bevel
    disk(c, 12, 12, 9.2, fill)
    c.set(12, 2, C["g2"] if disabled else C["au1"])
    return c

def circle():
    c = Canvas(24, 24); disk(c, 12, 12, 11.5, C["wh"]); return c

# name: (frames list, frame w, frame h, pivot (x, y) in 0..1, kind) ; kind world = PPU 32, ui = PPU 25
SHEETS = {
    **{f"Lantern_{n}": ([lantern(*(C[k] for k in ks), i) for i in range(2)], 16, 16, (0.5, 0.5), "world") for n, ks in LANTERN.items()},
    "FX_Wisp": ([wisp(i) for i in range(4)], 16, 16, (0.6875, 0.5), "world"),        # pivot on the fireball head
    "FX_Poison": ([poison(i) for i in range(4)], 64, 64, (0.5, 0.5), "world"),
    "FX_MoonBeam": ([beam(i) for i in range(2)], 32, 16, (0.0, 0.5), "world"),        # pivot left: scale/tiling grows away from lantern
    "FX_MoonBeam_Start": ([beam_start(i) for i in range(2)], 16, 16, (0.5, 0.5), "world"),
    "FX_Hit": ([hit(i) for i in range(3)], 16, 16, (0.5, 0.5), "world"),
    "FX_Crit": ([crit(i) for i in range(4)], 24, 24, (0.5, 0.5), "world"),
    "FX_Break": ([brk(i) for i in range(5)], 32, 32, (0.5, 0.375), "world"),          # pivot at the grave base (y=20 of 32, from top)
    "FX_SoulOrb": ([soul_orb(i) for i in range(2)], 8, 8, (0.5, 0.5), "world"),
    "Icon_Wisp": ([ui(ic_wisp)], 16, 16, (0.5, 0.5), "ui"), "Icon_Poison": ([ui(ic_poison)], 16, 16, (0.5, 0.5), "ui"),
    "Icon_Moon": ([ui(ic_moon)], 16, 16, (0.5, 0.5), "ui"), "Icon_Lock": ([ui(ic_lock)], 16, 16, (0.5, 0.5), "ui"),
    "Icon_Energy": ([ui(ic_energy)], 16, 16, (0.5, 0.5), "ui"),
    "Skill_Dash": ([ui(sk_dash)], 16, 16, (0.5, 0.5), "ui"), "Skill_Frenzy": ([ui(sk_frenzy)], 16, 16, (0.5, 0.5), "ui"),
    "Skill_Focus": ([ui(sk_focus)], 16, 16, (0.5, 0.5), "ui"), "Skill_Harvest": ([ui(sk_harvest)], 16, 16, (0.5, 0.5), "ui"),
    "UI_SkillSlot": ([skill_slot(False)], 24, 24, (0.5, 0.5), "ui"), "UI_SkillSlot_Disabled": ([skill_slot(True)], 24, 24, (0.5, 0.5), "ui"),
    "UI_Circle": ([circle()], 24, 24, (0.5, 0.5), "ui"),
}

if __name__ == "__main__":
    strips = {}
    for name, (frames, w, h, _, _) in SHEETS.items():
        assert all(f.w == w and f.h == h for f in frames), name
        rows = [[p for f in frames for p in f.px[y]] for y in range(h)]
        assert any(p for r in rows for p in r), name + " is empty"
        write_png(os.path.join(OUT, name + ".png"), rows); strips[name] = rows
    # preview: every sheet on its own row, 1px gap
    W = max(len(r[0]) for r in strips.values()) + 2
    img = []
    for rows in strips.values():
        for r in rows: img.append(r + [None] * (W - len(r)))
        img.append([None] * W)
    write_png(os.path.join(OUT, "preview_FX_x6.png"), preview(img, 6))
    print("fx ok", len(SHEETS), "sheets")
