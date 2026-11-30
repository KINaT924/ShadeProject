using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 환생 패널의 스크롤 목록 중 강화 슬롯 하나를 표시하는 스크립트
/// 해당 슬롯의 이름, 레벨, 현재 효과, 비용을 보여주고 버튼 클릭 시 담당 매니저에 강화 요청
/// </summary>


public class RebirtUpgradeSlot : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] RebirthUpgradeManager upMng;       // 강화 요청할 매니저 참조
    [SerializeField] RebirthManager rebirthMng;          // 환생 재화 변경 알림용 참조
    [SerializeField] int idx;                           // 몇번째 강화인지 체크용

    [Header("UI관련")]
    [SerializeField] TMP_Text titleText;                // 강화 이름
    [SerializeField] TMP_Text lvText;                   // 현재 레벨
    [SerializeField] TMP_Text valueText;                // 현재 효과
    [SerializeField] TMP_Text costText;                 // 강화 비용
    [SerializeField] Button btn;                        // 강화 버튼\


    private void OnEnable()
    {
        // 패널이 열릴 때 재화, 강화 변경 알림을 연결하고 바로 갱신
        rebirthMng.CoinChanged += HandleCoinChanged;
        upMng.Upgraded += HandleUpgraded;
        btn.onClick.AddListener(OnClickUpgrade);
        Refresh();
    }

    private void OnDisable()
    {
        // 연결 해제
        rebirthMng.CoinChanged -= HandleCoinChanged;
        upMng.Upgraded -= HandleUpgraded;
        btn.onClick.RemoveListener(OnClickUpgrade);
    }

    // 버튼을 누르면 호출
    void OnClickUpgrade()
    {
        upMng.TryUpgrade(idx);
    }

    // 환생 재화가 변경되었을 때 버튼 활성 상태를 갱신하기위한 메소드
    void HandleCoinChanged(long coin)
    {
        Refresh();
    }

    // 강화 성공 시 변경점 갱신하기 위해 호출
    void HandleUpgraded(int upgradeIdx)
    {
        // 내 슬롯만 갱신
        if (upgradeIdx == idx)
            Refresh();
    }

    // 버튼의 활성 상태를 현재 값으로 갱신하는 용도의 메소드
    void Refresh()
    {
        RebirthUpgradeManager.RebirthUpgradeInfo info = upMng.Get(idx);

        titleText.text = info.title;
        lvText.text = $"LV {info.lv}";

        // 무기 슬롯은 환생 횟수가 모자라면 조건을 보여주고 잠금
        bool locked = upMng.IsLocked(idx);
        if (locked)
            valueText.text = $"조건 : 환생 {upMng.NeedRebirth(idx)}회";
        else
            valueText.text = info.type == eREBIRTH.SLOT ? $"+{info.Total:0}" : $"+{info.Total * 100f:0}%";

        btn.interactable = !locked && !info.IsMax && rebirthMng.Coin >= info.Cost;
        costText.text = info.IsMax ? "MAX" : NumFormat.Short(info.Cost);
    }
}
