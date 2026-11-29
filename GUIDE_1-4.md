# 스크립트 안내 1~4단계

이 문서는 아래 4단계의 스크립트 작성과 Unity 연결 방법을 순서대로 정리한 거예요.

1. 타격감과 사운드
2. 랜턴 3종
3. 스킬바
4. 무기 탭

## 진행 방법
- 단계마다 **[스크립트]**를 먼저 작성하고, 컴파일 에러가 없는지 확인한 다음 **[Unity 연결]**을 해요.
- **단계마다 플레이로 확인하고 커밋해요.** 한 번에 다 하면 문제가 생겼을 때 원인을 찾기 어려워요.
- 표기 규칙:
  - **(새 파일)**: 통째로 새로 만드는 스크립트예요.
  - **(수정)**: 기존 파일에 추가하거나 바꾸는 부분이에요.
- 수치(쿨타임, 비용, 데미지)는 전부 임시 값이에요. 밸런스는 7단계에서 조정해요.

---

# 0. WeaponBase 수정 (1~4단계 공통, 가장 먼저 해요)

뒤 단계들이 모두 이 기능을 써서 한 번에 고쳐요. 추가하는 기능은 세 가지예요.
- **스킬 버프 반영:** `SetBuff`
- **무기 고유 강화 반영:** `SetUnique`, `uniqueSpd`
- **꺼진 상태에서 시작하는 랜턴을 위한 기본값 처리:** `InitBase`
  - 랜턴은 꺼진 채로 시작하기 때문에 Awake가 늦게 불려요.
  - Awake보다 강화 적용이 먼저 들어오면, 기본 공격력이 0으로 저장되는 버그가 생겨요. `InitBase`가 이걸 막아요.

### `Weapon/WeaponBase.cs` (수정)

필드 쪽 `float criAdd;` 줄 아래에 **추가**해요.
```csharp
    float buffSpd;                                                  // 스킬 버프 공속 보너스 (광분)
    float buffCri;                                                  // 스킬 버프 치확 보너스 (집중)
    protected float uniqueSpd;                                      // 무기 고유 강화 공속 보너스 (자식 무기에서 사용)
    bool isInit;                                                    // 기본값을 저장했는지 체크
```

`Awake()`를 아래로 **바꾸고**, `InitBase()`를 **추가**해요.
```csharp
    // 게임 시작 시 인스펙터에 입력된 값을 기본값으로 저장
    protected virtual void Awake()
    {
        InitBase();
    }

    // 기본값을 딱 한 번만 저장하는 메소드
    // 꺼진 채로 시작하는 랜턴은 Awake보다 강화 적용(Recalc)이 먼저 올 수 있어서 Recalc에서도 호출
    void InitBase()
    {
        if (isInit)
            return;

        isInit = true;
        baseAtk = atk;
        baseInterval = attackInterval;
        baseCri = cri;
    }
```

`Recalc()`를 아래로 **바꾸고**(`protected`로 바뀌어요), `SetBuff`와 `SetUnique`를 **추가**해요.
```csharp
    // 스킬 버프가 켜지거나 꺼질 때 SkillManager가 호출하는 메소드
    public void SetBuff(float spdPer, float criPlus)
    {
        buffSpd = spdPer;
        buffCri = criPlus;
        Recalc();
    }

    // 무기 고유 강화를 할 때 WeaponUniqueManager가 호출하는 메소드
    // slot 0, 1번이 무엇을 올리는지는 무기마다 다르기 때문에 자식 무기에서 덮어써서 사용
    public virtual void SetUnique(int slot, float value)
    {
    }

    // 기본값 + 혼 강화 + 환생 강화 + 스킬 버프 + 고유 강화를 합쳐서 최종 스탯을 만드는 메소드
    protected void Recalc()
    {
        InitBase();
        atk = (baseAtk + atkAdd) * atkMul;
        attackInterval = baseInterval / (1f + spdBonus + buffSpd + uniqueSpd);
        cri = Mathf.Clamp01(baseCri + criAdd + buffCri);
    }
```

### `Grave/Grave.cs` (수정): 묘 가운데 위치
묘의 피벗이 바닥이라서, 이펙트와 발사체가 노릴 "가운데" 위치를 하나 만들어요. `HpRatio` 줄 아래에 **추가**해요.
```csharp
    public Vector3 Center => transform.position + Vector3.up * 0.5f;    // 묘의 가운데 (피벗이 바닥이라 0.5칸 위)
```

---

# 1단계. 타격감과 사운드

## [스크립트]

### `Stage/StageManager.cs` (수정)
BGM을 고를 때 쓸 지역 종류 번호예요. `Loop` 프로퍼티 아래에 **추가**해요.
```csharp
    public int MapIdx => regionIdx % regions.Length;                    // 현재 지역 종류 (0 마을, 1 도시, 2 수도), BGM 선택용
```
`ClearStage()` 안의 `StageCleared?.Invoke();` 아래에 **추가**해요.
```csharp
        SoundManager.Inst.Play(eSFX.CLEAR);
```

### `GameInfo/SoundManager.cs` (새 파일)
```csharp
using UnityEngine;

// 효과음 종류 (인스펙터의 Sfxs 배열을 이 순서대로 채워야 함)
public enum eSFX
{
    HIT,
    CRIT,
    BREAK,
    SOUL,
    UPGRADE,
    DENIED,
    CLICK,
    CLEAR,
    REBIRTH,
    SKILL,
    UNLOCK,
    WISP,
    POISON,
    MOON
}

/// <summary>
/// 게임의 모든 소리를 재생하는 스크립트
/// 지역이 바뀌면 그 지역 BGM으로 바꾸고, 다른 스크립트는 SoundManager.Inst.Play(eSFX.HIT)처럼 효과음을 요청
/// </summary>

public class SoundManager : MonoBehaviour
{
    public static SoundManager Inst { get; private set; }  // 어디서든 부를 수 있는 단 하나의 매니저

    [Header("레퍼런스")]
    [SerializeField] StageManager stageMng;                 // 지역 변경 알림용 참조
    [SerializeField] AudioSource bgmSrc;                    // BGM 재생기 (Loop 체크)
    [SerializeField] AudioSource sfxSrc;                    // 효과음 재생기

    [Header("사운드")]
    [SerializeField] AudioClip[] bgms;                      // 지역 순서 BGM (마을, 도시, 수도)
    [SerializeField] AudioClip[] sfxs;                      // eSFX 순서 효과음
    [SerializeField] float sfxGap = 0.05f;                  // 같은 효과음의 최소 간격 (독 장판처럼 한 번에 여러 번 맞을 때 소리 폭주 방지)
    float[] lastTime;                                       // 효과음별 마지막 재생 시간

    private void Awake()
    {
        Inst = this;
        lastTime = new float[sfxs.Length];
    }

    private void OnEnable()
    {
        // 스테이지가 바뀔 때마다 BGM 확인
        stageMng.StageChanged += HandleStageChanged;
    }

    private void OnDisable()
    {
        // 연결 해제
        stageMng.StageChanged -= HandleStageChanged;
    }

    // 스테이지가 바뀌면 호출, 지역 종류가 바뀌었을 때만 BGM 교체
    void HandleStageChanged(string stageName)
    {
        AudioClip clip = bgms[stageMng.MapIdx];
        if (bgmSrc.clip == clip)
            return;

        bgmSrc.clip = clip;
        bgmSrc.Play();
    }

    // 효과음을 재생하는 메소드, 같은 소리가 너무 빨리 겹치면 무시
    public void Play(eSFX type)
    {
        int i = (int)type;
        if (Time.unscaledTime - lastTime[i] < sfxGap)
            return;

        lastTime[i] = Time.unscaledTime;
        sfxSrc.PlayOneShot(sfxs[i]);
    }
}
```

### `GameInfo/FxAnim.cs` (새 파일)
스프라이트 프레임을 넘겨 주는 아주 작은 애니메이션 재생기예요. 이펙트, 발사체, 랜턴 모두 이걸 써요. Animator를 만들지 않아도 돼요.
```csharp
using UnityEngine;

/// <summary>
/// 스프라이트 프레임을 순서대로 바꿔주는 간단한 애니메이션 스크립트
/// 한 번만 재생하면 끝나고 스스로 삭제(타격 이펙트), loop면 계속 반복(발사체, 장판, 랜턴)
/// </summary>

[RequireComponent(typeof(SpriteRenderer))]
public class FxAnim : MonoBehaviour
{
    [SerializeField] Sprite[] frames;           // 재생할 프레임 (순서대로)
    [SerializeField] float fps = 14f;           // 초당 프레임 수
    [SerializeField] bool loop;                 // 체크하면 무한 반복, 끄면 한 번 재생 후 삭제
    SpriteRenderer sr;                          // 그림을 바꿀 렌더러
    float timer;                                // 재생 시간

    private void Awake()
    {
        sr = GetComponent<SpriteRenderer>();
    }

    // 매 프레임 시간에 맞는 그림으로 교체
    private void Update()
    {
        timer += Time.deltaTime;
        int f = (int)(timer * fps);

        if (!loop && f >= frames.Length)
        {
            Destroy(gameObject);
            return;
        }

        sr.sprite = frames[f % frames.Length];
    }
}
```

