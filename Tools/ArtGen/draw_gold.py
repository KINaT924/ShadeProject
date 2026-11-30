"""Grade art: gold shovel keeper sheet (max grade) + grade pips for upgrade slots.
Keeper_Sheet_Gold: same frames/layout as Keeper_Sheet, only the shovel blade metal (m0/m1/m2, used nowhere else) recoloured gold,
so the gold sprites can be swapped 1:1 by index. UI_Grade_{On,Off}: 5x5 diamond pips (on = gold, off = dark socket).
Importing draw_keeper regenerates its own out/ files (same content). Usage: python draw_gold.py"""
import os
import draw_keeper as K
from draw_keeper import Canvas, write_png, OUT
from draw_ui import U

GOLD = {K.P["m0"]: U["au0"], K.P["m1"]: U["au1"], K.P["m2"]: U["au2"]}
gold = [[GOLD.get(p, p) for p in row] for row in K.keeper]
n = sum(p in GOLD for row in K.keeper for p in row)
assert n > 0 and len(gold) == len(K.keeper) and len(gold[0]) == len(K.keeper[0]), n
write_png(os.path.join(OUT, "Keeper_Sheet_Gold.png"), gold)

DIAMOND = {0: (2, 2), 1: (1, 3), 2: (0, 4), 3: (1, 3), 4: (2, 2)}
def pip(fill, hi):
    c = Canvas(5, 5)
    for y, (a, b) in DIAMOND.items(): c.rect(a, y, b, y, U["ol"])      # dark edge
    c.rect(1, 2, 3, 2, fill); c.set(2, 1, hi); c.set(2, 3, fill)         # inner plus, lit top
    return c
write_png(os.path.join(OUT, "UI_Grade_On.png"), pip(U["au1"], U["au2"]).px)
write_png(os.path.join(OUT, "UI_Grade_Off.png"), pip(U["f2"], U["f2"]).px)
print("gold ok, recoloured px", n)
