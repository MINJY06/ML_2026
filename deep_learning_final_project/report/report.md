# 경구 DPP-4 억제 후보 스크리닝: 우선군 4,970개 도킹에서 후속 검증 후보 5개 선별

**Why?** 먹는 당뇨병약인 DPP-4 억제제의 후보를 실험 전에 계산으로 먼저 좁혀 후속 실험의 부담을 줄이기 위해서다.

**한 일.** 사람 DPP-4 억제 후보를 계산으로 골라 경구 우선 후보 4,970개를 도킹했다.

**후보 수.** 도킹 점수가 있는 4,673개에서 최종 후보 5개와 예비 1개를 골랐고, 결과를 본 뒤 제외 풀 4,461개를 추가 도킹해 후보 2개를 사후에 더했다.

**도킹 점수 검증.** 알려진 활성 분자와 물성이 비슷한 비교 분자를 같은 방식으로 도킹해 점수가 둘을 가려내는지 보았더니, 무작위(AUC 0.5)보다 조금 나은 0.6 안팎이라 구분 능력이 약했다.

**말할 수 있는 범위.** ‘후속 검증 우선 후보’까지이며 약효, 안전성, 신약 발견은 말할 수 없다.

## 1. 질병과 표적

제2형 당뇨병에서는 인슐린이 충분하지 않거나 효과적으로 작용하지 않아 혈당 조절이 어렵다. 식후 인크레틴은 혈당이 높을 때 인슐린 분비를 돕고 DPP-4는 이를 분해한다. DPP-4 억제는 인크레틴 작용을 연장해 혈당 조절을 돕고, 이를 표적으로 한 구조 기반 가상 선별도 보고돼 있다[11][12][13]. 리나글립틴은 실제 허가된 경구 DPP-4 억제제이며, 메트포르민 병용 24주 연구에서 HbA1c 기저치 대비 변화가 리나글립틴군 −0.56%p, 위약군 +0.10%p였다[18]. 허가된 약의 임상 성적이지 후보의 성적이 아니다.

[표] 참조 구조 2RGU
| 항목 | 내용 | 출처 |
|---|---|---|
| 수용체 | 사람 DPP-4 효소(PDB 2RGU), 사슬 A | [1] |
| 기준 리간드 | BI 1356(리나글립틴), 화학 성분 코드 356 | [1] |
| 분해능 | 2.60 Å, X선 결정학 | [1] |
| 등록 변이 | 없음 | [1] |
| 표적 정보 | 사람 DPP-4(UniProt P27487) | [19] |

2RGU는 사람 DPP-4 효소와 리나글립틴(BI 1356)의 공결정 복합체이며 사슬 A만 썼다. 결정 리간드를 제거한 이유는, 리간드가 남아 있으면 포켓이 차 있어 새 분자가 들어갈 자리가 없고 점수가 왜곡되기 때문이다. 제거한 리간드는 탐색 상자 기준과 재도킹 정답 확인에만 썼다. 시작 좌표는 결정 좌표 대신 새로 생성해 정답 미리 알려 주지 않았다.

## 2. 후보 선별 흐름

ChEMBL 37에서 고유 주성분 구조를 뽑아 고리 골격, Ro5 위반 1건 이하, 분자량 150~500, 중원자 10~40, PAINS 경고 없음 순으로 걸러 골격별 대표 최대 2개를 남겼다. 845,689개 골격 대표는 모두 다른 분자이며 같은 골격이라도 치환기가 다르면 중복이 아니다. 이 중 용해도 통과를 순차 단계로 적용하고, 용해도 통과 279,407개에 활성과 ADMET를 각각 따로 평가했다. 845,689개에 세 판정이 병렬로 들어간 것이 아니다.

![선별 깔때기](experiment/results/report_figures/screening_counts.png)

그림은 위에서 아래로 후보가 줄어드는 과정이다. 칸의 폭은 개수의 로그값에 비례하므로 폭이 절반이어도 개수가 절반이 아니고, 실제 개수는 칸 안의 숫자로 읽는다.

