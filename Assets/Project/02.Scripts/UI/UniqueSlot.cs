using TMPro;
using UnityEngine;
using UnityEngine.UI;


public class UniqueSlot : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] WeaponUniqueManager uniqueMng;     // 강화 요청할 매니저
    [SerializeField] RebirthManager rebirthMng;         // 환생 재화 변경 알림용

    [Header("UI 관련")]
    [SerializeField] TMP_Text titleText;    // 강화 이름
    [SerializeField] TMP_Text descText;     // 효과 설명
    [SerializeField] TMP_Text lvText;       // 현재 레벨
    [SerializeField] TMP_Text costText;     // 비용
    [SerializeField] Button btn;            // 강화 버튼
    int idx = -1;                           // 보여주는 강화 번호 (Bind 전에는 -1)

    private void OnEnable()
    {
        // 재화나 강화 변경 시 갱신
        rebirthMng.CoinChanged += HandleCoinChanged;
        uniqueMng.Upgraded += HandleUpgraded;
        btn.onClick.AddListener(OnClickUpgrade);
        if (idx >= 0)
            Refresh();
    }

    private void OnDisable()
    {
        // 연결 해제
        rebirthMng.CoinChanged -= HandleCoinChanged;
        uniqueMng.Upgraded -= HandleUpgraded;
        btn.onClick.RemoveListener(OnClickUpgrade);
    }

    // WeaponTab이 무기를 고를 때 호출
    public void Bind(int newIdx)
    {
        idx = newIdx;
        Refresh();
    }

    // 버튼을 누르면 호출
    void OnClickUpgrade()
    {
        uniqueMng.TryUpgrade(idx);
    }

    // 환생 재화가 바뀌면 버튼 상태 갱신
    void HandleCoinChanged(long coin)
    {
        Refresh();
    }

    // 강화 성공 시 호출
    void HandleUpgraded(int upgradeIdx)
    {
        //  내 칸일때 갱신
        if (upgradeIdx == idx)
            Refresh();
    }

    // 글자와 버튼 상태를 현재 값으로 갱신
    void Refresh()
    {
        WeaponUniqueManager.UniqueInfo info = uniqueMng.Get(idx);

        titleText.text = info.title;
        descText.text = info.desc;
        lvText.text = $"LV {info.lv}";
        costText.text = info.IsMax ? "MAX" : NumFormat.Short(info.Cost);
        btn.interactable = !info.IsMax && rebirthMng.Coin >= info.Cost;
    }
}

