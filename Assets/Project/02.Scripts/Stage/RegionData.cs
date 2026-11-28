using UnityEngine;

/// <summary>
/// 지역의 설정값을 담는 데이터
/// 지역마다 담겨있는 묘의 대한 정보를 스테이지마다 추가하지않고
/// 데이터 값이 저장되어 있는 오브젝트 하나로 관리하기 위함
/// </summary>


// 프로젝트 창 우클릭으로 생성 가능하게 추가
[CreateAssetMenu(fileName = "RegionData", menuName = "GraveKeeper/Region Data")]
public class RegionData : ScriptableObject
{
    [Header("지역 정보")]
    [SerializeField] string regionName = "마을 묘지";           // UI에 표시될 지역 이름
    [SerializeField] int maxStage = 3;                          // 해당 지역의 스테이지 최대 수

    [Header("묘 레퍼런스")]
    [SerializeField] Grave gravePrefab;                         // 해당 지역에서 생성될 묘
    [SerializeField] Grave specialPrefab;                       // 낮은 확률로 생성될 특수 묘
    [SerializeField, Range(0f, 1f)] float specialChance = 0.1f; // 특수 묘 나왈 확률
    [SerializeField] float specialRewardMultiple = 5f;          // 특수 묘 보상 배율

    [Header("묘의 스탯")]
    [SerializeField] float baseHp = 30f;                        // 첫 스테이지 묘지의 체력
    [SerializeField] float hpGrowth = 1.25f;                    // 스테이지가 오를 때 마다 곱해질 묘의 체력 배율
    [SerializeField] int baseReward = 5;                        // 첫 스테이지 묘 보상 혼
    [SerializeField] float rewardGrowth = 1.2f;                 // 스테이지 보상 혼 배율

    [Header("스테이지 진행")]
    [SerializeField] int baseQuota = 20;                        // 첫 스테이지 파괴 할당량
    [SerializeField] int quotaStep = 5;                         // 스테이지 오를 때마다 오르는 할당량
    [SerializeField] int maxGraves = 8;                         // 맵에 동시에 존재하는 묘 개수

    public string RegionName => regionName;
    public int MaxStage => maxStage;
    public Grave GravePrefab => gravePrefab;
    public Grave SpecialPrefab => specialPrefab;
    public int MaxGraves => maxGraves;
    public float SpecialRewardMultiple => specialRewardMultiple;

    public float GetHp(int stageIdx) => baseHp * Mathf.Pow(hpGrowth, stageIdx);     // 묘의 스테이지 별 체력 계산
    public int GetReward(int stageIdx) => Mathf.RoundToInt(baseReward * Mathf.Pow(rewardGrowth, stageIdx));     // 혼의 스테이지별 보상 계산
    public int GetQuota(int stageIdx) => baseQuota + quotaStep * stageIdx;      // 묘의 스테이지별 할당량 계산
    public bool RollSpecial() => specialPrefab != null && Random.value < specialChance;     // 묘를 생성할때 호출, 특수 묘가 등록되어있다면 확률로 등장
}
