"""App icon: grave keeper front-facing bust (32x32 logical px, x16 -> 512x512 PNG).
Reuses draw_keeper's palette / Canvas / PNG writer (importing it also regenerates its out/ files, same content).
Output: out/App_Icon.png. Usage: python draw_icon.py"""
import os, math
from draw_keeper import P, Canvas, write_png, OUT

N, S = 32, 16                                   # logical size, upscale

# ---- spectral flames behind the hood (own canvas, dark outline only so they stay soft) ----
fl = Canvas(N, N)
def wisp(cx, base, h, lean):
    # teardrop flame: 3px wide at the base, tapering to a bright tip, leaning sideways
    for i in range(h):
        y = base - i; x = cx + round(lean * i / h); w = 1 if i < h * 0.6 else 0
        col = P["f0"] if i < h * 0.4 else (P["f1"] if i < h - 1 else P["f2"])
        fl.rect(x - w, y, x + w, y, col)
for cx, base, h, lean in ((10, 11, 8, -3), (21, 11, 8, 3), (7, 15, 6, -2), (24, 15, 6, 2)):
    wisp(cx, base, h, lean)
fl.outline(P["ol"])

# ---- keeper bust (transparent canvas, outlined like the in-game sprite) ----
k = Canvas(N, N)
# armor shoulders + robe (bust is cut at the bottom edge)
k.rect(6, 21, 25, 21, P["a2"]); k.rect(5, 22, 26, 22, P["a1"]); k.rect(4, 23, 27, 23, P["a1"]); k.rect(4, 24, 27, 24, P["a0"])
k.set(6, 20, P["a2"]); k.set(25, 20, P["a2"]); k.set(10, 20, P["a2"]); k.set(21, 20, P["a2"])     # small spikes
k.rect(5, 25, 26, 31, P["r1"]); k.rect(14, 25, 17, 31, P["r2"]); k.rect(5, 25, 7, 31, P["r0"])   # robe, front fold, side shade
k.rect(6, 28, 25, 29, P["belt"]); k.rect(15, 28, 16, 29, P["brass"])
# hood: peaked top, wide brim around the face
hood = {4: (15, 16), 5: (14, 17), 6: (13, 18), 7: (12, 19), 8: (11, 20), 9: (10, 21), 10: (10, 21)}
for y in range(11, 21): hood[y] = (9, 22)
for y, (a, b) in hood.items(): k.rect(a, y, b, y, P["r2"])
for y in range(11, 21): k.rect(9, y, 10, y, P["r1"]); k.set(22, y, P["r3"])     # left shade, right rim light
for x, y in ((16, 4), (17, 5), (18, 6), (19, 7), (20, 8)): k.set(x, y, P["r3"])
k.rect(12, 21, 19, 21, P["r0"])                                                   # neck shadow under the hood
k.rect(13, 10, 18, 10, P["r1"])                                                   # brim shadow over the face
# face void with burning eyes and glowing jaw
face = {11: (13, 18), 12: (12, 19), 13: (12, 19), 14: (12, 19), 15: (12, 19), 16: (12, 19), 17: (12, 19), 18: (13, 18), 19: (14, 17)}
for y, (a, b) in face.items(): k.rect(a, y, b, y, P["face"])
for x, y, c in ((13, 14, "f2"), (14, 14, "f2"), (14, 15, "f1"), (13, 13, "f0"),
                (17, 14, "f2"), (18, 14, "f2"), (17, 15, "f1"), (18, 13, "f0"),
                (14, 17, "f0"), (15, 17, "f1"), (16, 17, "f1"), (17, 17, "f0"), (15, 18, "f0"), (16, 18, "f0")):
    k.set(x, y, P[c])
k.outline(P["ol"]); k.outline(P["ol2"])

# ---- background: night gradient + dithered teal glow behind the head + a few soul sparks ----
def bg(x, y):
    t = y / (N - 1)
    base = [round(10 + 14 * t), round(18 + 22 * t), round(24 + 20 * t)]
    d = math.hypot(x - 15.5, y - 13)
    if d < 9 or (d < 12 and (x + y) % 2 == 0):                  # inner glow, then checker-dither falloff
        base = [base[0] + 6, base[1] + 30, base[2] + 28]
    return (*base, 255)
img = [[bg(x, y) for x in range(N)] for y in range(N)]
for x, y in ((3, 4), (28, 9), (4, 15), (27, 16), (2, 10)): img[y][x] = P["f0"]
for layer in (fl, k):                               # flames behind, keeper on top
    for y in range(N):
        for x in range(N):
            if layer.px[y][x]: img[y][x] = layer.px[y][x]

big = [[img[y // S][x // S] for x in range(N * S)] for y in range(N * S)]
write_png(os.path.join(OUT, "App_Icon.png"), big)
assert len(big) == 512 and len(big[0]) == 512
print("icon ok", os.path.join(OUT, "App_Icon.png"))
