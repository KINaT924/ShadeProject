# 망령모으지기 인수인계

2D 모바일 방치형 RPG예요. 채굴할고양의 코어 루프를 바탕으로 만든 **과제용 모작**이에요.

- 엔진과 플랫폼: Unity 6000.3.8f1, URP 2D, Android, 세로 화면 (기준 해상도 1080×1920)
- 저장소: KINaT924/Sparta_Project (main 브랜치)
- 갱신일: 2026-11-29
- 진행도: 약 55% (과제 기준)
- 작업 안내서: `GUIDE_1-4.md` (1~4단계 스크립트와 Unity 연결 순서). **L1084까지 완료**
- 최종 결과물:
  1. 폰에서 실행되는 APK
  2. 과제 소개서 PDF. 코어 루프 구현 여부, 인게임 설계, 설계 의도를 담아요.
- 출시, 광고, 결제는 하지 않아요.

---

## 1. 게임 설계 결정사항

### 기본
- **시점과 그림체:** 탑다운, 세로 화면, 도트 그래픽이에요. 월드는 32 PPU, UI 스프라이트는 25 PPU예요. UI는 그림 1픽셀이 캔버스 4단위가 되게 맞췄어요.
- **이동:** 묘지기가 가장 가까운 묘를 찾아가서 자동으로 공격해요. 플레이어가 직접 움직이지 않아요.
- **기본 공격:** 삽 근접 공격이에요. 묘지기 본체는 항상 삽만 써요.
- **묘:** 반격하지 않는 수집 대상이에요.
  - 특수 묘는 10% 확률로 나오고, 보상은 5배예요.

### 스테이지 (무한 반복)
- 지역 하나에 스테이지가 3개 있어요(N-1부터 N-3까지). 할당량만큼 묘를 부수면 다음 스테이지로 넘어가요.
- 지역은 마을 → 도시 → 수도 → 마을 … 순서로 끝없이 돌아요.
  - 앞자리 숫자는 계속 올라가요(1-1, 2-1, 3-1, 4-1 …).
- 한 바퀴를 돌 때마다 보정 배율을 곱해요: 묘 체력 ×13, 보상 ×10 (`loopHpGrowth`, `loopRewardGrowth`).
  - 이건 보상이 아니라 **연속성 보정**이에요.
  - 3-3(수도) 다음 4-1(마을)에서 체력이 떨어지지 않게 하려는 거예요. 예: 3-3은 312, 4-1은 390.
- 지역별 모습:
  - 마을: 흙바닥, 나무 십자가 묘
  - 도시: 돌길, 비석
  - 수도: 대리석, 귀족 석관

### 재화 2종
| 재화 | 얻는 법 | 쓰는 곳 | 환생하면 |
|---|---|---|---|
| **혼** | 묘를 부숴요 | 무기별 데미지 강화, 랜턴 해금 | 초기화 |
| **환생 재화** (아이콘: 빛나는 랜턴) | 환생할 때 받아요 | 묘지기 기본 능력치 강화, 무기별 고유 강화 | 유지 |

- **환생 조건:** 2-1에 도달하면 환생할 수 있어요 (`needRegin = 2`).
- **환생 보상:** (현재 지역 번호 - 2 + 1) × 10이에요. 더 멀리 가서 환생할수록 많이 받아요.

### 하단 탭 3개
- **캐릭터:** 현재 종합 스탯을 보여줘요.
  - 공격력, 초당 공격 횟수, 치명타 확률과 배율, 혼 보상 배율, 환생 횟수, 환생 재화
- **무기:** 무기 아이콘 목록이 나오고, 누르면 그 무기의 고유 강화 목록이 나와요. 환생 재화로 사요.
  - 삽 고유 강화: 넓은 삽질, 연속 삽질 (3번째는 미정)
  - 파묘 보너스는 다른 강화와 겹쳐서 뺐어요.
- **환생:** 위쪽에 환생 조건과 환생 버튼이 있어요. 아래 스크롤 목록에서 환생 재화로 강화해요.

  | 강화 | 레벨당 효과 | 최대 | 기본 비용 | 비용 증가 |
  |---|---|---|---|---|
  | 공격력 | +10% | 무제한 | 5 | ×1.3 |
  | 공격 속도 | +5% | 20 | 5 | ×1.4 |
  | 치명타 확률 | +2%p | 20 | 8 | ×1.4 |
  | 혼 드랍률 증가 | +10% | 5 | 5 | ×1.35 |
  | 무기 슬롯 증가 | +1 | 3 | 50 | ×3 |

  - ⚠️ 무기 슬롯 증가는 아래 랜턴 해금 방식과 겹쳐서 다른 강화로 바꿔야 해요.

