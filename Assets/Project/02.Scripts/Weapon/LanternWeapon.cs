using UnityEngine;

/// <summary>
/// 머리 주변에 떠 다니는 공격용 랜턴 무기들의 공통 부모 스크립트
/// </summary>

public abstract class LanternWeapon : WeaponBase
{
    [Header("랜턴 연출")]
    [SerializeField] float bobHeight = 0.08f;       // 두둥실 높이
    [SerializeField] float bobSpeed = 2f;           // 떠다니는 속도
    Vector3 basePos;                                // 처음 놓인 위치
    float bobPhase;                                 // 랜턴마다 다른 박자로 떠다니게 설정

    protected override void Awake()
    {
        base.Awake();
        basePos = transform.localPosition;
        bobPhase = Random.value * 6.28f;
    }

    // 쿨타임 계산(각자)와 부양과 목표를 찾는것까지
    protected override void Update()
    {
        base.Update();
        transform.localPosition = basePos + Vector3.up * Mathf.Sin(Time.time * bobSpeed + bobPhase) * bobHeight;
        TryAttack(FindTarget());
    }

    // 공격할 묘를 고르는 메소드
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
            if(sqr < nearestSqr)
            {
                nearestSqr = sqr;
                nearest = g;
            }
        }
        return nearest;
    }
}