남은 279,407개에 활성 모델(예측 pIC50 6 이상)과 ADMET 모델(hERG·AMES·DILI가 모두 0.5 이하)을 각각 적용했다. 두 판정은 같은 분자에 따로 적용한 독립 집계이므로 교집합을 순차 탈락으로 그리지 않는다. 교집합 5,740개 중 경구 흡수·생체이용률이 좋고 CYP3A4 억제가 약한 4,970개를 1차 도킹 대상으로 삼았다. 경구 우선 조건(HIA_Hou ≥ 0.5, Bioavailability_Ma ≥ 0.5, CYP3A4_Veith ≤ 0.5)을 만족하지 못한 770개는 활성이 낮아서 뺀 것이 아니라 보류한 것이다.

[표] 선별 단계와 사용한 모델
| 단계 | 남은 수 | 제외 수 | 기준 | 사용한 모델·도구 |
|---|---|---|---|---|
| 원본 ID 레코드 | 2,897,819 | — | — | — |
| 고유 주성분 구조 | 2,789,237 | 108,582 | 중복 제거, 처리 실패 15 | RDKit [14] |
| 고리 골격 존재 | 2,766,621 | 22,616 | Bemis-Murcko 골격 [9] | RDKit [14] |
| Ro5 위반 ≤1 | 2,394,564 | 372,057 | Lipinski 규칙 [7] | RDKit [14] |
| 150 ≤ 분자량 ≤ 500 | 2,157,778 | 236,786 | 분자량 범위 | RDKit [14] |
| 중원자 10~40 | 2,157,343 | 435 | 중원자 범위 | RDKit [14] |
| PAINS 경고 없음 | 2,038,164 | 119,179 | PAINS 필터 [8] | RDKit [14] |
| 골격별 대표 ≤2 | 845,689 | 1,192,475 | Ro5 위반·QED [10] 순 대표 2개 | RDKit [14] |
| 용해도 통과(logS ≥ −4) | 279,407 | 566,282 | 예측 logS ≥ −4 [5] | 용해도 MLP [4][15] |
| 활성: pIC50 ≥ 6 (병렬) | 85,370 | — | 예측 pIC50 ≥ 6 | 활성 MLP [3][15] |
| 안전성: hERG·AMES·DILI ≤ 0.5 (병렬) | 25,783 | — | 세 점수 모두 0.5 이하 | ADMET-AI [6] |
| 둘 다: 교집합 | 5,740 | — | 활성 + 안전성 동시 충족 | — |
| 경구 우선(HIA·BA ≥ 0.5, CYP ≤ 0.5) | 4,970 | 770 | 경구 조건 충족 | ADMET-AI [6] |
| 규칙 B 보정(별도 경로) | +229 | — | 학습 범위 밖 분자 추가 도킹 | — |
| 제외 풀 추가 도킹(사후, 별도 경로) | 4,461 | — | 제외 풀 1,192,475개 중 경구 우선 4,937개 도킹 | — |

## 3. 사용한 모델과 판단 기준

전처리는 RDKit이 맡고, 용해도 MLP는 845,689개 전체에, 활성 MLP와 ADMET-AI는 용해도 통과 279,407개에만 적용했다. 예측 pIC50 6은 IC50 1 µM(1,000 nM)에 해당하며 활성의 증거가 아니라 작업 기준이다. ADMET의 0.5는 점수 절반을 경계로 삼은 편의 기준이고, 5절의 0.45는 그보다 엄격하게 잡은 값이며 둘 다 보정된 확률이 아니다. GNINA는 pH 7.4·전하 +1 조건으로 재도킹 검증과 후보 4,970개 도킹에 모두 사용했다. 각 모델의 한계는 6절 결론과 한계에 적었다.

[표] 모델과 선택 이유
| 모델 / 도구 | 입력 → 출력 | 선택 이유 |
|---|---|---|
| RDKit [14] | SMILES → 3D 구조, 물성 | 전처리와 물성 계산의 표준 도구, 선별 모든 단계에 사용 |
| 용해도 MLP [4][15] | 6개 기술자 → logS (높을수록 잘 녹음) | 저비용 전수 필터로 도킹 전 대량 탈락, cLogP와 다른 지표 |
| 활성 MLP [3][15] | Morgan 지문(radius 2, 2,048비트) → pIC50 (높을수록 강함) | DPP-4 활성 후보를 예측 pIC50 6 이상으로 좁혀 도킹 대상을 줄임 |
| ADMET-AI [6] | SMILES → 6개 점수 (높을수록 위험) | 독성·흡수·대사 위험 신호를 한 번에 선별, 세 점수는 탈락 기준, 세 점수는 경구 기준 |
| GNINA [2] | 수용체 + 리간드 SMILES → CNNscore(높을수록 좋음), affinity(kcal/mol, 낮을수록 강함) | 딥러닝 자세 평가와 경험식 결합 점수를 함께 제공, 재도킹 검증과 후보 도킹에 사용 |

