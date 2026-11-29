using UnityEngine;

/// <summary>
/// 도깨비불의 유도 공격 수단을 관리하는 스크립트
/// </summary>

public class WispShot : MonoBehaviour
{
    [Header("도깨비불 관련")]
    [SerializeField] float speed = 7f;              // 날아가는속도
    [SerializeField] float turnSpeed = 360f;        // 초당 꺽이는 속도
    [SerializeField] float turnAccel = 1440f;       // 목표 주위만 빙빙도는거 방지
    [SerializeField] float life = 3f;               // 최대 비행시간
    Grave target;                                   // 목표
    float dmg;                                      // 주는 데미지
    bool isCri;                                     // 치명타 여부
    Vector2 dir;                                    // 방향


    public void Update()
    {
        life -= Time.deltaTime;
        if (life <= 0f || target == null || !target.IsAlive)
        {
            Destroy(gameObject);
            return;
        }

        Vector2 to = target.Center - transform.position;
        if (to.sqrMagnitude < 0.06f)
        {
            target.TakeDamage(dmg, isCri);
            Destroy(gameObject);
            return;
        }

        turnSpeed += turnAccel * Time.deltaTime;
        dir = Vector3.RotateTowards(dir, to.normalized, turnSpeed * Mathf.Deg2Rad * Time.deltaTime, 0f);
        transform.position += (Vector3)(dir * speed * Time.deltaTime);
        transform.rotation = Quaternion.Euler(0f,0f,Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg);
    }

    // 랜턴이 생성 직후 호출
    public void Init(Grave t, float d, bool c, Vector2 startDir)
    {
        // 데미지, 목표와 방향 설정
        target = t;
        dmg = d;
        isCri = c;
        dir = startDir.normalized;
    }
}
