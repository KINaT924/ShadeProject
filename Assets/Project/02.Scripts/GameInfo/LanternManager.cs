using System;
using UnityEngine;

/// <summary>
/// 랜턴 해금을 관리하는 스크립트
/// 혼을 써서 정해진 순서(도깨비불 - 포이즌 - 달빛)대로 하나씩 열고, 환생하면 다시 잠금
/// 해금된 랜턴과 그 랜턴의 혼 강화 슬롯만 화면에 켜줌
/// </summary>

public class LanternManager : MonoBehaviour
{
    [Serializable] public class LanternInfo
    {
        public LanternWeapon lantern;       // 해금할 랜턴
        public long unlockCost;             // 해금 비용
        public GameObject upgradeSlot;      // 해금되면 보여줄 강화 슬롯
    }

    [Header("레퍼런스")]
    [SerializeField] SoulManager soulMng;       // 혼 소비용 참조
    [SerializeField] GameObject unlockSlot;     // 다음 랜턴 해금 슬롯 ( 다 열면 숨김 )

    [Header("랜턴 목록(해금 순서)")]
    [SerializeField] LanternInfo[] lanterns;    // 도깨비불, 포이즌, 달빛 순서로
    [SerializeField] int unlocked;              // 몇개 해금됫는지 디버깅용
    public event Action Unlocked;               // 해금 상태 변경 알림

    public int UnlockedCount => unlocked;
    public bool IsAllUnlocked => unlocked >= lanterns.Length;
    public long NextCost => IsAllUnlocked ? 0 : lanterns[unlocked].unlockCost;      // 다음 해금 비용

    private void Start()
    {
        Apply();
    }

    // 해금 버튼에서 호출
    public bool TryUnlockNext()
    {
        // 비용 체크
        if (IsAllUnlocked)
            return false;
        if (!soulMng.TrySpend(NextCost))
        {
            SoundManager.i.Play(eSFX.DENIED);
            return false;
        }

        unlocked++;
        Apply();
        SoundManager.i.Play(eSFX.UNLOCK);
        Unlocked?.Invoke();
        return true;
    }

    // 환생할 때 호출, 모든 랜턴 다시 비활성화
    public void ResetAll()
    {
        unlocked = 0;
        Apply();
        Unlocked?.Invoke();
    }

    // 해금된 랜턴과 강화 슬롯만 켜고, 해금 슬롯은 남은 게 있을 때만 켬
    void Apply()
    {
        for (int i = 0; i < lanterns.Length; i++)
        {
            bool on = i < unlocked;
            lanterns[i].lantern.gameObject.SetActive(on);
            if (lanterns[i].upgradeSlot != null)
                lanterns[i].upgradeSlot.SetActive(on);
        }
        unlockSlot.SetActive(!IsAllUnlocked);
    }
}
