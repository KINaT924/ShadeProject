using System;
using UnityEngine;

/// <summary>
/// 게임 진행을 저장하고 불러오는 스크립트
/// 시작할 때 각 매니저에 저장값을 넣고 종료할때 저장
/// 자리를 비운 오프라인 보상도 다룸
/// </summary>

public class SaveManager : MonoBehaviour
{
    // 저장 파일에 들어가는 값 묶음
    [Serializable]
    public class SaveData
    {
        public long soul;                // 보유 혼
        public long coin;                // 보유 환생 재화
        public int rebirthCount;         // 누적 환생 횟수
        public int regionIdx;            // 현재 지역
        public int stageIdx;             // 현재 스테이지
        public int unlocked;             // 해금한 랜턴 비트
        public int[] mgTo;               // 합성되어 따라가는 슬롯 번호 (-1 = 단독)
        public bool[] fused;             // 합성 본체 여부
        public int[] order;              // 랜턴 해금 순서
        public int[] upLv;               // 혼 강화 레벨들
        public int[] rbLv;               // 환생 강화 레벨들
        public int[] uqLv;               // 고유 강화 레벨들
        public long lastTicks;           // 마지막 저장 시각 (UTC Ticks, 0이면 오프라인 보상 없음)
        public float soulPerSec;          // 플레이 중 평균 혼 획득량 (초당)
    }

    const string KEY = "save";              // PlayerPrefs 키

    [Header("레퍼런스")]
    [SerializeField] SoulManager soulMng;                   // 혼
    [SerializeField] RebirthManager rebirthMng;             // 환생 재화, 횟수
    [SerializeField] StageManager stageMng;                 // 진행 위치
    [SerializeField] UpgradeManager upgradeMng;             // 혼 강화
    [SerializeField] RebirthUpgradeManager rebirthUpMng;    // 환생 강화
    [SerializeField] WeaponUniqueManager uniqueMng;         // 고유 강화
    [SerializeField] LanternManager lanternMng;             // 랜턴 해금
    [SerializeField] OfflinePopup offlinePopup;             // 오프라인 보상 팝업

    [Header("오프라인 보상")]
    [SerializeField] float maxOfflineHours = 8f;            // 최대 인정 시간
    [SerializeField] float offlineRate = 0.5f;              // 접속 중 대비 효율
    [SerializeField] float minOfflineSec = 60f;             // 이보다 짧으면 보상 없음
    [SerializeField] float minPlaySec = 60f;                // 이만큼 플레이해야 초당 획득량 갱신

    SaveData data;                      // 불러온 데이터
    long lastSoul;                      // 획득량 측정용 직전 혼
    double earned;                      // 이번 접속에서 번 혼
    float playTime;                     // 이번 접속 플레이 시간

    private void Awake()
    {
        // 다른 매니저들의 Start보다 먼저 저장값을 넣어둠
        Load();
    }

    private void OnEnable()
    {
        // 혼 증가량을 재서 초당 획득량 계산
        soulMng.SoulChanged += HandleSoulChanged;
    }

    private void OnDisable()
    {
        // 연결 해제
        soulMng.SoulChanged -= HandleSoulChanged;
    }

    private void Start()
    {
        // 앱을 새로 켰을 때 오프라인 보상
        GiveOffline();
    }

    private void Update()
    {
        // 접속 중인 시간만 계산
        playTime += Time.unscaledDeltaTime;
    }

    private void OnApplicationPause(bool pause)
    {
        // 백그라운드로 가면 저장, 돌아오면 오프라인 보상
        if (pause)
            Save();
        else
            GiveOffline();
    }

    private void OnApplicationQuit()
    {
        // 종료할 때 저장
        Save();
    }

    // 혼이 늘어난 만큼만 획득량에 더하도록 설정
    void HandleSoulChanged(long soul)
    {
        if (soul > lastSoul)
            earned += soul - lastSoul;
        lastSoul = soul;
    }

