using System;
using UnityEngine;

/// <summary>
/// 행동력과 스킬 지속을 관리하는 스크립트
/// 행동력은 시간이 지날수록 자동으로 차오르고, 스킬은 사용 시 해당 코스트만큼 행동력 차감
/// </summary>

public enum eSKILL
{
    DASH,           // 질주 : 이동속도 증가
    FRENZY,         // 광분 : 공격속도 증가
    FOCUS,          // 집중 : 치확 증가
    HARVEST         // 수확 : 혼드랍율 증가
}

public class SkillManager : MonoBehaviour
{
    [Serializable] public class SkillInfo
    {
        public eSKILL type;                         // 스킬 종류
        public string title;                        // 스킬 이름
        public float cost = 50f;                    // 행동력 소비량
        public float duration = 10f;                // 지속 시간
        public float value = 1f;                    // 효과량
        [NonSerialized] public float remain;        // 남은 지속시간

        public bool IsActive => remain > 0f;        // 버프가 켜져있는지 체크
    }

    [Header("레퍼런스")]
    [SerializeField] KeeperController keeper;           // 질주 적용 대상
    [SerializeField] SoulManager soulMng;               // 수확 적용 대상
    [SerializeField] WeaponBase[] weapons;              // 광분, 집중 적용 대상

    [Header("행동력 관련")]
    [SerializeField] float maxEnergy = 300f;            // 최대 행동력
    [SerializeField] float regen = 5f;                  // 초당 회복량
    [SerializeField] float energy;                      // 현재 행동력

    [Header("스킬 목록")]
    [SerializeField] SkillInfo[] skills;                // 스킬바 버튼 순서

    public float Energy => energy;
    public float MaxEnergy => maxEnergy;
    public SkillInfo Get(int idx) => skills[idx];

    private void Update()
    {
        // 행동력 회복
        energy = MathF.Min(maxEnergy, energy + regen * Time.deltaTime);

        bool ended = false;
        foreach (SkillInfo s in skills)
        {
            if (!s.IsActive)
                continue;

            // 버프 지속 시간 감소 끝나면 효과 종료
            s.remain -= Time.deltaTime;
            if (s.remain <= 0f)
            {
                s.remain = 0f;
                ended = true;
            }
        }

        if (ended)
            ApplyAll();
    }

    // 스킬 버튼에서 호출
    public bool TryUse(int idx)
    {
        // 이미 켜져있거나 행동력이 부족하면 버프 x
        SkillInfo s = skills[idx];
        if (s.IsActive || energy < s.cost)
            return false;

        energy -= s.cost;
        s.remain = s.duration;
        ApplyAll();
        SoundManager.i.Play(eSFX.SKILL);
        return true;
    }

    // 켜져있는 같은 종류 스킬의 효과량
    float Value0f(eSKILL type)
    {
        foreach (SkillInfo s in skills)
        {
            if (s.type == type && s.IsActive)
                return s.value;
        }
        return 0f;
    }

    // 현재 켜진 버프를 각 대상에게 전달
    void ApplyAll()
    {
        keeper.SetSpeedMul(1f + Value0f(eSKILL.DASH));

        foreach (WeaponBase w in weapons)
            w.SetBuff(Value0f(eSKILL.FRENZY), Value0f(eSKILL.FOCUS));

        soulMng.SetBuffMul(1f + Value0f(eSKILL.HARVEST));
    }
}