### 랜턴 무기 3종 (아트 완료, 코드는 아직 없음)
- 랜턴마다 **자기 랜턴이 머리 위에 떠 있어요.** 묘지기 모션 없이 각자 쿨타임마다 자동으로 발사해요.
- **해금:** 혼으로 해요. 순서는 고정이에요: 도깨비불 → 포이즌 장판 → 달빛 레이저.
  - 늦게 열리는 랜턴일수록 기본 DPS가 높고, 해금 비용과 강화 비용도 높아요.
  - 혼으로 사는 것이라 환생하면 초기화돼요. 이 부분은 확정이 필요해요.

| 랜턴 | 공격 방식 | 시작 쿨타임 | 스프라이트 |
|---|---|---|---|
| 도깨비불 | 가장 가까운 묘에 유도탄 2발 | 1.5초 | `Lantern_Wisp`, `FX_Wisp` |
| 포이즌 장판 | 묘가 있는 곳 중 한 곳을 골라 보라색 독 장판을 깔아요. 4초 동안 0.5초마다 피해, 반지름 1칸 | 4초 | `Lantern_Poison`, `FX_Poison` |
| 달빛 레이저 | 가장 가까운 묘 방향으로 직선 광선을 쏴요. 0.6초 동안 늘었다가 줄어들고, 줄 위의 묘를 전부 때려요. 길이는 화면 절반 | 5초 | `Lantern_Moon`, `FX_MoonBeam`, `FX_MoonBeam_Start` |

### 스킬 (아트 완료, 코드는 아직 없음)
- **행동력:** 0에서 300까지 초당 5씩 차요. 0에서 가득 차기까지 1분이에요.
- **스킬바:** 업그레이드 패널 바로 위에 한 줄로 붙어요. 행동력 게이지 원 1개와 스킬 버튼 4개예요.
- 스킬은 모두 N초 동안 지속되는 버프예요.

| 스킬 | 효과 | 코스트 | 지속 | 아이콘 |
|---|---|---|---|---|
| 질주 | 이동 속도 2배 | 50 | 10초 | `Skill_Dash` |
| 광분 | 공격 속도 +50% | 100 | 10초 | `Skill_Frenzy` |
| 집중 | 치명타 확률 +30% | 100 | 10초 | `Skill_Focus` |
| 수확 | 혼 보상 2배 | 150 | 15초 | `Skill_Harvest` |

---

## 2. 구현 현황

