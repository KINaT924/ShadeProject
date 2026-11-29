using NUnit.Framework;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// 시작 무기인 삽을 관리하는 스크립트
/// '삽으로 하는 행동'만 작성
/// 고유 강화 추가
/// </summary>

public class ShovelWeapon : WeaponBase
{
    [Header("연출")]
    [SerializeField] Animator anim;                         // 묘지기 기본 공격 모션 애니메이션
    [SerializeField] string attackTrigger = "Attack";       // 애니메이터에 설정된 트리거 이름

    [Header("고유 강화")]
    [SerializeField] float splashRate = 0.5f;               // 넓은 삽질로 인한 피해 비율
    float splashRadius;                                     // 넓은 삽질 범위
    float doubleChance;                                     // 연속 삽질 확률

    Grave pendingTarget;                                    // 묘션이 끝나고 추적할 묘
    float pendingDmg;                                       // 그 때 줄 데미지
    bool pendingCri;                                        // 치명타 여부
    private static readonly List<Grave> hits = new List<Grave>();   // 넓은 삽질 할 시 대상 목록


    // 삽으로 공격했을 때 실행되는 메소드
    protected override void PerformAttack(Grave target, float dmg, bool isCri)
    {
        // 애니메이터가 없다면 바로 때리게 설정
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


    // 공격 애니메이션 중 끝의 이벤트가 발동했을 때 호출
    // 묘가 사라졌을 때 헛스윙 후 이동
    public void OnHitFrame()
    {
        if (pendingTarget != null && pendingTarget.IsAlive)
            DealHit(pendingTarget, pendingDmg, pendingCri);

        pendingTarget = null;
    }

    // 데미지 처리. 고유강화까지 계산
    void DealHit(Grave target, float dmg, bool isCri)
    {
        target.TakeDamage(dmg, isCri);

        if (doubleChance > 0f && Random.value < doubleChance && target.IsAlive)
            target.TakeDamage(dmg, isCri);
        if (splashRadius <= 0f)
            return;

        hits.Clear();
        foreach (Grave g in Grave.Active)
        {
            if (g != target && Vector2.Distance(g.transform.position,
                                        target.transform.position) <= splashRadius)
                hits.Add(g);
        }
        foreach (Grave g in hits)
            g.TakeDamage(dmg * splashRate, false);
    }


    // 고유 무기의 강화 적용
    public override void SetUnique(int slot, float value)
    {
        if (slot == 0)
            splashRadius = value;
        else
            doubleChance = value;
    }
}
