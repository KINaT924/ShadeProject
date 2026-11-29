using UnityEngine;

/// <summary>
/// 플레이어 주체가 되는 묘지기 스크립트
/// 묘지기의 이동, 전투 방식자체는 자동. 스킬 발동은 버튼 형식
/// </summary>

public class KeeperController : MonoBehaviour
{
    enum eSTATE
    {
        IDLE,               // 주변에 묘가 없어 대기 상태
        MOVING,             // 타겟 묘로 이동 중
        ATTACKING,          // 타겟 묘 공격 중
    }

    [Header("이동관련")]
    [SerializeField] float moveSpeed = 2.5f;
    [SerializeField] float reTargetInterval = 0.25f;        // 가까운 묘를 탐색하는 주기
    [SerializeField] eSTATE state = eSTATE.IDLE;            // 현재 묘지기 상태
    float reTargetTimer;                                    // 재탐색 쿨타임
    float speedMul = 1f;                                    // 스킬 버프로 인한 이동 속도 배율

    [Header("무기관련")]
    [SerializeField] WeaponBase shovel;                     // 기본 무기 - 삽
                                                            
    [Header("레퍼런스")]
    [SerializeField] SpriteRenderer bodySr;                 // 묘지기 외형
    [SerializeField] Animator anim;                         // 묘지기 애니메이터
    [SerializeField] string moveBool = "isMoving";          // 애니메이터에 설정된 이동 Bool 이름


    [Header("묘 관련")]
    Grave curTarget;                                        // 노리는 묘


    private void Awake()
    {

        if(shovel == null)
        {
            // 기본 무기가 연결이 되어있지않다면 삽으로 고정
            shovel = GetComponent<ShovelWeapon>();
        }
    }


    private void Update()
    {
        UpdateTarget();

        // 묘지기가 움직이지 않는 상태로 변경하는 이유
        if(curTarget == null || shovel == null)
        {
            state = eSTATE.IDLE;
            return;
        }

        float dis = Vector2.Distance(transform.position, curTarget.transform.position);

        // 멈춰서 공격하는 거리를 사거리보다 조금 짧게. 이미 공격중이라면 사거리 끝까지는 그대로 공격
        float stopDis = state == eSTATE.ATTACKING ? shovel.Range : shovel.Range * 0.85f;
        if(dis > stopDis)
        {
            state = eSTATE.MOVING;
            MoveTowards(curTarget.transform.position);
        }
        else
        {
            state = eSTATE.ATTACKING;

            // 제자리 공격 중에도 묘쪽을 향해 바라보게
            if (bodySr != null)
                bodySr.flipX = curTarget.transform.position.x < transform.position.x;
        }

        // 묘지기는 삽으로 공격
        shovel.TryAttack(curTarget);
    }


    // Update에서 상태가 정해졌다면 호출
    // 매 프레임 이동 상태를 애니메이터에 전달
    private void LateUpdate()
    {
        if (anim != null)
            anim.SetBool(moveBool, state == eSTATE.MOVING);
    }

    // 목표를 정할때 호출
    // 목표가 없거나 목표를 파괴했을 때 새로운 목표를 찾기위한 메소드
    void UpdateTarget()
    {
        reTargetTimer -= Time.deltaTime;

        bool newTarget = curTarget == null || !curTarget.IsAlive;          
        bool timeToRecheck = state == eSTATE.MOVING && reTargetTimer <= 0f;

        if(newTarget || timeToRecheck)
        {
            curTarget = FindNearestGrave();
            reTargetTimer = reTargetInterval;
        }
    }


    // 활성화 된 묘중에서 가장 가까운 묘를 탐색
    Grave FindNearestGrave()
    {
        Grave nearest = null;
        float nearestSqr = float.MaxValue;
        Vector2 pos = transform.position;

        // 가까운 묘의 좌표값을 찾기위함
        foreach(Grave grave in Grave.Active)
        {
            if (!grave.IsAlive)
                continue;

            float sqr = ((Vector2)grave.transform.position - pos).sqrMagnitude;
            if(sqr < nearestSqr)
            {
                nearestSqr = sqr;
                nearest = grave;
            }
        }

        return nearest;
    }


    // 목표 위치로 이동할 때 호출
    void MoveTowards(Vector2 des)
    {
        // 현재 위치와 목표 위치로 이동할 때 속도값 기입하여 해당 프레임동안 이동
        Vector2 curPos = transform.position;
        Vector2 nextPos = Vector2.MoveTowards(curPos, des, moveSpeed * speedMul * Time.deltaTime);
        transform.position = nextPos;

        float dirX = des.x - curPos.x;
        if(bodySr != null && Mathf.Abs(dirX) > 0.01f)
        {
            // 묘지기 외형을 이동하는 외형 자세로 변경
            bodySr.flipX = dirX < 0f;
        }
    }

    public void SetSpeedMul(float mul)
    {
        speedMul = mul;
    }
}