### `UI/DmgText.cs` (새 파일)
```csharp
using TMPro;
using UnityEngine;

/// <summary>
/// 묘 위에 떠오르는 데미지 숫자 스크립트
/// 위로 올라가면서 점점 투명해지고 사라짐, 치명타는 크고 금색
/// </summary>

public class DmgText : MonoBehaviour
{
    [SerializeField] TMP_Text txt;                                          // 숫자를 표시할 월드 텍스트
    [SerializeField] float life = 0.6f;                                     // 떠 있는 시간
    [SerializeField] float rise = 0.8f;                                     // 올라가는 높이
    [SerializeField] Color normalColor = Color.white;                       // 일반 데미지 색
    [SerializeField] Color criColor = new Color(1f, 0.82f, 0.3f);           // 치명타 색
    float timer;                                                            // 지난 시간
    Vector3 startPos;                                                       // 처음 위치

    // FxManager가 생성 직후 호출, 숫자와 색을 정함
    public void Init(float dmg, bool isCri)
    {
        txt.text = dmg.ToString("N0");
        txt.color = isCri ? criColor : normalColor;
        if (isCri)
            transform.localScale *= 1.4f;
        startPos = transform.position;
    }

    // 위로 올라가며 투명해지고, 시간이 다 되면 삭제
    private void Update()
    {
        timer += Time.deltaTime;
        float k = timer / life;

        transform.position = startPos + Vector3.up * rise * k;
        txt.alpha = 1f - k;

        if (k >= 1f)
            Destroy(gameObject);
    }
}
```

### `GameInfo/SoulOrb.cs` (새 파일)
```csharp
using UnityEngine;

/// <summary>
/// 묘가 부서질 때 튀어나와 화면 위 혼 아이콘으로 날아가는 구슬 스크립트
/// 혼은 이미 지급된 상태이고, 이 구슬은 "혼을 얻었다"는 걸 눈으로 보여주는 연출만 담당
/// </summary>

public class SoulOrb : MonoBehaviour
{
    [SerializeField] float speed = 12f;             // HUD로 날아가는 속도
    [SerializeField] float scatter = 0.6f;          // 처음에 사방으로 튀는 거리
    [SerializeField] float scatterTime = 0.25f;     // 튀는 시간
    RectTransform icon;                             // 날아갈 목표 (HUD 혼 아이콘)
    Vector3 vel;                                    // 튀는 방향과 속도
    float timer;                                    // 지난 시간

    // FxManager가 생성 직후 호출, 목표 아이콘과 튀는 방향을 정함
    public void Init(RectTransform target)
    {
        icon = target;
        vel = (Vector3)(Random.insideUnitCircle.normalized * scatter / scatterTime);
    }

    // 처음엔 사방으로 튀었다가, 그 다음 HUD 아이콘 위치로 날아감
    private void Update()
    {
        timer += Time.deltaTime;
        if (timer < scatterTime)
        {
            transform.position += vel * Time.deltaTime;
            return;
        }

        // 화면 좌표(오버레이 캔버스)를 월드 좌표로 변환, 카메라가 움직여도 매 프레임 다시 계산
        Vector3 des = Camera.main.ScreenToWorldPoint(icon.position);
        des.z = 0f;
        transform.position = Vector3.MoveTowards(transform.position, des, speed * Time.deltaTime);

        if ((transform.position - des).sqrMagnitude < 0.04f)
        {
            SoundManager.Inst.Play(eSFX.SOUL);
            Destroy(gameObject);
        }
    }
}
```

### `GameInfo/FxManager.cs` (새 파일)
```csharp
using UnityEngine;

/// <summary>
/// 타격감 연출을 한곳에서 생성하는 스크립트
/// 피격(불꽃, 데미지 숫자, 치명타 흔들림)과 파괴(먼지, 혼 구슬, 흔들림)를 묘가 요청하면 만들어줌
/// </summary>

public class FxManager : MonoBehaviour
{
    public static FxManager Inst { get; private set; }     // 어디서든 부를 수 있는 단 하나의 매니저

    [Header("레퍼런스")]
    [SerializeField] CameraFollow cam;                      // 화면 흔들림용 참조
    [SerializeField] RectTransform soulIcon;                // HUD 혼 아이콘 (혼 구슬 목표)

    [Header("이펙트 프리팹")]
    [SerializeField] FxAnim hitFx;                          // 일반 타격 불꽃
    [SerializeField] FxAnim critFx;                         // 치명타 불꽃
    [SerializeField] FxAnim breakFx;                        // 묘 파괴 먼지
    [SerializeField] SoulOrb orbPrefab;                     // 혼 구슬
    [SerializeField] DmgText dmgTextPrefab;                 // 데미지 숫자

    [Header("연출 설정")]
    [SerializeField] int orbCount = 3;                      // 파괴 시 나오는 혼 구슬 수
    [SerializeField] float critShake = 0.08f;               // 치명타 흔들림 세기
    [SerializeField] float breakShake = 0.05f;              // 파괴 흔들림 세기

    private void Awake()
    {
        Inst = this;
    }

    // 묘가 맞았을 때 Grave가 호출, 불꽃 + 데미지 숫자, 치명타면 화면 흔들림
    public void Hit(Vector3 pos, float dmg, bool isCri)
    {
        Instantiate(isCri ? critFx : hitFx, pos, Quaternion.identity);
        Instantiate(dmgTextPrefab, pos + Vector3.up * 0.4f, Quaternion.identity).Init(dmg, isCri);

        if (isCri)
            cam.Shake(critShake, 0.12f);
    }

    // 묘가 부서졌을 때 Grave가 호출, 먼지 + 혼 구슬 + 화면 흔들림
    public void Break(Vector3 pos, Vector3 center)
    {
        Instantiate(breakFx, pos, Quaternion.identity);
        cam.Shake(breakShake, 0.1f);

        for (int i = 0; i < orbCount; i++)
            Instantiate(orbPrefab, center, Quaternion.identity).Init(soulIcon);
    }
}
```

### `GameInfo/CameraFollow.cs` (수정): 화면 흔들림
흔들림이 따라가기 계산에 섞이지 않게, 따라가는 위치(`followPos`)를 따로 저장해요. 필드와 메서드를 아래처럼 바꿔요.
```csharp
    Vector3 velocity;       // 현재 속도 값
    Vector3 followPos;      // 흔들림을 뺀 실제 따라가는 위치
    float shakePower;       // 흔들림 세기
    float shakeTimer;       // 남은 흔들림 시간

    private void Awake()
    {
        followPos = transform.position;
    }

    private void LateUpdate()
    {
        if (target == null)
            return;

        Vector3 desired = target.position + (Vector3)offset;
        desired.z = transform.position.z;

        // 카메라가 부드럽게 따라가기 위한 설정 (흔들림은 마지막에 따로 더함)
        followPos = Vector3.SmoothDamp(followPos, desired, ref velocity, smoothTime);

        Vector3 shake = Vector3.zero;
        if (shakeTimer > 0f)
        {
            shakeTimer -= Time.deltaTime;
            shake = (Vector3)(Random.insideUnitCircle * shakePower);
        }
        transform.position = followPos + shake;
    }

    // 치명타, 파괴 때 FxManager가 호출하는 화면 흔들림
    public void Shake(float power, float time)
    {
        shakePower = power;
        shakeTimer = time;
    }
```

### `Grave/Grave.cs` (수정): 연출 호출
`TakeDamage` 안의 `PlayHitFlash();` 아래에 **추가**해요.
```csharp
        FxManager.Inst.Hit(Center, dmg, isCri);
        SoundManager.Inst.Play(isCri ? eSFX.CRIT : eSFX.HIT);
```
`Break()` 안의 `Destroy(gameObject);` 위에 **추가**해요.
```csharp
        FxManager.Inst.Break(transform.position, Center);
        SoundManager.Inst.Play(eSFX.BREAK);
```
`TakeDamage`와 `Break`에 있는 `Debug.Log` 두 줄은 **지워요.** 랜턴이 생기면 초당 수십 번 찍혀서 폰에서 느려져요.