    // 저장된 값이 있으면 각 매니저에 넣음
    void Load()
    {
        string json = PlayerPrefs.GetString(KEY, "");
        if (string.IsNullOrEmpty(json))
            return;

        data = JsonUtility.FromJson<SaveData>(json);
        soulMng.Load(data.soul);
        rebirthMng.Load(data.coin, data.rebirthCount);
        stageMng.Load(data.regionIdx, data.stageIdx);
        lanternMng.Load(data.unlocked, data.order);

        // 강화 개수가 바뀌었어도 겹치는 칸까지만 넣음
        for (int i = 0; i < Mathf.Min(upgradeMng.Count, data.upLv.Length); i++)
        {
            upgradeMng.Get(i).lv = data.upLv[i];
            if (data.mgTo != null && i < data.mgTo.Length)
                upgradeMng.LoadMerge(i, data.mgTo[i], data.fused[i]);
        }
        for (int i = 0; i < Mathf.Min(rebirthUpMng.Count, data.rbLv.Length); i++)
            rebirthUpMng.Get(i).lv = data.rbLv[i];
        for (int i = 0; i < Mathf.Min(uniqueMng.Count, data.uqLv.Length); i++)
            uniqueMng.Get(i).lv = data.uqLv[i];
        lastSoul = data.soul;
    }

    // 지금 상태를 저장
    void Save()
    {
        SaveData d = new SaveData();
        d.soul = soulMng.Soul;
        d.coin = rebirthMng.Coin;
        d.rebirthCount = rebirthMng.RebirthCount;
        d.regionIdx = stageMng.RegionIdx;
        d.stageIdx = stageMng.StageIdx;
        d.unlocked = lanternMng.Mask;
        d.order = lanternMng.Order;

        d.upLv = new int[upgradeMng.Count];
        d.mgTo = new int[upgradeMng.Count];
        d.fused = new bool[upgradeMng.Count];
        for (int i = 0; i < d.upLv.Length; i++)
        {
            d.upLv[i] = upgradeMng.Get(i).lv;
            d.mgTo[i] = upgradeMng.Get(i).mergedTo;
            d.fused[i] = upgradeMng.Get(i).isFused;
        }
        d.rbLv = new int[rebirthUpMng.Count];
        for (int i = 0; i < d.rbLv.Length; i++)
            d.rbLv[i] = rebirthUpMng.Get(i).lv;
        d.uqLv = new int[uniqueMng.Count];
        for (int i = 0; i < d.uqLv.Length; i++)
            d.uqLv[i] = uniqueMng.Get(i).lv;

        // 충분히 플레이했으면 이번 접속 기준으로 초당 획득량 갱신, 아니면 이전 값 유지
        float prevRate = data != null ? data.soulPerSec : 0f;
        d.soulPerSec = playTime >= minPlaySec ? (float)(earned / playTime) : prevRate;
        d.lastTicks = DateTime.UtcNow.Ticks;

        PlayerPrefs.SetString(KEY, JsonUtility.ToJson(d));
        PlayerPrefs.Save();
        data = d;
    }

    // 마지막 저장 이후 지난 시간만큼 혼 지급 + 팝업
    // 한 번 주면 lastTicks를 0으로 해서 중복 지급 방지
    void GiveOffline()
    {
        if (data == null || data.lastTicks == 0)
            return;

        double sec = (DateTime.UtcNow.Ticks - data.lastTicks) / (double)TimeSpan.TicksPerSecond;
        data.lastTicks = 0;
        if (sec < minOfflineSec)
            return;

        sec = Math.Min(sec, maxOfflineHours * 3600.0);
        long reward = (long)(data.soulPerSec * sec * offlineRate);
        if (reward <= 0)
            return;

        soulMng.Add(reward);
        lastSoul = soulMng.Soul;        // 오프라인 보상은 획득량 측정에서 뺌
        offlinePopup.Show(reward, sec);
    }

    // 테스트용
    [ContextMenu("저장 데이터 삭제")]
    void DeleteSave()
    {
        PlayerPrefs.DeleteKey(KEY);
        Debug.Log("Save, 저장 데이터 삭제");
    }
}
