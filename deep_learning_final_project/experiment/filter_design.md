# 필터 설계: DPP-4 가상 스크리닝 (결과를 보기 전에 기준을 확정)

원칙: 무작위·상위 N개 자르기 금지. 모든 단계는 "기준 → 컬럼 → 개수"로 남긴다.
전체 후보는 CSV/SQLite의 컬럼 누적 표로 관리한다 (`experiment/results/screen/master.sqlite`, 단계별 통과 목록 CSV, `counts.csv`).

## 단계표

| 단계 | 기준 (사전 확정) | 도구 | 남기는 컬럼 | 개수 |
|---|---|---|---|---|
| 0 입력 | ChEMBL 37 chemreps 2,897,819건 | - | chembl_id, smiles | 2,897,819 (실측) |
| 1 중복·오류 | 같은 부모 구조는 사전순 최소 ID 1개. 파싱 오류 15건 제외 | RDKit | is_unique | 2,789,237 (실측, 중복 108,567건 제거) |
| 2 하드 규칙 | 고리 포함(비고리 25,079건 제외), Ro5 위반 ≤ 1, 150 ≤ MW ≤ 500, 중원자 10~40, PAINS 없음 | RDKit | ro5_violations, mw, logp, hbd, hba, pains | 약 2.06M (표본 19,924건 비율 73.8%로 추정, 전수 계산 필요) |
| 3 골격 대표 | Bemis–Murcko 골격별 최대 2개. 정렬: Ro5 위반 수 → QED 내림차순 → ID | RDKit | scaffold_id, rank_in_scaffold | 골격 863,412개 → 최대 약 1.2M대 (상한, 미측정) |
| 4a 용해도 | ESOL MLP 예측 logS ≥ −4. −4±0.7(MAE)은 "경계" 표시 | PyTorch MLP | pred_logS, solubility_flag | 측정 후 기록 |
| 4b ADMET | 제외: hERG·AMES·DILI 양성 확률 > 0.5. 주의 표시: HIA_Hou < 0.5, Bioavailability_Ma < 0.5, CYP3A4_Veith > 0.5 | ADMET-AI | 항목별 확률, admet_flag | 측정 후 기록 |
| 4c 활성 예측 | DPP-4(ChEMBL 타겟 CHEMBL284) IC50 → pIC50로 학습, 예측 pIC50 ≥ 6.0 | Morgan FP + MLP (+ 선택: GNN) | pred_pIC50, is_known_active | 측정 후 기록 |
| 5 도킹 대상 | 4단계 통과 후보 중 계산 예산 N_dock 이내. 초과 시 골격 대표를 예측 pIC50 내림차순으로 선택 (규칙 기록) | - | dock_set | N_dock |
| 6 도킹 | 4A5S 사슬 A, N7F 포켓 상자. 재도킹 RMSD ≤ 2 Å 먼저 통과해야 후보 도킹 진행. 후보 기준: CNNscore ≥ 0.5 그리고 affinity ≤ 기준약 4종의 중앙값 | GNINA (Docker) | affinity, CNNscore, CNNaffinity, pose_file, dock_status | 측정 후 기록 |
| 7 최종 | 4c와 6에서 모두 상위 25%인 후보 중 서로 다른 골격 3~5개. 기준 충족이 적으면 적은 대로 보고 | RDKit 그림 | final_reason, nearest_known_inhibitor | 3~5 |

## 설계 결정과 이유

- **골격 대표 선택만으로는 후보가 충분히 줄지 않습니다.** 고리 포함 골격이 863,412개라 골격당 2개를 남겨도 100만 개 이상 남을 수 있습니다. 그래서 4단계의 빠른 예측 모델(CPU 가능)로 도킹 전에 더 줄입니다. 이 점이 PPT 예제(512개 표본)와 다릅니다.
- **도킹이 가장 비쌉니다.** 이 PC에서는 `nvidia-smi`가 없어 NVIDIA GPU를 확인하지 못했습니다 (CPU 도킹 가정). N_dock은 후보 20개로 1개당 시간을 먼저 재서 정합니다 (계산 방식: 가용 시간 × 작업자 수 ÷ 1개당 초).
- **기준약 4종**(sitagliptin, vildagliptin, linagliptin, alogliptin)을 같은 설정으로 도킹해 점수 기준선으로 씁니다. ChEMBL 속의 기존 DPP-4 활성 분자는 `is_known_active`로 표시해 "재발견"과 "신규 후보"를 구분합니다.
- **누수 방지**: 활성 예측 모델의 학습 분자가 후보 목록에 있으면 `in_training`으로 표시하고 신규 후보 순위에서 분리합니다.
- **점수는 더하지 않습니다.** pIC50(예측), logS, ADMET 확률, 도킹 affinity는 단위·방향이 다릅니다. 각 기준을 따로 적용합니다.
- **실패 처리**: 계산 실패는 `status=failed`와 사유로 기록하고 임의 점수를 주지 않습니다.
- **ADMET 항목 이름**은 ADMET-AI 출력 컬럼에서 먼저 확인한 뒤 확정합니다 (위 이름은 예상값).

## 확장 (선택): REINVENT
최종 후보와 기준약을 시드로 SMILES를 생성하고, 생성 분자에 2~6단계를 동일하게 적용합니다. 생성 수, 유효·고유 비율, 통과 수, 원본 ChEMBL 후보와의 점수 비교를 기록합니다.

## 모델 사용 정리 (모델 다양성 근거)
RDKit(규칙·골격, 모델 수에서 제외) / ESOL MLP / ADMET-AI / DPP-4 활성 예측 모델 / GNINA(물리 점수 + CNN) / REINVENT(선택).

## 실측이 필요한 값
단계 2·3의 전수 개수, 4단계 통과 수, 도킹 1건당 시간, ADMET-AI 처리 속도(후보 10,000건으로 측정), ChEMBL의 DPP-4 활성 데이터 수.