### `Weapon/ShovelWeapon.cs` (수정): 타격 프레임에 데미지
지금은 공격을 시작하는 순간 데미지가 들어가요. 이걸 삽이 묘에 닿는 순간(Attack 8번 프레임)으로 바꿔요. 4단계 고유 강화(넓은 삽질, 연속 삽질)도 여기에 미리 넣어요. 클래스 전체를 아래로 **바꿔요**.
```csharp
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// 시작 무기인 삽을 관리하는 스크립트
/// 공격 모션을 시작하고, 삽이 닿는 프레임(Animation Event)에 실제 데미지를 줌
/// 고유 강화: 넓은 삽질(주변 묘에도 피해), 연속 삽질(확률로 한 번 더)
/// </summary>

public class ShovelWeapon : WeaponBase
{
    [Header("연출")]
    [SerializeField] Animator anim;                         // 묘지기 기본 공격 모션 애니메이션
    [SerializeField] string attackTrigger = "Attack";       // 애니메이터에 설정된 트리거 이름

    [Header("고유 강화")]
    [SerializeField] float splashRate = 0.5f;               // 넓은 삽질: 주변 묘가 받는 피해 비율
    float splashRadius;                                     // 넓은 삽질 범위 (0이면 없음)
    float doubleChance;                                     // 연속 삽질 확률 (0.05 = 5%)

    Grave pendingTarget;                                    // 모션이 끝나면 때릴 묘
    float pendingDmg;                                       // 그때 줄 데미지
    bool pendingCri;                                        // 치명타 여부
    private static readonly List<Grave> hits = new List<Grave>();     // 넓은 삽질 대상 임시 목록

    // 공격 시작, 애니메이터가 없으면 바로 때림
    protected override void PerformAttack(Grave target, float dmg, bool isCri)
    {
        if (anim == null)
        {
            DealHit(target, dmg, isCri);
            return;
        }

        pendingTarget = target;
        pendingDmg = dmg;
        pendingCri = isCri;
        anim.SetTrigger(attackTrigger);
    }

    // Attack 클립 8번 프레임의 Animation Event가 AnimEventRelay를 통해 호출
    // 그 사이 묘가 사라졌으면 헛스윙
    public void OnHitFrame()
    {
        if (pendingTarget != null && pendingTarget.IsAlive)
            DealHit(pendingTarget, pendingDmg, pendingCri);

        pendingTarget = null;
    }

    // 실제 데미지 처리, 고유 강화가 있으면 추가 타격과 주변 피해까지
    void DealHit(Grave target, float dmg, bool isCri)
    {
        target.TakeDamage(dmg, isCri);

        if (doubleChance > 0f && Random.value < doubleChance && target.IsAlive)
            target.TakeDamage(dmg, isCri);

        if (splashRadius <= 0f)
            return;

        // 목표 주변의 다른 묘를 먼저 모은 뒤 때림 (때리는 도중 목록이 바뀌는 것 방지)
        hits.Clear();
        foreach (Grave g in Grave.Active)
        {
            if (g != target && g.IsAlive && Vector2.Distance(g.transform.position, target.transform.position) <= splashRadius)
                hits.Add(g);
        }
        foreach (Grave g in hits)
            g.TakeDamage(dmg * splashRate, false);
    }

    // 무기 고유 강화 적용: 0번 넓은 삽질 범위, 1번 연속 삽질 확률
    public override void SetUnique(int slot, float value)
    {
        if (slot == 0)
            splashRadius = value;
        else
            doubleChance = value;
    }
}
```

### `Player/AnimEventRelay.cs` (새 파일)
Animation Event는 **Animator가 붙은 오브젝트(Body)**의 함수만 부를 수 있어요. 삽 스크립트는 Keeper 본체에 있어서, Body에서 삽으로 신호를 전달해 주는 스크립트가 필요해요.
```csharp
using UnityEngine;

/// <summary>
/// Body(Animator가 있는 오브젝트)에 붙어서 애니메이션 이벤트를 삽에게 전달하는 스크립트
/// Animation Event는 같은 오브젝트의 함수만 부를 수 있어서 필요한 중계 역할
/// </summary>

public class AnimEventRelay : MonoBehaviour
{
    [SerializeField] ShovelWeapon shovel;       // 신호를 받을 삽

    // Attack 클립의 Animation Event에서 선택할 함수
    public void HitFrame()
    {
        shovel.OnHitFrame();
    }
}
```

### `Player/KeeperController.cs` (수정): 묘 쪽 바라보기 (+ 3단계 질주 준비)
`Update()` 안의 `state = eSTATE.ATTACKING;` 아래에 **추가**해요.
```csharp
            // 제자리 공격 중에도 묘 쪽을 바라봄
            if (bodySr != null)
                bodySr.flipX = curTarget.transform.position.x < transform.position.x;
```

### 버튼과 진행 효과음 (수정)
| 파일 | 위치 | 추가할 줄 |
|---|---|---|
| `UI/TabMenu.cs` | `Open()` 맨 위 | `SoundManager.Inst.Play(eSFX.CLICK);` |
| `GameInfo/UpgradeManager.cs` | `TryUpgrade` 안 `info.lv++;` 위 | `SoundManager.Inst.Play(eSFX.UPGRADE);` |
| `GameInfo/RebirthUpgradeManager.cs` | `TryUpgrade` 안 `info.lv++;` 위 | `SoundManager.Inst.Play(eSFX.UPGRADE);` |
| `GameInfo/RebirthManager.cs` | `DoRebirth` 안 `rebirthCount++;` 아래 | `SoundManager.Inst.Play(eSFX.REBIRTH);` |

## [Unity 연결]
1. **오디오 설정**
   - `05.Audio/BGM`의 wav 3개를 선택하고 Load Type을 **Streaming**, Compression Format을 **Vorbis**로 바꾸고 Apply를 눌러요.
2. **SoundManager**
   - `Managers` 아래에 빈 오브젝트 `SoundManager`를 만들어요.
   - 같은 오브젝트에 SoundManager 스크립트와 **Audio Source 2개**를 붙여요.
     - 첫 번째 Audio Source(BGM): Loop 체크, Play On Awake 해제, Volume 0.5
     - 두 번째 Audio Source(SFX): Play On Awake 해제
   - 연결해요: Stage Mng, Bgm Src(첫 번째), Sfx Src(두 번째)
   - **Bgms 3칸:** BGM_Village, BGM_City, BGM_Capital
   - **Sfxs 14칸 (순서 중요):** Hit, Crit, Break, Soul, Upgrade, Denied, Click, StageClear, Rebirth, Skill, Unlock, Wisp, Poison, Moon
3. **이펙트 프리팹 3개** (`04.Prefabs/FX` 폴더를 새로 만들어요)
   - 빈 오브젝트에 Sprite Renderer와 FxAnim을 붙여요. Sprite Renderer의 Order in Layer는 **20**이에요. 묘보다 위에 보이게 하려는 거예요.

     | 프리팹 | Frames | Fps | Loop |
     |---|---|---|---|
     | FX_Hit | FX_Hit_0~2 | 18 | 끔 |
     | FX_Crit | FX_Crit_0~3 | 16 | 끔 |
     | FX_Break | FX_Break_0~4 | 14 | 끔 |

   - Frames 배열은 Project 창에서 스프라이트 시트를 펼쳐서, 조각들을 한꺼번에 선택하고 배열 제목 위로 끌어다 놓으면 한 번에 들어가요.
4. **SoulOrb 프리팹**
   - Sprite Renderer(FX_SoulOrb_0, Order 30), FxAnim(FX_SoulOrb_0~1, Fps 8, **Loop 체크**), SoulOrb을 붙여요.
5. **DmgText 프리팹**
   - Hierarchy 우클릭 → **3D Object → Text - TextMeshPro**로 만들어요. UI 쪽이 아니라 3D 쪽이에요.
   - 텍스트 설정:
     - Font Asset: neodgm
     - Font Size: 4
     - Alignment: 가운데
     - Extra Settings → Order in Layer: 40
   - DmgText 스크립트를 붙이고 Txt에 자기 자신의 TMP를 넣어요. 그리고 프리팹으로 만들어요.
6. **FxManager**
   - `Managers` 아래에 `FxManager`를 만들고 스크립트를 붙여요.
   - 연결해요:
     - Cam: Main Camera
     - Soul Icon: HUD의 혼 아이콘 Image
     - 프리팹 5개
7. **타격 프레임 이벤트**
   - Keeper/Body에 **AnimEventRelay**를 붙이고, Shovel 칸에 Keeper의 ShovelWeapon을 넣어요.
   - Body를 선택한 채 Window → Animation → **Animation** 창을 열어요. 클립을 **Attack**으로 바꿔요.
   - 삽이 내려찍는 프레임에서 **Add Event**(타임라인 위의 깃발 버튼)를 눌러요. 시트 기준 8번 그림(Keeper_Sheet_8)이 보이는 곳이에요.
   - Inspector의 Function에서 **HitFrame()**을 골라요.
8. 저장하고 플레이해서 확인해요.
   - 맞을 때 불꽃, 숫자, 소리가 나와요.
   - 치명타일 때 금색 숫자가 뜨고 화면이 흔들려요.
   - 묘가 부서지면 먼지가 일고 혼 구슬이 HUD로 날아가요.
   - 지역이 바뀌면 BGM이 바뀌어요.
   - 데미지가 삽이 닿는 순간에 들어가요.

---

# 2단계. 랜턴 3종

## [스크립트]

### `Weapon/LanternWeapon.cs` (새 파일)
```csharp
using UnityEngine;

/// <summary>
/// 머리 위에 떠 있는 랜턴 무기들의 공통 부모 스크립트
/// 둥실둥실 떠다니며, 묘지기 모션과 상관없이 스스로 목표를 찾아 쿨타임마다 자동 공격
/// </summary>

public abstract class LanternWeapon : WeaponBase
{
    [Header("랜턴 연출")]
    [SerializeField] float bobHeight = 0.08f;       // 위아래로 떠다니는 높이
    [SerializeField] float bobSpeed = 2f;           // 떠다니는 속도
    Vector3 basePos;                                // 처음 놓인 위치 (묘지기 기준)
    float bobPhase;                                 // 랜턴마다 다른 박자로 떠다니게 하는 값

    protected override void Awake()
    {
        base.Awake();
        basePos = transform.localPosition;
        bobPhase = Random.value * 6.28f;
    }

    // 쿨타임 계산(부모) + 떠다니기 + 목표를 찾아 공격 시도
    protected override void Update()
    {
        base.Update();
        transform.localPosition = basePos + Vector3.up * Mathf.Sin(Time.time * bobSpeed + bobPhase) * bobHeight;
        TryAttack(FindTarget());
    }

    // 공격할 묘를 고르는 메소드, 기본은 사거리 안에서 가장 가까운 묘 (랜덤이 필요한 랜턴은 덮어씀)
    protected virtual Grave FindTarget()
    {
        Grave nearest = null;
        float nearestSqr = range * range;
        Vector2 pos = transform.position;

        foreach (Grave g in Grave.Active)
        {
            if (!g.IsAlive)
                continue;

            float sqr = ((Vector2)g.transform.position - pos).sqrMagnitude;
            if (sqr < nearestSqr)
            {
                nearestSqr = sqr;
                nearest = g;
            }
        }
        return nearest;
    }
}
```

