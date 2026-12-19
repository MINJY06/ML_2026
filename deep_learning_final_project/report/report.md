# 경구 DPP-4 억제 후보 스크리닝: 우선군 4,970개 도킹에서 후속 검증 후보 5개 선별

**Why?** 먹는 당뇨병약인 DPP-4 억제제의 후보를 실험 전에 계산으로 먼저 좁혀 후속 실험의 부담을 줄이기 위해서다.

**한 일.** 사람 DPP-4 억제 후보를 계산으로 골라 경구 우선 후보 4,970개를 도킹했다.

**후보 수.** 도킹 점수가 있는 4,673개에서 최종 후보 5개와 예비 1개를 골랐고, 결과를 본 뒤 제외 풀 4,461개를 추가 도킹해 후보 2개를 사후에 더했다.

**도킹 점수 검증.** 알려진 활성 분자와 물성이 비슷한 비교 분자를 같은 방식으로 도킹해 점수가 둘을 가려내는지 보았더니, 무작위(AUC 0.5)보다 조금 나은 0.6 안팎이라 구분 능력이 약했다.

**말할 수 있는 범위.** '후속 검증 우선 후보'까지이며 약효, 안전성, 신약 발견은 말할 수 없다.

## 1. 질병과 표적

제2형 당뇨병에서는 인슐린이 충분하지 않거나 효과적으로 작용하지 않아 혈당 조절이 어렵다. 식후 인크레틴은 혈당이 높을 때 인슐린 분비를 돕고 DPP-4는 이를 분해한다. DPP-4 억제는 인크레틴 작용을 연장하고 인슐린 증가·글루카곤 감소를 통해 혈당 조절을 돕는다. 리나글립틴은 실제 허가된 경구 DPP-4 억제제다. 메트포르민 병용 24주 연구에서 HbA1c의 기저치 대비 변화가 리나글립틴군 −0.56%p, 위약군 +0.10%p였다[18]. 사람 DPP-4는UniProt P27487로 등록돼 있다[19].

[표] 참조 구조 2RGU
| 항목 | 내용 | 출처 |
|---|---|---|
| 구조 | 인간 DPP-4와 리나글립틴의 공결정 복합체(사슬 A) | [1] |
| 해상도 | 2.60 Å(X선 결정학), 등록 변이 없음 | [1] |
| 기준 리간드 | BI 1356(리나글립틴), 화학 성분 코드 356 | [1] |

결정 리간드(리나글립틴)를 수용체에서 제거하면 포켓이 이미 차 있어 새 분자가 들어갈 자리가 없고 점수가 왜곡된다. 제거한 리간드는 버리지 않고 탐색 상자의 위치와 크기를 정하는 기준과, 같은 리간드를 새로 만든 좌표에서 다시 도킹해 결정 자세를 재현하는지 확인하는 시험의 정답으로 썼다. 시작 좌표는 결정 좌표를 쓰지 않고 새로 생성해 정답을 미리 알려 주지 않았다.

## 2. 후보 선별 흐름

ChEMBL 37 CGP 성분 파일(2,897,819행)에서 주성분 canonical isomeric SMILES가 같은 것만 합치고 사전순 최소 ID를 대표로 사용했다. 같은 골격이라도 다른 치환기는 중복이 아니다. RDKit 2026.03.6으로 파싱해 고유 주성분 2,789,237개를 얻었고, Bemis–Murcko 골격 863,412종이 확인됐다[9,14].

![선별 깔때기](experiment/results/report_figures/screening_counts.png)

그림은 위에서 아래로 후보가 줄어드는 과정이다. 칸의 폭은 개수의 로그값에 비례하므로 폭이 절반이어도 개수가 절반이 아니고, 실제 개수는 칸 안의 숫자로 읽는다.

순차 필터로 물성·구조 조건을 통과한 279,407개에 용해도 MLP를 적용해 279,407개가 남았다. 같은 279,407개에 활성 MLP와 ADMET-AI를 병렬로 평가했고, 두 판정을 모두 통과한 5,740개에서 경구 우선 조건(장 흡수·생체이용률 ≥ 0.5, CYP3A4 억제 ≤ 0.5)을 만족하는 4,970개를 1차 도킹 대상으로 삼았다. 나머지 770개는 활성이 낮아서 뺀 것이 아니라 보류했다. 규칙 B 보정(별도 경로)은 용해도 모델 학습 범위 밖 분자 68,697개를 탈락시키지 않고 추가 도킹해 229개를 얻었고, 재선정한 최종 5개는 1차와 같았다.

