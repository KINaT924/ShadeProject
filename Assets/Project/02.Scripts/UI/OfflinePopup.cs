using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 오브라인 보상 관련으로 팝업을 알려주는 스크립트
/// 세이브매니저에서 념거온 정보값으로 표시하고 확인버튼으로 닫을 수 있게 설정
/// </summary>

public class OfflinePopup : MonoBehaviour
{
    [Header("UI 관련")]
    [SerializeField] TMP_Text timeText;     // 자리 비운 시간
    [SerializeField] TMP_Text rewardText;   // 받은 혼
    [SerializeField] Button okBtn;          // 확인 버튼

    private void OnEnable()
    {
        // 확인 버튼 연결
        okBtn.onClick.AddListener(OnClickOk);
    }

    private void OnDisable()
    {
        // 연결 해제
        okBtn.onClick.RemoveListener(OnClickOk);
    }

    // SaveManager가 보상을 준 뒤 호출, 팝업을 켜고 내용 채움
    public void Show(long reward, double sec)
    {
        gameObject.SetActive(true);
        int h = (int)(sec / 3600);
        int m = (int)(sec % 3600 / 60);
        timeText.text = h > 0 ? $"{h}시간 {m}분 동안" : $"{m}분 동안";
        rewardText.text = NumFormat.Short(reward);
    }

    // 확인 버튼을 누르면 닫음
    void OnClickOk()
    {
        SoundManager.i.Play(eSFX.SOUL);
        gameObject.SetActive(false);
    }
}