### `Weapon/WispShot.cs` (새 파일)
```csharp
using UnityEngine;

/// <summary>
/// 도깨비불 유도탄 스크립트
/// 목표 묘를 향해 방향을 틀며 날아가고, 닿으면 데미지를 주고 사라짐
/// </summary>

public class WispShot : MonoBehaviour
{
    [SerializeField] float speed = 7f;              // 날아가는 속도
    [SerializeField] float turnSpeed = 360f;        // 초당 꺾을 수 있는 각도
    [SerializeField] float turnAccel = 1440f;       // 시간이 갈수록 더 잘 꺾이게 (목표 주위를 빙빙 도는 것 방지)
    [SerializeField] float life = 3f;               // 최대 비행 시간
    Grave target;                                   // 목표 묘
    float dmg;                                      // 줄 데미지
    bool isCri;                                     // 치명타 여부
    Vector2 dir;                                    // 현재 날아가는 방향

    // 랜턴이 생성 직후 호출, 목표와 데미지, 처음 방향을 정함
    public void Init(Grave t, float d, bool c, Vector2 startDir)
    {
        target = t;
        dmg = d;
        isCri = c;
        dir = startDir.normalized;
    }

    // 목표 쪽으로 조금씩 방향을 틀며 이동, 닿으면 데미지
    private void Update()
    {
        life -= Time.deltaTime;
        // shortcut: 목표가 먼저 부서지면 그냥 사라짐, 다른 묘로 옮겨가게 하려면 여기서 재탐색
        if (life <= 0f || target == null || !target.IsAlive)
        {
            Destroy(gameObject);
            return;
        }

        Vector2 to = target.Center - transform.position;
        if (to.sqrMagnitude < 0.06f)
        {
            target.TakeDamage(dmg, isCri);
            Destroy(gameObject);
            return;
        }

        turnSpeed += turnAccel * Time.deltaTime;
        dir = Vector3.RotateTowards(dir, to.normalized, turnSpeed * Mathf.Deg2Rad * Time.deltaTime, 0f);
        transform.position += (Vector3)(dir * speed * Time.deltaTime);
        transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg);
    }
}
```

### `Weapon/WispLantern.cs` (새 파일)
```csharp
using UnityEngine;

/// <summary>
/// 도깨비불 랜턴 스크립트
/// 가장 가까운 묘에게 유도탄을 여러 발(기본 2발) 부채꼴로 발사
/// 고유 강화: 0번 발사 수 증가, 1번 공격 속도 증가
/// </summary>

public class WispLantern : LanternWeapon
{
    [Header("도깨비불")]
    [SerializeField] WispShot shotPrefab;           // 유도탄 프리팹
    [SerializeField] int shotCount = 2;             // 기본 발사 수
    [SerializeField] float spreadAngle = 30f;       // 양 끝 탄이 벌어지는 각도
    int extraShot;                                  // 고유 강화로 늘어난 발사 수

    // 목표 방향 기준으로 부채꼴로 유도탄 발사 (한 발마다 atk 데미지)
    protected override void PerformAttack(Grave target, float dmg, bool isCri)
    {
        SoundManager.Inst.Play(eSFX.WISP);

        int count = shotCount + extraShot;
        Vector2 dir = (target.Center - transform.position).normalized;

        for (int i = 0; i < count; i++)
        {
            float ang = count == 1 ? 0f : Mathf.Lerp(-spreadAngle, spreadAngle, i / (float)(count - 1));
            WispShot shot = Instantiate(shotPrefab, transform.position, Quaternion.identity);
            shot.Init(target, dmg, isCri, Quaternion.Euler(0f, 0f, ang) * dir);
        }
    }

    // 고유 강화 적용: 0번 발사 수, 1번 공격 속도
    public override void SetUnique(int slot, float value)
    {
        if (slot == 0)
        {
            extraShot = (int)value;
        }
        else
        {
            uniqueSpd = value;
            Recalc();
        }
    }
}
```

### `Weapon/PoisonPool.cs` (새 파일)
```csharp
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// 바닥에 깔리는 독 장판 스크립트
/// 정해진 시간 동안 일정 간격으로 범위 안의 모든 묘에게 데미지, 끝날 때 서서히 사라짐
/// </summary>

public class PoisonPool : MonoBehaviour
{
    [SerializeField] SpriteRenderer sr;             // 장판 그림 (사라질 때 투명하게)
    [SerializeField] float fadeTime = 0.3f;         // 사라지는 시간
    float dmg;                                      // 한 번에 주는 데미지
    bool isCri;                                     // 치명타 여부 (장판 전체에 적용)
    float duration;                                 // 지속 시간
    float tick;                                     // 데미지 간격
    float radius;                                   // 범위 반지름
    float timer;                                    // 지난 시간
    float tickTimer;                                // 다음 데미지까지 남은 시간
    private static readonly List<Grave> hits = new List<Grave>();     // 이번에 맞을 묘 임시 목록

    // 랜턴이 생성 직후 호출, 데미지와 시간, 크기를 정함 (그림은 크기 1일 때 반지름 1칸)
    public void Init(float d, bool c, float dur, float tk, float r)
    {
        dmg = d;
        isCri = c;
        duration = dur;
        tick = tk;
        radius = r;
        transform.localScale = Vector3.one * r;
    }

    // 간격마다 범위 안 묘에게 데미지, 끝나갈수록 투명해지고 시간이 다 되면 삭제
    private void Update()
    {
        timer += Time.deltaTime;
        tickTimer -= Time.deltaTime;

        if (tickTimer <= 0f)
        {
            tickTimer = tick;
            hits.Clear();
            foreach (Grave g in Grave.Active)
            {
                if (g.IsAlive && Vector2.Distance(g.transform.position, transform.position) <= radius)
                    hits.Add(g);
            }
            foreach (Grave g in hits)
                g.TakeDamage(dmg, isCri);
        }

        float left = duration - timer;
        if (left < fadeTime)
        {
            Color c = sr.color;
            c.a = Mathf.Max(0f, left / fadeTime);
            sr.color = c;
        }

        if (timer >= duration)
            Destroy(gameObject);
    }
}
```

### `Weapon/PoisonLantern.cs` (새 파일)
```csharp
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// 포이즌 장판 랜턴 스크립트
/// 사거리 안의 묘 중 하나를 무작위로 골라 그 자리에 독 장판을 깜
/// 고유 강화: 0번 범위 증가, 1번 지속 시간 증가
/// </summary>

public class PoisonLantern : LanternWeapon
{
    [Header("포이즌 장판")]
    [SerializeField] PoisonPool poolPrefab;         // 독 장판 프리팹
    [SerializeField] float duration = 4f;           // 기본 지속 시간
    [SerializeField] float tick = 0.5f;             // 데미지 간격
    [SerializeField] float radius = 1f;             // 기본 반지름
    float addRadius;                                // 고유 강화로 늘어난 반지름
    float addDuration;                              // 고유 강화로 늘어난 지속 시간
    private static readonly List<Grave> cands = new List<Grave>();    // 후보 묘 임시 목록

    // 목표 선택을 "가장 가까운 묘"에서 "사거리 안 무작위 묘"로 바꿈
    protected override Grave FindTarget()
    {
        cands.Clear();
        foreach (Grave g in Grave.Active)
        {
            if (g.IsAlive && Vector2.Distance(g.transform.position, transform.position) <= range)
                cands.Add(g);
        }
        return cands.Count > 0 ? cands[Random.Range(0, cands.Count)] : null;
    }

    // 고른 묘의 발밑에 독 장판 생성 (한 번 맞을 때마다 atk 데미지)
    protected override void PerformAttack(Grave target, float dmg, bool isCri)
    {
        SoundManager.Inst.Play(eSFX.POISON);
        PoisonPool pool = Instantiate(poolPrefab, target.transform.position, Quaternion.identity);
        pool.Init(dmg, isCri, duration + addDuration, tick, radius + addRadius);
    }

    // 고유 강화 적용: 0번 범위, 1번 지속 시간
    public override void SetUnique(int slot, float value)
    {
        if (slot == 0)
            addRadius = value;
        else
            addDuration = value;
    }
}
```

