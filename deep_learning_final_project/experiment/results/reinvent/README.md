# REINVENT 확장 — 다시 돌리는 방법과 파일 설명

보고서 6절의 근거 폴더다. 본 선별(1~5절)과 **같은 기준·같은 상수**를 생성 분자에 그대로 적용했고,
생성물을 위해 새로 만든 기준은 없다.

## 1. 준비

```
pip install "reinvent4"            # Python 3.11 이상. torch는 CPU 빌드로 충분하다.
```

사전학습 모델(prior)은 용량이 커서(81 MB) 저장소에 넣지 않았다. Zenodo에서 받는다.

```
https://zenodo.org/api/records/20701824/files/pubchem_ecfp4_with_count_with_rank_reinvent4_dict_voc.prior/content
```

- 크기 `81,205,029` 바이트, MD5 `97a16081c3b5897b9e900d2f448e0bf6`
- 받은 파일을 REINVENT4 설치 폴더의 `priors/` 아래에 같은 이름으로 둔다.

보상 함수를 쓰는 강화학습(`staged_learning`)은 쓰지 않았다. `sampling`만 썼으므로
생성 목표를 따로 정할 필요가 없고, 그래서 **새 기준을 만들지 않았다**고 말할 수 있다.

## 2. 실행 순서

```
reinvent sampling.toml                                        # 생성  (GPU 약 3분, CPU 약 60분)
python -X utf8 ../../scripts/reinvent_novelty.py              # 시드·ChEMBL 중복 판정
python -X utf8 ../../scripts/reinvent_filter.py               # 본 선별과 같은 필터
python -X utf8 ../../scripts/dock_reinvent.py                 # GNINA 도킹 (--cpu 가능)
python -X utf8 ../../scripts/reinvent_selection.py            # 본 선별과 같은 4단계 선정
python -X utf8 ../../scripts/reinvent_plots.py                # 그림 2장
```

`reinvent_filter.py`는 용해도 MLP를 다시 학습해 **MAE 0.70, R² 0.846** 이 재현되는지
`assert`로 확인한다. 환경이 달라 값이 어긋나면 거기서 멈춘다.

## 3. 파일

| 파일 | 내용 |
|---|---|
| `seed.smi` | 시드 9개 (최종 후보 8개 + 기준약 리나글립틴). SMILES와 ID를 탭으로 나눈 형식 |
| `sampling.toml` | 생성 설정 |
| `generated.csv` | 생성 결과 4,697개 (유효하고 서로 다른 것) |
| `novelty.csv` | 시드·ChEMBL과의 일치 판정. 입체화학을 보는 열과 무시하는 열이 따로 있다 |
| `filter.csv` | 본 선별과 같은 기준을 적용한 전체 판정표 |
| `filter_counts.csv` | 단계별 남은 수 (규칙 A와 규칙 B 각각) |
| `dock/results.csv` | GNINA 도킹 점수 1,477개 (성공 1,444, 준비 실패 33) |
| `selection.csv` | 네 단계 선정을 통과한 16개와 신규 여부 |
| `selection_summary.json` | 단계별 수, 생산적인 시드, 제외된 ID |
| `*_summary.json` | 각 단계의 요약 수치 |
| `reinvent_funnel.png`, `reinvent_scatter.png` | 보고서 그림 8, 9 |

도킹 중간 파일(`_in.sdf`, `_poses.sdf`, `.log`)은 용량 때문에 넣지 않았다.
점수는 `dock/results.csv`에 모두 있고, 위 순서를 다시 돌리면 중간 파일도 다시 만들어진다.

## 4. 신규성을 두 가지로 센 이유

입체화학(분자의 좌우 방향) 표기만 다르고 뼈대가 같은 분자가 생성물에 섞인다.
문자열로만 비교하면 이것이 ‘새 분자’로 잡히므로 두 가지를 모두 적었다.

| 기준 | 수 |
|---|---|
| 시드·ChEMBL과 **입체화학까지** 일치하는 것만 제외 | 4,679 |
| 입체화학을 **무시하고** 비교해도 일치가 없는 것 | 4,566 |

차이 113개는 이미 알려진 구조에 입체 표기만 다른 분자다.
생성물에는 `GEN00001` 형식의 자체 ID를 붙였고 **ChEMBL ID를 새로 지어내지 않았다**.
