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


    private void LateUpdate()
    {
        if (target == null)
            return;

        Vector3 desired = target.position + (Vector3)offset;
        desired.z = transform.position.z;

        // 카메라가 부드럽게 따라가기 위한 설정
        transform.position = Vector3.SmoothDamp(transform.position, desired, ref velocity, smoothTime);
    }
}
