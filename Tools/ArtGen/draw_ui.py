"""UI kit (pixel, matches the map palette). 9-slice frames + 16x16 icons + a mock HUD preview at 288x512 (game px).
Outputs in out/: UI_Panel, UI_Slot, UI_Button_{Normal,Pressed,Disabled}, Icon_{Soul,Atk,Speed,Cri}, preview_UI_*.png"""
import os
from draw_keeper import Canvas, write_png, preview, hexc, OUT
from draw_graves import tile as village_tile

U = {k: hexc(v) for k, v in {
    "ol": "0b1114", "bone": "d9cfb0", "bone0": "a39a80",
    "f0": "221e2c", "f1": "2c2838", "f2": "3c3549",            # panel fills (night violet, same as capital stone)
    "au0": "8a6a2a", "au1": "c79e44", "au2": "f0d27a",          # gold
    "t0": "138a78", "t1": "2fd1b5", "t2": "9effea",             # soul teal
    "b0": "1f4a44", "b1": "2c6b61", "b2": "3f8f80",             # button teal stone
    "g0": "2a2c33", "g1": "3d4049", "g2": "565a64",             # disabled grey
    "w0": "4a3320", "w1": "74522f", "m1": "8d9ba1", "m2": "c3d0d4",
    "r1": "c0453a", "r2": "ff8a5c",
}.items()}

def frame9(w, h, fill, edge_hi, edge_lo, rivet=True):
    # 1px dark outline, 1px bevel (light top/left, dark bottom/right), fill, gold corner rivets
    c = Canvas(w, h)
    c.rect(1, 0, w - 2, h - 1, U["ol"]); c.rect(0, 1, w - 1, h - 2, U["ol"])
    c.rect(1, 1, w - 2, h - 2, fill)
    c.rect(2, 1, w - 3, 1, edge_hi); c.rect(1, 2, 1, h - 3, edge_hi)
    c.rect(2, h - 2, w - 3, h - 2, edge_lo); c.rect(w - 2, 2, w - 2, h - 3, edge_lo)
    if rivet:
        for x, y in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)): c.set(x, y, U["au1"])
    return c

def panel():   # main window / top bar: border 6
    c = frame9(24, 24, U["f0"], U["bone0"], U["f2"])
    c.rect(3, 3, 20, 3, U["f1"])                              # inner shadow line under the top bevel
    return c

def slot():    # list row inside a panel: border 4, no rivets
    return frame9(16, 16, U["f1"], U["f2"], U["f0"], rivet=False)

def button(state):  # border 6 (left/right) x 5 (top/bottom); pressed = 1px lower, no top highlight
    fill, hi, lo = {"Normal": (U["b1"], U["t1"], U["b0"]), "Pressed": (U["b0"], U["b1"], U["b0"]),
                    "Disabled": (U["g1"], U["g2"], U["g0"])}[state]
    c = Canvas(24, 16)
    off = 1 if state == "Pressed" else 0
    f = frame9(24, 15, fill, hi, lo, rivet=False)
    for y in range(15):
        for x in range(24): c.set(x, y + off, f.px[y][x])
    if state != "Pressed": c.rect(1, 15, 22, 15, U["ol"])   # base lip gives the 3D press depth
    gold = U["g2"] if state == "Disabled" else U["au1"]
    for x, y in ((2, 2 + off), (21, 2 + off)): c.set(x, y, gold)
    return c

def icon_soul():
    c = Canvas(16, 16)
    c.rows(4, 5, [(3, 5), (2, 6), (1, 7), (0, 8), (0, 8), (0, 8), (1, 7), (2, 6), (3, 5)], U["t0"])
    c.rows(5, 6, [(2, 4), (1, 5), (0, 6), (0, 6), (0, 6), (1, 5), (2, 4)], U["t1"])
    c.rows(6, 1, [(2, 2), (1, 2), (1, 3), (0, 3)], U["t1"])   # solid flame tip leaning right
    c.rect(7, 8, 9, 10, U["t2"]); c.set(6, 9, U["t2"])
    c.set(7, 9, U["ol"]); c.set(9, 9, U["ol"])               # tiny face, same as keeper flame
    c.outline(U["ol"]); return c

def icon_atk():   # shovel
    c = Canvas(16, 16)
    c.line(3, 12, 9, 6, U["w1"], 2); c.set(2, 13, U["w0"]); c.set(3, 13, U["w0"])
    c.rows(9, 2, [(2, 3), (1, 4), (0, 5), (0, 5), (1, 4)], U["m1"])
    c.set(11, 2, U["m2"]); c.set(10, 3, U["m2"]); c.set(9, 4, U["m2"])
    c.outline(U["ol"]); return c

def icon_speed():  # hourglass with teal sand
    c = Canvas(16, 16)
    c.rect(3, 1, 12, 2, U["au1"]); c.rect(3, 13, 12, 14, U["au1"]); c.rect(3, 1, 12, 1, U["au2"])
    c.rows(4, 3, [(0, 7), (1, 6), (2, 5), (3, 4), (3, 4), (2, 5), (1, 6), (0, 7)], U["f2"])
    c.rows(5, 4, [(0, 5), (1, 4)], U["t1"]); c.set(7, 7, U["t2"]); c.set(7, 9, U["t1"]); c.rows(5, 10, [(1, 4), (0, 5)], U["t1"])
    c.outline(U["ol"]); return c

