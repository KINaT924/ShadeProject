using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 업그레이드 패널에서 다음 랜턴 해금을 보여주는 슬롯 스크립트
/// 다음에 열릴 랜턴의 아이콘, 이름, 비용을 보여주고 버튼으로 해금 요청알림
/// </summary>

public class UnlockSlot : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] LanternManager lanternMng;                 // 해금 요청 참조
    [SerializeField] SoulManager soulMng;                       // 혼 변경 알림용
    [SerializeField] RebirthManager rebirthMng;                 // 환생 횟수 확인용
    [SerializeField] UnlockPopup unlockPopup;                   // 후보 선택 팝업

    [Header("UI 관련")]
    [SerializeField] TMP_Text costText;                         // 해금 비용 또는 조건
    [SerializeField] Button btn;                                // 해금 버튼
    [SerializeField] GameObject soulIcon;                       // 혼 비용 아이콘

    private void OnEnable()
    {
        // 혼, 환생 재화, 해금 상태가 바뀌면 갱신
        soulMng.SoulChanged += HandleSoulChanged;
        rebirthMng.CoinChanged += HandleSoulChanged;
        lanternMng.Unlocked += Refresh;
        btn.onClick.AddListener(OnClickUnlock);
        Refresh();

    }

    private void OnDisable()
    {
        // 연결 해제
        soulMng.SoulChanged -= HandleSoulChanged;
        rebirthMng.CoinChanged -= HandleSoulChanged;
        lanternMng.Unlocked -= Refresh;
        btn.onClick.RemoveListener(OnClickUnlock);
    }

    // 후보 2개를 뽑아 선택 팝업 열기
    void OnClickUnlock()
    {
        unlockPopup.Show(lanternMng.RollCandidates());
    }

    // 혼, 환생 재화 변경 시 갱신
    void HandleSoulChanged(long value)
    {
        Refresh();
    }

    // 환생 재화가 바뀌면 조건 다시 확인
    void HandleCoinChanged(long coin)
    {
        Refresh();
    }

    // 칸이 있으면 혼 비용과 버튼, 없으면 해금 조건
    void Refresh()
    {
        if (lanternMng.IsAllUnlocked)
            return;

        int need = lanternMng.UnlockedCount + 1;
        bool open = lanternMng.CanUnlock;
        soulIcon.SetActive(open);

        // 혼 아이콘이 있으면 아이콘 오른쪽 영역, 조건 안내 중엔 버튼 전체 가운데로
        costText.rectTransform.anchoredPosition = new Vector2(open ? 44f : 0f, 4f);
        costText.rectTransform.sizeDelta = new Vector2(open ? -104f : -24f, 0f);

        if (open)
            costText.text = NumFormat.Short(lanternMng.NextCost);
        else
            costText.text = rebirthMng.RebirthCount >= need ? "환생 탭 해금" : $"조건 : 환생 {need}회";

        btn.interactable = open && soulMng.Soul >= lanternMng.NextCost;
    }
}
