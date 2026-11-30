using System;
using UnityEngine;

/// <summary>
/// 환생을 관리하는 스크립트
/// 환생 재화 보관과 소비, 환생 조건과 실행을 확인하는 담당
/// </summary>

public class RebirthManager : MonoBehaviour
{
    [Header("레퍼런스")]
    [SerializeField] StageManager stageMng;             // 지역 확인 + 환생시 초기화해야할 지역에 대한 참조
    [SerializeField] SoulManager soulMng;               // 혼 초기화용 참조
    [SerializeField] UpgradeManager upgradeMng;         // 혼을 사용하는 강화 수단에 대한 초기화 참조
    [SerializeField] LanternManager lanternMng;         // 환생시 랜턴 잠금용 참조

    [Header("환생 설정")]
    [SerializeField] int needRegin = 2;                 // 해당 지역에 도달 시 환생 가능
    [SerializeField] long coinPerRegion = 10;           // 조건 지역부터 더 진행할 시 늘어나는 지급량

    [Header("환생 정보")]
    [SerializeField] long coin;                         // 보유 환생 재화
    [SerializeField] int rebirthCount;                  // 누적 환생 횟수
    public event Action<long> CoinChanged;              // UI의 환생 재화 변경 알림
    public event Action Reborn;                         // 환생 완료 알람

    public long Coin => coin;
    public int NeedRegion => needRegin;
    public bool CanRebirth => stageMng.RigionNum >= needRegin;                  // 환생 가능 조건 체크
    public long RewardPreview => CanRebirth ? (stageMng.RigionNum - needRegin + 1) * coinPerRegion : 0;     // 환생 시 받을 재화
    public int RebirthCount => rebirthCount;        // UI 표시용 누적 환생 횟수 

    private void Start()
    {
        // 시작 시 보유량을 UI에 전달
        CoinChanged?.Invoke(coin);
    }

    // 환생 버튼에서 호출되는 메소드
    // 환생 재화부터 지급 후 초기화 진행
    public void DoRebirth()
    {
        if (!CanRebirth)
            return;

        coin += RewardPreview;          // 스테이지 초기화 직전에 먼저 재화부터 지급 
        rebirthCount++;

        SoundManager.i.Play(eSFX.REBIRTH);

        // 혼재화 소모 강화 전부 초기화 + 지역
        soulMng.ResetSoul();
        upgradeMng.ResetAll();
        lanternMng.ResetAll();
        stageMng.ResetStage();

        CoinChanged?.Invoke(coin);
        Reborn?.Invoke();
    }

    // 환생 재화를 소비하는 메소드
    public bool TrySpend(long cost)
    {
        if (cost < 0 || coin < cost)
            return false;

        coin -= cost;
        CoinChanged?.Invoke(coin);
        return true;
    }

    // 환생 재화와 환생횟수를 저장
    public void Load(long savedCoin, int savedCount)
    {
        coin = savedCoin;
        rebirthCount = savedCount;
    }
}
