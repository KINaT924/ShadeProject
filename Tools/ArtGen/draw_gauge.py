"""Attack cooldown gauge for upgrade slots (UI kit palette).
UI_Gauge_Frame: 9-slice trough (16x10, border 3). UI_Gauge_Fill: 4x4 teal bar, every column identical so a
horizontally Filled/stretched Image stays crisp. Outputs out/UI_Gauge_{Frame,Fill}.png. Usage: python draw_gauge.py"""
import os
from draw_keeper import Canvas, write_png, OUT
from draw_ui import U

def gauge_frame():
    # dark outline, sunken trough: dark top/left inner edge, light bottom/right (opposite of buttons = reads as a slot)
    c = Canvas(16, 10)
    c.rect(1, 0, 14, 9, U["ol"]); c.rect(0, 1, 15, 8, U["ol"])
    c.rect(1, 1, 14, 8, U["f0"])
    c.rect(2, 1, 13, 1, U["ol"]); c.rect(1, 2, 1, 7, U["ol"])          # inner shadow
    c.rect(2, 8, 13, 8, U["f2"]); c.rect(14, 2, 14, 7, U["f2"])         # bottom/right lip
    return c

def gauge_fill():
    c = Canvas(4, 4)
    for y, col in enumerate((U["t2"], U["t1"], U["t1"], U["t0"])): c.rect(0, y, 3, y, col)
    return c

f, g = gauge_frame(), gauge_fill()
assert all(len(set(map(str, row))) == 1 for row in g.px), "fill columns must match"
write_png(os.path.join(OUT, "UI_Gauge_Frame.png"), f.px)
write_png(os.path.join(OUT, "UI_Gauge_Fill.png"), g.px)
print("gauge ok")
