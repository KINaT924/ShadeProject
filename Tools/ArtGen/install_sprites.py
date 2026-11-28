"""Copy confirmed sprites into the Unity project, writing each .meta FIRST (so Unity imports with these settings).
Template = the project's own Keeper_Sheet.png.meta (Unity 6000.3 format). Settings: Sprite, PPU 32, Point, Compression None."""
import os, re, shutil, secrets, uuid

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
DST = r"E:\Unity\Sparta_Project\Assets\Project\03.Art\Sprites"
tpl = open(os.path.join(DST, "Keeper_Sheet.png.meta"), encoding="utf-8").read()

def sub(pat, rep, s):
    s2, n = re.subn(pat, rep, s, flags=re.M); assert n, pat; return s2

def make_meta(name, mode, frames=1, ground=False):
    s = tpl
    s = sub(r"^guid: \w+", "guid: " + uuid.uuid4().hex, s)
    s = sub(r"^  spriteMode: \d+", f"  spriteMode: {mode}", s)
    s = sub(r"^  spriteMeshType: \d+", f"  spriteMeshType: {0 if ground else 1}", s)        # 0 = Full Rect (needed for Tiled)
    s = sub(r"^  alignment: \d+", f"  alignment: {0 if ground else 7}", s)                 # 7 = Bottom, 0 = Center
    s = sub(r"^  spritePivot: .*", "  spritePivot: {x: 0.5, y: %s}" % ("0.5" if ground else "0"), s)
    s = sub(r"^    wrap([UVW]): \d", (lambda m: f"    wrap{m.group(1)}: {0 if ground else 1}"), s)   # 0 = Repeat
    s = sub(r"^    textureCompression: \d", "    textureCompression: 0", s)                # 0 = None
    s = sub(r"^    filterMode: \d", "    filterMode: 0", s)                                # Point
    s = sub(r"^  spritePixelsToUnits: \d+", "  spritePixelsToUnits: 32", s)
    base = os.path.splitext(name)[0]
    ids = [(f"{base}_{i}", secrets.randbits(63) * (1 if secrets.randbits(1) else -1) or 1, secrets.token_hex(16)) for i in range(frames)] if mode == 2 else []
    table = "".join(f"  - first:\n      213: {iid}\n    second: {n}\n" for n, iid, _ in ids)
    s = sub(r"^  internalIDToNameTable:\n(?:  - first:\n      213: -?\d+\n    second: \w+\n)+", "  internalIDToNameTable:" + ("\n" + table if ids else " []\n"), s)
    sprites = "".join(f"""    - serializedVersion: 2
      name: {n}
      rect:
        serializedVersion: 2
        x: {i * 32}
        y: 0
        width: 32
        height: 32
      alignment: 7
      pivot: {{x: 0.5, y: 0}}
      border: {{x: 0, y: 0, z: 0, w: 0}}
      customData:
      outline: []
      physicsShape: []
      tessellationDetail: -1
      bones: []
      spriteID: {sid}
      internalID: {iid}
      vertices: []
      indices:
      edges: []
      weights: []
""" for i, (n, iid, sid) in enumerate(ids))
    s = sub(r"^    sprites:\n(?:    - serializedVersion: 2\n(?:      .*\n|        .*\n)+)+", "    sprites:" + ("\n" + sprites if ids else " []\n"), s)
    s = sub(r"^    spriteID: \w+\n    internalID: 0", f"    spriteID: {secrets.token_hex(16)}\n    internalID: 0", s)
    s = sub(r"^    spriteCustomMetadata:\n      entries:\n      - key: .*\n        value: .*\n", "    spriteCustomMetadata:\n      entries: []\n", s)
    s = sub(r"^    nameFileIdTable:\n(?:      \w+: -?\d+\n)+", "    nameFileIdTable:" + ("\n" + "".join(f"      {n}: {iid}\n" for n, iid, _ in ids) if ids else " {}\n"), s)
    assert "Keeper" not in s, name
    return s

plan = {
    "Graves": [("Grave_Village.png", 1, 1), ("Grave_City.png", 1, 1), ("Grave_Capital.png", 1, 1),
               ("Grave_Village_Special.png", 2, 3), ("Grave_City_Special.png", 2, 2), ("Grave_Capital_Special.png", 2, 2)],
    "Grounds": [(n, 1, 1) for n in ("Ground_Village.png", "Ground_City.png", "Ground_Capital.png")],
    "Props": [(n, 1, 1) for n in sorted(os.listdir(SRC)) if n.startswith("Prop_")],
}
for folder, items in plan.items():
    d = os.path.join(DST, folder); os.makedirs(d, exist_ok=True)
    for name, mode, frames in items:
        dst = os.path.join(d, name)
        assert not os.path.exists(dst), "already exists: " + dst
        open(dst + ".meta", "w", encoding="utf-8", newline="\n").write(make_meta(name, mode, frames, folder == "Grounds"))
        shutil.copy2(os.path.join(SRC, name), dst)
        print(folder, name, "mode", mode, "frames", frames)