[표] 선별 단계와 사용한 모델
| 단계 | 남은 수 | 제외 수 | 기준 | 사용한 모델·도구 |
|---|---|---|---|---|
| 원본 ID 레코드 | 2,897,819 | — | — | ChEMBL 37 CGP [3] |
| 고유 주성분 구조 | 2,789,237 | 108,567 | canonical isomeric SMILES 중복 제거 | RDKit [14] |
| 고리 골격 존재 | 2,766,621 | 22,616 | Bemis–Murcko 골격, 비고리 제외 | RDKit [9] |
| Ro5 위반 ≤1 | 2,394,564 | 372,057 | 분자량>500, cLogP>5, HBD>5, HBA>10 각각 위반 1건 | RDKit [7] |
| 150 ≤ 분자량 ≤ 500 | 2,157,778 | 236,786 | 분자량 범위 | RDKit [14] |
| 중원자 10~40 | 2,157,343 | 435 | 중원자 수 범위 | RDKit [14] |
| PAINS 경고 없음 | 2,038,164 | 119,179 | PAINS 하위구조 경고 없음 | RDKit [8] |
| 골격별 대표 ≤2 | 845,689 | 1,192,475 | 골격당 최대 2개, QED 내림차순[10] | RDKit [9] |
| 예측 logS ≥ −4.0 | 279,407 | 566,282 | 용해도 MLP 예측 logS 기준, SwissADME moderately soluble 경계[5] | 용해도 MLP [4] |
| 활성: 예측 pIC50 ≥ 6 | 85,370 | — | DPP-4 활성 가능성, IC50 1 µM 이하에 해당 | 활성 MLP [3] |
| 안전성: hERG·AMES·DILI ≤ 0.5 | 25,783 | — | 세 독성 위험 점수 모두 0.5 이하 | ADMET-AI [6] |
| 병렬 평가: 활성·안전성 모두 통과 | 5,740 | — | 두 조건 동시 만족(독립 집계) | 활성 MLP + ADMET-AI |
| 경구 우선: HIA·BA ≥ 0.5, CYP3A4 ≤ 0.5 | 4,970 | 770 | 장 흡수·생체이용률 높고 CYP3A4 억제 약함 | ADMET-AI [6] |
| 규칙 B 보정(별도 경로) | 229 | — | 학습 범위 밖 68,697개 탈락 면제, 경구 우선 통과 | 용해도 MLP + ADMET-AI |

## 3. 사용한 모델과 판단 기준

용해도 MLP는 ESOL 실측 logS로 학습한 회귀 모델로, 물성 필터 통과 279,407개에 적용해 예측 logS ≥ −4.0을 기준으로 삼았다[4]. 활성 MLP는 ChEMBL DPP-4 실측 pIC50로 학습해 예측 pIC50 6 이상(IC50 1 µM)을 작업 기준으로 삼았다[3]. ADMET-AI는 6개 분류 점수를 예측해 hERG·AMES·DILI는 0.5 초과 제외, HIA·생체이용률·CYP3A4는 경구 우선 조건으로 썼다[6]. GNINA는 CNNscore(높을수록 자세가 그럴듯함)와 affinity(낮을수록 강한 예측)를 출력했다[2]. 0.5와 0.45는 보정된 확률이 아닌 편의 기준이다. 

[표] 모델과 선택 이유
| 모델 / 도구 | 입력 → 출력 | 선택 이유 |
|---|---|---|
| 용해도 MLP | 분자량·cLogP·HBD·HBA·TPSA·회전결합 수 → logS 예측(클수록 용해도가 좋음) | 저비용 물성 모델로 전수 선별 후 비싼 도킹을 나중에 수행하려고[4,5] |
| 활성 MLP | Morgan 지문(radius 2, 1024비트) → 예측 pIC50(클수록 활성이 강함) | ChEMBL DPP-4 실측 IC50로 학습한 회귀 모델로 활성 가능성을 먼저 걸러 도킹 대상을 줄이려고[3] |
| ADMET-AI | SMILES → 6개 분류 점수(hERG·AMES·DILI는 클수록 우려, HIA·BA는 클수록 좋음, CYP3A4는 클수록 억제 우려) | 대규모 화합물 라이브러리에 사전학습 모델을 실행해 위험 신호를 선별하려고[6] |
| GNINA | 수용체·리간드 3D → CNNscore(높을수록 자세가 그럴듯함), affinity(kcal/mol, 낮을수록 강한 예측) | 신경망 자세 평가와 경험적 도킹 점수를 함께 제공해서[2] |
| RDKit | SMILES → 파싱, 골격, 물성·지문 계산 | 전처리 도구로 구조 처리와 기술자 계산에 사용[14] |

