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

    public float Atk => atk;                                        // UI 표시 현재 공격력
    public float Cri => cri;                                        // UI 표시 현재 치확
    public float AttackInterval => attackInterval;                  // UI 표시 현재 공속
    public float Range => range;                                    // 사거리를 읽기 위한 프로퍼티


    // 게임 시작 시 스탯을 인스펙터에 입력된 값으로 기본값으로 설정
    // 업그레이드는 이 값에서 추가로 더해 다시 계산
    protected virtual void Awake()
    {
        baseAtk = atk;
    }


    // 자식(무기) 클래스가 원하면 덮어쓰기 가능하게 설계
    protected virtual void Update()
    {
        if (cooldownTimer > 0f)
            cooldownTimer -= Time.deltaTime;
    }

    // 무기 강화를 할때마다 호출되는 메소드
    public void SetAtkBonus(float atkAdd)
    {
        // 기본 공격력 + 강화공격력
        atk = baseAtk + atkAdd;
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
