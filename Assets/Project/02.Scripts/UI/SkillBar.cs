using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 업그레이드 패널 위에 스킬바를 표시하는 스크립트
/// 행동력 게이지와 스킬 버튼 4개의 코스트, 남은 시간, 사용가능 여부를 매 프레임마다 갱신
/// </summary>


public class SkillBar : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] SkillManager skillMng;         // 행동력, 스킬 정보 참조

    [Header("행동력 게이지")]
    [SerializeField] Image gaugeFill;               // 원형으로 차오르는 게이지
    [SerializeField] TMP_Text gaugeText;            // 현재 행동력의 숫자

    [Header("스킬 버튼")]
    [SerializeField] Button[] btns;                 // 스킬 버튼
    [SerializeField] Image[] remainFills;           // 버프 남은시간 표시
    [SerializeField] TMP_Text[] costTexts;          // 코스트 표시


    private void Start()
    {
        // 버튼마다 자기 번호의 스킬을 쓰도록 연결하고 코스트 표시
        for (int i = 0; i < btns.Length; i++)
        {
            int idx = i;
            btns[i].onClick.AddListener(() => skillMng.TryUse(idx));
            costTexts[i].text = skillMng.Get(i).cost.ToString("0");
        }
    }

    private void Update()
    {
        // 행동력이 매순간 변하기때문에 프레임마다 갱신
        float energy = skillMng.Energy;
        gaugeFill.fillAmount = energy / skillMng.MaxEnergy;
        gaugeText.text = ((int)energy).ToString();

        for(int i = 0; i < btns.Length; i++)
        {
            SkillManager.SkillInfo s = skillMng.Get(i);
            remainFills[i].fillAmount = s.IsActive ? s.remain / s.duration : 0f;
            btns[i].interactable = !s.IsActive && energy >= s.cost;
        }
    }
}
