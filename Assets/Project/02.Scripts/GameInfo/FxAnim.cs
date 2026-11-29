using UnityEngine;

/// <summary>
/// 스프라이트 프레임을 순서대로 바꿔주어 정렬시켜주는 간단한 애니메이션 관리 스크립트
/// 이펙트 종류는 한번 재생하고 끝나고 스스로를 삭제시키고 loop체크 시 계속 반복(발사체, 장판, 랜덤)
/// </summary>


[RequireComponent (typeof(SpriteRenderer))]
public class FxAnim : MonoBehaviour
{
    [SerializeField] Sprite[] frames;           // 재생할 프레임
    [SerializeField] float fps = 14f;           // 초당 프레임 수
    [SerializeField] bool loop;                 // 체크할시 무한반복, 끄면 한번 재생 후 삭제
    SpriteRenderer sr;                          // 그림을 바꿀 렌더러
    float timer;                                // 재생 시간


    private void Awake()
    {
        sr = GetComponent<SpriteRenderer>();
    }

    // 매 프레임 시간에 맞는 그림으로 교체
    private void Update()
    {
        timer += Time.deltaTime;
        int f = (int)(timer * fps);

        if(!loop && f >= frames.Length)
        {
            Destroy(gameObject);
            return;
        }

        sr.sprite = frames[f % frames.Length];
    }
}
