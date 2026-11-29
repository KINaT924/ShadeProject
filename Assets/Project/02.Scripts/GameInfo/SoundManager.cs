using UnityEngine;


/// <summary>
/// 게임의 모든 소리를 관리하는 스크립트
/// 지역이 바뀌면 BGM 변경을, 타격음 및 스킬 사운드 같은 효과음을 담당
/// </summary>

// 해당 효과음의 종류
public enum eSFX
{
    HIT,
    CRIT,
    BREAK,
    SOUL,
    UPGRADE,
    DENIED,
    CLICK,
    CLEAR,
    REBIRTH,
    SKILL,
    UNLOCK,
    WISP,
    POISON,
    MOON
}

public class SoundManager : MonoBehaviour
{
    public static SoundManager i;                       // 어디서든 이 매니저를 호출할 수 있게

    [Header("레퍼런스")]
    [SerializeField] StageManager stageMng;             // 지역 변경 알림용 참조
    [SerializeField] AudioSource bgmSrc;                // BGM 재생기
    [SerializeField] AudioSource sfxSrc;                // 효과음 재생기

    [Header("사운드 관련")]
    [SerializeField] AudioClip[] bgms;                  // BGM 순서를 담당할 지역 순서
    [SerializeField] AudioClip[] sfxs;                  // SFX 순서 효과음
    [SerializeField] float sfxGap = 0.05f;              // 같은 효과음과의 최소 거리간격
    float[] lastTime;                                   // 효과음 별 마지막 재생 시간

    private void Awake()
    {
        i = this;
        lastTime = new float[sfxs.Length];
    }

    private void OnEnable()
    {
        // 스테이지가 바뀔 때마다 BGM 확인
        stageMng.StageChanged += HandleStageChanged;
    }

    private void OnDisable()
    {
        // 연결 해제
        stageMng.StageChanged -= HandleStageChanged;
    }

    // 스테이지가 바뀌면 호출
    void HandleStageChanged(string stageName)
    {
        // 지역 종류가 바뀌면 BMG교체
        AudioClip clip = bgms[stageMng.Mapidx];
        if (bgmSrc.clip == clip)
            return;

        bgmSrc.clip = clip;
        bgmSrc.Play();
    }

    // 효과음을 재생시키는 메소드
    public void Play(eSFX type)
    {
        // 같은 소리가 너무 빨리 겹칠시 무시
        int i = (int)type;
        if (Time.unscaledTime - lastTime[i] < sfxGap)
            return;

        lastTime[i] = Time.unscaledTime;
        sfxSrc.PlayOneShot(sfxs[i]);
    }
}