[표] 모델 성능과 설정
| 모델 | 학습 / 평가 | 평가 성능 | 주요 설정 |
|---|---|---|---|
| 용해도 MLP | ESOL 1,128 / 103 | MAE 0.70 logS, R² 0.846 | MW·cLogP·HBD·HBA·TPSA·회전결합 수, StandardScaler, MLP(32,16), seed 13 |
| 활성 MLP | 3,229 / 656 | MAE 0.672, R² 0.498 | Morgan 반지름 2, 2,048비트, MLP(128,32), seed 13 |
| ADMET-AI | — / 279,407 + 68,697 | 모델 성능 미평가 | 사전학습 모델 6개, GPU 배치 실행 |
| GNINA | — / 재도킹 1건, 후보 4,970, 대조 600 | 재도킹 RMSD 1.526 Å | Docker v1.3.3, GPU RTX 4060, seed 13 (나머지는 4절 설정표) |

## 4. 도킹 결과와 점수 검증

리나글립틴 재도킹 결과, pH 7.4·전하 +1 조건의 1위 RMSD는 1.526 Å, CNNscore 0.8856, affinity −9.31 kcal/mol이었다. 중성 형태(전하 0)의 1위 RMSD는 1.483 Å으로 둘 다 2 Å 미만이다. 아래 그림은 중성 형태 자세이다.

![재도킹 1위 자세와 결정 자세의 겹침](experiment/results/redock_2rgu/overlay.png)

그림은 중성 형태로 처음 시험한 재도킹의 1위 자세이다. 파란 선은 실험으로 얻은 결정 구조의 리간드이고 주황 선은 GNINA가 1위로 꼽은 자세이다. 왼쪽은 위에서 본 평면(X–Y), 오른쪽은 옆에서 본 평면(X–Z)이며, 두 선이 겹칠수록 실제 결합 자세를 잘 재현한 것이다.

[표] GNINA 설정
| 설정 | 값 | 어디에 썼나 | 왜 이렇게 했나 |
|---|---|---|---|
| 도킹 프로그램 | GNINA v1.3.3, Docker | 모든 도킹 | 버전·환경 고정, 같은 입력→같은 결과. CNNscore는 GNINA 신경망의 자세 평가 점수. |
| GPU | NVIDIA RTX 4060 | 후보 4,970개, 대조 600개 | 4,970개 처리용. 같은 입력에서 CPU-GPU CNNscore 차이 0.0004 이하, affinity 동일. |
| seed | 13 | 모든 도킹 | 무작위 탐색 고정으로 재실행 결과 재현. 최종 후보는 seed 1~8로 안정성 확인. |
| autobox_add / exhaustiveness / num_modes | 4 Å / 8 / 9 | 탐색 상자·철저도·자세 수 | 결정 리간드보다 4 Å 넓게 잡아 포켓 전체 덮고, GNINA 기본값으로 4,970개 처리 시간과 절충. 후보 점수는 CNNscore 최고 자세에서 읽는다. |
| 3D 입력 준비 | Open Babel [16] pH 7.4 → RDKit [14] 2026.03.6 → MMFF | 모든 후보 | 혈액 pH 7.4 대표 전하 상태로 도킹. RDKit은 버전에 따라 다른 배좌를 만들어 2026.03.6으로 고정. |

- 활성과 ADMET 판정을 모두 통과한 후보(`pass_joint`가 참)
- 장 흡수 점수(HIA_Hou) 0.5 이상
- 생체이용률 점수(Bioavailability_Ma) 0.5 이상
- CYP3A4 억제 점수(CYP3A4_Veith) 0.5 이하