[표] 모델 성능과 설정
| 모델 | 학습 / 평가 | 평가 성능 | 주요 설정 |
|---|---|---|---|
| 용해도 MLP | 1,025 / 103 | MAE 0.70, R² 0.846 | MLP(32,16), 조기 종료, seed 13 [4][15] |
| 활성 MLP | 3,229 / 656 | MAE 0.672, R² 0.498 | Morgan radius 2/1024비트, MLP(128,32), seed 13 [3][15] |
| ADMET-AI | 사전학습(재학습 안 함) | 이번 평가 안 함 | 6개 분류 모델, 279,407개 + 규칙 B 68,697개에 실행[6] |
| GNINA | 1개 재도킹(2RGU) | RMSD 1.526 Å, CNNscore 0.8856 | Docker v1.3.3, seed 13, autobox_add 4, exhaustiveness 8, pH 7.4[1,2] |

## 4. 도킹 결과와 점수 검증

기준약 리나글립틴을 GNINA 설정표의 조건으로 다시 도킹한 결과 1위 자세 RMSD는 1.526 Å로 2 Å 미만이었다(CNNscore 0.8856, affinity −9.31 kcal/mol). 처음 시험한 중성 형태(전하 0)에서도 1위 자세 RMSD 1.483 Å로 2 Å 미만이었다(CNNscore 0.8836, affinity −9.66 kcal/mol). 둘 다 GNINA의 자세 재현 기준(RMSD < 2 Å)을 충족했다[2].

![재도킹 1위 자세와 결정 자세의 겹침](experiment/results/redock_2rgu/overlay.png)

그림은 중성 형태 재도킹의 1위 자세이다. 파란 선은 결정 리간드, 주황 선은 GNINA 1위 자세. 왼쪽 X–Y, 오른쪽 X–Z 평면이며 두 선이 겹칠수록 결합 자세 잘 재현.

[표] GNINA 설정
|설정|값|어디에 썼나|왜 이렇게 했나|
|---|---|---|---|
|도킹 프로그램|GNINA v1.3.3, Docker|모든 도킹|버전·실행 환경 고정. CNNscore는 GNINA 신경망의 자세 평가[2]|
|GPU|NVIDIA RTX 4060|후보 4,970개, 대조 600개|4,970개 도킹 위해 GPU 사용. CPU-GPU CNNscore 차이 0.0004 이하|
|seed|13|모든 도킹|무작위 탐색 고정으로 재실행 시 같은 결과. 최종 후보는 seed 1~8로 확인|
|autobox_add|4 Å|탐색 상자|결정 리간드 둘레보다 4 Å 넓게 잡아 포켓 전체 덮음|
|exhaustiveness|8|탐색 철저도|값 클수록 탐색 철저. GNINA 기본값으로 4,970개 처리와 절충|
|num_modes|9|저장 자세 수|상위 9개 저장해 순위별 점수 확인. 후보 점수는 CNNscore 최고값|
|3D 입력|Open Babel pH 7.4 → RDKit 2026.03.6 → MMFF|모든 후보|혈액 pH 7.4 대표 전하 상태로 도킹. RDKit은 버전에 따라 배좌가 달라 2026.03.6으로 고정[14,16]|



후보 4,970개를 모두 도킹한 결과 4,658개는 정상 종료, 297개는 3차원 구조 생성 단계에서 실패, 15개는 도킹 후 결과 파일 읽기 오류였다. 마지막 15개는 GNINA가 정상 종료했고 RDKit이 설폭사이드 표기([S+][O-])를 거부해 CNNscore 최고 자세를 직접 읽어 복구했다. 점수가 있는 후보는 4,673개이며 이후 분석의 분모로 쓴다. 준비 실패 297개는 점수가 없는 것이지 0점이 아니므로 비교에서 제외했다. 실패 원인은 Open Babel pH 7.4 SMILES를 RDKit이 읽지 못한 경우 229개, 3차원 생성 실패 55개, MMFF 최적화 실패 9개, 부모/입체 변화 4개였다[14,16].

