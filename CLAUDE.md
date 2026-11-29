# CLAUDE.md: 망령모으지기 작업 규칙

새 작업 공간에서 시작하면 **먼저 `HANDOFF.md`를 읽어요.** 설계 결정, 구현 현황, 다음 할 일, 설계 의도가 모두 거기에 있어요.

## 사용자와 일하는 방식
- 답변은 **한국어**로 해요.
- **사용자가 직접 실행해요.**
  - Claude는 해야 할 일을 단계별로 알려주고 코드를 제공해요.
  - 코드에는 클래스와 함수의 기능과 역할을 한국어 주석으로 자세히 달아요.
  - Unity 에디터 작업(인스펙터 연결, 씬 배치)은 사용자가 해요.
  - 커밋도 사용자가 직접 해요. Claude는 커밋 제목과 내용만 정리해 줘요.
  - 예외: 사용자가 명시적으로 부탁한 것은 Claude가 직접 해요. 예를 들면 아트와 사운드 생성, 폰트, 씬 YAML 수정이에요.
- **과제용 모작이에요.** 출시, 광고, 결제는 제안하지 않아요.
  - 최종 결과물은 APK와 과제 소개서 PDF예요.
  - 할 일의 우선순위는 코어 루프와 설계 의도를 보여주는 데 도움이 되는 순서로 정해요.
- **최소한의 변경으로 해결해요.** 요청하지 않은 기능은 만들지 않아요.
  - 답변 끝에 확인하지 못한 것과 위험한 점을 한두 줄로 적어요.

## 코드 스타일 (사용자 스타일을 따라요)
- 필드와 직접 만든 메서드에는 `private`을 쓰지 않아요.
  - 예: `[SerializeField] float atk;`, `void Recalc()`
  - Unity 콜백은 `private void Awake()`처럼 써요.
- 이름은 짧은 약어를 써요. 예: curHp, sr, anim, dmg, isCri, cri, atk, upMng, rebirthMng, idx
- enum은 `e`로 시작하고 값은 대문자예요. 예: `enum eSTATE { IDLE, MOVING, ATTACKING }`, `eREBIRTH`
- 이벤트 이름은 명사구예요. 예: `event Action<Grave> BrokenGrave`, `Upgraded`, `CoinChanged`
- 주석 위치:
  - 클래스 위에는 `/// <summary>` 한국어 2~3줄을 달아요.
  - 메서드 위에는 `//` 한국어 주석을 달아요.
  - 필드 줄 끝 `//` 주석은 열을 맞춰요.
- `[Header("레퍼런스")]`, `[Header("UI 관련")]`처럼 한국어 헤더로 묶어요.
- 한 줄짜리 if는 중괄호 없이 두 줄로 써요.
- 사용자가 정한 이름은 바꾸지 않아요. 예: `RigionNum`, `needRegin`, `RebirtUpgradeSlot`
- 이벤트 구독 패턴:
  - OnEnable에서 구독하고 OnDisable에서 해제해요.
  - 매니저는 Start에서 처음 값을 알려요.
  - 패널은 OnEnable에서 `Refresh()`를 불러요.

## 기술 메모
- **Unity 6000.3.8f1, URP 2D, TextMeshPro**
  - 본문 폰트는 neodgm(RASTER_HINTED)이에요. 글자 크기는 16의 배수로 써요.
- **프리팹 레퍼런스:** 프리팹은 씬 오브젝트(매니저) 레퍼런스를 저장하지 못해요. 씬에 놓인 인스턴스에서 직접 연결해요.
- **Python:** 표준 라이브러리만 써요. numpy, PIL, fontTools는 없어요.
  - 아트와 사운드 스크립트는 `Tools/ArtGen`에 있어요. 자세한 건 HANDOFF 5장을 봐요.
- **씬과 프리팹 YAML 수정:**
  - Unity가 닫혀 있을 때만 해요. 확인은 `tasklist | grep -i "^Unity.exe"`로 하고, `head`를 쓰지 않아요.
  - 수정한 뒤에는 `check_scene.py`로 검사해요.
