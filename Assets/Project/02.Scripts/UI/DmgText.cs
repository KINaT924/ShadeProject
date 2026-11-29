using TMPro;
using UnityEngine;

/// <summary>
/// 묘가 받는 데미지를 묘 위로 떠오르게 하는 피격 표시용 스크립트
/// 위로 올라가면서 점점 투명해지고 사라짐
/// </summary>

public class DmgText : MonoBehaviour
{
    [Header("텍스트 관련")]
    [SerializeField] TMP_Text txt;                                      // 숫자를 표시할 월드 텍스트
    [SerializeField] float life = 0.6f;                                 // 떠 있는 시간
    [SerializeField] float rise = 0.8f;                                 // 올라갈 높이
    [SerializeField] Color normalColor = Color.white;                   // 노말 데미지 색깔
    [SerializeField] Color criColor = new Color(1f, 0.82f, 0.3f);       // 치명타 색깔
    float timer;                                                        // 체크용 시간
    Vector3 startPos;                                                   // 텍스트 나타날 위치

    // FxManager가 생성 직후 호출
    public void Init(float dmg, bool isCri)
    {
        // 나타날 숫자와 색을 정함
        txt.text = dmg.ToString("N0");
        txt.color = isCri ? criColor : normalColor;

        // 위치
        if (isCri)
            transform.localPosition *= 1.4f;
        startPos = transform.position;
    }

    // 위로 갈 수록 투명해지고 시간이 지날 시 삭제
    private void Update()
    {
        timer += Time.deltaTime;
        float k = timer / life;

        transform.position = startPos + Vector3.up * rise * k;
        txt.alpha = 1f - k;

        if (k >= 1f)
            Destroy(gameObject);
    }
}