![후보 도킹 산점도(a, 1차 규칙 기준 4,673개)와 대조 실험 ROC(b)](experiment/results/report_figures/docking_scatter.png)

그림의 (a)는 점수가 있는 후보 4,673개(1차 규칙 기준)를 한 점씩 찍은 것이다. 가로축은 affinity이고 축이 뒤집혀 있어 오른쪽일수록 예측 결합이 강하며, 세로축은 CNNscore라서 위쪽일수록 자세가 그럴듯하다. 오른쪽 위가 두 점수가 모두 좋은 쪽이다. 주황 점은 Pareto 전선, 초록 마름모는 최종 후보 5개, 갈색 삼각형은 제외 풀 도킹 뒤 사후에 더한 후보 2개(4,673개에 속하지 않는다), 흰 사각형은 예비 후보이다. (b)는 알려진 활성과 비교 분자를 점수 순으로 세웠을 때 활성이 위쪽에 모이는지 보는 ROC 곡선이다. 점선 대각선이 무작위(AUC 0.500)이고 곡선이 대각선에서 멀수록 변별력이 크다. 점선은 1차 대조, 실선은 전하를 맞춘 2차 대조다.

후보를 고르는 데 도킹 점수를 썼으므로, 이 점수가 알려진 활성과 그렇지 않은 분자를 가려내는지 먼저 시험했다. 결과는 변별력이 약했다. 1차 대조(CNNscore AUC 0.557)와 전하를 맞춘 2차 대조(0.593) 모두 AUC가 0.6 안팎으로 효과가 약했다. 무작위 기준선은 0.500이다. 중원자 수만으로 활성과 비교 분자를 가르면 AUC 0.484로 무작위(0.500) 이하여서 점수가 크기만 재는 것은 아니다.

## 5. 최종 후보

이 선정을 '규칙 A'라고 부른다. 규칙 A는 용해도 처리로, 예측 logS가 −4보다 낮으면 탈락시키고(용해도 필터), 최종 선정에서는 용해도 모델의 학습 범위 밖 분자도 뺐다. 학습 범위 밖은 용해도 모델이 학습한 분자의 분자량·cLogP·HBD·HBA·TPSA·회전결합 수 범위(1~99백분위 상자)를 벗어난 분자로, 모델이 믿을 만한 예측을 못 하는 분자이다.

점수가 있는 4,673개에서 세 점수를 더하지 않고 따로 두고 '세 점수가 모두 더 좋은 다른 후보가 없는 것'을 Pareto 전선이라고 부른다. 13개는 골격이 이미 모두 달라서 '골격당 하나' 규칙으로 제외된 후보가 없다. 그 규칙은 과제의 목표가 서로 다른 골격이어서 같은 골격이면 CNNscore가 가장 높은 분자 하나(동점이면 ChEMBL ID 순)를 대표로 쓰도록 정한 것이고, '서로 다른 골격'은 이 규칙으로 만든 결과이다.

![도킹 점수가 있는 후보에서 최종 후보 5개까지](experiment/results/report_figures/selection_steps.png)

그림은 왼쪽에서 오른쪽으로 후보가 줄어드는 과정이고, 칸 위의 숫자가 그 단계에서 남은 후보 수이다. 주황 칸은 분석자가 정한 값이 들어간 단계, 초록 칸이 최종 후보이다.

ADMET 0.45는 분석자가 정한 값이고, 0.30~0.50 민감도에서 목록이 달라진다. 대표를 CNNscore로 고른 근거도 약하다. 두 대조에서 CNNscore와 affinity의 AUC가 거의 같아 어느 쪽이 낫다고 할 수 없었고, CNNscore는 재도킹에서 정답에 가까운 자세에 0.8856을 주었다. 다른 점수로 자르면 목록이 달라져 affinity 상위 5개는 두 개만, 예측 pIC50 상위 5개는 한 개만 겹친다. 그러므로 5개는 우열의 증거가 아니라 검토 분량에 맞춘 절단이며, 13개 골격은 동등한 후보 풀이고 ADMET 컷에 따라 5개가 달라진다. 5개 모두 실측 IC50가 없고 pIC50는 예측값이다.

