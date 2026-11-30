using TMPro;
using UnityEngine;

/// <summary>
/// 캐릭터 탭에서 묘지기의 현재 종합 스탯을 보여주는 스크립트
/// 여기서 계산하지않고 표시만 하는 역할
/// </summary>

public class StatPanel : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] WeaponBase weapon;                     // 스탯을 읽을 기본 무기 - 삽
    [SerializeField] RebirthManager rebirthMng;             // 환생 횟수, 환생 재화 읽기와 환생 알림
    [SerializeField] SoulManager soulMng;                   // 혼 보상 배율 읽기용
    [SerializeField] UpgradeManager upgradeMng;             // 혼 강화 알림용
    [SerializeField] RebirthUpgradeManager rebirthUpMng;    // 환생 강화 알림용

    [Header("UI 관련")]
    [SerializeField] TMP_Text atkText;          // 공격력
    [SerializeField] TMP_Text spdText;          // 초당 공격 횟수
    [SerializeField] TMP_Text criText;          // 치명타 확률
    [SerializeField] TMP_Text criMulText;       // 치명타 배율
    [SerializeField] TMP_Text rewardText;       // 혼 보상 배율
    [SerializeField] TMP_Text rebirthText;      // 누적 환생 횟수
    [SerializeField] TMP_Text coinText;         // 보유 환생 재화

    private void OnEnable()
    {
        // 탭이 열려 있는동안 스탯이 바뀌면 갱신
        upgradeMng.Upgraded += HandleUpgraded;
        rebirthUpMng.Upgraded += HandleUpgraded;
        rebirthMng.Reborn += Refresh;
        Refresh();
    }

    private void OnDisable()
    {
        // 연결 해제
        upgradeMng.Upgraded -= HandleUpgraded;
        rebirthUpMng.Upgraded -= HandleUpgraded;
        rebirthMng.Reborn -= Refresh;
    }

    // 혼 강화나 환생 강화가 성공했을 때 호출하여 갱신
    void HandleUpgraded(int idx)
    {
        Refresh();
    }

    // 현재 최종 스탯을 읽어와 UI에 표시하는 메소드
    void Refresh()
    {
        atkText.text = weapon.Atk.ToString("N1");
        spdText.text = $"{1f / weapon.AttackInterval:0.00}/s";
        criText.text = $"{weapon.Cri * 100f:0}%";
        criMulText.text = $"x{weapon.CriMultiple:0.0}";
        rewardText.text = $"{soulMng.RewardMul * 100f:0}%";
        rebirthText.text = rebirthMng.RebirthCount.ToString("N0");
        coinText.text = NumFormat.Short(rebirthMng.Coin);
    }
}
