using System;
using UnityEngine;

/// <summary>
/// 환생재화를 사용하는 무기별 고유 강화를 관리하는 스크립트
/// 무기마다 2개의 강화가 존재하고 레벨 합계를 각 무기에 전달
/// </summary>

public class WeaponUniqueManager : MonoBehaviour
{
    [Serializable] public class UniqueInfo
    {
        public WeaponBase weapon;           // 강화할 무기
        public int slot;                    // 그 무기의 몇 번째 고유 강화인지 (0 또는 1)
        public string title;                // 강화 이름
        public string desc;                 // 효과 설명
        public int lv;                      // 현재 레벨
        public int maxLv;                   // 최대 레벨, 0은 재한x
        public long baseCost = 10;          // 기본 비용
        public float costGrowth = 1.5f;     // 레벨당 비용 배율
        public float valuePerLevel = 1f;    // 레벨당 증가량

        public long Cost => (long)(baseCost * Mathf.Pow(costGrowth, lv));       // 다음 레벨 비용
        public bool IsMax => maxLv > 0 && lv >= maxLv;                          // 최대 레벨 여부
        public float Total => lv * valuePerLevel;                               // 레벨 누적 효과
    }

    [Header("레퍼런스")]
    [SerializeField] RebirthManager rebirthMng;     // 환생 재화 소비용 참조

    [Header("고유 강화 목록")]
    [SerializeField] UniqueInfo[] uniques;          // 무기 순서대로 2칸씩
    public event Action<int> Upgraded;              // 강화 성공 알림

    public UniqueInfo Get(int idx) => uniques[idx];
    public int Count => uniques.Length;             // 저장용 강화 개수


    private void Start()
    {
        ApplyAll();
    }

    // 슬롯의 강화 버튼에서 호출
    public bool TryUpgrade(int idx)
    {
        // 환생 재화가 부족하거나 최대 레벨이면 실패
        UniqueInfo info = uniques[idx];
        if (info.IsMax)
            return false;
        if (!rebirthMng.TrySpend(info.Cost))
            return false;

        SoundManager.i.Play(eSFX.UPGRADE);
        info.lv++;
        info.weapon.SetUnique(info.slot, info.Total);
        Upgraded?.Invoke(idx);
        return true;
    }

    // 시작할 때 현재 레벨을 모든 무기에 적용
    void ApplyAll()
    {
        foreach (UniqueInfo info in uniques)
            info.weapon.SetUnique(info.slot, info.Total);
    }
}
