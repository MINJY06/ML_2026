# DPP-4 억제 후보 스크리닝 (경구 우선군 4,970개 도킹)

제2형 당뇨병 경구 치료 표적인 사람 DPP-4에 대해, ChEMBL 37에서 경구 투여를 고려한 서로 다른 화학 골격의 후보를 계산으로 골라 **후속 실험 우선 후보**를 제시하는 프로젝트다. 결론은 ‘후속 검증 우선 후보’까지이며 약효를 입증하지 않는다.

## 보고서를 만들 AI에게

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

이 폴더 밖의 옛 결과는 읽지 않는다. 이전 단계(파일럿 100개, 93개 도킹) 결과는 폐기했고 후보 ID나 분모(93, 100)를 보고서에 쓰지 않는다.
지침의 숫자는 대조용이므로 파일과 다르면 파일 값을 쓴다.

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
