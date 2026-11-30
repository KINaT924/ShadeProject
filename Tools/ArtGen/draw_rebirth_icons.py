"""Rebirth upgrade icons (16x16, UI kit palette) for the 5 permanent upgrades in the rebirth panel.
Icon_RB_{Atk,Speed,Cri,Drop,Slot}: sword, lightning bolt, crit burst, soul + up arrow, lantern + plus badge.
Each carries a teal soul spark so they read as 'rebirth' next to the soul-upgrade icons. Usage: python draw_rebirth_icons.py"""
import os
from draw_keeper import Canvas, write_png, preview, OUT
from draw_ui import U, icon_soul

def spark(c, x, y):   # small teal 4-point twinkle (rebirth accent)
    c.set(x, y, U["t2"]); c.set(x - 1, y, U["t1"]); c.set(x + 1, y, U["t1"]); c.set(x, y - 1, U["t1"]); c.set(x, y + 1, U["t1"])

def atk():    # sword, blade up-right, gold guard
    c = Canvas(16, 16)
    for i in range(8): c.set(5 + i, 10 - i, U["m2"]); c.set(6 + i, 10 - i, U["m1"]); c.set(5 + i, 9 - i, U["m2"])
    c.set(13, 2, U["m2"]); c.set(13, 3, U["m1"])                                   # tip
    c.line(3, 8, 7, 12, U["au1"]); c.set(4, 9, U["au2"])                          # crossguard
    c.line(2, 13, 4, 11, U["w1"], 2); c.set(1, 14, U["au1"])                      # grip + pommel
    c.outline(U["ol"]); spark(c, 12, 12); return c

def speed():  # gold lightning bolt
    c = Canvas(16, 16)
    c.rows(6, 1, [(3, 5), (2, 4), (1, 3), (0, 2), (-1, 5), (2, 4), (1, 3), (0, 2), (-1, 1), (-2, 0), (-3, -1)], U["au1"])
    c.rows(6, 1, [(3, 3), (2, 2), (1, 1), (0, 0), (-1, 0)], U["au2"])            # lit edge
    c.rows(6, 6, [(2, 2), (1, 1), (0, 0)], U["au0"])                              # lower shade
    c.outline(U["ol"]); spark(c, 3, 4); spark(c, 12, 12); return c

def cri():    # red crit burst with bright core
    c = Canvas(16, 16)
    for x, y in ((7, 1), (8, 1), (7, 14), (8, 14), (1, 7), (1, 8), (14, 7), (14, 8),
                 (3, 3), (12, 3), (3, 12), (12, 12)): c.set(x, y, U["r1"])
    for i in range(2, 6): c.set(7, i, U["r1"]); c.set(8, i, U["r1"]); c.set(7, 15 - i, U["r1"]); c.set(8, 15 - i, U["r1"])
    for i in range(2, 6): c.set(i, 7, U["r1"]); c.set(i, 8, U["r1"]); c.set(15 - i, 7, U["r1"]); c.set(15 - i, 8, U["r1"])
    for i in range(4, 7): c.set(i, i, U["r1"]); c.set(15 - i, i, U["r1"]); c.set(i, 15 - i, U["r1"]); c.set(15 - i, 15 - i, U["r1"])
    c.rect(5, 5, 10, 10, U["r1"]); c.rect(6, 6, 9, 9, U["r2"]); c.rect(7, 7, 8, 8, U["au2"])
    c.outline(U["ol"]); return c

def drop():   # soul flame shifted left + gold up arrow
    s = icon_soul(); c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            if s.px[y][x]: c.set(x - 3, y, s.px[y][x])
    a = Canvas(16, 16)
    a.rows(8, 4, [(3, 4), (2, 5), (1, 6), (3, 4), (3, 4), (3, 4), (3, 4)], U["au1"])
    a.rows(11, 4, [(0, 0), (-1, -1), (0, 0), (0, 0)], U["au2"])
    a.outline(U["ol"])
    for y in range(16):
        for x in range(16):
            if a.px[y][x]: c.px[y][x] = a.px[y][x]
    return c

def slot():   # empty weapon slot frame with gold plus
    c = Canvas(16, 16)
    c.rect(1, 2, 14, 14, U["f2"]); c.rect(2, 3, 13, 13, U["f0"]); c.rect(2, 3, 13, 3, U["ol"]); c.rect(2, 3, 2, 13, U["ol"])
    c.rect(7, 5, 8, 11, U["au1"]); c.rect(4, 7, 11, 8, U["au1"]); c.rect(7, 5, 8, 5, U["au2"]); c.rect(4, 7, 4, 8, U["au2"])
    c.outline(U["ol"]); spark(c, 13, 2); return c

icons = {"Icon_RB_Atk.png": atk(), "Icon_RB_Speed.png": speed(), "Icon_RB_Cri.png": cri(),
         "Icon_RB_Drop.png": drop(), "Icon_RB_Slot.png": slot()}
for n, c in icons.items():
    assert len(c.px) == 16 and all(len(r) == 16 for r in c.px) and any(any(r) for r in c.px), n
    write_png(os.path.join(OUT, n), c.px)
# preview strip for review
strip = [sum((row + [None] * 2 for row in rows), []) for rows in zip(*(c.px for c in icons.values()))]
write_png(os.path.join(OUT, "preview_RB_icons.png"), preview(strip, 8))
print("rebirth icons ok")
