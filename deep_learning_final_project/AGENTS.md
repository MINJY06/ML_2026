# AI 작업 지침 — DPP-4 스크리닝 보고서

보고서를 만들어 달라는 요청을 받으면 **`skill/dpp4-screening-report/SKILL.md`를 끝까지 읽고 그대로 실행한다.**
작업 폴더는 이 폴더(`deep_learning_final_project/`)이고, 이 폴더 밖의 파일은 읽지 않는다.
GitHub 웹 페이지의 렌더링된 화면이 아니라 체크아웃된 로컬 파일을 연다.
스크립트를 실행하고 근거 CSV를 읽어야 하므로, 먼저 저장소를 `git clone` 한다. 필요한 외부 패키지는 `python-docx` 하나다.

1. `skill/dpp4-screening-report/SKILL.md` 를 끝까지 읽는다.
2. `report/report_template.md` 를 `report/report.md` 로 복사하고 `【작성: …】` 빈칸을 모두 채운다.
   절 제목, `[표] …` 줄, `![설명](…)` 그림 줄, 표의 `|---|---|` 줄은 한 글자도 건드리지 않는다.
3. **`python -X utf8 experiment/scripts/check_draft.py` 를 실행한다. `FAIL 0` 이 될 때까지 `report.md` 만 고친다.**
   Word 를 쓰지 않아 0.2 초면 끝나고, 절별 글자 수를 4 번 검사와 같은 값으로 센다. 분량 문제는 여기서 다 끝낸다.
4. `python experiment/scripts/build_report.py` 를 실행해 `report/report.docx` 를 만든다.
5. `python experiment/scripts/check_report.py report/report.docx --pages` 를 실행한다.
   **FAIL 이 하나라도 있으면 `report.md` 를 고쳐 3 번부터 다시 한다**(분량 FAIL 이면 3 번만 되풀이하고 docx 는 만들지 않는다)**.** 한도 안에 들어올 때까지 되풀이한다.
   **바퀴마다 FAIL 개수와 한도 초과 글자 수를 적어 두고, 세 바퀴 연속으로 둘 다 줄지 않으면 멈추고 수치를 사람에게 보고한다.**
   줄어들고 있으면 바퀴 수가 서른을 넘어도 계속한다. 멈출 이유는 횟수가 아니라 진전이 없는 것이다.
   검사기에 없는 기준(9 쪽 등)을 스스로 만들어 거기에 맞추려 하지 않는다.
6. `python experiment/scripts/verify_report_numbers.py` 를 실행해 보고서의 숫자가 근거 파일과 맞는지 확인한다.
7. 두 검사의 **출력 전문을 그대로** 보인다. 파일 경로도 함께 알린다. 수치를 손으로 옮겨 적지 않는다.

검사가 모두 통과하면 다음과 같이 나온다.

```
FAIL 0  WARN 1  PASS 24
```

## 하지 않는 것

- **`python-docx` 등으로 docx 를 직접 만들기.** docx 를 만드는 것은 `build_report.py` 하나뿐이다.
  직접 만들면 그림 9 장이 0 장이 되고 글꼴·분량 검사가 통째로 빠진다.
- 보고서 스크립트를 새로 짜기.
- 그림을 새로 그리기, 내려받기, 경로를 바꾸기. 그림 9 장은 코드가 넣는다.
  그림 자리에 `[그림 N. …]` 같은 글자 placeholder 를 넣지 않는다.
- 표·그림 번호를 직접 적기. 번호는 렌더러가 매긴다. "아래 표", "그림에" 라고만 쓴다.
- **분량 한도를 넘긴 채로 넘기기.** 한도 15 쪽, 15 쪽을 넘으면 실패다(과제 한도는 20 쪽).
  본문 합계 8,370 자가 한도이며 절별 한도는 `SKILL.md` 8 절에 있다.
- `SKILL.md` 나 이 파일을 요약해 보고서 본문에 옮기기. 읽는 사람이 알고 싶은 것은
  어떤 분자를 왜 후보로 골랐는가이지 이 코드가 어떻게 생겼는가가 아니다.
