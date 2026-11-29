using UnityEngine;

/// <summary>
/// 타격감 연출을 담당하는 스크립트
/// 피격과 파괴를 묘가 요청하면 생성
/// </summary>

public class FxManager : MonoBehaviour
{
    public static FxManager i;

    [Header("레퍼런스")]
    [SerializeField] CameraFollow cam;
    [SerializeField] RectTransform soulIcon;

    [Header("이펙트 관련")]
    [SerializeField] FxAnim hitFx;                  // 일반 타격용 불꽃
    [SerializeField] FxAnim critFx;                 // 치명타 불꽃
    [SerializeField] FxAnim breakFx;                // 묘 파괴 먼지
    [SerializeField] SoulOrb orbPrefab;             // 혼 구슬
    [SerializeField] DmgText dmgTextPrefab;         // 데미지 숫자

    [Header("연출 설정")]
    [SerializeField] int orbCount = 3;              // 파괴 시 나오는 혼 구슬 개수
    [SerializeField] float critShake = 0.08f;       // 치명타 흔들림
    [SerializeField] float breakeShake = 0.05f;     // 파괴 흔들림

    private void Awake()
    {
        i = this;
    }

    // 묘가 피격당했을 시 묘지기에서 호출
    // 이펙트, 데미지, 치명타 흔들림 
    public void Hit(Vector3 pos, float dmg, bool isCri)
    {
        Instantiate(isCri ? critFx : hitFx, pos, Quaternion.identity);
        Instantiate(dmgTextPrefab, pos + Vector3.up * 0.4f, Quaternion.identity).Init(dmg, isCri);

        if (isCri)
            cam.Shake(critShake, 0.12f);
    }

    // 묘가 부셔졋을 때 묘지기에서 호출
    // 연출, 파괴 흔들림 
    public void Break(Vector3 pos, Vector3 center)
    {
        Instantiate(breakFx, pos, Quaternion.identity);
        cam.Shake(breakeShake, 0.1f);

        for(int i = 0; i < orbCount; i++)
        {
            Instantiate(orbPrefab, center, Quaternion.identity).Init(soulIcon);
        }
    }
}