후보 4,970개 도킹 결과 4,658개 정상 종료, 297개 3D 구조 생성 실패(점수 없음), 15개 결과 읽기 오류였다. 마지막 15개는 GNINA 정상 종료, RDKit이 설폭사이드 표기(`[S+][O-]`) 거부로 CNNscore 최고 자세를 직접 읽어 복구했다. 점수 있는 후보 4,673개를 분모로 쓴다. 준비 실패 297개 사유: Open Babel pH 7.4 SMILES RDKit 거부 229, 3D 임베딩 실패 55, MMFF 실패 9, 부모·입체 변화 4(`full4970/results.csv`의 `reason` 열).

![후보 도킹 산점도(a, 1차 규칙 기준 4,673개)와 대조 실험 ROC(b)](experiment/results/report_figures/docking_scatter.png)

그림 (a)는 점수 있는 후보 4,673개(1차 규칙 기준)를 한 점씩 찍은 것. 가로축 affinity는 축 뒤집혀 오른쪽이 예측 결합 강하고, 세로축 CNNscore는 위쪽이 자세 그럴듯. 주황 점은 Pareto 전선, 초록 마름모는 최종 후보 5개, 갈색 삼각형은 사후 추가 2개(4,673개 외), 흰 사각형은 예비 후보. 최종 후보 위쪽 몰림은 CNNscore 순으로 5개 잘랐기 때문. (b)는 활성과 비교 분자를 점수 순으로 세웠을 때 활성 위쪽 모이는지 보는 ROC 곡선. 점선 대각선은 무작위(AUC 0.500), 곡선 멀수록 변별력 큼. 점선=1차 대조, 실선=전하 맞춘 2차 대조.

후보 고르는 데 도킹 점수 썼으므로, 이 점수가 알려진 활성과 그렇지 않은 분자 가려내는지 시험했다. 결과는 변별력 약했다. 1차 대조(CNNscore AUC 0.557)와 전하 맞춘 2차 대조(AUC 0.593) 모두 0.6 안팎으로 무작위 0.500보다 조금 나을 뿐. 전하 맞추면 두 점수 모두 0.5 제외해 약한 변별력 확인되나, 효과 작고 활성 94개뿐이라 후보 순위 정하는 근거로는 약하다. 중원자 수만으로 가르면 AUC 0.484로 무작위(0.500) 이하라 점수가 크기만 재는 것 아님.

## 5. 최종 후보

이 선정 규칙을 ‘규칙 A’라고 부른다. 규칙 A는 예측 logS가 −4보다 낮은 분자를 탈락시키고, 용해도 모델의 학습 범위를 벗어난 분자도 함께 제외하는 용해도 처리다.

점수가 있는 4,673개에서 CNNscore·affinity·예측 pIC50 세 점수를 각각 비교해, 세 점수 모두 더 좋은 다른 후보가 없는 34개를 Pareto 전선으로 삼았다. 이 가운데 hERG·AMES·DILI 최댓값이 0.45 이하인 20개에서 logS 경계(−4 ±0.70)에 걸린 7개를 뺀 13개가 남았다. 13개는 골격이 모두 달라서 골격당 대표 하나만 두는 규칙으로 빠진 후보는 없었다. 이 규칙은 과제의 목표가 서로 다른 골격이기 때문에 같은 골격에서는 CNNscore가 가장 높은 분자 하나(동점이면 ChEMBL ID 순)만 대표로 쓰도록 정한 것이며, ‘서로 다른 골격’은 계산이 찾아낸 다양성이 아니라 이 규칙이 만든 결과다. 13개에서 CNNscore 상위 5개를 골랐다.

![도킹 점수가 있는 후보에서 최종 후보 5개까지](experiment/results/report_figures/selection_steps.png)

그림은 왼쪽에서 오른쪽으로 후보가 줄어드는 과정이고, 칸 위의 숫자가 그 단계에서 남은 후보 수이다. 주황 칸은 분석자가 정한 값이 들어간 단계이고 초록 칸이 최종 후보이다.

대표를 CNNscore로 고른 근거는 약하다. 두 대조에서 CNNscore와 affinity의 AUC가 거의 같아 어느 쪽이 낫다고 할 수 없었고, 다른 점수로 13개를 자르면 목록이 달라져 affinity 상위 5개는 두 개만, 예측 pIC50 상위 5개는 한 개만 겹친다. 5개는 우열의 증거가 아니라 검토 분량에 맞춘 절단이고 13개 골격은 동등한 후보 풀이다. 5개 모두 실측 IC50가 없고 pIC50는 예측값이다.

