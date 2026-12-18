# AI 작업 지침 — DPP-4 스크리닝 보고서

보고서를 만들어 달라는 요청을 받으면 **`skill/SKILL.md`를 끝까지 읽고 그대로 실행한다.**
작업 폴더는 이 폴더(`deep_learning_final_project/`)이고, 이 폴더 밖의 파일은 읽지 않는다.
GitHub 웹 페이지에서 읽지 않는다. 로컬 파일을 연다.

1. `skill/SKILL.md` 를 끝까지 읽는다.
2. `report/report_template.md` 를 `report/report.md` 로 복사하고 `【작성: …】` 빈칸을 모두 채운다.
   절 제목, `[표] …` 줄, `![설명](…)` 그림 줄, 표의 `|---|---|` 줄은 한 글자도 건드리지 않는다.
3. `python experiment/scripts/build_report.py` 를 실행해 `report/report.docx` 를 만든다.
4. `python experiment/scripts/check_report.py report/report.docx --pages` 를 실행한다.
   **FAIL 이 하나라도 있으면 `report.md` 를 고쳐 3 번부터 다시 한다.** 통과할 때까지 되풀이한다.
5. 파일 경로, 쪽수, 절별 글자 수를 알린다.

검사가 모두 통과하면 다음과 같이 나온다.

```
FAIL 0  WARN 0  PASS 22
```

## 하지 않는 것

- **`python-docx` 등으로 docx 를 직접 만들기.** docx 를 만드는 것은 `build_report.py` 하나뿐이다.
  직접 만들면 그림 7 장이 0 장이 되고 글꼴·분량 검사가 통째로 빠진다.
- 보고서 스크립트를 새로 짜기.
- 그림을 새로 그리기, 내려받기, 경로를 바꾸기. 그림 7 장은 코드가 넣는다.
  그림 자리에 `[그림 N. …]` 같은 글자 placeholder 를 넣지 않는다.
- 표·그림 번호를 직접 적기. 번호는 렌더러가 매긴다. "아래 표", "그림에" 라고만 쓴다.
- **분량 한도를 넘긴 채로 넘기기.** 목표 7~8 쪽, 9 쪽을 넘으면 실패다.
  본문 합계 5,000 자가 한도이며 절별 한도는 `SKILL.md` 8 절에 있다.
- `SKILL.md` 나 이 파일을 요약해 보고서 본문에 옮기기. 읽는 사람이 알고 싶은 것은
  어떤 분자를 왜 후보로 골랐는가이지 이 코드가 어떻게 생겼는가가 아니다.
