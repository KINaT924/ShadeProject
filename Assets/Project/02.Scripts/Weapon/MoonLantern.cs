using UnityEngine;

/// <summary>
/// 달빛 레이저 무기 스크립트
/// 가장 가까운 묘 방향으로 직선 모두 공격
/// 고유 강화 : 길이 증가, 굵기 증가
/// </summary>

public class MoonLantern : LanternWeapon
{
    [Header("달빛 레이저")]
    [SerializeField] MoonBeam beamPrefab;           // 레이저 프리팹
    [SerializeField] float length = 5f;             // 기본 길이
    [SerializeField] float width = 0.5f;            // 기본 굵기
    float addLength;                                // 고유 강화로 늘어난 길이
    float addWidth;                                 // 고유 강화로 늘어난 굵기

    // 목표 방향으로 회전한 레이저를 랜턴 위치에서 생성
    protected override void PerformAttack(Grave target, float dmg, bool isCri)
    {
        SoundManager.i.Play(eSFX.MOON);

        Vector2 dir = (target.Center - transform.position).normalized;
        float ang = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg;
        MoonBeam beam = Instantiate(beamPrefab, transform.position, Quaternion.Euler(0f, 0f, ang));
        beam.Init(dir, length + addLength, width + addWidth, dmg, isCri);
    }

    // 고유 강화 적용 : 0 = 길이, 1 = 굵기
    public override void SetUnique(int slot, float value)
    {
        if (slot == 0)
            addLength = value;
        else
            addWidth = value;
    }
}
