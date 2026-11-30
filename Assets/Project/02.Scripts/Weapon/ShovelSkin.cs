using UnityEngine;

/// <summary>
/// 삽이 최고 등급이 되면 묘지기 스프라이트를 금색 삽 버전으로 바꿔주는 스크립트
/// 애니메이터가 고른 스프라이트를 LateUpdate에서 같은 번호의 금색 스프라이트로 바꿔치기함
/// </summary>

public class ShovelSkin : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] UpgradeManager upgradeMng;     // 삽 등급 확인용
    [SerializeField] SpriteRenderer sr;             // 묘지기 스프라이트
    [SerializeField] int shovelIdx;                 // 강화 목록에서 삽 번호

    [Header("스프라이트")]
    [SerializeField] Sprite[] normal;               // Keeper_Sheet 순서대로
    [SerializeField] Sprite[] gold;                 // Keeper_Sheet_Gold 같은 순서

    // 애니메이터가 스프라이트를 정한 뒤에 바꿔야 해서 LateUpdate 사용
    private void LateUpdate()
    {
        if (upgradeMng.Get(shovelIdx).Grade < UpgradeManager.MAX_GRADE)
            return;

        int i = System.Array.IndexOf(normal, sr.sprite);
        if (i >= 0)
            sr.sprite = gold[i];
    }
}