### `Weapon/MoonBeam.cs` (새 파일)
```csharp
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// 달빛 레이저 스크립트
/// 발사 순간 직선 위의 모든 묘에게 한 번 데미지, 그림은 빠르게 뻗었다가 얇아지며 사라짐
/// </summary>

public class MoonBeam : MonoBehaviour
{
    [SerializeField] SpriteRenderer beamSr;         // 레이저 몸통 (Draw Mode Tiled, 피벗 왼쪽)
    [SerializeField] float life = 0.6f;             // 전체 연출 시간
    [SerializeField] float graveHalf = 0.4f;        // 묘의 반 폭 (레이저 굵기에 더해서 판정)
    float length;                                   // 레이저 길이
    float width;                                    // 레이저 굵기
    float timer;                                    // 지난 시간
    private static readonly List<Grave> hits = new List<Grave>();     // 이번에 맞을 묘 임시 목록

    // 랜턴이 생성 직후 호출, 직선 위의 묘를 모두 찾아 데미지
    public void Init(Vector2 dir, float len, float wid, float dmg, bool isCri)
    {
        length = len;
        width = wid;
        Vector2 start = transform.position;

        hits.Clear();
        foreach (Grave g in Grave.Active)
        {
            if (!g.IsAlive)
                continue;

            Vector2 to = (Vector2)g.Center - start;
            float along = Vector2.Dot(to, dir);                         // 레이저 방향으로 얼마나 앞에 있는지
            float side = Mathf.Abs(to.x * dir.y - to.y * dir.x);        // 레이저에서 옆으로 떨어진 거리
            if (along >= 0f && along <= len && side <= wid * 0.5f + graveHalf)
                hits.Add(g);
        }
        foreach (Grave g in hits)
            g.TakeDamage(dmg, isCri);

        UpdateLook(0f);
    }

    // 시간에 맞춰 길이와 굵기를 바꾸고, 끝나면 삭제
    private void Update()
    {
        timer += Time.deltaTime;
        float k = timer / life;
        if (k >= 1f)
        {
            Destroy(gameObject);
            return;
        }
        UpdateLook(k);
    }

    // 앞 30% 시간 동안 끝까지 뻗고, 뒤로 갈수록 얇아짐
    void UpdateLook(float k)
    {
        beamSr.size = new Vector2(length * Mathf.Clamp01(k / 0.3f), 0.5f);                     // 스프라이트 높이 16px = 0.5칸
        beamSr.transform.localScale = new Vector3(1f, width / 0.5f * (1f - k * k), 1f);
    }
}
```

### `Weapon/MoonLantern.cs` (새 파일)
```csharp
using UnityEngine;

/// <summary>
/// 달빛 레이저 랜턴 스크립트
/// 가장 가까운 묘 방향으로 직선 레이저를 쏴서 그 줄의 묘를 모두 때림
/// 고유 강화: 0번 길이 증가, 1번 굵기 증가
/// </summary>

public class MoonLantern : LanternWeapon
{
    [Header("달빛 레이저")]
    [SerializeField] MoonBeam beamPrefab;           // 레이저 프리팹
    [SerializeField] float length = 5f;             // 기본 길이 (화면 절반 정도)
    [SerializeField] float width = 0.5f;            // 기본 굵기
    float addLength;                                // 고유 강화로 늘어난 길이
    float addWidth;                                 // 고유 강화로 늘어난 굵기

    // 목표 방향으로 회전한 레이저를 랜턴 위치에 생성
    protected override void PerformAttack(Grave target, float dmg, bool isCri)
    {
        SoundManager.Inst.Play(eSFX.MOON);

        Vector2 dir = (target.Center - transform.position).normalized;
        float ang = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg;
        MoonBeam beam = Instantiate(beamPrefab, transform.position, Quaternion.Euler(0f, 0f, ang));
        beam.Init(dir, length + addLength, width + addWidth, dmg, isCri);
    }

    // 고유 강화 적용: 0번 길이, 1번 굵기
    public override void SetUnique(int slot, float value)
    {
        if (slot == 0)
            addLength = value;
        else
            addWidth = value;
    }
}
```

### `GameInfo/LanternManager.cs` (새 파일)
```csharp
using System;
using UnityEngine;

/// <summary>
/// 랜턴 해금을 관리하는 스크립트
/// 혼을 써서 정해진 순서(도깨비불 → 포이즌 → 달빛)대로 하나씩 열고, 환생하면 다시 잠금
/// 해금된 랜턴과 그 랜턴의 혼 강화 슬롯만 화면에 켜줌
/// </summary>

public class LanternManager : MonoBehaviour
{
    [Serializable] public class LanternInfo
    {
        public LanternWeapon lantern;       // 해금할 랜턴 (씬에서 꺼진 채로 시작)
        public long unlockCost;             // 해금 비용 (혼)
        public GameObject upgradeSlot;      // 해금되면 보여줄 혼 강화 슬롯
    }

    [Header("레퍼런스")]
    [SerializeField] SoulManager soulMng;           // 혼 소비용 참조
    [SerializeField] GameObject unlockSlot;         // 다음 랜턴 해금 슬롯 (다 열면 숨김)

    [Header("랜턴 목록 (해금 순서)")]
    [SerializeField] LanternInfo[] lanterns;        // 도깨비불, 포이즌, 달빛 순서
    [SerializeField] int unlocked;                  // 해금된 개수 (디버그 확인용)
    public event Action Unlocked;                   // 해금 상태 변경 알림

    public int UnlockedCount => unlocked;
    public bool IsAllUnlocked => unlocked >= lanterns.Length;
    public long NextCost => IsAllUnlocked ? 0 : lanterns[unlocked].unlockCost;     // 다음 해금 비용

    private void Start()
    {
        Apply();
    }

    // 해금 버튼에서 호출, 혼이 충분하면 다음 랜턴을 엶
    public bool TryUnlockNext()
    {
        if (IsAllUnlocked)
            return false;
        if (!soulMng.TrySpend(NextCost))
        {
            SoundManager.Inst.Play(eSFX.DENIED);
            return false;
        }

        unlocked++;
        Apply();
        SoundManager.Inst.Play(eSFX.UNLOCK);
        Unlocked?.Invoke();
        return true;
    }

    // 환생할 때 RebirthManager가 호출, 모든 랜턴을 다시 잠금
    public void ResetAll()
    {
        unlocked = 0;
        Apply();
        Unlocked?.Invoke();
    }

    // 해금된 랜턴과 강화 슬롯만 켜고, 해금 슬롯은 남은 게 있을 때만 켬
    void Apply()
    {
        for (int i = 0; i < lanterns.Length; i++)
        {
            bool on = i < unlocked;
            lanterns[i].lantern.gameObject.SetActive(on);
            if (lanterns[i].upgradeSlot != null)
                lanterns[i].upgradeSlot.SetActive(on);
        }
        unlockSlot.SetActive(!IsAllUnlocked);
    }
}
```

### `UI/UnlockSlot.cs` (새 파일)
```csharp
using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 업그레이드 패널에서 "다음 랜턴 해금"을 보여주는 슬롯 스크립트
/// 다음에 열릴 랜턴의 아이콘, 이름, 비용을 보여주고 버튼으로 해금 요청
/// </summary>

public class UnlockSlot : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] LanternManager lanternMng;     // 해금 요청할 매니저
    [SerializeField] SoulManager soulMng;           // 혼 변경 알림용

    [Header("UI 관련")]
    [SerializeField] Image icon;                    // 다음 랜턴 아이콘
    [SerializeField] TMP_Text titleText;            // 다음 랜턴 이름
    [SerializeField] TMP_Text costText;             // 해금 비용
    [SerializeField] Button btn;                    // 해금 버튼
    [SerializeField] Sprite[] icons;                // 해금 순서대로 아이콘 (Icon_Wisp, Icon_Poison, Icon_Moon)
    [SerializeField] string[] titles = { "도깨비불 해금", "포이즌 장판 해금", "달빛 레이저 해금" };

    private void OnEnable()
    {
        // 혼이나 해금 상태가 바뀌면 갱신
        soulMng.SoulChanged += HandleSoulChanged;
        lanternMng.Unlocked += Refresh;
        btn.onClick.AddListener(OnClickUnlock);
        Refresh();
    }

    private void OnDisable()
    {
        // 연결 해제
        soulMng.SoulChanged -= HandleSoulChanged;
        lanternMng.Unlocked -= Refresh;
        btn.onClick.RemoveListener(OnClickUnlock);
    }

    // 버튼을 누르면 호출
    void OnClickUnlock()
    {
        lanternMng.TryUnlockNext();
    }

    // 혼이 바뀌면 버튼 활성 상태 갱신
    void HandleSoulChanged(long soul)
    {
        Refresh();
    }

    // 다음 랜턴 정보와 버튼 상태를 갱신 (다 열었으면 LanternManager가 이 슬롯을 꺼줌)
    void Refresh()
    {
        if (lanternMng.IsAllUnlocked)
            return;

        int i = lanternMng.UnlockedCount;
        icon.sprite = icons[i];
        titleText.text = titles[i];
        costText.text = lanternMng.NextCost.ToString("N0");
        btn.interactable = soulMng.Soul >= lanternMng.NextCost;
    }
}
```

### `GameInfo/RebirthManager.cs` (수정): 환생하면 랜턴 잠금
레퍼런스에 **추가**해요.
```csharp
    [SerializeField] LanternManager lanternMng;         // 환생시 랜턴 잠금용 참조
```
`DoRebirth()` 안의 `upgradeMng.ResetAll();` 아래에 **추가**해요.
```csharp
        lanternMng.ResetAll();
```

