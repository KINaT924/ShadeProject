using UnityEngine;

/// <summary>
/// 플레이어인 묘지기를 메인으로 메인카메라가 따라가는 스크립트
/// </summary>


public class CameraFollow : MonoBehaviour
{
    [Header("카메라 설정")]
    [SerializeField] Transform target;                              // 따라갈 대상 (묘지기)
    [SerializeField] Vector2 offset = new Vector2(0f, -2f);         // 카메라 위치 보정값
    [SerializeField] float smoothTime = 0.15f;                      // 카메라가 따라가는데 걸리는 시간
    Vector3 velocity;       // 현재 속도 값
    Vector3 followPos;      // 흔들림 없이 따라가는 위치
    float shakePower;       // 흔들림 세기
    float shakeTimer;       // 남은 흔들림 시간

    private void Awake()
    {
        followPos = transform.position;
    }


    private void LateUpdate()
    {
        if (target == null)
            return;

        Vector3 desired = target.position + (Vector3)offset;
        desired.z = transform.position.z;

        // 카메라가 부드럽게 따라가기 위한 설정
        transform.position = Vector3.SmoothDamp(followPos, desired, ref velocity, smoothTime);

        Vector3 shake = Vector3.zero;
        if(shakeTimer > 0f)
        {
            shakeTimer -= Time.deltaTime;
            shake = (Vector3)(Random.insideUnitCircle * shakePower);
        }
        transform.position = followPos + shake;
    }

    // 치명타, 파괴 때 이펙트매니저가 호출하는 화면 흔들림
    public void Shake(float power, float time)
    {
        shakePower = power;
        shakeTimer = time;
    }
}
