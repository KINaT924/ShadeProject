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

    [Header("UI 관련")]
    [SerializeField] Image icon;                                // 다음 랜턴 아이콘
    [SerializeField] TMP_Text titleText;                        // 다음 랜턴의 이름
    [SerializeField] TMP_Text costText;                         // 해금 비용
    [SerializeField] Button btn;                                // 해금 버튼
    [SerializeField] Sprite[] icons;                            // 해금 순서대로 해당 아이콘
    [SerializeField] string[] titles = { "도깨비불 해금", "포이즌장판 해금", "달빛 레이저 해금" };

    private void OnEnable()
    {
        // 혼이나 해금 상태가 바뀌면 갱신
        soulMng.SoulChanged += HandleSoulChanged;
        lanternMng.Unlocked += Refresh;
        btn.onClick.AddListener(OnClickUnlock);
        Refresh();

    }

    private void OnDisable()
    {
        // 연결 해제
        soulMng.SoulChanged -= HandleSoulChanged;
        lanternMng.Unlocked -= Refresh;
        btn.onClick.RemoveListener(OnClickUnlock);
    }

    void OnClickUnlock()
    {
        lanternMng.TryUnlockNext();
    }

    void HandleSoulChanged(long soul)
    {
        Refresh();
    }

    // 다음 랜턴 정보와 버튼 상태를 갱신
    void Refresh()
    {
        if (lanternMng.IsAllUnlocked)
            return;

        int i = lanternMng.UnlockedCount;
        icon.sprite = icons[i];
        titleText.text = titles[i];
        costText.text = lanternMng.NextCost.ToString("N0");
        btn.interactable = soulMng.Soul >= lanternMng.NextCost;
    }
}
