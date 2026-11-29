using UnityEngine;

/// <summary>
/// 묘가 부서질 때 드랍효과를 남기고 화면 위 아이콘으로 날라가는 연출용 스크립트
/// 눈으로 보여주는 연출이기에 도착하지않아도 이미 지급된 상태
/// </summary>


public class SoulOrb : MonoBehaviour
{
    [Header("연출")]
    [SerializeField] float speed = 12f;                 // HUD 날라가는 속도
    [SerializeField] float scatter = 0.6f;              // 튀는 드랍 연출 거리
    [SerializeField] float scatterTime = 0.25f;         // 튀는 시간
    RectTransform icon;                                 // 도착 목표
    Vector3 vel;                                        // 방향과 속도
    float timer;                                        // 체크용 시간

    // 이펙트매니저가 생성 직후 호출
    public void Init(RectTransform target)
    {
        // 목표와 방향 계산
        icon = target;
        vel = (Vector3)(Random.insideUnitCircle.normalized * scatter / scatterTime);
    }

    private void Update()
    {
        // 처음엔 사방으로 튀었다가, HUD 아이콘위치로 날라가기 시작
        timer += Time.deltaTime;
        if(timer < scatterTime)
        {
            transform.position += vel * Time.deltaTime;
            return;
        }

        // 화면 좌표를 월드 좌표로 변환시켜 카메라가 움직여도 매 프레임을 다시 계산
        Vector3 des = Camera.main.ScreenToWorldPoint(icon.position);
        des.z = 0f;
        transform.position = Vector3.MoveTowards(transform.position, des, speed * Time.deltaTime);

        if ((transform.position - des).sqrMagnitude < 0.04f)
        {
            SoundManager.i.Play(eSFX.SOUL);
            Destroy(gameObject);
        }
    }
}