![용해도 필터에서 규칙 A와 규칙 B의 차이](experiment/results/report_figures/rule_ab_flow.png)

그림은 용해도 필터에서 규칙 A와 규칙 B가 어떻게 갈라지는지 보여 준다. 후보 분자는 왼쪽 세로선을 따라 ①②③ 순서로 조건을 확인하고, 오른쪽 두 열은 같은 조건에서 규칙 A와 규칙 B가 각각 통과시키는지 탈락시키는지를 나타낸다. 두 규칙의 결과가 다른 줄은 노란 배경의 ③번 하나뿐이며, 예측 logS가 −4 미만이면서 용해도 모델의 학습 범위 밖인 분자를 규칙 A는 탈락시키고 규칙 B는 ‘용해도 미검증’ 표시만 붙여 남긴다.

규칙 B는 규칙 A에서 학습 범위 밖 분자의 탈락만 없앤 것이다. 용해도 필터를 점검하다 결함을 찾았다. 알려진 DPP-4 활성 2,244개(도킹과 무관한 양성 대조)에서 용해도 모델 학습 범위 안 통과율이 범위 밖보다 훨씬 높았다. 그래서 예측 logS가 −4 미만이더라도 ESOL 기술자 범위(6개 기술자의 1~99 백분위 상자) 밖이면 탈락시키지 않고 ‘용해도 미검증’ 표시만 붙였다. 범위 밖 분자 78,177개 중 이로 탈락했던 68,697개를 다시 평가해 경구 우선 229개를 얻고 같은 설정으로 도킹해 193개 점수를 확보했다. 재선정 결과 최종 5개는 1차와 같았다.

![알려진 DPP-4 활성의 규칙 A 용해도 필터 통과율](experiment/results/report_figures/rule_ab_passrate.png)

그림은 알려진 DPP-4 활성이 규칙 A의 용해도 필터를 통과한 비율이다. 왼쪽 막대는 용해도 모델의 학습 범위 안, 오른쪽 막대는 범위 밖의 분자이고, 막대가 높을수록 통과가 잘 된 것이다. 같은 활성 분자인데도 범위 밖에서만 많이 탈락했으므로, 이것이 규칙 B로 고친 근거이다.

아래 그림은 최종 후보 5개, 사후 추가 2개, 예비 1개의 구조이고, 색칠한 부분이 각 분자의 골격이다. 그림의 S1~S8은 표의 골격 열과 같은 번호이며 8개의 골격은 서로 다르고, 여덟 분자 사이의 구조 유사도(Morgan 지문 Tanimoto)도 모두 0.24 이하로 낮다. 점수와 선정 이유는 그 아래 표에 있다.

![최종 후보 구조](experiment/results/finalist_review/structures.png)

[표] 최종 후보
| ID | 골격 | 구분 | 전하 | CNNscore | affinity | 예측 pIC50 | ADMET 최대 | 선정 또는 보류 이유 |
|---|---|---|---|---|---|---|---|---|
| CHEMBL4990373 | S1 | priority | +1 | 0.965 | −7.41 | 6.60 | 0.20 | 아민, CNN·affinity 상위권, ADMET 0.20 최저, 모든 민감도 기준 선정 |
| CHEMBL4983542 | S2 | priority | +1 | 0.950 | −6.83 | 5.99 | 0.37 | 아민, 중원자 18, hERG 0.37, SMILES 입체 미지정, seed 반복 CNN 0.907~0.953 |
| CHEMBL3463330 | S3 | additional | 0 | 0.971 | −8.68 | 6.00 | 0.38 | 중성, CNN·affinity 상위권, AMES 0.38 |
| CHEMBL36631 | S4 | additional | 0 | 0.959 | −8.95 | 7.17 | 0.43 | 중성 트라이펩타이드, 접촉 겹침 0.69, AMES·DILI 0.43 경계, 경구 분해 우려 |
| CHEMBL4247833 | S5 | hold | 0 | 0.951 | −6.44 | 8.32 | 0.34 | 중성, 중원자 13, pIC50 8.91 외삽 가능성, 음전하 상태 배제 못 함 |
| CHEMBL1558522 | S6 | reserve | 0 | — | — | 6.60 | — | 주 규칙의 6번째, 중성, 접촉 겹침 0.62 |
| CHEMBL3953432 | S7 | added | 0 | 0.974 | −6.63 | 6.03 | 0.43 | 사후 추가, 중성, 중원자 15, 8회 seed 반복 CNN 0.970±0.006, RMSD 최대 0.5 Å(8/8 재현), lactam 핵 SV2A 유사 |
| CHEMBL5075094 | S8 | added_caution | +1 | 0.953 | −7.44 | 7.32 | 0.33 | 사후 추가, +1, seed 반복 CNN 0.869±0.089, RMSD 최대 3.2 Å로 8회 중 6회만 2 Å 안, Dimorphite-DL pH 6.4~8.4 −1·0·+1 보여 전하 불확실 |

