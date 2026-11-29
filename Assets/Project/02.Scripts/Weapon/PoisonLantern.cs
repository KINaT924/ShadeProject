using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// 포이즌 장판 무기 스크립트
/// 사거리 안의 묘 중 무작위로 하나를 골라 그자리에 장판을 설치
/// 고유 강화 : 범위 증가, 지속시간 증가
/// </summary>

public class PoisonLantern : LanternWeapon
{
    [Header("포이즌 장판")]
    [SerializeField] PoisonPool poolPrefab;                     // 독 장판 프리팹
    [SerializeField] float duration = 4f;                       // 지속 시간
    [SerializeField] float tick = 0.5f;                         // 데미지 간격
    [SerializeField] float radius = 1f;                         // 기본 반지름
    float addRadius;                                            // 고유 강화로 늘어난 장판길이
    float addDuration;                                          // 고유 강화로 늘어난 지속시간
    static readonly List<Grave> cands = new List<Grave>();      // 후보 묘 목록


    // 해당 무기가 발사 될 때, 가까운 묘가 아닌 랜덤 묘로 타겟 교체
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

    // 선택된 묘의 발밑에 장판 생성, 틱당 데미지
    protected override void PerformAttack(Grave target, float dmg, bool isCri)
    {
        SoundManager.i.Play(eSFX.POISON);
        PoisonPool pool = Instantiate(poolPrefab, target.transform.position, Quaternion.identity);
        pool.Init(dmg, isCri, duration + addDuration, tick, radius + addRadius);
    }

    // 고유 강화 적용 : 0 = 범위, 1 = 지속 시간
    public override void SetUnique(int slot, float value)
    {
        if (slot == 0)
            addRadius = value;
        else
            addDuration = value;
    }
}
