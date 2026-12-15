# ML_2026

| 폴더 | 내용 |
|---|---|
| [`deep_learning_final_project/`](deep_learning_final_project/) | 딥러닝 기말 프로젝트: DPP-4 억제 후보 스크리닝(경구 우선군 4,970개 도킹) |

## 딥러닝 기말 프로젝트 보고서를 만들 AI에게

사용자가 “이 저장소의 skill로 보고서(Word)를 만들어 줘”라고 하면 **아래 순서만** 실행한다. 프로젝트 루트는 `deep_learning_final_project/`이고 모든 상대경로는 여기서 시작한다. 이 폴더 밖의 파일은 읽지 않는다.

1. `deep_learning_final_project/skill/dpp4-screening-report/SKILL.md`를 끝까지 읽는다.
2. 작업 디렉터리를 `deep_learning_final_project/`로 바꾼다.
3. `report/report_template.md`를 `report/report.md`로 복사하고 `【작성: …】` 빈칸을 모두 채운다.
4. `python experiment/scripts/build_report.py`를 실행해 `report/report.docx`를 만든다.
5. 쪽수와 남은 빈칸을 확인하고 파일 경로와 쪽수를 알린다.

python-docx 등으로 docx를 직접 만들거나, 새 그림을 그리거나, 새 보고서 스크립트를 만들지 않는다.
