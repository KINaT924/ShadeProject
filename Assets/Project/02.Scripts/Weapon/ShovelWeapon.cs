using UnityEngine;

/// <summary>
/// 시작 무기인 삽을 관리하는 스크립트
/// '삽으로 하는 행동'만 작성
/// </summary>

public class ShovelWeapon : WeaponBase
{
    [Header("연출")]
    [SerializeField] Animator anim;                         // 묘지기 기본 공격 모션 애니메이션
    [SerializeField] string attackTrigger = "Attack";       // 애니메이터에 설정된 트리거 이름


    // 삽으로 공격했을 때 실행되는 메소드
    protected override void PerformAttack(Grave target, float dmg, bool isCri)
    {
        if (anim != null)
            anim.SetTrigger(attackTrigger);

        target.TakeDamage(dmg, isCri);
    }
}
