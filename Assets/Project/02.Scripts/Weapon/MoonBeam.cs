using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// 달빛 레이저 생성 관련 스크립트
/// 직선위에 모든 묘에게 데미지
/// </summary>


public class MoonBeam : MonoBehaviour
{
    [Header("달빛 레이저 관련")]
    [SerializeField] SpriteRenderer beamSr;                     // 레이저 몸통
    [SerializeField] float life = 0.6f;                         // 연출 시간
    [SerializeField] float graveHalf = 0.4f;                    // 묘의 반 폭
    float length;                                               // 레이저의 길이
    float width;                                                // 레이저의 굵기
    float timer;                                                // 체크용 시간
    static readonly List<Grave> hits = new List<Grave>();

    // 레이저에 대한 정보
    public void Init(Vector2 dir, float len, float wid, float dmg, bool isCri)
    {
        length = len;
        width = wid;
        Vector2 start = transform.position;

        hits.Clear();
        foreach(Grave g in Grave.Active)
        {
            if (!g.IsAlive)
                continue;

            Vector2 to = (Vector2)g.Center - start;
            float along = Vector2.Dot(to, dir);                     // 레이저의 방향을 구해 얼마나 앞에 있는지 체크
            float side = Mathf.Abs(to.x * dir.y - to.y * dir.x);    // 레이저에서 옆으로 떨어진 거리
            if(along >= 0f && along <= len && side <= wid * 0.5f + graveHalf)
                hits.Add(g);
        }
        foreach (Grave g in hits)
            g.TakeDamage(dmg, isCri);

        UpdateLook(0f);
    }

    private void Update()
    {
        // 시간에 따라 굵기와 길이가 바뀌고 끝나면 삭제
        timer += Time.deltaTime;
        float k = timer / life;
        if (k >= 1f)
        {
            Destroy(gameObject);
            return;
        }
        UpdateLook(k);
    }

    void UpdateLook(float k)
    {
        // 앞의 30%는 원형을 유지하고 뒤로 갈수록 얇아짐
        beamSr.size = new Vector2(length * Mathf.Clamp01(k / 0.3f), 0.5f);                  // 스프라이트의 높이
        beamSr.transform.localScale = new Vector3(1f, width / 0.5f * (1f - k * k), 1f);
    }
}
