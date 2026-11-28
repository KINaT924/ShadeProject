"""Undead grave keeper pixel sprites (32x32, PPU 32, facing right, pivot bottom).
Outputs: Keeper_Sheet.png (10 frames: idle x2, walk x4, attack x4), Lantern.png (2 frames, 16x16),
and x8 previews. Pure stdlib PNG writer (no Pillow)."""
import os, struct, zlib, math

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

def hexc(h, a=255):
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

P = {
    "ol": hexc("0b1114"),                     # outline
    "ol2": hexc("d9cfb0"),                    # outer light outline: keeps keeper/graves readable on dark ground
    "r0": hexc("18232a"), "r1": hexc("24353b"), "r2": hexc("354c50"), "r3": hexc("4b6a6a"),  # robe/hood
    "a0": hexc("2c3a3c"), "a1": hexc("47605d"), "a2": hexc("6f8c86"),  # armor plates
    "f0": hexc("138a78"), "f1": hexc("2fd1b5"), "f2": hexc("9effea"),  # spectral flame
    "face": hexc("071014"),
    "w0": hexc("4a3320"), "w1": hexc("74522f"),                        # shovel wood
    "m0": hexc("57636a"), "m1": hexc("8d9ba1"), "m2": hexc("c3d0d4"),  # shovel metal
    "belt": hexc("3d2a1c"), "brass": hexc("a98236"),
    "l0": hexc("1d1e26"), "l1": hexc("373847"), "l2": hexc("5a5c70"),  # lantern frame
}

class Canvas:
    # ox/oy: drawing origin offset, so keeper code keeps 32x32 coordinates inside a bigger frame
    def __init__(self, w, h, ox=0, oy=0): self.w, self.h, self.ox, self.oy = w, h, ox, oy; self.px = [[None] * w for _ in range(h)]
    def set(self, x, y, c):
        x += self.ox; y += self.oy
        if 0 <= x < self.w and 0 <= y < self.h and c is not None: self.px[y][x] = c
    def arc(self, cx, cy, r, a0, a1, cols):
        # crescent smear: cols[0] on the outer edge, inner rows follow
        for k, col in enumerate(cols):
            for s in range(0, 61):
                a = math.radians(a0 + (a1 - a0) * s / 60)
                self.set(round(cx + math.cos(a) * (r - k)), round(cy + math.sin(a) * (r - k)), col)
    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.set(x, y, c)
    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; err = dx + dy
        while True:
            for t in range(thick):
                if dx >= -dy: self.set(x0, y0 + t, c)
                else: self.set(x0 + t, y0, c)
            if x0 == x1 and y0 == y1: break
            e2 = 2 * err
            if e2 >= dy: err += dy; x0 += sx
            if e2 <= dx: err += dx; y0 += sy
    def rows(self, x0, y0, spans, c):
        # spans: list of (start_offset, end_offset) per row
        for i, (a, b) in enumerate(spans): self.rect(x0 + a, y0 + i, x0 + b, y0 + i, c)
    def outline(self, c):
        solid = [[p is not None for p in row] for row in self.px]
        for y in range(self.h):
            for x in range(self.w):
                if solid[y][x]: continue
                for nx, ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if 0 <= nx < self.w and 0 <= ny < self.h and solid[ny][nx]:
                        self.px[y][x] = c; break

def write_png(path, rows):
    h, w = len(rows), len(rows[0])
    raw = b"".join(b"\x00" + b"".join(bytes(p if p else (0, 0, 0, 0)) for p in row) for row in rows)
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

# ---------------- keeper parts ----------------

def flame(c, bob, phase):
    # spectral wisps rising from the hood (flicker by phase)
    # spectral flame streaming backward (left) off the hood, so the facing direction reads at a glance
    tips = [(9, 2), (6, 6), (7, 10)] if phase == 0 else [(8, 1), (5, 7), (7, 9)]
    for x, y in tips:
        c.line(x, y + bob, 12, 7 + bob, P["f0"])
        c.set(x, y + bob, P["f1"])
    c.line(11, 4 + bob, 13, 6 + bob, P["f1"])