### 스크립트 (`Assets/Project/02.Scripts`)
| 파일 | 역할 |
|---|---|
| `Player/KeeperController.cs` | 가장 가까운 묘를 자동으로 쫓아가고, 사거리 안에 들어오면 무기를 발동해요. isMoving 애니메이션도 여기서 처리해요 |
| `Player/eSTATE` | IDLE, MOVING, ATTACKING 상태예요 |
| `Weapon/WeaponBase.cs` | 무기 공통 베이스예요. 최종 스탯은 `Recalc()`에서 계산해요: (기본 + 혼 강화) × 환생 배율, 공속(환생+버프+고유), 치확(환생+버프). `SetAtkBonus`는 혼 강화, `SetKeeperBonus`는 환생 강화, `SetBuff`는 스킬 버프, `SetUnique`는 무기 고유 강화예요. `InitBase`로 꺼진 채 시작하는 랜턴의 기본값 버그를 막아요 |
| `Weapon/ShovelWeapon.cs` | 삽 공격이에요. Attack 트리거를 발동하고, 8번 프레임의 `OnHitFrame()`에서 데미지가 들어가요. 고유 강화(넓은 삽질, 연속 삽질) 코드도 미리 들어 있어요 |
| `Player/AnimEventRelay.cs` | Body의 Animation Event(`HitFrame`)를 삽의 `OnHitFrame`으로 전달해요 |
| `GameInfo/SoundManager.cs` | 지역별 BGM과 효과음(`eSFX`)을 재생해요. `SoundManager.i.Play(eSFX.HIT)`처럼 불러요 |
| `GameInfo/FxManager.cs` | 피격(불꽃, 데미지 숫자, 치명타 흔들림)과 파괴(먼지, 혼 구슬, 흔들림) 연출을 만들어요 |
| `GameInfo/FxAnim.cs` | 스프라이트 프레임 애니메이션이에요. 한 번 재생 후 삭제되거나 반복해요 |
| `GameInfo/SoulOrb.cs`, `UI/DmgText.cs` | 혼 구슬이 HUD로 날아가는 연출, 떠오르는 데미지 숫자예요 |
| `Weapon/LanternWeapon.cs` | 랜턴 공통 부모(abstract)예요. 둥실 떠다니며 `FindTarget()`으로 목표를 찾아 자동 공격해요 |
| `Weapon/WispLantern.cs`, `WispShot.cs` | 도깨비불: 가까운 묘에 유도탄을 부채꼴로 쏴요 |
| `Weapon/PoisonLantern.cs`, `PoisonPool.cs` | 포이즌: 사거리 안 무작위 묘 자리에 독 장판을 깔아요 |
| `Weapon/MoonLantern.cs`, `MoonBeam.cs` | 달빛: 가까운 묘 방향 직선 레이저로 줄 위의 묘를 모두 때려요 |
| `GameInfo/LanternManager.cs` | 혼으로 랜턴을 순서대로 해금하고, 환생하면 다시 잠가요 |
| `Grave/Grave.cs`, `GraveSpawner.cs` | 묘의 체력, 피격, 파괴, 보상을 처리해요. 스포너는 `SetupStage(region, idx, hpMul, rewardMul)`로 묘를 만들어요 |
| `Stage/RegionData.cs`, `StageManager.cs` | 지역 데이터와 스테이지 진행을 맡아요. `RigionNum`, `Loop`, `ResetStage()`가 있어요 |
| `GameInfo/SoulManager.cs` | 혼을 획득하고 소비하고 초기화해요. `SetRewardBonus`로 보상 배율을 받아요 |
| `GameInfo/UpgradeManager.cs` | 혼으로 하는 무기별 데미지 강화예요. 환생하면 `ResetAll()`로 초기화돼요 |
| `GameInfo/RebirthManager.cs` | 환생 조건, 환생 재화 지급과 소비(`TrySpend`)예요. `RebirthCount`가 있어요 |
| `GameInfo/RebirthUpgradeManager.cs` | 환생 재화로 하는 강화예요(`eREBIRTH`: ATK, SPEED, CRI, REWARD, SLOT). 무기와 혼 매니저에 보너스를 적용해요 |
| `GameInfo/CameraFollow.cs` | 카메라가 묘지기를 따라가요. `Shake(power, time)`로 화면을 흔들어요 |
| `UI/HUD.cs` | 혼, 스테이지, 할당량을 표시해요 |
| `UI/UpgradeSlot.cs` | 혼 강화 슬롯이에요 |
| `UI/RebirthPanel.cs` | 환생 조건, 받을 재화, 보유 재화, 환생 버튼이에요 |
| `UI/RebirtUpgradeSlot.cs` | 환생 강화 슬롯이에요. 클래스 이름의 Rebirt 오타는 일부러 그대로 뒀어요 |
| `UI/TabMenu.cs` | 하단 탭이에요. `Open(idx)`로 패널 하나만 열어요 |
| `UI/StatPanel.cs` | 캐릭터 탭의 종합 스탯을 표시해요 |

### 씬 (`01.Scenes/Game.unity`)
- **Keeper:** Body(Animator), Lantern, KeeperController, ShovelWeapon이 있어요.
- **GraveSpawner:** 생성 영역은 8×12예요.
- **Maps:** 마을, 도시, 수도 맵이에요.
- **Main Camera:** Pixel Perfect 설정이에요(PPU 32, 288×512).
- **Managers:** StageManager, SoulManager, UpgradeManager(삽 1칸), RebirthManager, RebirthUpgradeManager(5칸), SoundManager(Audio Source 2개), FxManager가 있어요.
- **Keeper/Body:** AnimEventRelay가 붙어 있고, Keeper_Attack 클립에 `HitFrame` 이벤트가 있어요.
- **이펙트 프리팹:** `04.Prefabs/FX/`(Fx_Hit, Fx_Crit, Fx_Break, SoulOrb), `04.Prefabs/DmgText.prefab`
- BGM 3개는 Streaming + Vorbis로 바꿨어요.
- **Canvas:** HUD, UpgradePanel, CharacterPanel(StatPanel), WeaponPanel(비어 있음), RebirthPanel(ScrollView에 슬롯 4개), BottomTabBar가 있어요.
- **프리팹:** `04.Prefabs/UpgradeSlot_1.prefab`은 환생 강화 슬롯이에요.
  - 매니저 레퍼런스는 프리팹에 저장되지 않아요. 씬에 놓인 슬롯마다 직접 연결해요.

### 폰트
- 본문 폰트는 `neodgm.asset`(Neo둥근모, OFL 1.1)이에요.
  - 설정: Dynamic, RASTER_HINTED, 샘플링 16, 아틀라스 필터 Point
  - 글자 크기는 16의 배수(32, 48, 64)로 써요.
