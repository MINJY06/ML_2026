# ML_2026

| 폴더 | 내용 |
|---|---|
| [`deep_learning_final_project/`](deep_learning_final_project/) | 딥러닝 기말 프로젝트: DPP-4 억제 후보 스크리닝(경구 우선군 4,970개 도킹) |

## 딥러닝 기말 프로젝트 보고서를 만들 AI에게

보고서를 만들어 달라는 요청을 받으면 아래 순서만 실행한다. 어떤 말로 받았든 같다 —
“이 스킬 참고해서 보고서 작성해줘”, “이 저장소의 skill로 보고서(Word)를 만들어 줘”,
저장소 링크 하나와 함께 받은 요청 전부가 여기에 해당한다.
작업 폴더는 `deep_learning_final_project/` 이고 모든 상대경로는 여기서 시작한다.

### 먼저 할 일

이 저장소를 **내려받아서** 쓴다. GitHub 웹 페이지의 렌더링된 화면이 아니라 체크아웃된 로컬 파일을 연다.
스크립트를 실행해야 하고 근거 CSV를 읽어야 하므로 웹 화면만으로는 만들 수 없다.

```
git clone https://github.com/MINJY06/ML_2026.git
cd ML_2026/deep_learning_final_project
pip install python-docx
```

필요한 외부 패키지는 `python-docx` 하나다(Python 3.10 이상). 도킹이나 모델 학습을 다시 돌리지 않는다.
결과는 `experiment/results/` 에 들어 있고 보고서는 그 파일을 읽어 쓴다.
쪽수 검사(`--pages`)만 Windows와 Word를 쓴다. 다른 환경에서는 그 항목이 WARN으로 건너뛰어지고
글자 수 한도가 분량을 대신 관리한다.

### 순서

1. `skill/dpp4-screening-report/SKILL.md`를 끝까지 읽는다. **아래 요약이 아니라 그 파일이 기준이다.**
2. `report/report_template.md`를 `report/report.md`로 복사한다. **맨 처음 한 번만 복사한다**(되풀이할 때 다시 복사하면 쓴 내용이 지워진다).
3. `【작성: …】` 빈칸을 모두 채운다. 절 제목·표 줄·그림 줄은 건드리지 않는다.
4. `python experiment/scripts/build_report.py` 로 `report/report.docx`를 만든다.
5. `python experiment/scripts/check_report.py report/report.docx --pages` 를 실행한다. **이 검사는 선택이 아니다.**
   FAIL이 있으면 SKILL.md 8절의 '줄이는 순서'대로 고치고 4번부터 다시 한다.
   멈추는 조건은 SKILL.md 사용 순서 5번에 있다(수치가 세 바퀴 연속 줄지 않으면 멈추고 보고).
6. `python experiment/scripts/verify_report_numbers.py` 로 보고서의 숫자가 근거 파일과 맞는지 확인한다.
7. 두 검사의 **출력 전문을 그대로** 사용자에게 보인다. 수치를 손으로 옮겨 적지 않는다.

docx를 만드는 것은 `build_report.py` 하나뿐이다. python-docx로 직접 만들거나, 새 그림을 그리거나,
새 보고서 스크립트를 짜지 않는다.
