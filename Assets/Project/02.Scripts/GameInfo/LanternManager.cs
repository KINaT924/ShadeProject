using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// 랜턴 해금을 관리하는 스크립트
/// 기본 1칸 + 환생 강화(무기 슬롯 증가)만큼 열 수 있고, 후보 2개중 1개를 뽑아서 해금 .
/// 해금된 랜턴과 그 랜턴의 혼 강화 슬롯만 화면에 켜줌
/// </summary>

public class LanternManager : MonoBehaviour
{
    [Serializable] public class LanternInfo
    {
        public LanternWeapon lantern;       // 해금할 랜턴
        public long unlockCost;             // 해금 비용 (혼)
        public GameObject upgradeSlot;      // 해금되면 보여줄 강화 슬롯
    }

    [Header("레퍼런스")]
    [SerializeField] SoulManager soulMng;       // 혼 소비용 참조
    [SerializeField] GameObject unlockSlot;     // 다음 랜턴 해금 슬롯 ( 다 열면 숨김 )

    [Header("랜턴 목록(해금 순서)")]
    [SerializeField] LanternInfo[] lanterns;    // 도깨비불, 포이즌, 달빛 순서로
    [SerializeField] int ownedMask;             // 해금됫는지 디버깅용
    [SerializeField] int allowed;               // 환생 강화로 열 수 있는 칸 수 디버깅용
    public event Action Unlocked;               // 해금 상태 변경 알림


    List<int> order = new List<int>();          // 해금한 순서대로 랜턴 번호 (강화 비용 칸 결정용)
    public int[] Order => order.ToArray();      // 저장용
    public int Mask => ownedMask;                                                   // 저장용
    public bool IsOwned(int i) => (ownedMask & (1 << i)) != 0;                      // i번 랜턴 해금 여부
    public bool IsAllUnlocked => UnlockedCount >= lanterns.Length;
    public bool CanUnlock => UnlockedCount < allowed;                               // 남은 칸이 있는지
    public long NextCost => IsAllUnlocked ? 0 : lanterns[UnlockedCount].unlockCost;  // 다음 해금 비용
    public int UnlockedCount                    // 해금한 랜턴 수
    {
        get
        {
            int n = 0;
            for (int i = 0; i < lanterns.Length; i++)
                if (IsOwned(i))
                    n++;
            return n;
        }
    }

    private void Start()
    {
        Apply();
    }

    // 환생 강화 무기 슬롯 증가 레벨이 정해질 때 호출
    public void SetAllowed(int count)
    {
        allowed = Mathf.Clamp(1 + count, 1, lanterns.Length);
        Unlocked?.Invoke();
    }

    // 아직 안 연 랜턴 중 최대 2개를 무작위로 뽑아 후보로 돌려줌
    public int[] RollCandidates()
    {
        List<int> pool = new List<int>();
        for (int i = 0; i < lanterns.Length; i++)
            if (!IsOwned(i))
                pool.Add(i);
        while (pool.Count > 2)
            pool.RemoveAt(UnityEngine.Random.Range(0, pool.Count));
        return pool.ToArray();
    }

    // 이 무기가 몇 번째로 해금됐는지 (0부터, 랜턴이 아니거나 순서 정보가 없으면 -1)
    public int SlotOf(WeaponBase w)
    {
        for (int i = 0; i < lanterns.Length; i++)
            if (lanterns[i].lantern == w)
                return order.IndexOf(i);
        return -1;
    }

    // 후보 중 고른 랜턴을 혼으로 해금
    public bool TryUnlock(int i)
    {
        if (!CanUnlock || IsOwned(i))
            return false;
        if (!soulMng.TrySpend(NextCost))
        {
            SoundManager.i.Play(eSFX.DENIED);
            return false;
        }

        ownedMask |= 1 << i;
        order.Add(i);
        Apply();
        SoundManager.i.Play(eSFX.UNLOCK);
        Unlocked?.Invoke();
        return true;
    }

    // 환생할 때 호출, 모든 랜턴 다시 비활성화
    public void ResetAll()
    {
        ownedMask = 0;
        order.Clear();
        Apply();
        Unlocked?.Invoke();
    }

    // 해금된 랜턴을 켜고, 강화 슬롯은 해금됐고 합성으로 숨지 않은 것만 켬
    public void Apply()
    {
        for (int i = 0; i < lanterns.Length; i++)
        {
            bool on = IsOwned(i);
            lanterns[i].lantern.gameObject.SetActive(on);
            if (lanterns[i].upgradeSlot != null)
                lanterns[i].upgradeSlot.SetActive(on && !lanterns[i].lantern.IsMerged);
        }
        unlockSlot.SetActive(!IsAllUnlocked);
    }

    // 저장된 해금 비트와 해금 순서를 넣을 때 호출
    public void Load(int savedMask, int[] savedOrder)
    {
        ownedMask = savedMask;
        order = savedOrder != null ? new List<int>(savedOrder) : new List<int>();
    }
}