'구분'은 선정 규칙이 아니라 선정이 끝난 뒤의 추가 점검을 보고 붙인 판단이다. priority는 우려가 적어 먼저 검토할 후보, additional은 점수는 좋지만 우려가 한두 가지 있어 추가 검토가 필요한 후보, hold는 우려가 커서 뒤로 미룬 후보, reserve는 주 규칙의 6번째 예비다. added와 added_caution은 선정 뒤 제외 풀 도킹에서 같은 규칙의 상위 5개에 들어와 사후에 더한 후보이고, added_caution은 자세 재현이나 전하 상태에 우려가 있는 경우다.

모든 후보의 최고 CNN 자세는 포켓 안이었고(기준 리간드 중심에서 2.3~4.9 Å), 접촉 잔기 8~11개를 리나글립틴과 공유했다. seed를 1~8로 바꿔 되풀이해도 1위 자세는 2 Å 안에서 재현됐다(최대 1.38 Å). Open Babel로 pH 6.4~8.4를 훑어도 후보의 대표 상태는 한 종이고 pH 7.4와 같았으며, Dimorphite-DL [17](pH 7.4)이 준 전하도 도킹 입력과 같았다.

제외 풀 추가 도킹은 결과를 본 뒤의 사후 작업이다. 1차 선정에서 밀려난 분자에 같은 기준을 적용해 얻은 경구 우선 4,937개를 도킹해 4,461개의 점수를 얻었다. 같은 규칙 B로 1차 풀과 합친 9,327개에서 다시 고르면 새 후보 2개가 기존 2개를 밀어내지만, 기존 최종 5개와 예비 1개는 그대로 두고 새 2개를 사후에 더해 후보 7개와 예비 1개로 보고한다. 이는 규칙에 따른 상위 7개가 아니라 사후 결정이다.

## 6. 결론과 한계

경구 DPP-4 억제 후보 4,970개를 계산으로 도킹해 후속 검증 우선 후보 5개와 예비 1개를 골랐고, 결과를 본 뒤 제외 풀을 추가로 도킹해 후보 2개를 사후에 더했다. 사후에 더한 2개는 우선순위가 아니라 사후 결정이다. 이 보고서가 말할 수 있는 결과는 ‘후속 검증 우선 후보’까지다.

- - 도킹 점수 변별력 약함 — 1차 AUC 0.557, 2차 0.593, 무작위 0.500 — 두 대조 모두 0.6 안팎.
- 예측 모델 학습 분포 안에서만 점검 — 용해도 MLP(MAE 0.70, R² 0.846), 활성 MLP(MAE 0.672, R² 0.498), ADMET-AI 정확도 미평가 — 범위 밖 알 수 없고, 활성·ADMET 필터 양성 대조 점검 안 함.
- ADMET 0.45는 분석자가 정한 값으로, 모델 통과 경계(0.5)나 문헌 표준이 아니며 0.30~0.50 민감도에서 목록이 달라진다.
- 2RGU 사슬 A, 고정 포켓, pH 7.4 대표 상태 하나로만 도킹. 준비 실패 297개는 점수 없는 것.
- 작은 분자 CNNscore 유리 경향(CNN-중원자 −0.37, affinity-중원자 −0.45) 있으나, 중원자만 가른 음성 대조 AUC 0.484로 무작위 이하라 점수만 크기 아님.
- 예측 pIC50 실측값 아님. 5개·예비 1개 모두 실측 IC50 없고, seed 10개 앙상블 CHEMBL4247833 7.25~8.91, CHEMBL3463330 5.24~6.75 등 범위 있어 통과 seed 따라 달라질 수 있음.
- - 후속 연구: 제외 풀 추가 도킹 준비 실패 476개 처리, 점수 변별력 개선, 용해도 필터 양성 대조 점검을 활성·ADMET 필터에도 수행, 실험 검증 필요.

