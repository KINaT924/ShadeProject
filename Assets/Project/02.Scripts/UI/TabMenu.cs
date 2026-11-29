using UnityEngine;

/// <summary>
/// 하단의 버튼들을 눌러 패널을 열고닫는걸 관리하는 스크립트
/// </summary>

public class TabMenu : MonoBehaviour
{
    [SerializeField] GameObject[] panels;       // 하단의 버튼들을 순서대로 담기위한 참조


    // 탭 버튼의 Onclick을 통해 연결시킬 메소드
    public void Open(int idx)
    {
        SoundManager.i.Play(eSFX.CLICK);
        bool wasOpen = panels[idx].activeSelf;

        for (int i = 0; i < panels.Length; i++)
            panels[i].SetActive(false);

        panels[idx].SetActive(!wasOpen);
    }
}