## [Unity 연결]
1. **발사체 프리팹 3개** (`04.Prefabs/Weapons` 폴더를 새로 만들어요)
   - **WispShot:**
     - Sprite Renderer: FX_Wisp_0, Order 25
     - FxAnim: FX_Wisp_0~3, Fps 12, Loop 체크
     - WispShot 스크립트
   - **PoisonPool:**
     - Sprite Renderer: FX_Poison_0, Order **5**. 묘보다 아래에 깔려야 해서 묘의 Order보다 낮게 줘요.
     - FxAnim: FX_Poison_0~3, Fps 6, Loop 체크
     - PoisonPool 스크립트, Sr에는 자기 렌더러를 넣어요.
   - **MoonBeam** (부모 1개, 자식 2개):
     - 부모 `MoonBeam`: 빈 오브젝트에 MoonBeam 스크립트를 붙여요.
     - 자식 `Beam`:
       - Sprite Renderer: FX_MoonBeam_0, **Draw Mode Tiled**, Tile Mode Continuous, Order 25
       - FxAnim: FX_MoonBeam_0~1, Fps 10, Loop 체크
       - 부모의 Beam Sr 칸에 이 렌더러를 넣어요.
     - 자식 `Start`:
       - Sprite Renderer: FX_MoonBeam_Start_0, Order 26
       - FxAnim: Start_0~1, Fps 10, Loop 체크
2. **랜턴 3개** (Keeper의 자식)
   - **Lantern_Wisp:** 지금 있는 `Lantern` 오브젝트를 이름만 바꿔서 그대로 써요. 위치도 그대로 두고, 기존 Animator가 빛나는 연출을 계속 해요.
     - WispLantern 스크립트를 붙여요: Atk 6, Attack Interval 1.5, Range 6, Cri 0.1, Shot Prefab: WispShot
   - **Lantern_Poison:**
     - Lantern_Wisp를 복제하고 위치를 (0, 1.7)로 옮겨요.
     - **Animator 컴포넌트는 지우고**, WispLantern도 지워요. Animator가 남아 있으면 그림을 청록색으로 덮어써요.
     - FxAnim을 붙여요: Lantern_Poison_0~1, Fps 3, Loop 체크
     - Sprite는 Lantern_Poison_0이에요.
     - PoisonLantern 스크립트를 붙여요: Atk 8, Attack Interval 4, Range 6, Pool Prefab: PoisonPool
   - **Lantern_Moon:**
     - 같은 방법으로 위치 (0.9, 1.2)에 만들어요. 스프라이트는 Lantern_Moon이에요.
     - MoonLantern 스크립트를 붙여요: Atk 120, Attack Interval 5, Range 6, Beam Prefab: MoonBeam
   - **세 랜턴 모두 Inspector 맨 위 체크를 꺼서 비활성으로 시작해요.** 해금하면 LanternManager가 켜줘요.
3. **업그레이드 패널을 스크롤 목록으로 바꾸기**
   - 슬롯이 5개(삽, 랜턴 3개, 해금)가 되어서 지금 높이(200)로는 다 안 들어가요.
   - 환생 패널과 같은 방법으로 바꿔요.
     - UpgradePanel 안에 **ScrollView**를 만들어요. Horizontal은 끄고, Viewport에 RectMask2D를 붙여요.
     - Content에 Vertical Layout Group과 Content Size Fitter(Vertical: Preferred)를 붙여요.
   - 패널 높이는 360 정도로 늘리면 2줄 반이 보여요.
   - 기존 `UpgradeSlot_Shovel`을 Content 안으로 옮기고 Layout Element(Preferred Height 152)를 붙여요.
   - **혼 강화 슬롯 3개:**
     - UpgradeSlot_Shovel을 3번 복제해서 `UpgradeSlot_Wisp`, `UpgradeSlot_Poison`, `UpgradeSlot_Moon`을 만들어요.
     - UpgradeSlot의 Idx를 각각 1, 2, 3으로 바꾸고, 아이콘을 랜턴 아이콘으로 바꿔요.
   - **해금 슬롯:**
     - 하나를 더 복제해서 `UnlockSlot`을 만들어요.
     - UpgradeSlot 컴포넌트를 지우고 UnlockSlot을 붙여요.
     - 연결해요: Icon(왼쪽 아이콘 Image), Title Text(LvText를 이름 표시로 써요), Cost Text, Btn
     - Icons 3칸에 Icon_Wisp, Icon_Poison, Icon_Moon을 넣어요.
     - Content 맨 아래에 둬요.
4. **UpgradeManager**
   - Upgrades를 4칸으로 늘려요.

     | idx | Weapon | Base Cost | Cost Growth | Value Per Level |
     |---|---|---|---|---|
     | 1 | Lantern_Wisp | 50 | 1.17 | 1.5 |
     | 2 | Lantern_Poison | 400 | 1.19 | 2 |
     | 3 | Lantern_Moon | 3000 | 1.21 | 30 |

5. **LanternManager**
   - `Managers` 아래에 `LanternManager`를 만들어요.
   - 연결해요: Soul Mng, Unlock Slot(위에서 만든 UnlockSlot 오브젝트)
   - Lanterns 3칸을 채워요.

     | 칸 | Lantern | Unlock Cost | Upgrade Slot |
     |---|---|---|---|
     | 0 | Lantern_Wisp | 200 | UpgradeSlot_Wisp |
     | 1 | Lantern_Poison | 2000 | UpgradeSlot_Poison |
     | 2 | Lantern_Moon | 20000 | UpgradeSlot_Moon |

6. **환생 강화에도 랜턴 반영:** RebirthUpgradeManager의 Weapons를 4칸으로 늘려요(삽 + 랜턴 3개). 이렇게 해야 환생 강화의 공격력%, 공속, 치확이 랜턴에도 적용돼요.
7. **RebirthManager:** Lantern Mng 칸을 연결해요.
8. 저장하고 플레이해서 확인해요. 테스트할 때는 SoulManager의 Soul을 인스펙터에서 크게 넣어 두면 편해요.
   - 해금하면 랜턴이 나타나요.
   - 랜턴이 각자 발사해요.
   - 랜턴 강화 슬롯이 나타나요.
   - 환생하면 랜턴이 다시 잠겨요.

---

# 3단계. 스킬바

## [스크립트]

### `Player/KeeperController.cs` (수정): 질주 버프
필드(`reTargetTimer` 아래)에 **추가**해요.
```csharp
    float speedMul = 1f;                                    // 스킬 버프 이동 속도 배율 (질주)
```
메서드를 **추가**해요.
```csharp
    // 질주 스킬이 켜지거나 꺼질 때 SkillManager가 호출
    public void SetSpeedMul(float mul)
    {
        speedMul = mul;
    }
```
`MoveTowards` 안의 `moveSpeed * Time.deltaTime`을 `moveSpeed * speedMul * Time.deltaTime`으로 **바꿔요.**

### `GameInfo/SoulManager.cs` (수정): 수확 버프
필드에 **추가**해요.
```csharp
    float buffMul = 1f;                             // 스킬 버프 보상 배율 (수확)
```
메서드를 **추가**해요.
```csharp
    // 수확 스킬이 켜지거나 꺼질 때 SkillManager가 호출
    public void SetBuffMul(float mul)
    {
        buffMul = mul;
    }
```
`HandleGraveBroken` 안을 `Add((long)(grave.SoulReward * rewardMul * buffMul));`로 **바꿔요.**

