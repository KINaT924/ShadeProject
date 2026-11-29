using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;


/// <summary>
/// 플레이어가 공격하는 대상인 "묘" 오브젝트 관리 스크립트
/// 묘 오브젝트의 체력, 피격, 연출 등을 담당
/// </summary>


[RequireComponent(typeof(SpriteRenderer))]
public class Grave : MonoBehaviour
{
    private static readonly List<Grave> activeGraves = new List<Grave>();                   // 생성된 묘를 관리할 List
    public static IReadOnlyList<Grave> Active => activeGraves;                              // 읽기전용
    public event Action<Grave> BrokenGrave;                                                 // 파괴되었을 때 호출 알림용

    [Header("묘의 스탯")]
    [SerializeField] float maxHp = 30f;     // 최대 체력
    [SerializeField] int soulReward = 5;    // 묘가 부서짐으로서 플레이어에게 주는 혼의 값

    [Header("연출")]
    [SerializeField] Color hitFlashColor = Color.white;     // 묘가 피격당할 때 컬러
    [SerializeField] float hitFlashTime = 0.1f;             // 피격당했을 때 변화시간

    float curHp;                    // 현재 체력
    SpriteRenderer sr;              // 묘의 컬러를 담을 컴포넌트
    Color originColor;              // 원래의 색을 담을 컴포넌트
    Coroutine flashRoutine;         // 연속 피격 방지용 코루틴 변수

    public bool IsAlive => curHp > 0f && isActiveAndEnabled;      // Hp가 존재하는지, 활성화 상태인지 체크
    public int SoulReward => soulReward;    // 보상량 체크
    public float HpRatio => curHp / maxHp;  // 체력의 비율 체크. UI용
    public Vector3 Center => transform.position + Vector3.up * 0.5f;

    private void Awake()
    {
        // 참조 연결
        sr = GetComponent<SpriteRenderer>();
        originColor = sr.color;
    }

    private void OnEnable()
    {
        // 오브젝트 활성화 시
        curHp = maxHp;                      // 체력을 max로
        activeGraves.Add(this);             // 현 오브젝트를 List에 추가
    }

    private void OnDisable()
    {
        // 오브젝트 비활성화 시
        activeGraves.Remove(this);          // 현 오브젝트를 List에서 제거
    }

    // 스포너가 묘를 생성했을 당시 호출되며
    // 해당 묘가 가지고있는 체력, 보상들을 세팅하기 위한 메소드
    public void Init(float hp, int reward)
    {
        maxHp = hp;
        curHp = hp;
        soulReward = reward;
    }

    // 무기로 묘를 피격 시 호출되는 메소드
    public void TakeDamage(float dmg, bool isCri)
    {
        if (!IsAlive)
            return;

        curHp -= dmg;       // 현재 체력 감소
        PlayHitFlash();

        FxManager.i.Hit(Center, dmg, isCri);
        SoundManager.i.Play(isCri ? eSFX.CRIT : eSFX.HIT);

        // 해당 묘의 체력이 0이되어 파괴되면
        if (curHp <= 0f)
        {
            // 파괴되었을 때의 메소드 실행
            Break();
        }
    }

    // 묘가 파괴되면 호출되는 메소드
    void Break()
    {
        curHp = 0f;
        //Debug.Log($"{name} 파묘 !, 보상 지급 : {soulReward}");        // 보상 확인용
        BrokenGrave?.Invoke(this);          // 호출
        FxManager.i.Break(transform.position, Center);
        SoundManager.i.Play(eSFX.BREAK);
        Destroy(gameObject);                // 오브젝트 삭제
    }

    // 피격 시 호출되는 연출용 메소드
    void PlayHitFlash()
    {
        if (flashRoutine != null)
            StopCoroutine(flashRoutine);

        flashRoutine = StartCoroutine(HitFlashRoutine());       
    }

    // 피격 시 색을 바꾸는 연출을 진행하는 코루틴
    IEnumerator HitFlashRoutine()
    {
        sr.color = hitFlashColor;                       // 피격 시 색상으로 전환
        yield return new WaitForSeconds(hitFlashTime);
        sr.color = originColor;
        flashRoutine = null;
    }
}
