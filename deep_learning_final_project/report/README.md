# report/

- `report_template.md`: 보고서 양식(절 제목, 표 머리글, 그림 줄, `【작성: …】` 빈칸).
- `report.md`: 템플릿을 복사해 빈칸을 채운 보고서 원고.
- `report.docx`: `python experiment/scripts/build_report.py`가 `report.md`에서 만드는 최종 Word 파일.
- `report.pdf`: `report.docx`를 Word로 내보낸 읽기용 파일. 내용을 고칠 때는 이 파일이 아니라 `report.md`를 고치고 다시 빌드한 뒤 내보낸다.

docx는 반드시 `build_report.py`로만 만든다(글꼴, 표 폭, 그림 삽입을 이 스크립트가 맞춘다). 이전 버전의 보고서는 옛 93개 후보 결과를 담고 있어 저장소에서 제거했다.
