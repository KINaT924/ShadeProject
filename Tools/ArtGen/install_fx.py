"""Install draw_fx.py sheets + make_sfx.py audio into the project. Writes each sprite .meta FIRST (templates = the project's
Lantern.png.meta for multi-frame world sheets, Icon_Soul.png.meta for single UI sprites). Skips files that already exist.
World -> 03.Art/Sprites/Weapons (lanterns, projectiles) or Sprites/FX (hit feedback); UI -> Sprites/UI; audio -> 05.Audio/{SFX,BGM}
(audio metas are left to Unity's defaults). Usage: python install_fx.py"""
import os, re, shutil, secrets, uuid
from draw_fx import SHEETS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Project")
SP = os.path.join(ROOT, "03.Art", "Sprites"); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
T_WORLD = open(os.path.join(SP, "Lantern.png.meta"), encoding="utf-8").read()
T_UI = open(os.path.join(SP, "UI", "Icon_Soul.png.meta"), encoding="utf-8").read()

def sub(pat, rep, s):
    s2, n = re.subn(pat, rep, s, flags=re.M); assert n, pat; return s2

def world_meta(name, frames, w, h, piv, full_rect):
    s = sub(r"^guid: \w+", "guid: " + uuid.uuid4().hex, T_WORLD)
    s = sub(r"^  spriteMeshType: \d+", f"  spriteMeshType: {0 if full_rect else 1}", s)   # 0 = Full Rect (Tiled draw mode)
    ids = [(f"{name}_{i}", (secrets.randbits(62) + 1) * (1 if secrets.randbits(1) else -1), secrets.token_hex(16)) for i in range(frames)]
    s = sub(r"^  internalIDToNameTable:\n(?:  - first:\n      213: -?\d+\n    second: \w+\n)+",
            "  internalIDToNameTable:\n" + "".join(f"  - first:\n      213: {iid}\n    second: {n}\n" for n, iid, _ in ids), s)
    sprites = "".join(f"""    - serializedVersion: 2
      name: {n}
      rect:
        serializedVersion: 2
        x: {i * w}
        y: 0
        width: {w}
        height: {h}
      alignment: 9
      pivot: {{x: {piv[0]}, y: {piv[1]}}}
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
    s = sub(r"^    sprites:\n(?:    - serializedVersion: 2\n(?:      .*\n|        .*\n)+)+", "    sprites:\n" + sprites, s)
    s = sub(r"^    spriteID: \w+\n    internalID: 0", f"    spriteID: {secrets.token_hex(16)}\n    internalID: 0", s)
    s = sub(r"^    spriteCustomMetadata:\n      entries:\n      - key: .*\n        value: .*\n", "    spriteCustomMetadata:\n      entries: []\n", s)
    s = sub(r"^    nameFileIdTable:\n(?:      \w+: -?\d+\n)+", "    nameFileIdTable:\n" + "".join(f"      {n}: {iid}\n" for n, iid, _ in ids), s)
    assert "Lantern_0" not in s
    return s

def ui_meta():
    s = sub(r"^guid: \w+", "guid: " + uuid.uuid4().hex, T_UI)
    return sub(r"^    spriteID: \w+", f"    spriteID: {secrets.token_hex(16)}", s)

def put(src, dst, meta):
    if os.path.exists(dst): print("skip (exists)", os.path.basename(dst)); return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if meta: open(dst + ".meta", "w", encoding="utf-8", newline="\n").write(meta)
    shutil.copyfile(src, dst); print("installed", os.path.relpath(dst, ROOT))

for name, (frames, w, h, piv, kind) in SHEETS.items():
    src = os.path.join(OUT, name + ".png")
    if kind == "ui": put(src, os.path.join(SP, "UI", name + ".png"), ui_meta())
    else:
        folder = "FX" if name in ("FX_Hit", "FX_Crit", "FX_Break", "FX_SoulOrb") else "Weapons"
        put(src, os.path.join(SP, folder, name + ".png"), world_meta(name, len(frames), w, h, piv, name == "FX_MoonBeam"))
AU = os.path.join(OUT, "audio")
for f in sorted(os.listdir(AU)):
    put(os.path.join(AU, f), os.path.join(ROOT, "05.Audio", "BGM" if f.startswith("BGM") else "SFX", f), None)
