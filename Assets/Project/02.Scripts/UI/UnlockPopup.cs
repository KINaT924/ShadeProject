using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 무기 해금 시 후보 랜턴 2개 중 하나를 고르는 팝업 스크립트
/// 고르면 그 랜턴을 혼으로 해금하고 닫힘, 닫기 버튼은 혼을 쓰지 않고 닫음
/// </summary>

public class UnlockPopup : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] LanternManager lanternMng;         // 해금 요청 참조

    [Header("UI 관련")]
    [SerializeField] Button[] choiceBtns;               // 후보 버튼 2개
    [SerializeField] Image[] choiceIcons;               // 후보 아이콘
    [SerializeField] TMP_Text[] choiceNames;            // 후보 이름
    [SerializeField] Button closeBtn;                   // 닫기
    [SerializeField] Sprite[] icons;                    // 랜턴 순서 아이콘 (도깨비불, 포이즌, 달빛)
    [SerializeField] string[] titles = { "도깨비불", "포이즌 장판", "달빛 레이저" };
    int[] cands;                                        // 이번에 뜬 후보 랜턴 번호

    private void OnEnable()
    {
        // 버튼 연결
        choiceBtns[0].onClick.AddListener(OnClickFirst);
        choiceBtns[1].onClick.AddListener(OnClickSecond);
        closeBtn.onClick.AddListener(Close);
    }

    private void OnDisable()
    {
        // 연결 해제
        choiceBtns[0].onClick.RemoveListener(OnClickFirst);
        choiceBtns[1].onClick.RemoveListener(OnClickSecond);
        closeBtn.onClick.RemoveListener(Close);
    }

    // 후보를 받아 버튼에 그리고 팝업 열기 (후보가 1개면 두 번째 버튼 숨김)
    public void Show(int[] candidates)
    {
        cands = candidates;
        for (int i = 0; i < choiceBtns.Length; i++)
        {
            bool on = i < cands.Length;
            choiceBtns[i].gameObject.SetActive(on);
            if (!on)
                continue;
            choiceIcons[i].sprite = icons[cands[i]];
            choiceNames[i].text = titles[cands[i]];
        }
        gameObject.SetActive(true);
    }

    void OnClickFirst()
    {
        Choose(0);
    }

    void OnClickSecond()
    {
        Choose(1);
    }

    // 고른 후보 해금 시도 후 닫기
    void Choose(int k)
    {
        lanternMng.TryUnlock(cands[k]);
        Close();
    }

    void Close()
    {
        gameObject.SetActive(false);
    }
}