![용해도 필터에서 규칙 A와 규칙 B의 차이](experiment/results/report_figures/rule_ab_flow.png)

그림은 용해도 필터에서 규칙 A와 규칙 B가 어떻게 갈라지는지 보여 준다. 후보 분자는 왼쪽 세로선을 따라 ①②③ 순서로 조건을 확인하고, 오른쪽 두 열은 같은 조건에서 두 규칙이 각각 통과시키는지 탈락시키는지를 나타낸다. 결과가 다른 줄은 노란 배경의 ③번 하나뿐이며, 예측 logS가 −4 미만이면서 용해도 모델 학습 범위 밖인 분자를 규칙 A는 탈락시키고 규칙 B는 '용해도 미검증' 표시만 붙여 남긴다.

규칙 B는 규칙 A에서 학습 범위 밖 분자의 탈락만 없앤 것이다. 1차 선정 뒤 용해도 필터 점검하다 결함 발견. 알려진 DPP-4 활성 2,244개(도킹과 무관한 양성 대조)에서 ESOL 학습 범위 밖 화합물은 범위 안보다 통과율이 크게 낮았다(아래 그림). 그래서 규칙 B 적용해 학습 범위 밖이면 탈락시키지 않았다(78,177개 중 68,697개 대상). 같은 기준으로 경구 우선 229개를 얻었고 같은 설정으로 도킹했다(성공 193, 준비 실패 35). 재선정 결과 점수 있는 후보 4,866개, Pareto 39개, 골격 16개였고 최종 5개와 예비 1개는 1차와 같았다. 규칙 B 후보 CNNscore 중앙값 0.52(1차 0.68)였다.

![알려진 DPP-4 활성의 규칙 A 용해도 필터 통과율](experiment/results/report_figures/rule_ab_passrate.png)

그림은 알려진 DPP-4 활성이 규칙 A의 용해도 필터를 통과한 비율이다. 왼쪽 막대는 학습 범위 안, 오른쪽 막대는 범위 밖 분자이고, 막대가 높을수록 통과가 잘 된 것이다. 같은 활성 분자인데도 범위 밖에서 많이 탈락했으므로, 이것이 규칙 B로 고친 근거이다.

아래 그림은 최종 후보 5개, 사후 추가 2개, 예비 1개의 구조이고, 색칠한 부분이 각 분자의 골격이다. 그림의 S1~S8은 표의 골격 열과 같은 번호이며 8개 골격은 서로 다르고, 여덟 분자 사이의 구조 유사도(Morgan 지문 Tanimoto)도 모두 0.24 이하로 낮다. 점수와 선정 이유는 그 아래 표에 있다.

![최종 후보 구조](experiment/results/finalist_review/structures.png)

[표] 최종 후보
| ID | 골격 | 구분 | 전하 | CNNscore | affinity | 예측 pIC50 | ADMET 최대 | 선정 또는 보류 이유 |
|---|---|---|---|---|---|---|---|---|
| CHEMBL4990373 | S1 | priority | +1 | 0.965 | −7.41 | 6.60 | 0.20 | 양전하 아민, Glu205/206 접촉, ADMET 최대 0.20, ADMET 민감도 모두 선정 |
| CHEMBL4983542 | S2 | priority | +1 | 0.950 | −6.83 | 6.78 | 0.37 | 양전하 아민, Glu206/Tyr547/Tyr662 접촉, hERG 0.37, SMILES 입체 중심 미지정 |
| CHEMBL3463330 | S3 | additional | 0 | 0.971 | −8.68 | 6.19 | 0.38 | CNN·affinity 상위권, 중성, AMES 0.38 |
| CHEMBL36631 | S4 | additional_caution | 0 | 0.959 | −8.95 | 6.71 | 0.43 | affinity 최고, 접촉 겹침 0.69. 트라이펩타이드로 분해 우려, AMES·DILI 0.43 경계 |
| CHEMBL4247833 | S5 | hold | 0 | 0.951 | −6.44 | 8.91 | 0.34 | 중원자 13개, pIC50 외삽 가능성, Dimorphite-DL −1 출현[17] |
| CHEMBL3953432 | S6 | added | 0 | 0.974 | −6.63 | 6.03 | 0.36 | 제외 풀 도킹 뒤 상위 5개 진입. CNNscore 최고, 접촉 겹침 0.71, seed 8회 재현. pIC50 6.03으로 활성 근거 약함 |
| CHEMBL5075094 | S7 | added_caution | +1 | 0.953 | −7.44 | 7.32 | 0.33 | 제외 풀 도킹 뒤 상위 5개 진입. 양전하 아민, pIC50 7.32. seed 반복 자세 불안정(2 Å 이내 6/8) |
| CHEMBL1558522 | S8 | reserve | 0 | 0.946 | −6.74 | 6.82 | 0.32 | 주 규칙 6번째(예비). 중성, 소분자, 접촉 겹침 0.62 |



