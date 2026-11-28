using TMPro;
using UnityEngine;

/// <summary>
/// 화면 상단에 게임 진행 정보를 표시하는 스크립트
/// 보유한 혼, 현재 스테이지, 할당량 등 게임에서 안보이는걸 눈에 보여주기 위함
/// </summary>

public class HUD : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] SoulManager soulMng;       // 혼 변경을 받을 참조
    [SerializeField] StageManager stageMng;     // 스테이지, 할당량 을 받을 참조

    [Header("표시 텍스트")]
    [SerializeField] TMP_Text soulText;         // 보유 혼
    [SerializeField] TMP_Text stageText;        // 스테이지 진행도
    [SerializeField] TMP_Text quotaText;        // 현재 할당량

    private void OnEnable()
    {
        // 매니저들의 연결
        soulMng.SoulChanged += UpdateSoul;
        stageMng.StageChanged += UpdateStage;
        stageMng.QuotaChanged += UpdateQuota;
    }

    private void OnDisable()
    {
        // 연결 해제
        soulMng.SoulChanged -= UpdateSoul;
        stageMng.StageChanged -= UpdateStage;
        stageMng.QuotaChanged -= UpdateQuota;
    }

    // 혼 보유량에 변경점이 생기면 호출
    void UpdateSoul(long soul)
    {
        soulText.text = soul.ToString("N0");
    }

    // 스테이지에 변경점이 생기면 호출
    void UpdateStage(string stagename)
    {
        stageText.text = stagename;
    }

    // 할당량에 변경점이 생기면 호출
    void UpdateQuota(int cur, int max)
    {
        quotaText.text = $"{cur} / {max}";
    }
}
