using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 환생 패널 상단을 표시하는 스크립트
/// 환생조건, 환생 시 받을 재화 양, 보유 환생 재화를 보여주고 환생 버튼 클릭시 해당 정보를 전달
/// </summary>

public class RebirthPanel : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] RebirthManager rebirthMng;         // 환생 실행, 재화에 대한 참조
    [SerializeField] StageManager stageMng;             // 지역 변경 알림 참조

    [Header("UI 관련")]
    [SerializeField] TMP_Text conditionText;            // 환생 조건 안내
    [SerializeField] TMP_Text rewardText;               // 보상 안내
    [SerializeField] TMP_Text coinText;                 // 내가 지닌 보유 환생 재화
    [SerializeField] Button btn;                        // 환생 버튼

    private void OnEnable()
    {
        // 패널이 열리면 현재 정보를 갱신하기위한 연결 
        stageMng.StageChanged += HandleStageChanged;
        rebirthMng.CoinChanged += HandleCoinChanged;
        btn.onClick.AddListener(rebirthMng.DoRebirth);
        Refresh();
    }

    private void OnDisable()
    {
        // 연결 해제
        stageMng.StageChanged -= HandleStageChanged;
        rebirthMng.CoinChanged -= HandleCoinChanged;
        btn.onClick.RemoveListener(rebirthMng.DoRebirth);
    }

    // 지역 변경시 환생 조건달성과 지급량 변경에 대한 정보값을 저장하기 위한 호출
    void HandleStageChanged(string stageName)
    {
        Refresh();
    }

    // 환생 재화가 변경되었을 시 호출
    void HandleCoinChanged(long coin)
    {
        Refresh();
    }

    // 글자와 버튼 활성 상태를 현재 값으로 갱신하기 위한 메소드
    void Refresh()
    {
        conditionText.text = $"{rebirthMng.NeedRegion} - 1 도달 시 환생 가능 (현재{stageMng.StageName})";
        rewardText.text = "+" + NumFormat.Short(rebirthMng.RewardPreview);
        coinText.text = NumFormat.Short(rebirthMng.Coin);
        btn.interactable = rebirthMng.CanRebirth;
    }
}