최고 CNN 자세가 포켓 안(기준 리간드 중심과 2.3~4.9 Å)이고 접촉 잔기 8~11개를 리나글립틴과 공유했다. Seed 1~8 반복 도킹에서 모든 후보의 1위 자세가 2 Å 안(최대 1.38 Å)에 재현됐다. Open Babel의 pH 6.4~8.4 21점 대표 상태는 후보 모두 1종이고 pH 7.4와 동일했다[16]. Dimorphite-DL(pH 7.4)이 도킹 입력과 같은 전하를 줬다[17].

제외 풀 추가 도킹은 1차 선정 뒤 한 사후 작업이다. 밀려난 분자들에 같은 기준 적용했더니 경구 우선 조건 만족 분자가 4,937개였고, 같은 설정(2RGU, 같은 포켓, GNINA v1.3.3 GPU, seed 13, pH 7.4)으로 도킹했다. 성공 4,426, 준비 실패 476, 읽기 실패 35 복구해 점수 있는 후보 4,461개 얻었다. 같은 규칙 B로 1차 풀(4,866개)과 합친 9,327개에서 다시 선정하면 최종 5개는 CHEMBL3953432, CHEMBL3463330, CHEMBL4990373, CHEMBL36631, CHEMBL5075094로 바뀌어 새 2개가 기존 2개 밀어낸다. 그러나 기존 5개와 예비 1개 그대로 두고 새 2개 사후 추가 후보로 더해 7개와 예비 1개로 보고한다. 이것은 규칙 상위 7개가 아니라 사후 결정이다.

## 6. 결론과 한계

후속 검증 우선 후보 5개(CHEMBL4990373, CHEMBL4983542, CHEMBL3463330, CHEMBL36631, CHEMBL4247833)와 예비 1개(CHEMBL1558522), 사후 추가 2개(CHEMBL3953432, CHEMBL5075094)를 보고했다. 사후 추가 2개는 제외 풀 추가 도킹 뒤 같은 규칙 적용 시 상위 5개에 들어와 사후에 더한 결정이다. 이 결과는 '후속 검증 우선 후보'까지이며 약효, 안전성, 신약 발견은 말할 수 없다. 선행 DPP-4 가상 선별 연구(Guasch 등 2012[11], Tanwar 등 2014[12], Ward 등 2005[13])는 실험 규모가 작아 직접 비교 대상은 아니다.

- 도킹 점수 변별력 약함. 1차 AUC 0.557, 2차 0.593, 무작위 0.500. 2차는 1차 본 뒤 추가
- 예측 모델 한계 — 용해도 0.70, 활성 0.672. 656개 중 371개 96.2% 6 통과, 범위 밖 불명
- 용해도 필터만 양성 대조 점검, 활성·ADMET 미점검. 규칙 B로 용해도 결함 고쳤으나 다른 필터 미점검
- ADMET 0.45는 분석자 정함, 목록 민감(0.30~0.50). 준비 실패 297개 점수 없음, 나쁜 점수 아님
- 작은 분자 CNNscore 유리(CNN·중원자 −0.37, aff·중원자 −0.45). 크기 AUC 0.48
- 단백질(2RGU) 고정 포켓·도킹. decoy ChEMBL, 비활성 미보장. 전하 불일치로 94% 아민, decoy 33%

후속 연구: 제외된 분자 중 추가 도킹에서 준비에 실패한 476개의 처리, 점수 변별력 개선, 용해도 필터에 쓴 양성 대조 점검을 활성·ADMET 필터에도 수행, 실험 검증.

확인하지 않은 내용: 실측 효능, 안전성, 다른 단백질 구조에서의 일관성, REINVENT 최적화, 실험 검증.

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