### `GameInfo/SkillManager.cs` (새 파일)
```csharp
using System;
using UnityEngine;

// 스킬 종류
public enum eSKILL
{
    DASH,       // 질주: 이동 속도
    FRENZY,     // 광분: 공격 속도
    FOCUS,      // 집중: 치명타 확률
    HARVEST     // 수확: 혼 보상
}

/// <summary>
/// 행동력과 스킬(N초 지속 버프)을 관리하는 스크립트
/// 행동력은 시간이 지나면 차오르고, 스킬을 쓰면 코스트만큼 소비해서 일정 시간 버프를 적용
/// 버프가 켜지고 꺼질 때마다 묘지기, 무기, 혼 매니저에 현재 버프 값을 다시 전달
/// </summary>

public class SkillManager : MonoBehaviour
{
    [Serializable] public class SkillInfo
    {
        public eSKILL type;                 // 스킬 종류
        public string title;                // 스킬 이름
        public float cost = 50f;            // 행동력 소비량
        public float duration = 10f;        // 지속 시간
        public float value = 1f;            // 효과량 (질주 1 = 2배, 광분 0.5 = +50%, 집중 0.3 = +30%, 수확 1 = 2배)
        [NonSerialized] public float remain;    // 남은 지속 시간

        public bool IsActive => remain > 0f;    // 버프가 켜져 있는지
    }

    [Header("레퍼런스")]
    [SerializeField] KeeperController keeper;       // 질주 적용 대상
    [SerializeField] SoulManager soulMng;           // 수확 적용 대상
    [SerializeField] WeaponBase[] weapons;          // 광분, 집중 적용 대상 (삽 + 랜턴 3개)

    [Header("행동력")]
    [SerializeField] float maxEnergy = 300f;        // 최대 행동력
    [SerializeField] float regen = 5f;              // 초당 회복량
    [SerializeField] float energy;                  // 현재 행동력

    [Header("스킬 목록")]
    [SerializeField] SkillInfo[] skills;            // 스킬바 버튼 순서

    public float Energy => energy;
    public float MaxEnergy => maxEnergy;
    public SkillInfo Get(int idx) => skills[idx];

    // 행동력 회복, 켜진 버프 시간 감소, 끝난 버프가 있으면 효과 다시 적용
    private void Update()
    {
        energy = Mathf.Min(maxEnergy, energy + regen * Time.deltaTime);

        bool ended = false;
        foreach (SkillInfo s in skills)
        {
            if (!s.IsActive)
                continue;

            s.remain -= Time.deltaTime;
            if (s.remain <= 0f)
            {
                s.remain = 0f;
                ended = true;
            }
        }

        if (ended)
            ApplyAll();
    }

    // 스킬 버튼에서 호출, 이미 켜져 있거나 행동력이 부족하면 실패
    public bool TryUse(int idx)
    {
        SkillInfo s = skills[idx];
        if (s.IsActive || energy < s.cost)
            return false;

        energy -= s.cost;
        s.remain = s.duration;
        ApplyAll();
        SoundManager.Inst.Play(eSFX.SKILL);
        return true;
    }

    // 켜져 있는 같은 종류 스킬의 효과량 (꺼져 있으면 0)
    float ValueOf(eSKILL type)
    {
        foreach (SkillInfo s in skills)
        {
            if (s.type == type && s.IsActive)
                return s.value;
        }
        return 0f;
    }

    // 현재 켜진 버프를 각 대상에 전달 (꺼진 버프는 0이 들어가서 원래대로 돌아감)
    void ApplyAll()
    {
        keeper.SetSpeedMul(1f + ValueOf(eSKILL.DASH));

        foreach (WeaponBase w in weapons)
            w.SetBuff(ValueOf(eSKILL.FRENZY), ValueOf(eSKILL.FOCUS));

        soulMng.SetBuffMul(1f + ValueOf(eSKILL.HARVEST));
    }
}
```

### `UI/SkillBar.cs` (새 파일)
```csharp
using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 업그레이드 패널 위의 스킬바를 표시하는 스크립트
/// 행동력 게이지(원형)와 스킬 버튼 4개의 코스트, 남은 버프 시간, 사용 가능 여부를 매 프레임 갱신
/// </summary>

public class SkillBar : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] SkillManager skillMng;         // 행동력, 스킬 정보 참조

    [Header("행동력 게이지")]
    [SerializeField] Image gaugeFill;               // 원형으로 차오르는 게이지 (Filled, Radial 360)
    [SerializeField] TMP_Text gaugeText;            // 현재 행동력 숫자

    [Header("스킬 버튼 (스킬 목록 순서)")]
    [SerializeField] Button[] btns;                 // 스킬 버튼
    [SerializeField] Image[] remainFills;           // 버프 남은 시간 표시 (Filled, Radial 360)
    [SerializeField] TMP_Text[] costTexts;          // 코스트 표시

    private void Start()
    {
        // 버튼마다 자기 번호의 스킬을 쓰도록 연결하고 코스트 표시
        for (int i = 0; i < btns.Length; i++)
        {
            int idx = i;
            btns[i].onClick.AddListener(() => skillMng.TryUse(idx));
            costTexts[i].text = skillMng.Get(i).cost.ToString("0");
        }
    }

    // 행동력이 계속 변하기 때문에 매 프레임 갱신
    private void Update()
    {
        float energy = skillMng.Energy;
        gaugeFill.fillAmount = energy / skillMng.MaxEnergy;
        gaugeText.text = ((int)energy).ToString();

        for (int i = 0; i < btns.Length; i++)
        {
            SkillManager.SkillInfo s = skillMng.Get(i);
            remainFills[i].fillAmount = s.IsActive ? s.remain / s.duration : 0f;
            btns[i].interactable = !s.IsActive && energy >= s.cost;
        }
    }
}
```

## [Unity 연결]
1. **SkillManager**
   - `Managers` 아래에 `SkillManager`를 만들어요.
   - 연결해요:
     - Keeper: Keeper의 KeeperController
     - Soul Mng
     - Weapons 4칸: 삽, 도깨비불, 포이즌, 달빛
   - Skills 4칸을 채워요.

     | 칸 | Type | Title | Cost | Duration | Value |
     |---|---|---|---|---|---|
     | 0 | DASH | 질주 | 50 | 10 | 1 |
     | 1 | FRENZY | 광분 | 100 | 10 | 0.5 |
     | 2 | FOCUS | 집중 | 100 | 10 | 0.3 |
     | 3 | HARVEST | 수확 | 150 | 15 | 1 |

2. **스킬바 만들기** (Canvas 아래, 업그레이드 패널 바로 위)
   - 빈 오브젝트 `SkillBar`를 만들어요.
     - 아래쪽에 붙여서(stretch) 높이 120으로 두고, Pos Y는 업그레이드 패널 윗변에 맞춰요.
     - Horizontal Layout Group: Spacing 24, Child Alignment Middle Center
     - Control Child Size와 Force Expand는 모두 꺼요.
   - **게이지 `EnergyGauge`** (크기 104×104):
     - 바탕 Image: UI_SkillSlot
     - 자식 `Fill`: Image에 UI_Circle을 넣고, 색은 청록에 투명도 0.6이에요.
       - Image Type **Filled**, Fill Method **Radial 360**, Fill Origin Bottom
       - 크기는 바탕보다 조금 작게 해요.
     - 자식 `Icon`: Icon_Energy, 64×64
     - 자식 `Text`(TMP): neodgm, 크기 32, 아래쪽에 둬요.
   - **스킬 버튼 `Skill_0`** (크기 104×104):
     - Button과 Image: UI_SkillSlot
       - Button의 Transition을 Sprite Swap으로 하고, Disabled Sprite에 UI_SkillSlot_Disabled를 넣어요.
     - 자식 `Icon`: Skill_Dash, 64×64
     - 자식 `Remain`: UI_Circle, 검정에 투명도 0.5, Filled Radial 360
     - 자식 `Cost`(TMP): 크기 32, 오른쪽 아래에 둬요.
   - Skill_0을 3번 복제해서 아이콘을 Skill_Frenzy, Skill_Focus, Skill_Harvest로 바꿔요.
   - SkillBar에 **SkillBar** 스크립트를 붙이고 연결해요.
     - Gauge Fill, Gauge Text
     - Btns 4칸, Remain Fills 4칸, Cost Texts 4칸 (모두 스킬 순서대로)
3. 저장하고 플레이해서 확인해요. 테스트할 때는 SkillManager의 Energy를 300으로 넣으면 편해요.
   - 게이지가 차올라요.
   - 스킬을 쓰면 버튼이 회색이 되고 남은 시간 원이 줄어들어요.
   - 질주 중에는 이동이 빨라져요.
   - 캐릭터 탭에서 광분과 집중 중에 공속과 치확이 올라간 게 보여요.

---

# 4단계. 무기 탭

## [스크립트]

### `GameInfo/WeaponUniqueManager.cs` (새 파일)
```csharp
using System;
using UnityEngine;

/// <summary>
/// 무기별 고유 강화를 관리하는 스크립트 (환생 재화 사용, 환생해도 유지)
/// 무기마다 2칸씩 있고, 레벨 합계를 각 무기의 SetUnique로 전달하면 무기가 알아서 효과를 적용
/// </summary>

public class WeaponUniqueManager : MonoBehaviour
{
    [Serializable] public class UniqueInfo
    {
        public WeaponBase weapon;           // 강화할 무기
        public int slot;                    // 그 무기의 몇 번째 고유 강화인지 (0 또는 1)
        public string title;                // 강화 이름
        public string desc;                 // 효과 설명
        public int lv;                      // 현재 레벨
        public int maxLv;                   // 최대 레벨 (0 = 제한 없음)
        public long baseCost = 10;          // 기본 비용 (환생 재화)
        public float costGrowth = 1.5f;     // 레벨당 비용 배율
        public float valuePerLevel = 1f;    // 레벨당 증가량

        public long Cost => (long)(baseCost * Mathf.Pow(costGrowth, lv));       // 다음 레벨 비용
        public bool IsMax => maxLv > 0 && lv >= maxLv;                          // 최대 레벨 여부
        public float Total => lv * valuePerLevel;                               // 레벨 누적 효과
    }

    [Header("레퍼런스")]
    [SerializeField] RebirthManager rebirthMng;     // 환생 재화 소비용 참조

    [Header("고유 강화 목록")]
    [SerializeField] UniqueInfo[] uniques;          // 무기 순서대로 2칸씩 (삽0, 삽1, 도깨비불0, 도깨비불1 ...)
    public event Action<int> Upgraded;              // 강화 성공 알림

    public UniqueInfo Get(int idx) => uniques[idx];

    private void Start()
    {
        ApplyAll();
    }

    // 슬롯의 강화 버튼에서 호출, 환생 재화가 부족하거나 최대 레벨이면 실패
    public bool TryUpgrade(int idx)
    {
        UniqueInfo info = uniques[idx];
        if (info.IsMax)
            return false;
        if (!rebirthMng.TrySpend(info.Cost))
            return false;

        SoundManager.Inst.Play(eSFX.UPGRADE);
        info.lv++;
        info.weapon.SetUnique(info.slot, info.Total);
        Upgraded?.Invoke(idx);
        return true;
    }

    // 시작할 때 현재 레벨을 모든 무기에 적용
    void ApplyAll()
    {
        foreach (UniqueInfo info in uniques)
            info.weapon.SetUnique(info.slot, info.Total);
    }
}
```

