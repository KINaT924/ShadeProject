"""Writes Unity YAML directly (Unity must be CLOSED): animation clips, animator controllers, grave prefabs,
RegionData assets, and the Game.unity hierarchy + inspector references. Run once; aborts if outputs already exist."""
import os, re, uuid, random, shutil

ROOT = r"E:\Unity\Sparta_Project\Assets"
P = os.path.join(ROOT, "Project")
SPR = os.path.join(P, "03.Art", "Sprites")
ANIM = os.path.join(P, "03.Art", "Animations")
PREF = os.path.join(P, "04.Prefabs", "Graves")
DATA = os.path.join(P, "06.Data")
SCENE = os.path.join(P, "01.Scenes", "Game.unity")
MAT = "{fileID: 2100000, guid: a97c105638bdf8b4a8650670310a4cd3, type: 2}"   # URP Sprite-Lit-Default
HDR = "%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n"
rnd = random.Random()
def fid(): return rnd.randrange(10**15, 9 * 10**17)
def guid_of(path): return re.search(r"^guid: (\w+)", open(path + ".meta", encoding="utf-8").read(), re.M).group(1)
def write(path, text, meta=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    assert not os.path.exists(path), "exists: " + path
    open(path, "w", encoding="utf-8", newline="\n").write(text)
    if meta is not None and not os.path.exists(path + ".meta"):
        open(path + ".meta", "w", encoding="utf-8", newline="\n").write(meta)
def native_meta(main_id, g=None):
    return f"fileFormatVersion: 2\nguid: {g or uuid.uuid4().hex}\nNativeFormatImporter:\n  externalObjects: {{}}\n  mainObjectFileID: {main_id}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
def folder_meta(): return f"fileFormatVersion: 2\nguid: {uuid.uuid4().hex}\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
def ensure_dir(d):
    if not os.path.isdir(d):
        os.makedirs(d)
    if not os.path.exists(d + ".meta"): open(d + ".meta", "w", encoding="utf-8", newline="\n").write(folder_meta())
SCRIPT = {n: guid_of(os.path.join(P, "02.Scripts", sub, n + ".cs")) for sub, n in [
    ("Grave", "Grave"), ("Grave", "GraveSpawner"), ("Manager", "CameraFollow"), ("Player", "KeeperController"),
    ("Stage", "RegionData"), ("Stage", "StageManager"), ("Weapon", "ShovelWeapon")]}

# ---------- sprite references ----------
def sprites(rel):
    """[(fileID, guid)] for every sprite in a texture (Single -> 21300000)."""
    path = os.path.join(SPR, rel); g = guid_of(path); meta = open(path + ".meta", encoding="utf-8").read()
    table = re.search(r"nameFileIdTable:((?:\n      \w+: -?\d+)*)", meta).group(1)
    ids = [(n, int(v)) for n, v in re.findall(r"(\w+): (-?\d+)", table)]
    if not ids: return [(21300000, g)]
    ids.sort(key=lambda t: int(t[0].rsplit("_", 1)[1]))
    return [(v, g) for _, v in ids]
def sref(s): return f"{{fileID: {s[0]}, guid: {s[1]}, type: 3}}"

# ---------- animation clip ----------
def clip_text(name, frames, rate, loop=True):
    keys = "".join(f"    - time: {i / rate:.6g}\n      value: {sref(s)}\n" for i, s in enumerate(frames))
    mapping = "".join(f"    - {sref(s)}\n" for s in frames)
    return HDR + f"""--- !u!74 &7400000
AnimationClip:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name: {name}
  serializedVersion: 7
  m_Legacy: 0
  m_Compressed: 0
  m_UseHighQualityCurve: 1
  m_RotationCurves: []
  m_CompressedRotationCurves: []
  m_EulerCurves: []
  m_PositionCurves: []
  m_ScaleCurves: []
  m_FloatCurves: []
  m_PPtrCurves:
  - serializedVersion: 2
    curve:
{keys}    attribute: m_Sprite
    path:
    classID: 212
    script: {{fileID: 0}}
    flags: 2
  m_SampleRate: {rate}
  m_WrapMode: 0
  m_Bounds:
    m_Center: {{x: 0, y: 0, z: 0}}
    m_Extent: {{x: 0, y: 0, z: 0}}
  m_ClipBindingConstant:
    genericBindings:
    - serializedVersion: 2
      path: 0
      attribute: 0
      script: {{fileID: 0}}
      typeID: 212
      customType: 23
      isPPtrCurve: 1
      isIntCurve: 0
      isSerializeReferenceCurve: 0
    pptrCurveMapping:
{mapping}  m_AnimationClipSettings:
    serializedVersion: 2
    m_AdditiveReferencePoseClip: {{fileID: 0}}
    m_AdditiveReferencePoseTime: 0
    m_StartTime: 0
    m_StopTime: {len(frames) / rate:.6g}
    m_OrientationOffsetY: 0
    m_Level: 0
    m_CycleOffset: 0
    m_HasAdditiveReferencePose: 0
    m_LoopTime: {1 if loop else 0}
    m_LoopBlend: 0
    m_LoopBlendOrientation: 0
    m_LoopBlendPositionY: 0
    m_LoopBlendPositionXZ: 0
    m_KeepOriginalOrientation: 0
    m_KeepOriginalPositionY: 1
    m_KeepOriginalPositionXZ: 0
    m_HeightFromFeet: 0
    m_Mirror: 0
  m_EditorCurves: []
  m_EulerEditorCurves: []
  m_HasGenericRootTransform: 0
  m_HasMotionFloatCurves: 0
  m_Events: []
"""

# ---------- animator controller ----------
def controller_text(name, states, params=(), transitions=(), any_transitions=()):
    """states: [(stateName, clipGuid)], first = default. transitions: (src, dst, conditions, hasExit).
    conditions: [(mode, param)] mode 1=If(true/trigger) 2=IfNot."""
    sm = fid(); sid = {n: fid() for n, _ in states}; out = []
    trans_of = {n: [] for n, _ in states}; any_ids = []
    def trans(dst, conds, has_exit):
        t = fid()
        c = "".join(f"  - m_ConditionMode: {m}\n    m_ConditionEvent: {p}\n    m_EventTreshold: 0\n" for m, p in conds)
        out.append(f"""--- !u!1101 &{t}
AnimatorStateTransition:
  m_ObjectHideFlags: 1
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name:
  m_Conditions:{chr(10) + c if c else ' []' + chr(10)}  m_DstStateMachine: {{fileID: 0}}
  m_DstState: {{fileID: {sid[dst]}}}
  m_Solo: 0
  m_Mute: 0
  m_IsExit: 0
  serializedVersion: 3
  m_TransitionDuration: 0
  m_TransitionOffset: 0
  m_ExitTime: 1
  m_HasExitTime: {1 if has_exit else 0}
  m_HasFixedDuration: 1
  m_InterruptionSource: 0
  m_OrderedInterruption: 1
  m_CanTransitionToSelf: 0
""")
        return t
    for src, dst, conds, he in transitions: trans_of[src].append(trans(dst, conds, he))
    for dst, conds in any_transitions: any_ids.append(trans(dst, conds, False))
    for i, (n, g) in enumerate(states):
        tl = "".join(f"  - {{fileID: {t}}}\n" for t in trans_of[n])
        out.append(f"""--- !u!1102 &{sid[n]}
AnimatorState:
  serializedVersion: 6
  m_ObjectHideFlags: 1
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name: {n}
  m_Speed: 1
  m_CycleOffset: 0
  m_Transitions:{chr(10) + tl if tl else ' []' + chr(10)}  m_StateMachineBehaviours: []
  m_Position: {{x: 50, y: 50, z: 0}}
  m_IKOnFeet: 0
  m_WriteDefaultValues: 1
  m_Mirror: 0
  m_SpeedParameterActive: 0
  m_MirrorParameterActive: 0
  m_CycleOffsetParameterActive: 0
  m_TimeParameterActive: 0
  m_Motion: {{fileID: 7400000, guid: {g}, type: 2}}
  m_Tag:
  m_SpeedParameter:
  m_MirrorParameter:
  m_CycleOffsetParameter:
  m_TimeParameter:
""")
    child = "".join(f"  - serializedVersion: 1\n    m_State: {{fileID: {sid[n]}}}\n    m_Position: {{x: {300 + 250 * (i % 2)}, y: {60 + 90 * i}, z: 0}}\n" for i, (n, _) in enumerate(states))
    anyl = "".join(f"  - {{fileID: {t}}}\n" for t in any_ids)
    out.append(f"""--- !u!1107 &{sm}
AnimatorStateMachine:
  serializedVersion: 6
  m_ObjectHideFlags: 1
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name: Base Layer
  m_ChildStates:
{child}  m_ChildStateMachines: []
  m_AnyStateTransitions:{chr(10) + anyl if anyl else ' []' + chr(10)}  m_EntryTransitions: []
  m_StateMachineTransitions: {{}}
  m_StateMachineBehaviours: []
  m_AnyStatePosition: {{x: 50, y: 20, z: 0}}
  m_EntryPosition: {{x: 50, y: 120, z: 0}}
  m_ExitPosition: {{x: 800, y: 120, z: 0}}
  m_ParentStateMachinePosition: {{x: 800, y: 20, z: 0}}
  m_DefaultState: {{fileID: {sid[states[0][0]]}}}
""")
    pl = "".join(f"  - m_Name: {p}\n    m_Type: {t}\n    m_DefaultFloat: 0\n    m_DefaultInt: 0\n    m_DefaultBool: 0\n    m_Controller: {{fileID: 9100000}}\n" for p, t in params)
    head = f"""--- !u!91 &9100000
AnimatorController:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name: {name}
  serializedVersion: 5
  m_AnimatorParameters:{chr(10) + pl if pl else ' []' + chr(10)}  m_AnimatorLayers:
  - serializedVersion: 5
    m_Name: Base Layer
    m_StateMachine: {{fileID: {sm}}}
    m_Mask: {{fileID: 0}}
    m_Motions: []
    m_Behaviours: []
    m_BlendingMode: 0
    m_SyncedLayerIndex: -1
    m_DefaultWeight: 0
    m_IKPass: 0
    m_SyncedLayerAffectsTiming: 0
    m_Controller: {{fileID: 9100000}}
"""
    return HDR + head + "".join(out)

# ---------- scene / prefab object blocks ----------
def go(id_, name, comps, active=1):
    cl = "".join(f"  - component: {{fileID: {c}}}\n" for c in comps)
    return f"""--- !u!1 &{id_}
GameObject:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  serializedVersion: 6
  m_Component:
{cl}  m_Layer: 0
  m_Name: {name}
  m_TagString: Untagged
  m_Icon: {{fileID: 0}}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: {active}
"""
def tf(id_, go_id, pos=(0, 0, 0), children=(), father=0):
    ch = "".join(f"  - {{fileID: {c}}}\n" for c in children)
    return f"""--- !u!4 &{id_}
Transform:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go_id}}}
  serializedVersion: 2
  m_LocalRotation: {{x: 0, y: 0, z: 0, w: 1}}
  m_LocalPosition: {{x: {pos[0]}, y: {pos[1]}, z: {pos[2]}}}
  m_LocalScale: {{x: 1, y: 1, z: 1}}
  m_ConstrainProportionsScale: 0
  m_Children:{chr(10) + ch if ch else ' []' + chr(10)}  m_Father: {{fileID: {father}}}
  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}
"""
def sr(id_, go_id, sprite, order=0, sort_pivot=True, tiled_size=None):
    return f"""--- !u!212 &{id_}
SpriteRenderer:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go_id}}}
  m_Enabled: 1
  m_CastShadows: 0
  m_ReceiveShadows: 0
  m_DynamicOccludee: 1
  m_StaticShadowCaster: 0
  m_MotionVectors: 1
  m_LightProbeUsage: 1
  m_ReflectionProbeUsage: 1
  m_RayTracingMode: 0
  m_RayTraceProcedural: 0
  m_RenderingLayerMask: 1
  m_RendererPriority: 0
  m_Materials:
  - {MAT}
  m_StaticBatchInfo:
    firstSubMesh: 0
    subMeshCount: 0
  m_StaticBatchRoot: {{fileID: 0}}
  m_ProbeAnchor: {{fileID: 0}}
  m_LightProbeVolumeOverride: {{fileID: 0}}
  m_ScaleInLightmap: 1
  m_ReceiveGI: 1
  m_PreserveUVs: 0
  m_IgnoreNormalsForChartDetection: 0
  m_ImportantGI: 0
  m_StitchLightmapSeams: 1
  m_SelectedEditorRenderState: 0
  m_MinimumChartSize: 4
  m_AutoUVMaxDistance: 0.5
  m_AutoUVMaxAngle: 89
  m_LightmapParameters: {{fileID: 0}}
  m_SortingLayerID: 0
  m_SortingLayer: 0
  m_SortingOrder: {order}
  m_Sprite: {sref(sprite)}
  m_Color: {{r: 1, g: 1, b: 1, a: 1}}
  m_FlipX: 0
  m_FlipY: 0
  m_DrawMode: {2 if tiled_size else 0}
  m_Size: {{x: {tiled_size[0] if tiled_size else 1}, y: {tiled_size[1] if tiled_size else 1}}}
  m_AdaptiveModeThreshold: 0.5
  m_SpriteTileMode: 0
  m_WasSpriteAssigned: 1
  m_MaskInteraction: 0
  m_SpriteSortPoint: {1 if sort_pivot else 0}
"""
def animator(id_, go_id, ctrl_guid):
    return f"""--- !u!95 &{id_}
Animator:
  serializedVersion: 7
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go_id}}}
  m_Enabled: 1
  m_Avatar: {{fileID: 0}}
  m_Controller: {{fileID: 9100000, guid: {ctrl_guid}, type: 2}}
  m_CullingMode: 0
  m_UpdateMode: 0
  m_ApplyRootMotion: 0
  m_LinearVelocityBlending: 0
  m_StabilizeFeet: 0
  m_AnimatePhysics: 0
  m_WarningMessage:
  m_HasTransformHierarchy: 1
  m_AllowConstantClipSamplingOptimization: 1
  m_KeepAnimatorStateOnDisable: 0
  m_WriteDefaultValuesOnDisable: 0
"""
def mono(id_, go_id, script, fields=""):
    return f"""--- !u!114 &{id_}
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go_id}}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {SCRIPT[script]}, type: 3}}
  m_Name:
  m_EditorClassIdentifier:
{fields}"""
def ystr(s): return '"' + "".join(c if ord(c) < 128 else "\\u%04X" % ord(c) for c in s) + '"'

# ================= 1. clips + controllers =================
for d in (ANIM, os.path.join(ANIM, "Player"), os.path.join(ANIM, "Graves"), PREF, os.path.dirname(PREF), DATA): ensure_dir(d)
keeper = sprites("Keeper_Sheet.png")
# reuse the user's 3 keeper clips (keep GUIDs) -> move into Animations/Player and fill them in
kclips = {}
for n, fr, rate, loop in (("Keeper_Idle", keeper[0:2], 4, True), ("Keeper_Walk", keeper[2:6], 8, True), ("Keeper_Attack", keeper[6:10], 10, False)):
    src, dst = os.path.join(ROOT, n + ".anim"), os.path.join(ANIM, "Player", n + ".anim")
    g = guid_of(src); os.remove(src); shutil.move(src + ".meta", dst + ".meta")
    write(dst, clip_text(n, fr, rate, loop)); kclips[n] = g
for n in ("Keeper_Sheet_0", "Keeper_Sheet_2", "Keeper_Sheet_6"):   # empty auto-generated controllers, replaced by Keeper.controller
    os.remove(os.path.join(ROOT, n + ".controller")); os.remove(os.path.join(ROOT, n + ".controller.meta"))
keeper_ctrl_g = uuid.uuid4().hex
write(os.path.join(ANIM, "Player", "Keeper.controller"), controller_text("Keeper",
    [("Idle", kclips["Keeper_Idle"]), ("Walk", kclips["Keeper_Walk"]), ("Attack", kclips["Keeper_Attack"])],
    params=[("isMoving", 4), ("Attack", 9)],
    transitions=[("Idle", "Walk", [(1, "isMoving")], False), ("Walk", "Idle", [(2, "isMoving")], False), ("Attack", "Idle", [], True)],
    any_transitions=[("Attack", [(1, "Attack")])]), native_meta(9100000, keeper_ctrl_g))

def simple_anim(folder, name, frames, rate):
    cg, kg = uuid.uuid4().hex, uuid.uuid4().hex
    write(os.path.join(ANIM, folder, name + ".anim"), clip_text(name, frames, rate), native_meta(7400000, cg))
    write(os.path.join(ANIM, folder, name + ".controller"), controller_text(name, [(name, cg)]), native_meta(9100000, kg))
    return kg
lantern_ctrl_g = simple_anim("Player", "Lantern_Glow", sprites("Lantern.png"), 3)
special_ctrl = {r: simple_anim("Graves", f"Grave_{r}_Special", sprites(f"Graves/Grave_{r}_Special.png"), rate)
                for r, rate in (("Village", 4), ("City", 3), ("Capital", 3))}

# ================= 2. grave prefabs =================
grave_ref = {}   # name -> "{fileID: <Grave component>, guid: <prefab>, type: 3}"
for r in ("Village", "City", "Capital"):
    for special in (False, True):
        name = f"Grave_{r}" + ("_Special" if special else "")
        g_go, g_tf, g_sr, g_mb, g_an = fid(), fid(), fid(), fid(), fid()
        comps = [g_tf, g_sr, g_mb] + ([g_an] if special else [])
        fields = "  maxHp: 30\n  soulReward: 5\n  hitFlashColor: {r: 1, g: 0.5019608, b: 0.5019608, a: 1}\n  hitFlashTime: 0.1\n"
        body = (go(g_go, name, comps) + tf(g_tf, g_go) + sr(g_sr, g_go, sprites(f"Graves/{name}.png")[0])
                + mono(g_mb, g_go, "Grave", fields) + (animator(g_an, g_go, special_ctrl[r]) if special else ""))
        pg = uuid.uuid4().hex
        write(os.path.join(PREF, name + ".prefab"), HDR + body,
              f"fileFormatVersion: 2\nguid: {pg}\nPrefabImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
        grave_ref[name] = f"{{fileID: {g_mb}, guid: {pg}, type: 3}}"

# ================= 3. RegionData assets =================
region_g = []
for r, title, hp, reward, quota in (("Village", "마을 묘지", 30, 5, 20), ("City", "도시 묘지", 80, 12, 25), ("Capital", "수도 묘지", 200, 30, 30)):
    g = uuid.uuid4().hex; region_g.append(g)
    write(os.path.join(DATA, f"Region_{r}.asset"), HDR + f"""--- !u!114 &11400000
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 0}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {SCRIPT['RegionData']}, type: 3}}
  m_Name: Region_{r}
  m_EditorClassIdentifier:
  regionName: {ystr(title)}
  maxStage: 3
  gravePrefab: {grave_ref[f'Grave_{r}']}
  specialPrefab: {grave_ref[f'Grave_{r}_Special']}
  specialChance: 0.1
  specialRewardMultiple: 5
  baseHp: {hp}
  hpGrowth: 1.25
  baseReward: {reward}
  rewardGrowth: 1.2
  baseQuota: {quota}
  quotaStep: 5
  maxGraves: 8
""", native_meta(11400000, g))

# ================= 4. scene =================
scene = open(SCENE, encoding="utf-8").read()
assert "KeeperController" not in scene and SCRIPT["KeeperController"] not in scene, "scene already built"
blocks, roots = [], []
def obj(name, pos=(0, 0, 0), father=0, active=1, extra=lambda g: []):
    """creates GameObject+Transform; extra(go_id) returns [(compId, yaml)]; returns (go_id, tf_id, children_list)"""
    g, t = fid(), fid(); comps = extra(g); kids = []
    blocks.append(None); idx = len(blocks) - 1                      # placeholder: transform needs final children list
    blocks.extend(y for _, y in comps)
    def finish(): blocks[idx] = go(g, name, [t] + [c for c, _ in comps], active) + tf(t, g, pos, kids, father)
    return g, t, kids, finish
finishers = []
def make(name, pos=(0, 0, 0), parent=None, active=1, extra=lambda g: []):
    g, t, kids, fin = obj(name, pos, parent[1] if parent else 0, active, extra); finishers.append(fin)
    if parent: parent[2].append(t)
    else: roots.append(t)
    return g, t, kids

def with_sr(sprite, **kw):
    def f(g): i = fid(); return [(i, sr(i, g, sprite, **kw))]
    return f

# camera: add CameraFollow later (needs Keeper transform id)
# --- Keeper ---
keeper_ids = {}
def keeper_extra(g):
    kc, sh = fid(), fid(); keeper_ids.update(go=g, kc=kc, sh=sh); return [(kc, None), (sh, None)]
K = make("Keeper", (0, 0, 0), extra=keeper_extra)
body_ids = {}
def body_extra(g):
    s, a = fid(), fid(); body_ids.update(sr=s, an=a)
    return [(s, sr(s, g, keeper[0])), (a, animator(a, g, keeper_ctrl_g))]
make("Body", (0, 0, 0), K, extra=body_extra)
def lantern_extra(g):
    s, a = fid(), fid()
    return [(s, sr(s, g, sprites("Lantern.png")[0], order=10)), (a, animator(a, g, lantern_ctrl_g))]
make("Lantern", (-0.9, 1.2, 0), K, extra=lantern_extra)
# fill Keeper's two MonoBehaviours now that Body ids exist
kc_yaml = mono(keeper_ids["kc"], keeper_ids["go"], "KeeperController",
    f"  moveSpeed: 2.5\n  reTargetInterval: 0.25\n  state: 0\n  shovel: {{fileID: {keeper_ids['sh']}}}\n"
    f"  bodySr: {{fileID: {body_ids['sr']}}}\n  anim: {{fileID: {body_ids['an']}}}\n  moveBool: isMoving\n")
sh_yaml = mono(keeper_ids["sh"], keeper_ids["go"], "ShovelWeapon",
    f"  atk: 10\n  attackInterval: 0.8\n  range: 0.9\n  cri: 0.1\n  criMultiple: 2\n  anim: {{fileID: {body_ids['an']}}}\n  attackTrigger: Attack\n")
# Keeper was the first make(): blocks[0] = its GO/Transform placeholder, blocks[1..2] = its two MonoBehaviours
blocks =[kc_yaml if b is None and i == 1 else sh_yaml if b is None and i == 2 else b for i, b in enumerate(blocks)]

# --- GraveSpawner ---
sp_ids = {}
def sp_extra(g):
    m = fid(); sp_ids["mb"] = m
    return [(m, mono(m, g, "GraveSpawner", "  respawnDelay: 1.5\n  createAreaSize: {x: 8, y: 12}\n  minSpacing: 1.2\n  maxPlacementTries: 20\n"))]
make("GraveSpawner", (0, 0, 0), extra=sp_extra)

# --- Maps ---
M = make("Maps")
map_go = []
LAYOUT = {
    "Village": [("Prop_Village_Fence", [(x + 0.5, 6.6) for x in range(-5, 5)] + [(x + 0.5, -7.2) for x in range(-5, 5)]),
                ("Prop_Village_DeadTree", [(-5.2, 2.0), (5.3, -3.0), (-5.0, -5.6)]),
                ("Prop_Village_Mushroom", [(5.0, 4.2), (-5.4, -1.5), (4.6, -6.4), (-4.7, 5.3)])],
    "City": [("Prop_City_IronFence", [(x + 0.5, 6.6) for x in range(-5, 5)] + [(x + 0.5, -7.2) for x in range(-5, 5)]),
             ("Prop_City_StreetLamp", [(-4.8, 3.0), (4.8, -1.0), (-4.8, -5.0), (4.8, 5.0)])],
    "Capital": [("Prop_Capital_Hedge", [(-4, 6.6), (-2.5, 6.6), (2.5, 6.6), (4, 6.6), (-4, -7.2), (-2.5, -7.2), (2.5, -7.2), (4, -7.2)]),
                ("Prop_Capital_Banner", [(0, 6.4), (-4.8, 3.5), (4.8, -3.5)]),
                ("Prop_Capital_Obelisk", [(-4.8, -1.0), (4.8, 2.0), (0, -7.4)])],
}
for i, r in enumerate(("Village", "City", "Capital")):
    m = make(f"Map_{r}", parent=M, active=1 if i == 0 else 0); map_go.append(m[0])
    make("Ground", parent=m, extra=with_sr(sprites(f"Grounds/Ground_{r}.png")[0], order=-100, sort_pivot=False, tiled_size=(24, 36)))
    props = make("Props", parent=m)
    for pname, spots in LAYOUT[r]:
        for (x, y) in spots: make(pname.split("_", 2)[2], (x, y, 0), props, extra=with_sr(sprites(f"Props/{pname}.png")[0]))

# --- Managers / StageManager ---
Mg = make("Managers")
def sm_extra(g):
    m = fid()
    regs = "".join(f"  - {{fileID: 11400000, guid: {rg}, type: 2}}\n" for rg in region_g)
    maps = "".join(f"  - {{fileID: {mg}}}\n" for mg in map_go)
    return [(m, mono(m, g, "StageManager", f"  spawner: {{fileID: {sp_ids['mb']}}}\n  regions:\n{regs}  regionMaps:\n{maps}"
                                          "  autoAdvance: 1\n  regionIdx: 0\n  stageIdx: 0\n  brokenCount: 0\n"))]
make("StageManager", parent=Mg, extra=sm_extra)
for fin in finishers: fin()
assert None not in blocks

# camera: CameraFollow + PixelPerfect PPU 32 / 288x512 (9 x 16 units, portrait)
cf = fid()
scene = scene.replace("  - component: {fileID: 519420033}\n", f"  - component: {{fileID: 519420033}}\n  - component: {{fileID: {cf}}}\n", 1)
scene = scene.replace("  m_AssetsPPU: 100\n  m_RefResolutionX: 180\n  m_RefResolutionY: 320\n",
                      "  m_AssetsPPU: 32\n  m_RefResolutionX: 288\n  m_RefResolutionY: 512\n", 1)
scene = scene.replace("  orthographic size: 1.6\n", "  orthographic size: 8\n", 1)
assert "m_AssetsPPU: 32" in scene and f"{{fileID: {cf}}}" in scene
cf_yaml = mono(cf, 519420028, "CameraFollow", f"  target: {{fileID: {K[1]}}}\n  offset: {{x: 0, y: -2}}\n  smoothTime: 0.15\n")
root_lines = "".join(f"  - {{fileID: {t}}}\n" for t in roots)
scene = scene.replace("--- !u!1660057539", cf_yaml + "".join(blocks) + "--- !u!1660057539", 1)
scene = scene.rstrip("\n") + "\n" + root_lines
open(SCENE, "w", encoding="utf-8", newline="\n").write(scene)
print("built:", len(blocks), "scene blocks, roots", len(roots))
