"""Copy UI kit into Assets/Project/03.Art/Sprites/UI, meta written first.
Template = Grave_City.png.meta (single sprite). UI settings: PPU 25 (1 art px = 4 canvas units at 1080 ref), Center pivot,
Full Rect, Clamp, Point, no compression, 9-slice borders. Usage: python install_ui.py <project root>"""
import os, re, sys, shutil, uuid, secrets
SP = os.path.join(sys.argv[1], "Assets", "Project", "03.Art", "Sprites")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
tpl = open(os.path.join(SP, "Graves", "Grave_City.png.meta"), encoding="utf-8").read()

def sub(pat, rep, s):
    s2, n = re.subn(pat, rep, s, flags=re.M); assert n, pat; return s2

BORDER = {"UI_Panel": 6, "UI_Slot": 4, "UI_Button_Normal": 4, "UI_Button_Pressed": 4, "UI_Button_Disabled": 4}
names = list(BORDER) + ["Icon_Soul", "Icon_Atk", "Icon_Speed", "Icon_Cri", "Icon_Rebirth"]
dst = os.path.join(SP, "UI"); os.makedirs(dst, exist_ok=True)
for n in names:
    b = BORDER.get(n, 0)
    s = sub(r"^guid: \w+", "guid: " + uuid.uuid4().hex, tpl)
    s = sub(r"^  spriteMeshType: \d+", "  spriteMeshType: 0", s)
    s = sub(r"^  alignment: \d+", "  alignment: 0", s)
    s = sub(r"^  spritePivot: .*", "  spritePivot: {x: 0.5, y: 0.5}", s)
    s = sub(r"^  spritePixelsToUnits: \d+", "  spritePixelsToUnits: 25", s)
    s = sub(r"^  spriteBorder: .*", f"  spriteBorder: {{x: {b}, y: {b}, z: {b}, w: {b}}}", s)
    s = sub(r"^    spriteID: \w+", f"    spriteID: {secrets.token_hex(16)}", s)
    p = os.path.join(dst, n + ".png")
    if os.path.exists(p): continue   # already installed: keep its meta/GUID
    open(p + ".meta", "w", encoding="utf-8", newline="\n").write(s)
    shutil.copyfile(os.path.join(OUT, n + ".png"), p)
    print(n, "border", b)
