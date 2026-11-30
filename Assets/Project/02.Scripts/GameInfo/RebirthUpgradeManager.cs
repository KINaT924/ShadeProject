using System;
using UnityEngine;

/// <summary>
/// 환생 재화를 소비하여 묘지기 강화 수단을 관리하는 스크립트
/// 이 재화를 소모한 강화는 초기화되지않음
/// </summary>


// 환생 재화를 소모하는 강화 종류
public enum eREBIRTH 
{
    ATK,
    SPEED,
    CRI,
    REWARD,
    SLOT
}

public class RebirthUpgradeManager : MonoBehaviour
{
    [Serializable] public class RebirthUpgradeInfo
    {
        public eREBIRTH type;                   // 강화 종류
        public string title;                    // 강화 수단의 이름
        public int lv;                          // 현재 레벨
        public int maxLv;                       // 최대 레벨, 단 0일시 제한 없음
        public long baseCost = 5;               // 환생 재화 기본 강화 비용
        public float costGrowth = 1.3f;         // 레벨이 오를 때마다 추가되는 비용 배율
        public float valuePerLevel = 0.1f;      // 레벨당 증가량

        public long Cost => (long)(baseCost * Mathf.Pow(costGrowth, lv));       // 다음 레벨의 강화비용
        public bool IsMax => maxLv > 0 && lv >= maxLv;                          // 최대 레벨 도달 여부
        public float Total => lv * valuePerLevel;                               // 레벨 누적 보너스
    }


    [Header("레퍼런스")]
    [SerializeField] RebirthManager rebirthMng;             // 환생 재화를 소비할 매니저 참조
    [SerializeField] SoulManager soulMng;                   // 추가 보상 배율을 전달하기 위한 매니저 참조
    [SerializeField] LanternManager lanternMng;             // 무기 슬롯 증가 레벨만큼 해금 칸 열기
    [SerializeField] WeaponBase[] weapons;                  // 강화를 적용받을 무기 참조

    [Header("강화 관련")]
    [SerializeField] RebirthUpgradeInfo[] upgrades;         // 강화 목록
    public event Action<int> Upgraded;                      // 강화 성공 알림용

    public RebirthUpgradeInfo Get(int idx) => upgrades[idx];        // 슬롯을 통한 정보 읽기
    public int Count => upgrades.Length;                        // 저장된 강화 개수
    public int NeedRebirth(int idx) => upgrades[idx].type == eREBIRTH.SLOT ? upgrades[idx].lv + 2 : 0;     // 기본 1칸 다음부터라 2번째 칸 = 환생 2회
    public bool IsLocked(int idx) => !upgrades[idx].IsMax && rebirthMng.RebirthCount < NeedRebirth(idx);   // 환생 횟수 조건 미달 여부 확인

    private void Start()
    {
        ApplyAll();
    }

    // 슬롯 강화 버튼 클릭 시 호출되는 메소드
    public bool TryUpgrade(int idx)
    {
        // 최대 레벨이거나 재화가 부족할시 false 반환
        RebirthUpgradeInfo info = upgrades[idx];
        if (info.IsMax)
            return false;
        if (IsLocked(idx))
            return false;
        if (!rebirthMng.TrySpend(info.Cost))
            return false;

        SoundManager.i.Play(eSFX.UPGRADE);

        // 성공 시 레벨올리고 스탯 재계산
        info.lv++;
        ApplyAll();
        Upgraded?.Invoke(idx);
        return true;
    }

    // enum 타입이 같은 종류의 강화 보너스를 전부 더해 계산하는 메소드
    float TotalAll(eREBIRTH type)
    {
        float sum = 0f;
        foreach (RebirthUpgradeInfo info in upgrades)
        {
            if (info.type == type)
                sum += info.Total;
        }
        return sum;
    }

    // 현재 적용된 레벨의 합계를 무기와 매니저에 전달하기 위한 메소드
    void ApplyAll()
    {
        float atkPer = TotalAll(eREBIRTH.ATK);
        float spdPer = TotalAll(eREBIRTH.SPEED);
        float criPlus = TotalAll(eREBIRTH.CRI);

        foreach (WeaponBase w in weapons)
            w.SetKeeperBonus(atkPer, spdPer, criPlus);

        soulMng.SetRewardBonus(TotalAll(eREBIRTH.REWARD));
        lanternMng.SetAllowed((int)TotalAll(eREBIRTH.SLOT));
    }
}
