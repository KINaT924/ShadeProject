using UnityEngine;

/// <summary>
/// 도깨비불 무기 관련 스크립트
/// 가까운 대상에게 유도탄 여러발 발사
/// 고유 강화 : 발사수 증가, 공속증가
/// </summary>


public class WispLantern : LanternWeapon
{
    [Header("도깨비불")]
    [SerializeField] WispShot shotPrefab;       // 유도탄 프리팹
    [SerializeField] int shotCount;             // 기본 발사 수량
    [SerializeField] float spreadAngle = 30f;   // 양 끝 탄이 벌어지는 각도
    int extraShot;                              // 고유 강화로 늘어난 발사 수

    // 목표 방향 기준으로 유토탄 발사, 각발 데미지 판정
    protected override void PerformAttack(Grave target, float dmg, bool isCri)
    {
        SoundManager.i.Play(eSFX.WISP);

        int count = shotCount + extraShot;
        Vector2 dir = (target.Center - transform.position).normalized;

        for(int i = 0; i < count; i++)
        {
            float ang = count == 1 ? 0f : Mathf.Lerp(-spreadAngle, spreadAngle, i / (float)(count - 1));
            WispShot shot = Instantiate(shotPrefab, transform.position, Quaternion.identity);
            shot.Init(target, dmg, isCri, Quaternion.Euler(0f, 0f, ang) * dir);
        }
    }

    // 고유 강화 적용 : 0 = 발사 수, 1= 공속 
    public override void SetUnique(int slot, float value)
    {
        if(slot == 0)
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