def hood_and_body(c, bob, legs):
    b = bob
    # tattered robe (lower body)
    # feet / legs (drawn first so the robe hem overlaps them)
    for (fx, fy) in legs:
        c.rect(fx, fy, fx + 2, fy + 1, P["r0"]); c.set(fx + 2, fy + 1, P["a1"])
    # tattered robe (lower body) reaching down to the feet
    c.rows(9, 17 + b, [(1, 11), (1, 11), (0, 12), (0, 12), (0, 12), (0, 13), (-1, 13), (-1, 14), (-1, 14), (-2, 14), (-2, 15), (-2, 15)], P["r1"])
    c.rect(11, 17 + b, 13, 28 + b, P["r2"])              # front fold light
    c.rect(18, 18 + b, 20, 28 + b, P["r0"])              # back shade
    for x in (7, 10, 13, 16, 19, 22):                    # ragged hem
        c.set(x, 29 + b, P["r1"])
    c.rect(10, 20 + b, 21, 21 + b, P["belt"]); c.set(15, 20 + b, P["brass"]); c.set(15, 21 + b, P["brass"])
    # hood: peaked top, drooping brim over the face
    c.rows(9, 4 + b, [(5, 7), (3, 9), (2, 10), (1, 11), (1, 11), (1, 11), (1, 11), (1, 11), (2, 11), (3, 10)], P["r2"])
    c.rect(10, 7 + b, 12, 12 + b, P["r1"])               # back of hood shade
    c.set(14, 4 + b, P["r3"]); c.set(15, 4 + b, P["r3"]); c.set(17, 5 + b, P["r3"])  # rim light
    c.set(20, 7 + b, P["r2"]); c.set(21, 8 + b, P["r2"])  # brim lip
    # face opening (facing right): dark void with burning eyes
    c.rows(15, 8 + b, [(1, 5), (0, 5), (0, 5), (0, 5), (1, 4)], P["face"])
    c.set(17, 9 + b, P["f2"]); c.set(19, 9 + b, P["f2"]); c.set(18, 10 + b, P["f0"])
    c.set(17, 11 + b, P["f0"]); c.set(18, 11 + b, P["f1"]); c.set(19, 11 + b, P["f0"])   # glowing jaw
    # shoulder plates with small spikes
    c.rows(8, 14 + b, [(1, 15), (0, 16), (0, 16)], P["a1"])
    c.rect(8, 16 + b, 24, 16 + b, P["a0"])
    c.rect(9, 14 + b, 23, 14 + b, P["a2"])
    for x in (10, 14, 21): c.set(x, 13 + b, P["a2"])

def hand(c, x, y):
    c.rect(x, y, x + 1, y + 1, P["f1"]); c.set(x + 1, y, P["f2"])

def shovel(c, hx, hy, bx, by):
    # handle from (hx,hy) to (bx,by); blade centered beyond (bx,by) along the same direction
    c.line(hx, hy, bx, by, P["w1"])
    c.line(hx, hy + 1, bx, by + 1, P["w0"])
    dx, dy = bx - hx, by - hy; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L; px, py = -uy, ux
    for s in range(0, 6):            # blade length
        for t in range(-2, 3):       # blade width
            x = round(bx + ux * (s + 1) + px * t); y = round(by + uy * (s + 1) + py * t)
            col = P["m2"] if t == -2 or s == 5 else (P["m1"] if t < 1 else P["m0"])
            if s == 5 and abs(t) == 2: continue  # rounded tip
            c.set(x, y, col)
    c.set(round(hx - ux * 2), round(hy - uy * 2), P["w1"])  # grip end

def frame(kind, i):
    # 48x48 frame, keeper body stays 32x32 with feet at bottom-center -> pivot Bottom still lands on the feet
    c = Canvas(48, 48, 8, 16)
    bob = 0
    legs = [(11, 30), (16, 30)]
    if kind == "idle":
        bob = i % 2
    elif kind == "walk":
        bob = i % 2
        legs = [[(10, 30), (17, 29)], [(12, 30), (15, 30)], [(14, 29), (13, 30)], [(12, 30), (15, 30)]][i]
    phase = (i % 2)

    flame(c, bob, phase)
    hood_and_body(c, bob, legs)
    if kind in ("idle", "walk"):
        # shovel held in the right hand at the side, blade down near the ground
        sway = [0, 1, 0, -1][i] if kind == "walk" else 0
        shovel(c, 23, 14 + bob, 24 + sway, 23 + bob)
        hand(c, 22, 16 + bob)
    else:
        # swing attack: 0 wind-up behind, 1 rising forward, 2 hit (horizontal, front), 3 follow-through low
        h, b = [((18, 15), (9, 3)), ((21, 13), (25, 1)), ((22, 17), (31, 17)), ((21, 18), (28, 26))][i]
        # smears drawn first so the shovel sits on top of its own trail
        if i == 1:
            c.arc(21, 14, 15, -150, -80, [P["f0"]])
        elif i == 2:
            c.arc(22, 17, 16, -95, 10, [P["f2"], P["f1"], P["f1"], P["f0"]])
        elif i == 3:
            c.arc(22, 17, 14, 10, 50, [P["f0"]])
        shovel(c, h[0], h[1], b[0], b[1])
        hand(c, h[0] - 1, h[1] - 1)
        if i == 2:  # hit spark at the blade
            for x, y in ((38, 13), (39, 17), (38, 21), (40, 15), (40, 19)): c.set(x, y, P["f2"])
    c.outline(P["ol"]); c.outline(P["ol2"])
    return c

