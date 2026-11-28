using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 업그레이드 창의 슬롯을 표시하는 스크립트
/// 레벨, 비용 등을 화면에 표시하고 버튼이 눌리면 요청를 전달
/// </summary>

public class UpgradeSlot : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] UpgradeManager upgradeMng;         // 강화 요청할 매니저 참조
    [SerializeField] SoulManager soulMng;               // 혼을 담을 매니저 참조
    [SerializeField] int idx;                           // 몇번째 업그레이드인지 체크용

    [Header("UI관련")]
    [SerializeField] TMP_Text lvText;       // 현재 레벨
    [SerializeField] TMP_Text costText;     // 다음 강화 비용
    [SerializeField] Button btn;            // 강화 버튼

    private void OnEnable()
    {
        // 혼이나 업그레이드 변경점이 있다면 갱신 알림
        soulMng.SoulChanged += HandleSoulChanged;
        upgradeMng.Upgraded += HandleUpgraded;
        btn.onClick.AddListener(OnClickUpgrade);
    }

    private void OnDisable()
    {
        // 연결 해제
        soulMng.SoulChanged -= HandleSoulChanged;
        upgradeMng.Upgraded -= HandleUpgraded;
        btn.onClick.RemoveListener(OnClickUpgrade);
    }

    private void Start()
    {
        Refresh();
    }

    // 버튼을 눌렀을 때 호출
    void OnClickUpgrade()
    {
        upgradeMng.TryUpgrade(idx);
    }

    // 보유 혼이 변경되었을 때 호출
    void HandleSoulChanged(long soul)
    {
        Refresh();
    }

    // 업그레이드 성공시 호출
    void HandleUpgraded(int upgradeIdx)
    {
        if (upgradeIdx == idx)
            Refresh();
    }

    // 글자와 버튼의 활성 상탱를 현재 값으로 갱신하는 메소드
    void Refresh()
    {
        UpgradeManager.UpgradeInfo info = upgradeMng.Get(idx);

        lvText.text = $"LV {info.lv}";
        costText.text = info.IsMax ? "MAX" : info.Cost.ToString("N0");
        btn.interactable = !info.IsMax && soulMng.Soul >= info.Cost;
    }
}
