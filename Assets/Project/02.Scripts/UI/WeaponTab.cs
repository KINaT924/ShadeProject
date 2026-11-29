using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 무기 탭 패널용 관리 스크립트
/// 위쪽 무기 아이콘을 누르면 그 무기의 고유 강화 2칸을 아래에 보여줌
/// 아직 해금 안 된 랜턴은 자물쇠 표시 (강화는 미리 해둘 수 있음)
/// </summary>

public class WeaponTab : MonoBehaviour
{
    [Header("무기 (아이콘 순서)")]
    [SerializeField] WeaponBase[] weapons;          // 삽, 도깨비불, 포이즌, 달빛
    [SerializeField] Button[] iconBtns;             // 무기 아이콘 버튼
    [SerializeField] GameObject[] lockIcons;        // 해금 전이면 켤 자물쇠 (삽 칸은 비워둠)
    [SerializeField] string[] weaponNames = { "삽", "도깨비불", "포이즌 장판", "달빛 레이저" };

    [Header("UI 관련")]
    [SerializeField] TMP_Text weaponNameText;       // 고른 무기 이름
    [SerializeField] UniqueSlot[] slots;            // 고유 강화 2칸
    int cur;                                        // 현재 고른 무기 번호

    private void Start()
    {
        // 아이콘마다 자기 번호의 무기를 고르도록 연결
        for (int i = 0; i < iconBtns.Length; i++)
        {
            int idx = i;
            iconBtns[i].onClick.AddListener(() => Select(idx));
        }
    }

    private void OnEnable()
    {
        // 탭을 열 때마다 자물쇠 상태와 고른 무기 갱신
        for (int i = 0; i < weapons.Length; i++)
        {
            if (lockIcons[i] != null)
                lockIcons[i].SetActive(!weapons[i].gameObject.activeSelf);
        }
        Select(cur);
    }

    // 무기를 고르면 이름과 고유 강화 2칸을 그 무기 것으로 바꿈 (목록은 무기마다 2칸씩)
    void Select(int idx)
    {
        cur = idx;
        weaponNameText.text = weaponNames[idx];
        for (int s = 0; s < slots.Length; s++)
            slots[s].Bind(idx * 2 + s);
    }
}