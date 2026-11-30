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
        [NonSerialized] public int mergedTo = -1;        // 합성되어 따라가는 슬롯 번호
        [NonSerialized] public bool isFused;           // 합성 여부 

        public long Cost => (long)(baseCost * Mathf.Pow(costGrowth, lv));       // 다음 레벨 업그레이드 비용
        public bool IsMax => maxLv > 0 && lv >= maxLv;                          // 최대 레벨 도달 여부
        public float Grade =>Mathf.Min(lv / 10, MAX_GRADE);                     // 등급
    }

    [Serializable]public class SlotCost
    {
        public long baseCost;               // 기본 강화 비용
        public float costGrowth;            // 레벨당 비용 배율
    }

    public const int MAX_GRADE = 5;     // 최고 등급

    [Header("레퍼런스")]
    [SerializeField] SoulManager soulMng;           // 혼을 소비할 매니저 참조
    [SerializeField] LanternManager lanternMng;     // 합성으로 가려질 강화 슬롯 갱신용

    [Header("강화 관련")]
    [SerializeField] UpgradeInfo[] upgrades;        // 업그레이드 목록의 인덱스 순서
    [SerializeField] float fuseMul = 3f;            // 합성 무기의 레벨당 증가량 배율
    [SerializeField]
    SlotCost[] slotCosts =                          // 랜턴 해금 순서별 강화 비용 (뒤 칸일수록 비쌈)
    {
        new SlotCost { baseCost = 50, costGrowth = 1.17f },
        new SlotCost { baseCost = 400, costGrowth = 1.19f },
        new SlotCost { baseCost = 2000, costGrowth = 1.21f },
    };
    int pick = -1;                                  // 합성하려고 먼저 고른 슬롯 (-1 = 없음)
    public event Action<int> Upgraded;              // 업그레이드를 눌렀을 때 UI 갱신알림
    public UpgradeInfo Get(int idx) => upgrades[idx];   // 슬롯에서 정보읽기용
    public int Count => upgrades.Length;            // 저장된 강화 개수
    public int Pick => pick;                        // 합성 선택 표시용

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

    // 합성 가능 여부: 해금된 단독 랜턴이고 최고 등급
    public bool CanMerge(int idx)
    {
        UpgradeInfo info = upgrades[idx];
        return info.weapon is LanternWeapon && info.weapon.gameObject.activeSelf
            && !info.isFused && info.mergedTo < 0 && info.Grade >= MAX_GRADE;
    }

    // 합성 버튼에서 호출
    // 처음 누르면 선택, 같은 걸 다시 누르면 취소, 다른 걸 누르면 둘을 합성
    public void PickMerge(int idx)
    {
        if (!CanMerge(idx))
            return;

        if (pick == idx)
            pick = -1;
        else if (pick < 0 || !CanMerge(pick))
            pick = idx;
        else
        {
            Merge(pick, idx);
            pick = -1;
        }
        RefreshAll();
    }

    // a가 본체, b는 a를 따라감, 합쳐지면 다시 레벨 1
    void Merge(int a, int b)
    {
        upgrades[a].isFused = true;
        upgrades[a].lv = 1;
        upgrades[b].mergedTo = a;
        upgrades[b].lv = 0;
        SoundManager.i.Play(eSFX.UNLOCK);
        ApplyAll();
    }

    // 저장된 합성 상태를 넣을 때 호출
    public void LoadMerge(int idx, int mergedTo, bool isFused)
    {
        upgrades[idx].mergedTo = mergedTo;
        upgrades[idx].isFused = isFused;
    }

    // 다음 레벨 강화 비용, 랜턴은 무기 종류가 아니라 해금 순서 칸의 비용을 씀
    public long CostOf(int idx)
    {
        UpgradeInfo info = upgrades[idx];
        int slot = lanternMng.SlotOf(info.weapon);
        if (slot < 0 || slot >= slotCosts.Length)
            return info.Cost;
        return (long)(slotCosts[slot].baseCost * Mathf.Pow(slotCosts[slot].costGrowth, info.lv));
    }

    // 환생 시 현 레벨과 합성 전부 초기화
    public void ResetAll()
    {
        foreach (UpgradeInfo info in upgrades)
        {
            info.lv = 0;
            info.mergedTo = -1;
            info.isFused = false;
        }
        pick = -1;
        ApplyAll();
        RefreshAll();
    }

    // 모든 슬롯 UI 갱신 알림
    void RefreshAll()
    {
        for (int i = 0; i < upgrades.Length; i++)
            Upgraded?.Invoke(i);
    }

    // 각 무기에 슬롯 누적 공격력 보너스 + 합성 상태를 적용하는 메소드
    // 합성된 쪽은 본체의 레벨을 따라가게
    void ApplyAll()
    {
        foreach (UpgradeInfo info in upgrades)
        {
            UpgradeInfo src = info.mergedTo >= 0 ? upgrades[info.mergedTo] : info;
            float mul = src.isFused ? fuseMul : 1f;
            info.weapon.SetAtkBonus(src.lv * info.valuePerLevel * mul);

            LanternWeapon lw = info.weapon as LanternWeapon;
            if (lw != null)
                lw.MergeInto(info.mergedTo >= 0 ? upgrades[info.mergedTo].weapon as LanternWeapon : null);
        }
        lanternMng.Apply();
    }
}
