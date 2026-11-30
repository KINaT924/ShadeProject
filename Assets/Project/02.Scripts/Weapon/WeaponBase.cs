using UnityEngine;

/// <summary>
/// 모든 무기의 공통 부모 역할을 하는 추상 클래스 스크립트
/// 공격 속도, 사거리, 치명타 계산
/// </summary>


public abstract class WeaponBase : MonoBehaviour
{
    [Header("묘지기 기본 스탯")]
    [SerializeField] protected float atk = 10f;                     // 공격력
    [SerializeField] protected float attackInterval = 0.8f;         // 공속
    [SerializeField] protected float range = 0.9f;                  // 기본 사거리
    [SerializeField, Range(0f, 1f)] protected float cri = 0.1f;     // 치명타 확률 
    [SerializeField] protected float criMultiple = 2f;              // 치명타 배율
    float cooldownTimer;                                            // 다음 공격까지 남은 시간 0일 시 공격 가능
    float baseAtk;                                                  // 업그레이드 전의 기본공격력   
    float baseInterval;                                             // 업그레이드 전의 기본 공속
    float baseCri;                                                  // 업그레이드 전의 기본 치확
    float atkAdd;                                                   // 혼 재화 소모의 강화 공격력 - 초기화
    float atkMul = 1f;                                              // 환생 재화 소모 강화 공격력 - 초기화x
    float spdBonus;                                                 // 환생 재화 소모 강화 공속 - 초기화 x
    float criAdd;                                                   // 환생 재화 소모 강화 치확 - 초기화 x
    float buffSpd;                                                  // 광분 - 스킬 버프의 공속보너스
    float buffCri;                                                  // 집중 - 스킬 버프의 치확보너스
    protected float uniqueSpd;                                      // 무기 고유 강화 공속보너스
    bool isInit;                                                    // 기본값 체크용

    public float Atk => atk;                                        // UI 표시 현재 공격력
    public float Cri => cri;                                        // UI 표시 현재 치확
    public float CriMultiple => criMultiple;                        // UI 표시 치확 배율
    public float AttackInterval => attackInterval;                  // UI 표시 현재 공속
    public float Range => range;                                    // 사거리를 읽기 위한 프로퍼티
    public float CooldownRate => attackInterval > 0f ? 1f - Mathf.Clamp01(cooldownTimer / attackInterval) : 1f;     // UI 쿨타임 게이지

    // 게임 시작 시 스탯을 인스펙터에 입력된 값으로 기본값으로 설정
    protected virtual void Awake()
    {
       InitBase();
    }


    // 자식(무기) 클래스가 원하면 덮어쓰기 가능하게 설계
    protected virtual void Update()
    {
        if (cooldownTimer > 0f)
            cooldownTimer -= Time.deltaTime;
    }

    // 기본값을 한번 저장 저장하는 메소드
    // 랜턴은 Awake보다 먼저 호출하기에 Recalc메소드에서도 호출
    void InitBase()
    {
        if (isInit)
            return;

        isInit = true;
        baseAtk = atk;
        baseInterval = attackInterval;
        baseCri = cri;
    }


    // 혼 재화로 무기 강화를 할때마다 호출되는 메소드
    public void SetAtkBonus(float add)
    {
        atkAdd = add;
        // 혼 강화로 이루어진 공격력만 계산하고 최종 스탯은 다음 메소드에서 계산
        Recalc();
    }

    // 환생 강화를 할 때마다 호출되는 메소드
    // 묘지기의 환생 재화 강화를 받아서 저장하고 최종 스탯 재계산
    public void SetKeeperBonus(float atkPer, float spdPer, float criPlus)
    {
        atkMul = 1f + atkPer;
        spdBonus = spdPer;
        criAdd = criPlus;
        Recalc();
    }

    // 스킬 버프가 활성화 or 비활성화 될때마다 스킬매니저에서 호출
    public void SetBuff(float spdPer, float criPlus)
    {
        buffSpd = spdPer;
        buffCri = criPlus;
        Recalc();
    }

    // 무기 고유 강화를 할 때 호출
    // slot마다 무엇이 올라가는지 무기마다 다르기때문에 자식이 덮어서 사용
    public virtual void SetUnique(int slot, float value)
    {

    }

    // 기본값 + 혼 강화 + 환생 강화를 합쳐서 최종 스탯을 만드는 메소드
    protected void Recalc()
    {
        InitBase();
        // 공격력 = (기본 + 혼 강화) x 환생 배율, 공속은 간격을 줄이고, 치확은 100%를 넘지 않게 함
        atk = (baseAtk + atkAdd) * atkMul;
        attackInterval = baseInterval / (1f + spdBonus + buffSpd + uniqueSpd);
        cri = Mathf.Clamp01(baseCri + criAdd + buffCri);
    }

    // 공격 대상이 사거리 안에 있는지 확인
    public bool IsInRange(Grave target)
    {
        if (target == null)
            return false;
        return Vector2.Distance(transform.position, target.transform.position) <= range;
    }

    // 묘지기에서 호출하는 용도로, 공격 시도를 매 프레임마다 불린다
    // 대상을 읽고 실제 공격을 한다
    public bool TryAttack(Grave target)
    {
        if (target == null || !target.IsAlive)
            return false;
        if (cooldownTimer > 0f)
            return false;
        if (!IsInRange(target))
            return false;

        // 크리가 발동하였는지 체크하고 데미지 계산
        bool isCritical = Random.value < cri;
        float dmg = isCritical ? atk * criMultiple : atk;

        PerformAttack(target, dmg, isCritical);     // 무기 별 고유 공격 시작
        cooldownTimer = attackInterval;             // 공격 했으면 쿨타임
        return true;
    }

    // 무기마다 다른 실제 공격 방식을 담아 각 스크립트마다 다름
    protected abstract void PerformAttack(Grave target, float dmg, bool isCri);
}
