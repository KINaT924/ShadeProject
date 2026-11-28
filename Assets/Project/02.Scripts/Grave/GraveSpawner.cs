using System;
using System.Collections;
using UnityEngine;
using Random = UnityEngine.Random;


/// <summary>
/// 맵에 묘를 생성하여 배치하고 총괄 관리하는 스크립트
/// 게임 시작 시 StageManager에서 알려준 값으로 생성되는 묘, 재생성되는 묘를 담당
/// </summary>

public class GraveSpawner : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] float respawnDelay = 1.5f; // 묘가 리스폰 되는 시간
    RegionData region;      // 지역 데이터
    int stageIdx;           // 스테이지 번호
    float hpMul = 1f;       // 바퀴 수에 따른 체력 보정 배율
    float rewardMul = 1f;   // 바퀴 수에 따른 보상 보정 배율
    bool isSpawning;        // 생성중인가?

    [Header("생성 구역")]
    [SerializeField] Vector2 createAreaSize = new Vector2(8f, 12f);     // 오브젝트 중심으로 가로x세로 범위
    [SerializeField] float minSpacing = 1.2f;                           // 묘끼리의 생성간 최소 거리
    [SerializeField] int maxPlacementTries = 20;                        // 빈자리를 찾기위한 시도 횟수

    public event Action<Grave> GraveBroken;                             // 관리중인 묘가 파괴되면 알림


    // 스테이지 시작할 때 StageManager에서 호출되는 메소드
    // 이전 스테이지의 묘를 전부 정리후 재 배치
    public void SetupStage(RegionData regionData, int idx, float hpMultiple, float rewardMultiple)
    {
        StopAllCoroutines();
        ClearGraves();

        region = regionData;
        stageIdx = idx;
        hpMul = hpMultiple;
        rewardMul = rewardMultiple;
        isSpawning = true;

        for (int i = 0; i < region.MaxGraves; i++)
            SpawnGrave();
    }

    // 스테이지 클리어 시 새로운 묘 생성을 중단시키기 위한 메소드
    public void StopSpawning()
    {
        isSpawning = false;
        StopAllCoroutines();
    }

    // 비어있는 스폰 장소에 묘를 생성하는 메소드
    void SpawnGrave()
    {
        if (region == null || Grave.Active.Count >= region.MaxGraves)         // 최대 묘 개수를 초과하는것을 방지
            return;
        if (!TryGetFreePosition(out Vector2 pos))
            return;

        bool isSpecial = region.RollSpecial();          // 이번 묘가 특수 묘인지 결정
        Grave prefab = isSpecial ? region.SpecialPrefab : region.GravePrefab;

        int reward = Mathf.RoundToInt(region.GetReward(stageIdx) * rewardMul);
        if (isSpecial)
            reward = Mathf.RoundToInt(reward * region.SpecialRewardMultiple);

        Grave grave = Instantiate(prefab, pos, Quaternion.identity, transform);
        grave.Init(region.GetHp(stageIdx) * hpMul, reward);                         // 스테이지 값을 적용한 채로 생성
        grave.BrokenGrave += HandleGraveBroken;         // 묘가 파괴되었을 때 해당 메소드 호출
    }

    // 관리중인 묘가 파괴됬었을 때 호출
    // 묘가 파괴되었음을 알리고 생성 중이라면 잠시 뒤 새로운 묘를 예약처리
    void HandleGraveBroken(Grave brokenGrave)
    {
        brokenGrave.BrokenGrave -= HandleGraveBroken;   // 사라질 예정의 묘에서 연결을 제거
        GraveBroken?.Invoke(brokenGrave);               // StageManager에 전달

        if (isSpawning)
            StartCoroutine(RespawnAfterDelay());
    }

    // 딜레이 변수 이후 묘 하나 생성용의 코루틴
    IEnumerator RespawnAfterDelay()
    {
        yield return new WaitForSeconds(respawnDelay);
        SpawnGrave();
    }

    // 생성된 묘를 전부 제거하는 메소드
    void ClearGraves()
    {
        for (int i = transform.childCount -1; i>= 0; i--)
        {
            GameObject child = transform.GetChild(i).gameObject;

            if (child.TryGetComponent(out Grave grave))
                grave.BrokenGrave -= HandleGraveBroken;

            child.SetActive(false);
            Destroy(child);
        }
    }

    // 생성 구역 내에서 다른 묘와의 거리 이상 떨어진 위치를 찾기 위한 메소드
    bool TryGetFreePosition(out Vector2 pos)
    {
        Vector2 center = transform.position;
        Vector2 half = createAreaSize * 0.5f;
        float minSqr = minSpacing * minSpacing;

        for(int temp = 0; temp < maxPlacementTries; temp++)
        {
            Vector2 candidate = center + new Vector2(Random.Range(-half.x, half.x), Random.Range(-half.y, half.y));

            bool tooClose = false;
            foreach(Grave other in Grave.Active)
            {
                if(((Vector2)other.transform.position - candidate).sqrMagnitude < minSqr)
                {
                    tooClose = true;
                    break;
                }
            }

            if (!tooClose)
            {
                pos = candidate;
                return true;
            }
        }

        pos = default;
        return false;
    }

    // 노란 사각형 - Scene 체크용 
    private void OnDrawGizmosSelected()
    {
        Gizmos.color = Color.yellow;
        Gizmos.DrawWireCube(transform.position, createAreaSize);
    }
}
