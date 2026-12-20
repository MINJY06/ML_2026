# AI 작업 지침

보고서를 만들어 달라는 요청을 받으면 아래 순서만 실행한다. 어떤 말로 받았든 같다 —
“이 스킬 참고해서 보고서 작성해줘”, “이 저장소의 skill로 보고서(Word)를 만들어 줘”,
저장소 링크 하나와 함께 받은 요청 전부가 여기에 해당한다.
**`deep_learning_final_project/AGENTS.md` 와 `skill/dpp4-screening-report/SKILL.md` 가 기준이고, 이 파일은 그리로 가는 안내다.**

먼저 저장소를 내려받는다. GitHub 웹 페이지의 화면이 아니라 체크아웃된 로컬 파일을 연다.
스크립트를 실행하고 근거 CSV를 읽어야 하므로 웹 화면만으로는 만들 수 없다.

```
git clone https://github.com/MINJY06/ML_2026.git
cd ML_2026/deep_learning_final_project
pip install python-docx
```

필요한 외부 패키지는 `python-docx` 하나다(Python 3.10 이상). 도킹이나 모델 학습을 다시 돌리지 않는다.

1. `deep_learning_final_project/AGENTS.md` 를 읽고, 이어서 `skill/dpp4-screening-report/SKILL.md` 를 끝까지 읽는다.
2. 그 두 파일이 정한 순서대로 실행한다. 아래는 요약이며, 두 파일과 다르면 두 파일을 따른다.
   - `report/report_template.md` → `report/report.md` 복사(맨 처음 한 번만)
   - `【작성: …】` 빈칸 채우기
   - `python -X utf8 experiment/scripts/check_draft.py` → `FAIL 0` 이 될 때까지 `report.md` 만 고친다(0.2 초)
   - `python experiment/scripts/build_report.py`
   - `python experiment/scripts/check_report.py report/report.docx --pages`
   - `python experiment/scripts/verify_report_numbers.py`
3. 두 검사의 출력 전문을 그대로 보인다. 수치를 손으로 옮겨 적지 않는다.

쪽수 검사(`--pages`)만 Windows와 Word를 쓴다. 다른 환경에서는 그 항목이 WARN으로 건너뛰어지고
글자 수 한도가 분량을 대신 관리한다.

## 하지 않는 것

- `python-docx` 등으로 docx 를 직접 만들기. docx 를 만드는 것은 `build_report.py` 하나뿐이다.
- 새 보고서 스크립트를 짜기, 그림을 새로 그리거나 내려받기, 표·그림 번호를 직접 적기.
- 검사기에 없는 기준(쪽수 등)을 스스로 만들어 거기에 맞추기.
- 옛 93개 후보 결과를 읽거나 보고서에 쓰기. 폐기된 단계다.
