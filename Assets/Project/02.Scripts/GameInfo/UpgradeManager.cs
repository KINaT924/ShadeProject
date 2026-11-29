using UnityEngine;
using System;

/// <summary>
/// 혼을 소비하여 묘지기을 강화하는 수단들을 관리하는 스크립트
/// 각 업그레이드의 레벨, 비용, 증가량들을 관리하며 무기의 스탯을 계산하여 전달함
/// 환생시 해당 스크립트 모든 레벨 0으로 초기화
/// </summary>

public class UpgradeManager : MonoBehaviour
{
    [Serializable] public class UpgradeInfo
    {
        public WeaponBase weapon;           // 해당 슬롯이 강화할 무기
        public int lv;                      // 현재 레벨
        public int maxLv;                   // 최대 레벨 (0 = 제한 없음)
        public long baseCost = 10;          // 기본 업그레이드 비용
        public float costGrowth = 1.15f;    // 레벨이 오를 때마다 추가되는 비용 배율
        public float valuePerLevel = 2f;    // 레벨당 증가량, 업그레이드되는 개체마다 다름

        public long Cost => (long)(baseCost * Mathf.Pow(costGrowth, lv));       // 다음 레벨 업그레이드 비용
        public bool IsMax => maxLv > 0 && lv >= maxLv;                          // 최대 레벨 도달 여부
        public float Total => lv * valuePerLevel;                               // 레벨 누적 보너스
    }

    [Header("레퍼런스")]
    [SerializeField] SoulManager soulMng;           // 혼을 소비할 매니저 참조

    [Header("강화 관련")]
    [SerializeField] UpgradeInfo[] upgrades;        // 업그레이드 목록의 인덱스 순서
    public event Action<int> Upgraded;              // 업그레이드를 눌렀을 때 UI 갱신알림
    public UpgradeInfo Get(int idx) => upgrades[idx];   // 슬롯에서 정보읽기용

    private void Start()
    {
        ApplyAll();
    }

    // 업그레이드 시 호출되는 메소드
    public bool TryUpgrade(int idx)
    {
        // 혼이 부족하거나 최대레벨이면 업그레이드 실패
        UpgradeInfo info = upgrades[idx];
        if (info.IsMax)
            return false;
        if (!soulMng.TrySpend(info.Cost))
            return false;

        SoundManager.i.Play(eSFX.UPGRADE);

        // 성공 시 해당 항목 레벨을 올리고 스탯 계산
        info.lv++;
        ApplyAll();
        Upgraded?.Invoke(idx);
        return true;
    }
    
    public void ResetAll()
    {
        foreach (UpgradeInfo info in upgrades)
            info.lv = 0;
        ApplyAll();
        for (int i = 0; i < upgrades.Length; i++)
            Upgraded?.Invoke(i);
    }

    // 각 무기에 슬롯 누적 공격력 보너스를 적용하는 메소드
    void ApplyAll()
    {
        foreach(UpgradeInfo info in upgrades)
        {
            info.weapon.SetAtkBonus(info.Total);
        }
    }
}