def lantern(i):
    c = Canvas(16, 16)
    glow = P["f2"] if i == 0 else P["f1"]
    c.rect(7, 0, 8, 0, P["brass"]); c.set(6, 1, P["brass"]); c.set(9, 1, P["brass"])     # ring
    c.rows(4, 2, [(2, 5), (1, 6), (0, 7)], P["l1"]); c.rect(5, 2, 10, 2, P["l2"])       # cap
    c.rect(4, 5, 11, 11, P["l0"])                                                       # frame
    c.rect(5, 5, 10, 10, P["f0"]); c.rect(6, 6, 9, 9, P["f1"]); c.rect(7, 7, 8, 8, glow)  # soul fire glass
    c.rect(7, 5, 8, 10, P["l1"])                                                        # center bar
    c.set(7, 7, glow)
    c.rect(4, 11, 11, 11, P["brass"])                                                   # brass band
    c.rows(5, 12, [(0, 5), (1, 4), (2, 3)], P["l1"])                                    # base point
    c.outline(P["ol"])
    return c

def sheet(canvases):
    h = canvases[0].h
    return [[p for c in canvases for p in c.px[y]] for y in range(h)]

def preview(rows, scale, bg=True):
    out = []
    for y, row in enumerate(rows):
        line = []
        for x, p in enumerate(row):
            for sx in range(scale):
                if p is None and bg:
                    ck = (((x * scale + sx) // 8) + ((y * scale) // 8)) % 2
                    line.append((44, 52, 66, 255) if ck else (36, 42, 54, 255))
                else:
                    line.append(p)
        for sy in range(scale):
            if bg and any(p is None for p in row):
                l2 = []
                for x, p in enumerate(row):
                    for sx in range(scale):
                        if p is None:
                            ck = (((x * scale + sx) // 8) + ((y * scale + sy) // 8)) % 2
                            l2.append((44, 52, 66, 255) if ck else (36, 42, 54, 255))
                        else:
                            l2.append(p)
                out.append(l2)
            else:
                out.append(line)
    return out

frames = [frame("idle", i) for i in range(2)] + [frame("walk", i) for i in range(4)] + [frame("attack", i) for i in range(4)]
keeper = sheet(frames)
lan = sheet([lantern(0), lantern(1)])
write_png(os.path.join(OUT, "Keeper_Sheet.png"), keeper)
write_png(os.path.join(OUT, "Lantern.png"), lan)
write_png(os.path.join(OUT, "preview_Keeper_Sheet_x8.png"), preview(keeper, 8))
write_png(os.path.join(OUT, "preview_Lantern_x8.png"), preview(lan, 8))

# composite: idle frame + lantern floating at upper-left of the head (lantern is its own object in game)
# lantern kept ~0.9 unit left / ~1.2 unit up from the keeper's feet pivot so its effects don't cover the keeper
comp = Canvas(56, 48)
for y in range(48):
    for x in range(48): comp.set(x + 12, y, frames[0].px[y][x])
lc = lantern(0)
for y in range(16):
    for x in range(16):
        if lc.px[y][x]: comp.set(x + 0, y + 0, lc.px[y][x])
write_png(os.path.join(OUT, "preview_Composite_x10.png"), preview(comp.px, 10))
print("ok", OUT)
write_png(os.path.join(OUT, "preview_Attack_x10.png"), preview(sheet(frames[6:10]), 10))
