using UnityEngine;

/// <summary>
/// 머리 주변에 떠 다니는 공격용 랜턴 무기들의 공통 부모 스크립트
/// </summary>

public abstract class LanternWeapon : WeaponBase
{
    [Header("랜턴 연출")]
    [SerializeField] float bobHeight = 0.08f;       // 두둥실 높이
    [SerializeField] float bobSpeed = 2f;           // 떠다니는 속도
    SpriteRenderer[] srs;                           // 합성되면 숨길 랜턴 그림들
    LanternWeapon host;                             // 합성되어 따라가는 본체 (null = 단독)
    Vector3 basePos;                                // 처음 놓인 위치
    float bobPhase;                                 // 랜턴마다 다른 박자로 떠다니게 설정
    public bool IsMerged => host != null;           // 합성되어 숨겨진 상태인지

    protected override void Awake()
    {
        base.Awake();

        basePos = transform.localPosition;
        bobPhase = Random.value * 6.28f;
        srs = GetComponentsInChildren<SpriteRenderer>(true);
    }

    // 쿨타임 계산(각자)와 부양과 목표를 찾는것까지
    protected override void Update()
    {
        base.Update();

        // 합성되면 본체 위치에 겹쳐서 그림을 숨기고 공격만 같이 함
        if (host != null)
            transform.localPosition = host.transform.localPosition;
        else
            transform.localPosition = basePos + Vector3.up * Mathf.Sin(Time.time * bobSpeed + bobPhase) * bobHeight;
        foreach (SpriteRenderer s in srs)
            s.enabled = host == null;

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

    // 업그레이드 매니저가 합성 상태를 넣을 때 호출
    public void MergeInto(LanternWeapon main)
    {
        host = main;
    }
}
