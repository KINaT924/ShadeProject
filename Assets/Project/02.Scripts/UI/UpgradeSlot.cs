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
    [SerializeField] Image speedFill;       // 공격 쿨타임 게이지
    [SerializeField] Image[] gradePips;     // 등급 5칸
    [SerializeField] Sprite pipOn;          // 채워진 등급 칸
    [SerializeField] Sprite pipOff;         // 빈 등급 칸
    [SerializeField] Button mergeBtn;       // 합성 버튼 (삽 슬롯은 비워둠)
    [SerializeField] TMP_Text mergeText;    // 합성 / 취소

    private void OnEnable()
    {
        if (mergeBtn != null)
            mergeBtn.onClick.AddListener(OnClickMerge);

        // 혼이나 업그레이드 변경점이 있다면 갱신 알림
        soulMng.SoulChanged += HandleSoulChanged;
        upgradeMng.Upgraded += HandleUpgraded;
        btn.onClick.AddListener(OnClickUpgrade);
        Refresh();
    }

    private void OnDisable()
    {
        if (mergeBtn != null)
            mergeBtn.onClick.RemoveListener(OnClickMerge);

        // 연결 해제
        soulMng.SoulChanged -= HandleSoulChanged;
        upgradeMng.Upgraded -= HandleUpgraded;
        btn.onClick.RemoveListener(OnClickUpgrade);
    }

    private void Start()
    {
        Refresh();
    }

    private void Update()
    {
        speedFill.fillAmount = upgradeMng.Get(idx).weapon.CooldownRate;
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

    // 합성 버튼을 눌렀을 때 호출
    void OnClickMerge()
    {
        upgradeMng.PickMerge(idx);
    }

    // 글자와 버튼의 활성 상탱를 현재 값으로 갱신하는 메소드
    void Refresh()
    {
        UpgradeManager.UpgradeInfo info = upgradeMng.Get(idx);

        lvText.text = $"LV {info.lv}";
        // 합성 무기는 레벨 글자를 금색으로
        lvText.color = info.isFused ? new Color32(240, 210, 122, 255) : Color.white;

        // 레벨 10당 등급 1칸
        for (int i = 0; i < gradePips.Length; i++)
            gradePips[i].sprite = i < info.Grade ? pipOn : pipOff;

        // 최고 등급 랜턴만 합성 버튼 표시, 먼저 고른 슬롯은 취소
        if (mergeBtn != null)
        {
            mergeBtn.gameObject.SetActive(upgradeMng.CanMerge(idx));
            mergeText.text = upgradeMng.Pick == idx ? "취소" : "합성";
        }

        long cost = upgradeMng.CostOf(idx);
        costText.text = info.IsMax ? "MAX" : NumFormat.Short(cost);
        btn.interactable = !info.IsMax && soulMng.Soul >= cost;
    }
}
