using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// 독 장판무기 생성 관련 스크립트
/// 정해진 시간동안 일정 간격으로 묘에게 데미지
/// </summary>

public class PoisonPool : MonoBehaviour
{
    [Header("장판 관련")]
    [SerializeField] SpriteRenderer sr;                         // 장판 그림
    [SerializeField] float fadeTime = 0.3f;                     // 사라지는 시간
    float dmg;                                                  // 틱당 데미지
    bool isCri;                                                 // 치명타 여부
    float duration;                                             // 지속 시간
    float tick;                                                 // 데미지 간격
    float radius;                                               // 범위 반지름
    float timer;                                                // 지난 시간
    float tickTimer;                                            // 다음 데미지까지 시간
    static readonly List<Grave> hits = new List<Grave>();       // 이번에 맞는 묘의 목록

    // 무기 생성이후 해당 무기의 정보
    public void Init(float d, bool c, float dur, float tk, float r)
    {
        dmg = d;
        isCri = c;
        duration = dur;
        tick = tk;
        radius = r;
        transform.localScale = Vector3.one * r;
    }

    // 간격마다 범위 안 묘에게 데미지
    private void Update()
    {
        timer += Time.deltaTime;
        tickTimer -= Time.deltaTime;

        if(tickTimer <= 0f)
        {
            tickTimer = tick;
            hits.Clear();
            foreach(Grave g in Grave.Active)
            {
                if(g.IsAlive && Vector2.Distance(g.transform.position, transform.position) <= radius)
                    hits.Add(g);
            }
            foreach (Grave g in hits)
                g.TakeDamage(dmg, isCri);
        }

        // 지속시간이 끝나질수록 투명해지고 끝나면 장판삭제
        float left = duration - timer;
        if(left < fadeTime)
        {
            Color c = sr.color;
            c.a = Mathf.Max(0f, left / fadeTime);
            sr.color = c;
        }

        if (timer >= duration)
            Destroy(gameObject);
    }
}