확인하지 않은 내용: 실측 효능, 안전성, 다른 구조에서의 일관성, REINVENT, 실험 검증.

## 참고문헌

- [1] Eckhardt M, et al. (2007). BI 1356(리나글립틴)의 발견과 DPP-4 공결정 구조(2RGU). J Med Chem. https://doi.org/10.1021/jm701280z
- [2] McNutt AT, et al. (2021). GNINA 1.0: molecular docking with deep learning. J Cheminform. https://doi.org/10.1186/s13321-021-00522-2
- [3] Mendez D, et al. (2019). ChEMBL: towards direct deposition of bioassay data. Nucleic Acids Res. https://doi.org/10.1093/nar/gky1075
- [4] Delaney JS (2004). ESOL: Estimating aqueous solubility directly from molecular structure. J Chem Inf Comput Sci. https://doi.org/10.1021/ci034243x
- [5] Daina A, et al. (2017). SwissADME: a free web tool to evaluate pharmacokinetics, drug-likeness and medicinal chemistry friendliness. Sci Rep. https://doi.org/10.1038/srep42717
- [6] Swanson K, et al. (2024). ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries. Bioinformatics. https://doi.org/10.1093/bioinformatics/btae416
- [7] Lipinski CA, et al. (1997). Experimental and computational approaches to estimate solubility and permeability in drug discovery and development settings. Adv Drug Deliv Rev. https://doi.org/10.1016/S0169-409X(96)00423-1
- [8] Baell JB, Holloway GA (2010). New substructure filters for removal of pan assay interference compounds (PAINS) from screening libraries. J Med Chem. https://doi.org/10.1021/jm901137j
- [9] Bemis GW, Murcko MA (1996). The properties of known drugs. 1. Molecular frameworks. J Med Chem. https://doi.org/10.1021/jm9602928
- [10] Bickerton GR, et al. (2012). Quantifying the chemical beauty of drugs. Nat Chem. https://doi.org/10.1038/nchem.1243
- [11] Guasch L, et al. (2012). Identification of novel human dipeptidyl peptidase-IV inhibitors of natural origin (Part I): virtual screening and activity assays. PLoS ONE. https://doi.org/10.1371/journal.pone.0044971
- [12] Tanwar O, et al. (2014). Structure based virtual screening of MDPI database: discovery of structurally diverse and novel DPP-IV inhibitors. Bioorg Med Chem Lett. https://doi.org/10.1016/j.bmcl.2014.05.076
- [13] Ward RA, et al. (2005). Structure-based virtual screening for low molecular weight chemical starting points for dipeptidyl peptidase IV inhibitors. J Med Chem. https://doi.org/10.1021/jm0505866
- [14] RDKit: Open-source cheminformatics software. https://www.rdkit.org
- [15] Pedregosa F, et al. (2011). Scikit-learn: machine learning in Python. J Mach Learn Res 12:2825-2830. https://jmlr.org/papers/v12/pedregosa11a.html
- [16] O'Boyle NM, et al. (2011). Open Babel: an open chemical toolbox. J Cheminform. https://doi.org/10.1186/1758-2946-3-33
- [17] Ropp PJ, et al. (2019). Dimorphite-DL: an open-source program for enumerating the ionization states of drug-like small molecules. J Cheminform. https://doi.org/10.1186/s13321-019-0336-9
- [18] European Medicines Agency. Trajenta (linagliptin): EPAR, product information and summary. https://www.ema.europa.eu/en/medicines/human/EPAR/trajenta
- [19] UniProt Consortium. P27487 (DPP4_HUMAN), Dipeptidyl peptidase 4, Homo sapiens. https://www.uniprot.org/uniprotkb/P27487/entry
