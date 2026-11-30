using System;
using UnityEngine;

/// <summary>
/// 플레이어가 보유한 혼을 관리하는 스크립트
/// 파괴된 묘 알림을 전달받아 보상을 쌓고, 다양한 소모처에 소비할 때 사용
/// </summary>


public class SoulManager : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] GraveSpawner spawner;          // 묘 파괴 알람용 참조

    [Header("혼 관련")]
    [SerializeField] long soul;                     // 보유한 혼
    float rewardMul = 1f;                           // 환생 강화로 늘어나는 보상 배율
    float buffMul = 1f;                             // 스킬 버프로 인한 보상 배율 

    public event Action<long> SoulChanged;          // UI의 혼 수치 변경 알림
    public long Soul => soul;                       // UI 표시용 혼 보유량
    public float RewardMul => rewardMul;            // UI 표시용 혼 보상 배율


    private void OnEnable()
    {
        // 묘가 파괴될 때 보상을 받기위해 연결
        spawner.GraveBroken += HandleGraveBroken;
    }

    private void OnDisable()
    {
        // 연결 해제
        spawner.GraveBroken -= HandleGraveBroken;
    }

    private void Start()
    {
        // 시작 시 현재 혼 보유량을 UI에 전달
        SoulChanged?.Invoke(soul);
    }

    // 묘가 파괴되었을 때 보상을 주기위해 호출
    void HandleGraveBroken(Grave grave)
    {
        // 기본 보상 * 환생 강화 보상 배율
        Add((long)(grave.SoulReward * rewardMul * buffMul));
    }

    // 환생 강화로 추가보상을 받을때 호출하는 메소드
    public void SetRewardBonus(float bonus)
    {
        rewardMul = 1f + bonus;
    }

    // 수확 스킬이 켜지거나 비활성화 될 때 호출
    public void SetBuffMul(float mul)
    {
        buffMul = mul;
    }

    // 혼을 추가하는 메소드
    public void Add(long amount)
    {
        if (amount <= 0)
            return;

        soul += amount;
        SoulChanged?.Invoke(soul);
    }

    // 환생할 때 호출되는 메소드
    public void ResetSoul()
    {
        // 보유 혼을 0으로
        soul = 0;
        SoulChanged?.Invoke(soul);
    }

    // 혼을 소비하는 메소드
    public bool TrySpend(long cost)
    {
        // 보유량 부족시 소비하지않고 fasle반환
        if (cost < 0 || soul < cost)
            return false;

        soul -= cost;
        SoulChanged?.Invoke(soul);
        return true;
    }

    // 저장된 혼 보유량을 세이브
    public void Load(long savedSoul)
    {
        soul = savedSoul;
    }
}
