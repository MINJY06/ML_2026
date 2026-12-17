# AI 작업 지침

사용자가 “이 저장소의 skill로 보고서(Word)를 만들어 줘”라고 하면 아래 순서만 실행한다. 작업 폴더는 이 폴더(`deep_learning_final_project/`)이고, 이 폴더 밖의 파일은 읽지 않는다.

1. `skill/dpp4-screening-report/SKILL.md`를 끝까지 읽는다.
2. `report/report_template.md`를 `report/report.md`로 복사하고 `【작성: …】` 빈칸을 모두 채운다. 양식이 절 제목·표 머리글·그림 줄을 정하므로 반드시 양식에서 시작한다. `report/report.md`는 지난번 결과물이니 참고만 하고 문장을 그대로 옮기지 않는다.
3. `python experiment/scripts/build_report.py`를 실행해 `report/report.docx`를 만든다.
4. 쪽수(목표 5~7쪽, 최대 20쪽)와 남은 빈칸을 확인하고 파일 경로와 쪽수를 알린다.

하지 않는 것: python-docx 등으로 docx를 직접 만들기, 새 그림 그리기, 새 보고서 스크립트 만들기, 옛 93개 후보(CHEMBL5788958 등)나 분모 93, 100 쓰기.