### `UI/UniqueSlot.cs` (새 파일)
```csharp
using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 무기 탭에서 고유 강화 한 칸을 표시하는 스크립트
/// 어떤 강화를 보여줄지는 WeaponTab이 Bind로 정해주고, 버튼을 누르면 강화 요청
/// </summary>

public class UniqueSlot : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] WeaponUniqueManager uniqueMng;     // 강화 요청할 매니저
    [SerializeField] RebirthManager rebirthMng;         // 환생 재화 변경 알림용

    [Header("UI 관련")]
    [SerializeField] TMP_Text titleText;    // 강화 이름
    [SerializeField] TMP_Text descText;     // 효과 설명
    [SerializeField] TMP_Text lvText;       // 현재 레벨
    [SerializeField] TMP_Text costText;     // 비용
    [SerializeField] Button btn;            // 강화 버튼
    int idx = -1;                           // 보여주는 강화 번호 (Bind 전에는 -1)

    private void OnEnable()
    {
        // 재화나 강화 변경 시 갱신
        rebirthMng.CoinChanged += HandleCoinChanged;
        uniqueMng.Upgraded += HandleUpgraded;
        btn.onClick.AddListener(OnClickUpgrade);
        if (idx >= 0)
            Refresh();
    }

    private void OnDisable()
    {
        // 연결 해제
        rebirthMng.CoinChanged -= HandleCoinChanged;
        uniqueMng.Upgraded -= HandleUpgraded;
        btn.onClick.RemoveListener(OnClickUpgrade);
    }

    // WeaponTab이 무기를 고를 때 호출, 이 칸이 보여줄 강화를 정함
    public void Bind(int newIdx)
    {
        idx = newIdx;
        Refresh();
    }

    // 버튼을 누르면 호출
    void OnClickUpgrade()
    {
        uniqueMng.TryUpgrade(idx);
    }

    // 환생 재화가 바뀌면 버튼 상태 갱신
    void HandleCoinChanged(long coin)
    {
        Refresh();
    }

    // 강화 성공 시, 내 칸이면 갱신
    void HandleUpgraded(int upgradeIdx)
    {
        if (upgradeIdx == idx)
            Refresh();
    }

    // 글자와 버튼 상태를 현재 값으로 갱신
    void Refresh()
    {
        WeaponUniqueManager.UniqueInfo info = uniqueMng.Get(idx);

        titleText.text = info.title;
        descText.text = info.desc;
        lvText.text = $"LV {info.lv}";
        costText.text = info.IsMax ? "MAX" : info.Cost.ToString("N0");
        btn.interactable = !info.IsMax && rebirthMng.Coin >= info.Cost;
    }
}
```

### `UI/WeaponTab.cs` (새 파일)
```csharp
using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 무기 탭 패널 스크립트
/// 위쪽 무기 아이콘을 누르면 그 무기의 고유 강화 2칸을 아래에 보여줌
/// 아직 해금 안 된 랜턴은 자물쇠 표시 (강화는 미리 해둘 수 있음)
/// </summary>

public class WeaponTab : MonoBehaviour
{
    [Header("무기 (아이콘 순서)")]
    [SerializeField] WeaponBase[] weapons;          // 삽, 도깨비불, 포이즌, 달빛
    [SerializeField] Button[] iconBtns;             // 무기 아이콘 버튼
    [SerializeField] GameObject[] lockIcons;        // 해금 전이면 켤 자물쇠 (삽 칸은 비워둠)
    [SerializeField] string[] weaponNames = { "삽", "도깨비불", "포이즌 장판", "달빛 레이저" };

    [Header("UI 관련")]
    [SerializeField] TMP_Text weaponNameText;       // 고른 무기 이름
    [SerializeField] UniqueSlot[] slots;            // 고유 강화 2칸
    int cur;                                        // 현재 고른 무기 번호

    private void Start()
    {
        // 아이콘마다 자기 번호의 무기를 고르도록 연결
        for (int i = 0; i < iconBtns.Length; i++)
        {
            int idx = i;
            iconBtns[i].onClick.AddListener(() => Select(idx));
        }
    }

    private void OnEnable()
    {
        // 탭을 열 때마다 자물쇠 상태와 고른 무기 갱신
        for (int i = 0; i < weapons.Length; i++)
        {
            if (lockIcons[i] != null)
                lockIcons[i].SetActive(!weapons[i].gameObject.activeSelf);
        }
        Select(cur);
    }

    // 무기를 고르면 이름과 고유 강화 2칸을 그 무기 것으로 바꿈 (목록은 무기마다 2칸씩)
    void Select(int idx)
    {
        cur = idx;
        weaponNameText.text = weaponNames[idx];
        for (int s = 0; s < slots.Length; s++)
            slots[s].Bind(idx * 2 + s);
    }
}
```

## [Unity 연결]
1. **WeaponUniqueManager**
   - `Managers` 아래에 만들고 Rebirth Mng를 연결해요.
   - Uniques를 **8칸**으로 만들어요. 순서가 중요해요.

     | 칸 | Weapon | Slot | Title | Desc | Max | Base Cost | Growth | Value |
     |---|---|---|---|---|---|---|---|---|
     | 0 | 삽 | 0 | 넓은 삽질 | 주변 묘에게 50% 피해 (범위 +0.3) | 5 | 10 | 1.6 | 0.3 |
     | 1 | 삽 | 1 | 연속 삽질 | 한 번 더 때릴 확률 +5% | 10 | 10 | 1.5 | 0.05 |
     | 2 | Lantern_Wisp | 0 | 도깨비 무리 | 발사 수 +1 | 3 | 20 | 3 | 1 |
     | 3 | Lantern_Wisp | 1 | 빠른 불씨 | 공격 속도 +10% | 10 | 15 | 1.5 | 0.1 |
     | 4 | Lantern_Poison | 0 | 번지는 독 | 범위 +0.2 | 5 | 30 | 1.6 | 0.2 |
     | 5 | Lantern_Poison | 1 | 끈질긴 독 | 지속 시간 +1초 | 4 | 30 | 1.8 | 1 |
     | 6 | Lantern_Moon | 0 | 긴 달빛 | 길이 +1 | 4 | 50 | 1.7 | 1 |
     | 7 | Lantern_Moon | 1 | 굵은 달빛 | 굵기 +0.2 | 5 | 50 | 1.7 | 0.2 |

2. **WeaponPanel 꾸미기** (지금 비어 있어요)
   - 제목 아래에 빈 오브젝트 `IconRow`를 만들어요. Horizontal Layout Group, Spacing 32예요.
     - 안에 버튼 4개(`Icon_0~3`, 크기 128×128)를 만들어요.
       - 바탕 Image: UI_Slot
       - 자식 Image: Icon_Atk(삽), Icon_Wisp, Icon_Poison, Icon_Moon
     - 버튼 1~3에는 자식 `Lock`(Icon_Lock, 오른쪽 위, 48×48)을 하나씩 넣어요.
   - 그 아래에 `WeaponName`(TMP, 크기 48)을 둬요.
   - 그 아래에 고유 강화 칸 2개를 둬요.
     - 환생 패널의 슬롯 프리팹(UpgradeSlot_1)을 2개 놓아요.
     - `RebirtUpgradeSlot`을 지우고 **UniqueSlot**을 붙여요.
     - ValueText를 Desc Text로 써요.
     - 연결해요: Unique Mng, Rebirth Mng, 텍스트 4개, Btn
     - ⚠️ 여기서 **Apply는 누르지 마세요.** 이 둘은 프리팹과 컴포넌트가 다른 별개의 칸이에요. 필요하면 프리팹 연결을 끊어요(우클릭 → Prefab → Unpack).
   - WeaponPanel에 **WeaponTab**을 붙이고 연결해요.
     - Weapons 4칸: 삽, 랜턴 3개
     - Icon Btns 4칸
     - Lock Icons 4칸: 0번은 비워 둬요
     - Weapon Name Text
     - Slots 2칸
3. 저장하고 플레이해서 확인해요. RebirthManager의 Coin을 크게 넣고 테스트해요.
   - 아이콘을 누르면 강화 목록이 바뀌어요.
   - 넓은 삽질을 사면 주변 묘에게도 숫자가 떠요.
   - 도깨비 무리를 사면 탄이 3발이 돼요.

---

## 남은 주의점
- **환생 강화 "무기 슬롯 증가"는 아직 효과가 없어요.** 랜턴을 혼으로 해금하기로 해서예요. 다른 강화로 바꿀지 정해야 해요.
- **공속이 많이 오르면 삽의 타격이 빠질 수 있어요.** 공격 간격이 Attack 모션(8번 프레임까지)보다 짧아지면 앞 공격이 덮어써져요.
  - 공속을 크게 올렸는데 데미지가 덜 들어가면, Animator의 Attack 속도를 공속에 맞춰 올려야 해요.
- **저장 기능이 없어서 다 사라져요.** 강화, 해금, 고유 강화 모두 게임을 껐다 켜면 초기화돼요. 이건 5단계에서 해요.
