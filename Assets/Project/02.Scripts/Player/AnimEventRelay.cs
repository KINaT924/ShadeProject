using UnityEngine;

/// <summary>
/// 묘지기의 애니메이터에 붙혀 이벤트를 삽에게 전달시키는 스크립트
/// </summary>

public class AnimEventRelay : MonoBehaviour
{
    [SerializeField] ShovelWeapon shovel;       // 이벤트 신호를 받을 삽

    // 이벤트에서 선택할 함수
    public void HitFrame()
    {
        shovel.OnHitFrame();
    }
}