def icon_cri():   # bone skull with red crack glint
    c = Canvas(16, 16)
    c.rows(3, 2, [(2, 7), (1, 8), (0, 9), (0, 9), (0, 9), (0, 9), (1, 8), (2, 7)], U["bone"])
    c.rect(5, 10, 10, 12, U["bone"]); c.rect(4, 4, 4, 8, U["bone0"])
    c.rect(4, 6, 6, 7, U["ol"]); c.rect(9, 6, 11, 7, U["ol"]); c.set(7, 9, U["ol"]); c.set(8, 9, U["ol"])
    c.set(6, 12, U["bone0"]); c.set(8, 12, U["bone0"])
    for x, y in ((10, 2), (11, 3), (10, 4), (13, 1), (13, 5)): c.set(x, y, U["r1"])
    c.set(14, 3, U["r2"]); c.set(12, 3, U["r2"])
    c.outline(U["ol"]); return c

def icon_rebirth():   # rebirth currency: the keeper's lantern blazing with light (halo + rays, no outline on the light)
    from draw_keeper import lantern
    c = lantern(0)
    c.rect(6, 6, 9, 9, U["t2"]); c.rect(7, 7, 8, 8, hexc("ffffff")); c.rect(7, 5, 8, 10, U["t2"])   # glass burns white
    for y in range(16):   # two-step soft halo, brighter near the glass
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 8) ** 2
            if c.px[y][x] is None and d <= 7.2 ** 2: c.px[y][x] = hexc("2fd1b5", 170 if d <= 5.2 ** 2 else 80)
    for i, col in enumerate((hexc("ffffff"), U["t2"], U["t1"])):   # rays: white at the lantern, fading outward
        for y in (7, 8): c.set(2 - i, y, col); c.set(13 + i, y, col)
        c.set(2 - i, 3 - i, col); c.set(13 + i, 3 - i, col); c.set(2 - i, 13 + i, col); c.set(13 + i, 13 + i, col)
    return c

kit = {"UI_Panel.png": panel(), "UI_Slot.png": slot(), "Icon_Rebirth.png": icon_rebirth(),
       **{f"UI_Button_{s}.png": button(s) for s in ("Normal", "Pressed", "Disabled")},
       "Icon_Soul.png": icon_soul(), "Icon_Atk.png": icon_atk(), "Icon_Speed.png": icon_speed(), "Icon_Cri.png": icon_cri()}
for n, c in kit.items(): write_png(os.path.join(OUT, n), c.px)

# ---------- 9-slice helper for the mock ----------
def nine(c, w, h, b):
    sw, sh = c.w, c.h
    def src(i, n, s): return i if i < b else (s - (n - i) if i >= n - b else b + (i - b) % (s - 2 * b))
    return [[c.px[src(y, h, sh)][src(x, w, sw)] for x in range(w)] for y in range(h)]

# tiny 3x5 digit font, only for the preview mock (real text = TMP font)
DIG = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111",
       "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001001001001",
       "8": "111101111101111", "9": "111101111001111", "-": "000000111000000", "/": "001001010100100",
       ",": "000000000010100", " ": "000000000000000", "+": "000010111010000", "L": "100100100100111", "v": "000000101101010"}

W, H = 288, 512
img = [[village_tile[y % 64][x % 64] for x in range(W)] for y in range(H)]
def paste(rows, x0, y0):
    for y, row in enumerate(rows):
        for x, p in enumerate(row):
            if p and 0 <= x0 + x < W and 0 <= y0 + y < H: img[y0 + y][x0 + x] = p
def text(s, x, y, col, scale=1):
    for ch in s:
        g = DIG[ch]
        for i, bit in enumerate(g):
            if bit == "1":
                for dy in range(scale):
                    for dx in range(scale): img[y + (i // 3) * scale + dy][x + (i % 3) * scale + dx] = col
        x += 4 * scale

# top bar: soul (left), stage badge (center) + quota
paste(nine(kit["UI_Panel.png"], 84, 22, 6), 6, 6)
paste(kit["Icon_Soul.png"].px, 10, 9)
text("12,480", 30, 12, U["bone"], 2)
paste(nine(kit["UI_Panel.png"], 56, 34, 6), 116, 6)
text("1-2", 128, 12, U["au2"], 3)
text("12/20", 130, 30, U["bone"], 1)
# upgrade panel (bottom)
py = 360
paste(nine(kit["UI_Panel.png"], 276, 146, 6), 6, py)
for i, (icon, lv, cost, state) in enumerate([("Icon_Atk.png", "Lv 12", "1,200", "Normal"),
                                              ("Icon_Speed.png", "Lv 5", "860", "Pressed"),
                                              ("Icon_Cri.png", "Lv 3", "25,000", "Disabled")]):
    y = py + 10 + i * 44
    paste(nine(kit["UI_Slot.png"], 260, 40, 4), 14, y)
    paste(nine(kit["UI_Slot.png"], 28, 28, 4), 20, y + 6)
    paste(kit[icon].px, 26, y + 12)
    text(lv.replace("Lv ", "Lv"), 56, y + 10, U["bone"], 2)
    bt = nine(kit[f"UI_Button_{state}.png"], 84, 30, 6)
    paste(bt, 182, y + 5)
    off = 1 if state == "Pressed" else 0
    paste(kit["Icon_Soul.png"].px, 186, y + 11 + off)
    text(cost, 204, y + 15 + off, U["g2"] if state == "Disabled" else U["bone"], 2 if len(cost) < 6 else 1)

write_png(os.path.join(OUT, "preview_UI_Mock_x2.png"), preview(img, 2, bg=False))
strip = [kit[n] for n in kit]
hmax = max(c.h for c in strip)
rows = [[p for c in strip for p in ((c.px[y] if y < c.h else [None] * c.w) + [None] * 4)] for y in range(hmax)]
write_png(os.path.join(OUT, "preview_UI_Kit_x8.png"), preview(rows, 8))
print("ui ok")
