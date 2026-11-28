using System;
using System.Collections;
using UnityEngine;

/// <summary>
/// 스테이지 진행을 관리하는 스크립트
/// 할당된 묘만큼 파괴하면 자동으로 다음 스테이지 진행
/// </summary>


public class StageManager : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] GraveSpawner spawner;          // 묘를 생성하기 위한 스포너
    [SerializeField] RegionData[] regions;          // 지역 순서
    [SerializeField] GameObject[] regionMaps;       // 같은 순서의 맵 묶음

    [Header("진행 설정")]
    [SerializeField] bool autoAdvance = true;       // 클리어 시 자동으로 다음진행
    [SerializeField] float advenceDelay = 1f;       // 자동 진행 대기 시간

    [Header("현재 진행 정보")]
    [SerializeField] int regionIdx;     // 현재지역
    [SerializeField] int stageIdx;      // 현재 스테이지
    [SerializeField] int brokenCount;   // 현재 부순 묘
    int quota;
    bool isCleared;

    public event Action<string> StageChanged;           // 스테이지 변경 알림
    public event Action<int, int> QuotaChanged;         // 할당량 변경 알림
    public event Action StageCleared;                   // 스테이지 클리어 알림 

    public string StageName => $"{regionIdx + 1}-{stageIdx + 1}";       // 화면 표시용 스테이지 이름
    public bool IsCleared => isCleared;                                 // 클리어 여부 확인
    public bool HasNextStage => stageIdx + 1 < regions[regionIdx].MaxStage || regionIdx + 1 < regions.Length;  // 다음 스테이지 존재 여부

    private void OnEnable()
    {
        // 스포너에서 묘 파괴 알림
        spawner.GraveBroken += HandleGraveBroken;
    }

    private void OnDisable()
    {
        // 알림 해제
        spawner.GraveBroken -= HandleGraveBroken;
    }

    private void Start()
    {
        StartStage();
    }

    // 현재 지역과 스테이지 번호로 시작하는 스테이지를 알리는 메소드
    // 할당량을 다시 세팅하고 스포너에게 스테이지에 알맞는 묘를 배치하라고 전달하는 역할
    void StartStage()
    {
        RegionData region = regions[regionIdx];

        brokenCount = 0;
        quota = region.GetQuota(stageIdx);
        isCleared = false;

        for (int i = 0; i < regionMaps.Length; i++)
            regionMaps[i].SetActive(i == regionIdx);

        spawner.SetupStage(region, stageIdx);

        Debug.Log($"Stage : {StageName} {region.RegionName} 시작 - 할당량 {quota}, 묘 체력 : {region.GetHp(stageIdx): 0}"); 
        StageChanged?.Invoke(StageName);
        QuotaChanged?.Invoke(brokenCount, quota);
    }


    // 스포너가 묘를 파괴하는 시점에 호출되는 메소드
    // 파괴된 수를 올리고 할당량을 채우면 다음 진행
    void HandleGraveBroken(Grave grave)
    {
        if (isCleared)
            return;

        brokenCount++;
        QuotaChanged?.Invoke(brokenCount, quota);

        if (brokenCount >= quota)
            ClearStage();
    }

    // 할당량을 채운 시점에 호출되는 메소드
    // 다음 스테이지가 있다면 묘 생성을 멈추고 자동진행
    void ClearStage()
    {
        isCleared = true;
        Debug.Log($"Stage, {StageName} 클리어");
        StageCleared?.Invoke();

        if (!HasNextStage)
            return;

        spawner.StopSpawning();
        if (autoAdvance)
            StartCoroutine(AdvanceAfterDelay());
    }

    // 다음 스테이지로 넘어가기 위한 딜레이
    IEnumerator AdvanceAfterDelay()
    {
        yield return new WaitForSeconds(advenceDelay);
        AdvanceStage();
    }
    
    // 다음 스테이지에 관한 메소드
    public void AdvanceStage()
    {
        if (!IsCleared || !HasNextStage)
            return;

        StopAllCoroutines();
        stageIdx++;

        if (stageIdx >= regions[regionIdx].MaxStage)
        {
            stageIdx = 0;
            regionIdx++;
            Debug.Log($"Stage, 새 지역 입성 : {regions[regionIdx].RegionName}");
        }

        StartStage();
    }
}