- 숫자와 영문 일부는 `Electronic Highway Sign SDF`예요. 이 폰트의 Fallback은 neodgm으로 바꿔야 해요.
- 직접 만든 `GraveKeeperHangulDot`은 글자가 뒤틀려서 쓰지 않아요. 지워도 돼요.

### 아트 (`03.Art/Sprites`)
- **Keeper_Sheet:** 48×48, 10프레임이에요. 0–1 Idle, 2–5 Walk, 6–9 Attack이고 실제로 맞는 프레임은 8이에요.
- **Lantern:** 16×16, 2프레임이에요.
- **묘:** 6종이에요(`Graves/`).
- **바닥과 소품:** 바닥 3종(`Grounds/`), 소품 8종(`Props/`)이에요.
- **`Weapons/`:**
  - Lantern_Wisp, Lantern_Poison, Lantern_Moon (각 2프레임)
  - FX_Wisp (4프레임, 오른쪽을 봐요. 피벗은 불덩이 머리)
  - FX_Poison (64×64, 4프레임)
  - FX_MoonBeam (32×16, Full Rect, 피벗 왼쪽. Tiled로 길이를 늘려요)
  - FX_MoonBeam_Start
- **`FX/`:** FX_Hit (3프레임), FX_Crit (4프레임), FX_Break (5프레임), FX_SoulOrb (2프레임)
- **`UI/`:**
  - 기본 UI: UI_Panel, UI_Slot, UI_Button_* (9-slice)
  - 재화와 스탯 아이콘: Icon_Soul, Icon_Atk, Icon_Speed, Icon_Cri, Icon_Rebirth
  - 무기 아이콘: Icon_Wisp, Icon_Poison, Icon_Moon, Icon_Lock
  - 스킬: Icon_Energy, Skill_Dash, Skill_Frenzy, Skill_Focus, Skill_Harvest, UI_SkillSlot (+ _Disabled)
  - UI_Circle: 원형 Fill 용도예요(Radial Fill로 쿨타임과 게이지를 그려요).

### 사운드 (`05.Audio`, 칩튠 직접 합성)
- **SFX:** Hit, Crit, Break, Soul, Upgrade, Denied, Click, StageClear, Rebirth, Skill, Unlock, Wisp, Poison, Moon
- **BGM:** Village(A단조, 92BPM), City(D 도리안, 112BPM), Capital(E 화성단음계, 80BPM)
  - 16마디 루프예요. 아직 직접 들어서 확인하지 않았어요.

---

## 3. 다음 할 일 (우선순위 순)

`GUIDE_1-4.md` 순서대로 진행해요. **지금은 2단계 중간이에요.**
- ✅ 0단계(WeaponBase 공통 수정), 1단계 스크립트와 Unity 연결
- ⚠️ 1단계 남은 것: 효과음 한 줄 4곳(TabMenu, UpgradeManager, RebirthUpgradeManager, RebirthManager, GUIDE L555)
- ✅ 2단계 스크립트: LanternWeapon ~ LanternManager (GUIDE L1084까지)
- ⏭️ 바로 다음: `UI/UnlockSlot.cs`(L1087) → RebirthManager 랜턴 잠금(L1156) → 2단계 Unity 연결(L1166)

1. ~~**타격감과 사운드**~~ (완료, 위 효과음 4곳만 남음)
   - SoundManager를 만들어서 효과음과 지역별 BGM을 재생해요.
   - 타격 이펙트, 치명타 이펙트, 묘 파괴 이펙트를 붙여요.
   - 혼 구슬이 HUD로 날아가게 해요.
   - 데미지 숫자와 화면 흔들림을 넣어요.
   - Attack 8번 프레임에 Animation Event를 넣어서 그때 데미지가 들어가게 해요.
   - 제자리에서 공격할 때도 묘 쪽을 바라보게 해요.
2. **랜턴 3종** (진행 중: 스크립트 대부분 완료, 해금 UI와 Unity 연결 남음)
   - LanternWeapon이 WeaponBase를 상속해요. 랜턴은 각자 Update에서 직접 타겟을 찾아요.
   - 발사체, 장판, 레이저 스크립트를 만들어요.
   - 혼으로 순서대로 해금하는 UI를 만들어요.
3. **스킬바:** 행동력 게이지, 스킬 4개, 버프 지속 시간 처리를 만들어요.
4. **무기 탭:** 무기 아이콘 목록과 고유 강화를 만들어요.
5. **저장과 불러오기:** 혼, 강화 레벨, 환생 재화와 환생 강화, 스테이지, 해금 상태를 저장해요. 오프라인 보상도 만들어요.
6. **APK 빌드:** 중간에 한 번 미리 빌드해서 폰 해상도에서 UI와 폰트를 확인해요.
7. **밸런스를 조정해요.**
8. **과제 소개서 PDF를 만들어요.**

