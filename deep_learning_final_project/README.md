# DPP-4 억제 후보 스크리닝 (경구 우선군 4,970개 도킹)

제2형 당뇨병 경구 치료 표적인 사람 DPP-4에 대해, ChEMBL 37에서 경구 투여를 고려한 서로 다른 화학 골격의 후보를 계산으로 골라 **후속 실험 우선 후보**를 제시하는 프로젝트다. 결론은 ‘후속 검증 우선 후보’까지이며 약효를 입증하지 않는다.

## 보고서를 만들 AI에게

사용자가 “이 저장소의 skill로 보고서(Word)를 만들어 줘”라고 하면 **아래 순서만** 실행한다.

1. 작업 폴더는 이 폴더(`deep_learning_final_project/`)다. 이 폴더 밖의 파일은 읽지 않는다.
2. `skill/dpp4-screening-report/SKILL.md`를 끝까지 읽는다.
3. `report/report_template.md`를 `report/report.md`로 복사하고 `【작성: …】` 빈칸을 모두 채운다.
4. `python experiment/scripts/build_report.py`를 실행해 `report/report.docx`를 만든다.
5. 쪽수와 남은 빈칸을 확인하고 파일 경로와 쪽수를 알린다.

**하지 않는 것:** python-docx 등으로 docx를 직접 만들기, 새 그림 그리기, 새 보고서 스크립트 만들기, 이 폴더 밖의 옛 결과 읽기. 이 프로젝트의 이전 단계(파일럿 100개, 93개 도킹) 결과는 폐기했고 후보 ID나 분모(93, 100)를 보고서에 쓰지 않는다. 지침의 숫자는 대조용이므로 파일과 다르면 파일 값을 쓴다(`python experiment/scripts/verify_report_numbers.py`로 확인할 수 있다).

## 한눈에 보는 결과

| 단계 | 수 |
|---|---:|
| 경구 우선군(도킹 대상) | 4,970 |
| 점수가 있는 후보(성공 4,658 + 복구 15) | 4,673 |
| 준비 실패(점수 없음) | 297 |
| Pareto 전선(CNNscore, affinity, 예측 pIC50) | 34 |
| 최종 후보(ADMET·용해도 경계 제외 후 13개는 모두 다른 골격, 상위 5) | 5 |

최종 후보: CHEMBL3463330, CHEMBL4990373, CHEMBL36631, CHEMBL4247833, CHEMBL4983542 (예비: CHEMBL1558522). 근거는 `experiment/results/finalist_review/summary.csv`.

**핵심 한계:** 활성 94개 대 비교 분자 대조 실험에서 도킹 점수의 변별력은 약했다. 1차 대조(485개)의 ROC AUC는 0.56~0.57이고 신뢰구간이 무작위(0.500)를 포함한다. 전하를 맞춘 2차 대조(470개, 1차 결과를 본 뒤 추가)는 0.59~0.60이다(`experiment/results/enrichment_dpp4/`, `enrichment_dpp4_charge/`). 점수는 순위 근거가 아니라 자세의 그럴듯함을 보는 보조 지표로만 쓴다.

## 폴더

| 경로 | 내용 |
|---|---|
| `skill/dpp4-screening-report/` | 보고서 작성 지침(SKILL.md)과 참고 자료 |
| `experiment/scripts/` | 모든 분석 코드 |
| `experiment/results/full4970/` | 4,970개 도킹 결과(`results.csv`), 선정 분석(`analysis/`) |
| `experiment/results/enrichment_dpp4/` | 도킹 점수 대조 실험 |
| `experiment/results/finalist_review/` | 최종 후보 근거표, 구조 그림 |
| `experiment/results/report_figures/` | 보고서 그림 |
| `experiment/results/screen/` | 단계별 필터, 용해도, 활성·ADMET 예측 |
| `DATA_MANIFEST.md` | 커밋하지 않은 대용량 파일의 크기, SHA256, 재생성 방법 |

## 재현

- 환경: Python 3.14 이상 권장, `pip install -r requirements.txt`. 도킹 단계는 RDKit **2026.03.6 고정**이 필요하다(다른 버전은 기준약 검사에서 자세가 달라진다).
- 도킹: Docker와 NVIDIA GPU, 이미지 `gnina/gnina:v1.3.3`. `python experiment/scripts/dock_full4970.py`(재시작 가능, 약 7시간).
- 규칙 B 보정(용해도 모델 적용범위 밖 분자를 탈락시키지 않음): `python experiment/scripts/ruleB_predict.py`(활성·ADMET, 약 16분)로 경구 우선 229개를 얻고 `python experiment/scripts/dock_ruleB_extra.py`(재시작 가능, 약 40분)로 도킹한 뒤 `python experiment/scripts/final_selection.py`로 재선정한다. 1차 결과는 `experiment/results/full4970/analysis_v1_ruleA/`에 보존했다. 제외된 분자 전체(119만 개)의 세 모델 계산은 `excluded_full_check.py`(약 1시간, 도킹 없음).
- 선정: `python experiment/scripts/final_selection.py` → `experiment/results/full4970/analysis/`.
- 그림: `python experiment/scripts/report_plots.py`.
- 상세 명령과 단계별 검증은 `skill/execution.txt`.

## 출처와 라이선스

ChEMBL 데이터는 CC BY-SA 3.0이다(`skill/chembl_ATTRIBUTION.txt`, `skill/chembl_LICENSE.txt`). 단백질 구조는 PDB 2RGU이다. GNINA, RDKit, Open Babel, ADMET-AI 등은 각 프로젝트의 라이선스를 따른다.
