"""v2: dirt village + light outlines (copy PNGs, metas untouched), fences -> one Tiled renderer per row.
Usage: python apply_v2.py <project root>   (Unity must be closed)"""
import os, re, sys, shutil
ROOT = sys.argv[1]
A = os.path.join(ROOT, "Assets", "Project")
SP = os.path.join(A, "03.Art", "Sprites")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# 1. PNGs (same size as before -> existing metas/slices stay valid)
for rel in ["Keeper_Sheet.png", "Grounds/Ground_Village.png"] + [f"Graves/Grave_{r}{s}.png" for r in ("Village", "City", "Capital") for s in ("", "_Special")]:
    shutil.copyfile(os.path.join(OUT, os.path.basename(rel)), os.path.join(SP, rel))

# 2. fence import: Full Rect + Repeat (required by Tiled draw mode)
FENCES = {"Prop_Village_Fence": 20 / 32, "Prop_City_IronFence": 24 / 32}   # sprite height in units
fguid = {}
for n in FENCES:
    p = os.path.join(SP, "Props", n + ".png.meta"); s = open(p, encoding="utf-8").read()
    s, a = re.subn(r"^  spriteMeshType: \d+", "  spriteMeshType: 0", s, flags=re.M)
    s, b = re.subn(r"^    wrap([UVW]): \d", r"    wrap\1: 0", s, flags=re.M)
    assert a == 1 and b == 3, n
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    fguid[re.search(r"^guid: (\w+)", s, re.M).group(1)] = FENCES[n]

# 3. scene: per (parent, y) keep one fence at x=0 drawn Tiled 24 wide, delete the rest
sp = os.path.join(A, "01.Scenes", "Game.unity")
text = open(sp, encoding="utf-8").read()
parts = re.split(r"(?m)^(?=--- !u!)", text)
head, blocks = parts[0], parts[1:]
bid = lambda b: re.match(r"--- !u!\d+ &(-?\d+)", b).group(1)
byid = {bid(b): i for i, b in enumerate(blocks)}
rows, drop = {}, set()
for i, b in enumerate(blocks):
    if not b.startswith("--- !u!212 "): continue
    m = re.search(r"m_Sprite: \{fileID: \d+, guid: (\w+)", b)
    if not m or m.group(1) not in fguid: continue
    go = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", b).group(1)
    comps = re.findall(r"component: \{fileID: (-?\d+)\}", blocks[byid[go]])
    t = next(c for c in comps if blocks[byid[c]].startswith("--- !u!4 "))
    tb = blocks[byid[t]]
    y = re.search(r"m_LocalPosition: \{x: [-\d.e]+, y: ([-\d.e]+)", tb).group(1)
    father = re.search(r"m_Father: \{fileID: (-?\d+)\}", tb).group(1)
    key = (father, y)
    if key not in rows:
        rows[key] = t
        blocks[byid[t]] = re.sub(r"m_LocalPosition: \{x: [-\d.e]+,", "m_LocalPosition: {x: 0,", tb)
        b = b.replace("m_DrawMode: 0", "m_DrawMode: 2")
        b = re.sub(r"m_Size: \{x: [-\d.e]+, y: [-\d.e]+\}", f"m_Size: {{x: 24, y: {fguid[m.group(1)]}}}", b)
        blocks[i] = b
    else:
        drop |= {go, t, bid(b)}
        fb = byid[father]
        blocks[fb] = blocks[fb].replace(f"  - {{fileID: {t}}}\n", "", 1)
assert len(rows) == 4 and len(drop) == 4 * 9 * 3, (len(rows), len(drop))   # 2 regions x 2 rows, 10 pieces each
blocks = [b for b in blocks if bid(b) not in drop]
out = head + "".join(blocks)
assert not any(re.search(rf"\{{fileID: {d}\}}", out) for d in drop), "dangling ref"
open(sp, "w", encoding="utf-8", newline="\n").write(out)
print("ok rows", len(rows), "removed objects", len(drop) // 3)