### 정리할 것 (작은 항목)
- [ ] 환생 강화의 "무기 슬롯 증가"를 다른 강화로 바꿔요. 후보는 랜턴 해금 비용 할인이나 행동력 충전 속도예요.
- [ ] 랜턴 해금이 환생 시 초기화되는 게 맞는지 확정해요.
- [ ] `Electronic Highway Sign SDF`의 Fallback을 neodgm으로 바꾸고, GraveKeeperHangulDot 파일 3개를 지워요.
- [ ] neodgm의 OFL 라이선스 파일을 `03.Art/Fonts`에 넣어요.
- [x] BGM의 Import Settings를 Vorbis 압축으로 바꿔요.
- [ ] `Keeper_Sheet.png`와 `Lantern.png`의 Compression이 None인지 확인해요.
- [ ] 보상이 `int`라서 27-1 근처에서 넘칠 수 있어요. 나중에 `long`으로 바꿔요.
- [ ] 환생 확인 팝업이 아직 없어요.

---

## 4. 설계 의도 메모 (PDF에 쓸 내용)
- **재화를 2종으로 나눈 이유:** 혼은 한 판 안에서 쓰는 단기 성장이에요. 환생 재화는 판을 넘어 남는 장기 성장이에요. 환생하면 혼 강화가 사라지는 손해가 있지만, 영구 강화로 그 손해를 넘어서게 만들어서 "다시 시작할 이유"를 줘요.
- **환생 조건이 2-1인 이유:** 첫 지역 하나를 끝내야 환생을 처음 경험할 수 있어요. 그리고 더 멀리 갈수록 보상이 직선으로 늘어나서, 바로 환생할지 더 버틸지 고민하게 만들어요.
- **무한 지역 루프와 보정 배율:** 콘텐츠(지역 3개)는 그대로 다시 쓰면서 난이도는 계속 올라가요. 배율은 한 바퀴 돌았을 때 체력과 보상이 떨어지지 않게 맞춘 값이에요.
- **랜턴 3종의 공격 방식:** 단일 유도, 장판, 관통 직선으로 모두 달라서, 해금할 때마다 새로운 공격 방식이 생기는 성장을 보여줘요. 색도 청록, 보라, 하양으로 구분돼요.
- **스킬과 행동력:** 방치형이지만 틈틈이 접속해서 손으로 개입할 이유를 줘요. 게이지가 1분이면 차요.
- **도트 그래픽과 밝은 외곽선:** 어두운 바닥 위에서도 묘지기와 묘가 바로 눈에 띄게 했어요. 소품에는 일부러 외곽선을 넣지 않았어요.

---

## 5. 도구와 주의사항
- **아트와 사운드는 `Tools/ArtGen`의 Python 스크립트로 만들어요.** 표준 라이브러리만 써요. 결과물은 `out/`에 생기고, `out/`은 git에서 제외돼 있어요.
  - `draw_keeper.py`, `draw_graves.py`, `draw_maps.py`: 묘지기, 묘, 바닥, 소품
  - `draw_ui.py` → `install_ui.py`: UI 키트
  - `draw_fx.py`: 랜턴, 발사체, 이펙트, 스킬과 무기 아이콘
  - `make_sfx.py`: 칩튠 효과음과 BGM
  - `install_fx.py`: draw_fx와 make_sfx 결과물을 프로젝트에 넣어요. 이미 있는 파일은 건너뛰어요.
  - `make_kfont.py`, `ttf_read.py`: 예전 한글 폰트를 만들던 스크립트예요. 지금은 안 써요.
  - `install_sprites.py`, `build_scene.py`, `apply_v2.py`: 이미 한 번 실행한 기록용이에요. 다시 실행하지 않아요.
  - 같은 이름의 PNG를 덮어쓰면 기존 .meta(임포트 설정)가 그대로 유지돼요.
- **씬, 프리팹 YAML을 직접 고칠 때는 반드시 Unity를 닫은 상태에서 해요.**
  - 닫혔는지 확인: `tasklist | grep -i "^Unity.exe"`. 결과를 `head`로 자르면 Unity.exe가 안 보일 수 있어서 자르지 않아요.
  - 고친 뒤에는 `Tools/ArtGen/check_scene.py`로 검사해요.
- **카메라:** Pixel Perfect Camera가 Ortho Size를 자동으로 계산해요. 직접 바꿔도 적용되지 않아요.
