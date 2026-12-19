# 【작성: 결과를 한 줄로 쓴 제목】

**Why?** 먹는 당뇨병약인 DPP-4 억제제의 후보를 실험 전에 계산으로 먼저 좁혀 후속 실험의 부담을 줄이기 위해서다.

**한 일.** 사람 DPP-4 억제 후보를 계산으로 골라 경구 우선 후보 4,970개를 도킹했다.

**후보 수.** 도킹 점수가 있는 4,673개에서 최종 후보 5개와 예비 1개를 골랐고, 결과를 본 뒤 제외 풀 4,461개를 추가 도킹해 후보 2개를 사후에 더했다.

**도킹 점수 검증.** 알려진 활성 분자와 물성이 비슷한 비교 분자를 같은 방식으로 도킹해 점수가 둘을 가려내는지 보았더니, 무작위(AUC 0.5)보다 조금 나은 0.6 안팎이라 구분 능력이 약했다.

**말할 수 있는 범위.** ‘후속 검증 우선 후보’까지이며 약효, 안전성, 신약 발견은 말할 수 없다.

## 1. 질병과 표적

【작성: 제2형 당뇨병과 DPP-4, 리나글립틴을 두세 문단으로. 리나글립틴의 허가와 임상 수치에는 [18], DPP-4 표적 정보에는 [19], 2RGU에는 [1]을 문장 옆에 붙인다. 출처 이름이나 URL은 본문에 쓰지 않는다. ‘이 수치는 후보 성적이 아니다’ 같은 군말과, 확인되지 않은 ‘기존 전처리 재사용’·‘EGFR 사례와 다른 질문’ 같은 말은 쓰지 않는다】

[표] 참조 구조 2RGU
| 항목 | 내용 | 출처 |
|---|---|---|
| 【작성】 | 【작성】 | 【작성】 |

【작성: 참조 구조 문단. 결정 리간드를 수용체에서 제거한 이유도 한 문단】

## 2. 후보 선별 흐름

【작성: 전처리 문단. 같은 골격이라도 다른 치환기는 중복이 아니라는 점까지】

![선별 깔때기](experiment/results/report_figures/screening_counts.png)

그림은 위에서 아래로 후보가 줄어드는 과정이다. 칸의 폭은 개수의 로그값에 비례하므로 폭이 절반이어도 개수가 절반이 아니고, 실제 개수는 칸 안의 숫자로 읽는다.

【작성: 순차 필터와 병렬 평가를 구분해서 설명하는 문단. 규칙 B 보정(경구 우선 +229)은 아래 단계표에 한 행으로 넣는다(단계표의 규칙 B 행 이름은 ‘규칙 B 보정(별도 경로)’로 쓴다)】

[표] 선별 단계와 사용한 모델
| 단계 | 남은 수 | 제외 수 | 기준 | 사용한 모델·도구 |
|---|---|---|---|---|
| 【작성】 | 【작성】 | 【작성】 | 【작성】 | 【작성】 |

## 3. 사용한 모델과 판단 기준

【작성: 절 전체 350자 이내. 모델마다 문단을 만들지 않는다. 어느 모델이 어느 단계에 쓰였는지 한두 문장과 기준값의 이유 한두 문장만 쓴다. 모델의 한계는 이 절에 쓰지 않는다. 7절 한계 목록에만 쓰고, 이 절의 마지막 줄에 ‘각 모델의 한계는 7절 결론과 한계에 적었다.’라고만 쓴다. 표는 모델마다 한 행이고 RDKit 전처리는 ‘모델과 선택 이유’ 표에만 한 행으로 넣는다. 한 칸은 한 줄로 쓴다. 입력, 출력, 설정, 성능 숫자는 아래 표에만 쓴다. 활성 MLP는 SKILL 9절 3번 항목의 작성 규칙 6개를 따른다  기준값의 이유도 쓴다: 예측 pIC50 6은 IC50 1 µM(1,000 nM)에 해당한다는 점, ADMET의 0.5는 점수의 절반을 경계로 삼은 값이고 5절의 0.45는 그보다 엄격하게 잡은 값이며 둘 다 보정된 확률이 아닌 편의 기준이라는 점】

[표] 모델과 선택 이유
| 모델 / 도구 | 입력 → 출력 | 선택 이유 |
|---|---|---|
| 【작성】 | 【작성: 한 줄. 판단 방향(클수록 좋은지)까지】 | 【작성: 한 줄】 |

[표] 모델 성능과 설정
| 모델 | 학습 / 평가 | 평가 성능 | 주요 설정 |
|---|---|---|---|
| 【작성】 | 【작성: 숫자만】 | 【작성: 숫자만】 | 【작성: 숫자만】 |

## 4. 도킹 결과와 점수 검증

【작성: 기준약 재도킹 한두 문장. 도킹에 쓴 조건(pH 7.4, 전하 +1)의 1위 자세 RMSD 1.526 Å를 검증 값으로 먼저 쓰고, 처음 시험한 중성 형태의 1.483 Å도 함께 쓴다. 둘 다 2 Å 미만이다. 아래 그림은 중성 형태의 자세라고 밝힌다】

![재도킹 1위 자세와 결정 자세의 겹침](experiment/results/redock_2rgu/overlay.png)

그림은 중성 형태로 처음 시험한 재도킹의 1위 자세이다. 파란 선은 실험으로 얻은 결정 구조의 리간드이고 주황 선은 GNINA가 1위로 꼽은 자세이다. 왼쪽은 위에서 본 평면(X–Y), 오른쪽은 옆에서 본 평면(X–Z)이며, 두 선이 겹칠수록 실제 결합 자세를 잘 재현한 것이다.

[표] GNINA 설정
| 설정 | 값 | 어디에 썼나 | 왜 이렇게 했나 |
|---|---|---|---|
| 【작성】 | 【작성】 | 【작성】 | 【작성】 |

【작성: 도킹 결과 문단. 성공, 준비 실패, 읽기 실패와 복구를 매끄러운 문장으로. 도킹 대상 조건은 글머리표로  도킹 대상 조건 글머리표 바로 앞 문장은 ‘도킹 대상은 먹는 약에 필요하다고 분석자가 정한 다음 성질을 모두 만족하는 후보이다.’로 쓴다】

![후보 도킹 산점도(a, 1차 규칙 기준 4,673개)와 대조 실험 ROC(b)](experiment/results/report_figures/docking_scatter.png)

그림의 (a)는 점수가 있는 후보 4,673개(1차 규칙 기준)를 한 점씩 찍은 것이다. 가로축은 affinity이고 축이 뒤집혀 있어 오른쪽일수록 예측 결합이 강하며, 세로축은 CNNscore라서 위쪽일수록 자세가 그럴듯하다. 그러므로 오른쪽 위가 두 점수가 모두 좋은 쪽이다. 주황 점은 Pareto 전선, 초록 마름모는 최종 후보 5개, 갈색 삼각형은 제외 풀 도킹 뒤 사후에 더한 후보 2개(4,673개에 속하지 않는다), 흰 사각형은 예비 후보이며, 최종 후보가 위쪽에 몰린 것은 CNNscore 순으로 5개를 잘랐기 때문이다. (b)는 알려진 활성과 비교 분자를 점수 순으로 세웠을 때 활성이 위쪽에 모이는지 보는 ROC 곡선이다. 점선 대각선이 무작위(AUC 0.500)이고 곡선이 대각선에서 멀수록 변별력이 크다. 점선 곡선은 1차 대조, 실선 곡선은 전하를 맞춘 2차 대조다.

【작성: 위 그림 읽는 법 문단은 그대로 두고, 그 뒤에 AUC 해석을 쓴다. 첫 문장은 ‘후보를 고르는 데 도킹 점수를 썼으므로, 이 점수가 알려진 활성과 그렇지 않은 분자를 가려내는지 먼저 시험했다. 결과는 변별력이 약했다.’로 시작한다. 1차 대조(CNNscore AUC 0.557)와 전하를 맞춘 2차 대조(0.593)의 AUC만 쓰고 효과가 약하다(AUC 0.6 안팎)는 점을 먼저 쓴다. 신뢰구간, 상위 10% 농축, 승률, 접촉 잔기 겹침, CNNscore ≥ 0.90 구간은 쓰지 않는다】

## 5. 최종 후보

【작성: 규칙 A 정의 한 단락. 첫 문장에 이 선정을 ‘규칙 A’라고 이름 붙이고 용해도 처리(예측 logS −4 미만 탈락, 용해도 모델의 학습 범위 밖 분자도 제외)를 정의한다. 학습 범위 밖은 한 문장으로 풀어 쓴다(SKILL 5번 규칙 B 항목의 정의를 따른다)】

【작성: 선정 네 단계 한 단락. 점수가 있는 4,673개에서 세 점수(CNNscore, affinity, 예측 pIC50)를 더하지 않고 따로 두고 ‘세 점수가 모두 더 좋은 다른 후보가 없는 것’을 Pareto 전선(34개)이라고 풀어 쓴다. hERG·AMES·DILI 최댓값 0.45 이하 20개, 예측 logS가 경계(−4 ±0.70)에 걸린 7개를 뺀 13개, CNNscore 상위 5개 순서로 쓴다. **13개는 골격이 이미 모두 달라서 ‘골격당 하나’ 규칙으로 제외된 후보가 없다고 쓴다(‘골격당 하나를 남겨 13개’처럼 쓰지 않는다).** 그 규칙은 과제의 목표가 서로 다른 골격이어서 같은 골격이면 CNNscore가 가장 높은 분자 하나(동점이면 ChEMBL ID 순)를 대표로 쓰도록 정한 것이고, ‘서로 다른 골격’은 이 규칙으로 만든 결과라고 쓴다】

![도킹 점수가 있는 후보에서 최종 후보 5개까지](experiment/results/report_figures/selection_steps.png)

그림은 왼쪽에서 오른쪽으로 후보가 줄어드는 과정이고, 칸 위의 숫자가 그 단계에서 남은 후보 수이다. 주황 칸은 분석자가 정한 값이 들어간 단계이고 초록 칸이 최종 후보이다.

【작성: 위 그림 다음 한 단락. ADMET 0.45는 분석자가 정한 값이며 0.30~0.50 민감도에서 목록이 달라졌다는 점(‘사전 고정’이라는 말도 ‘고정했다는 근거가 없다’는 말도 쓰지 않는다). 순위가 바뀐 예 하나. CNNscore로 5개를 자른 근거는 약하다고 쓰고, 근거로는 두 대조에서 CNNscore와 affinity의 AUC가 거의 같았다는 점, CNNscore가 재도킹에서 정답에 가까운 자세에 높은 값을 주었다는 점, 다른 점수로 자르면 목록이 달라진다는 점(affinity 상위 5개는 2개, 예측 pIC50 상위 5개는 1개만 같다)을 쓴다. 5개는 우열의 증거가 아니라 검토 분량을 맞춘 절단이고 13개가 동등한 후보 풀이라는 점, 5개 모두 실측 IC50가 없고 pIC50는 예측값이라는 점】

![용해도 필터에서 규칙 A와 규칙 B의 차이](experiment/results/report_figures/rule_ab_flow.png)

그림은 용해도 필터에서 규칙 A와 규칙 B가 어떻게 갈라지는지 보여 준다. 후보 분자는 왼쪽 세로선을 따라 ①②③ 순서로 조건을 확인하고, 오른쪽 두 열은 같은 조건에서 규칙 A와 규칙 B가 각각 통과시키는지 탈락시키는지를 나타낸다. 두 규칙의 결과가 다른 줄은 노란 배경의 ③번 하나뿐이며, 예측 logS가 −4 미만이면서 용해도 모델의 학습 범위 밖인 분자를 규칙 A는 탈락시키고 규칙 B는 ‘용해도 미검증’ 표시만 붙여 남긴다.

【작성: 규칙 B 보정 한 단락. 첫 문장은 ‘규칙 B는 규칙 A에서 학습 범위 밖 분자의 탈락만 없앤 것이다’로 시작한다. 용해도 필터 결함을 도킹과 무관한 양성 대조로 찾은 경위, 결과를 본 뒤 고친 규칙이라는 점, 229개 추가 도킹과 재선정에서 최종 5개가 같았다는 점, 규칙 B 후보의 점수가 1차 후보보다 낮았다는 점(SKILL 5번의 규칙 B 항목 수치만 사용하되, 활성의 통과율 두 수치는 아래 통과율 그림에만 쓰고 본문에는 ‘범위 밖이 범위 안보다 통과율이 크게 낮았다(아래 그림)’로만 쓴다)】

![알려진 DPP-4 활성의 규칙 A 용해도 필터 통과율](experiment/results/report_figures/rule_ab_passrate.png)

그림은 알려진 DPP-4 활성이 규칙 A의 용해도 필터를 통과한 비율이다. 왼쪽 막대는 용해도 모델의 학습 범위 안, 오른쪽 막대는 범위 밖의 분자이고, 막대가 높을수록 통과가 잘 된 것이다. 같은 활성 분자인데도 범위 밖에서만 많이 탈락했으므로, 이것이 규칙 B로 고친 근거이다.

아래 그림은 최종 후보 5개, 사후 추가 2개, 예비 1개의 구조이고, 색칠한 부분이 각 분자의 골격이다. 그림의 S1~S8은 표의 골격 열과 같은 번호이며 8개의 골격은 서로 다르고, 여덟 분자 사이의 구조 유사도(Morgan 지문 Tanimoto)도 모두 0.24 이하로 낮다. 점수와 선정 이유는 그 아래 표에 있다.

![최종 후보 구조](experiment/results/finalist_review/structures.png)

[표] 최종 후보
| ID | 골격 | 구분 | 전하 | CNNscore | affinity | 예측 pIC50 | ADMET 최대 | 선정 또는 보류 이유 |
|---|---|---|---|---|---|---|---|---|
| 【작성】 | 【작성】 | 【작성】 | 【작성】 | 【작성】 | 【작성】 | 【작성】 | 【작성】 | 【작성】 |

구분은 선정 규칙이 아니라 선정 후 추가 점검을 보고 붙인 판단이다. priority는 우려가 적어 먼저 검토할 후보, additional은 점수는 좋지만 우려가 한두 가지 있어 추가로 검토할 후보, hold는 우려가 커서 뒤로 미룬 후보, reserve는 주 규칙의 6번째 예비이다. added와 added_caution은 선정 뒤 제외 풀을 도킹했더니 같은 규칙의 상위 5개에 들어와 사후에 더한 후보이고, added_caution은 자세 재현이나 전하 상태에 우려가 있는 경우이다.

【작성: 자세 확인, seed 반복, 상태 점검 결과를 두세 문장으로】

【작성: 제외 풀 추가 도킹 한 단락(SKILL 5번 아래 ‘제외 풀 추가 도킹’ 항목의 수치만 사용). 결과를 본 뒤 한 사후 작업이라는 점, 4,937개 중 4,461개가 점수를 얻었다는 점, 같은 규칙으로 다시 고르면 새 후보 2개가 5위 안에 들고 기존 2개가 밀려나지만 기존 후보를 지우지 않고 사후에 2개를 더해 후보 7개와 예비 1개로 보고한다는 점, 이것이 규칙 상위 7개가 아니라는 점을 쓴다. 단계표에는 ‘제외 풀 추가 도킹(사후, 별도 경로)’ 한 행을 넣는다】

## 6. 신규 구조 생성(REINVENT)

【작성: 생성 방법 한 단락. 이 절이 선택 확장이라는 점을 첫 문장에 쓴다. REINVENT4의 Mol2Mol 사전학습 모델로 **sampling**만 했고 보상 함수를 쓰는 강화학습(staged_learning)은 하지 않았다는 점, 시드는 최종 후보 8개와 기준약 리나글립틴을 합한 9개라는 점, 시드당 1,000개씩 뽑아 유효하고 서로 다른 분자 4,697개를 얻었다는 점을 쓴다. **생성물을 위해 새로 만든 기준은 없다**고 쓴다(SKILL 10번의 생성 항목 수치만 사용)】

![REINVENT 생성물의 선별 깔때기](experiment/results/reinvent/reinvent_funnel.png)

그림은 생성한 분자가 본 선별과 같은 단계를 거치며 줄어드는 과정이고, 칸 안의 숫자가 그 단계에서 남은 분자 수이다. 칸의 너비는 개수의 로그값에 비례한다. 둘째 칸의 ‘새 분자’는 입체화학까지 같은 분자만 제외한 수이다.

【작성: 신규성 판정 한 단락. 생성물이 시드·ChEMBL과 겹치는지 두 가지로 셌다고 쓴다. 입체화학까지 정확히 일치하는 것만 제외하면 4,679개, 입체화학을 무시하고 비교해도 일치가 없는 것은 4,566개이며 **두 수를 모두 쓰고 어느 기준인지 밝힌다.** 차이 113개는 알려진 구조에 입체 표기만 다른 분자라고 한 문장으로 설명한다. 생성물에는 GEN으로 시작하는 자체 ID를 붙였고 **ChEMBL ID를 새로 지어내지 않았다**고 쓴다】

![생성 분자의 도킹 점수와 시드 후보의 위치](experiment/results/reinvent/reinvent_scatter.png)

그림은 도킹에 성공한 생성 분자 1,444개의 점수 분포이고, 가로축은 affinity(왼쪽일수록 약하고 오른쪽일수록 강하다), 세로축은 CNNscore이다. 초록 마름모가 시드로 쓴 후보 8개, 주황 세모가 본 선별과 같은 네 단계를 통과한 생성 분자이고, 회색 점이 나머지이다.

【작성: 선별 결과 한 단락. **본 선별과 같은 네 단계를 같은 상수로 적용했다**는 점을 먼저 쓰고(Pareto 전선 → ADMET 최대 0.45 이하 → 예측 logS 경계 제외 → 골격당 하나), 1,444개에서 31, 23, 21, 16개로 줄고 마지막에 시드의 입체이성질체 1개(GEN00002)를 신규로 세지 않아 15개가 남았다고 쓴다. 15개의 골격이 모두 다르다는 점, 시드 9개 중 4개만 살아남은 생성물을 냈다는 점, 생성물의 affinity 최저값이 시드 최저값보다 낮았다는 점을 쓴다(SKILL 10번 수치만 사용)】

[표] REINVENT 생성 후보
| 생성 ID | 유래 시드 | 시드와 유사도 | CNNscore | affinity | 예측 pIC50 | ADMET 최대 |
|---|---|---|---|---|---|---|
| 【작성】 | 【작성】 | 【작성】 | 【작성】 | 【작성】 | 【작성】 | 【작성】 |

표는 CNNscore 상위 8개만 쓰고 15개 전체는 `experiment/results/reinvent/selection.csv`에 있다. ‘유래 시드’ 열이 생성물과 원래 후보를 잇는 열이며, ‘시드와 유사도’는 Morgan 지문 Tanimoto이다. 15개의 골격은 서로 다르므로 골격 열은 두지 않았다.

【작성: 이 절의 한계 한 단락. 생성물은 설계 구조이고 합성이나 실험으로 확인하지 않았다는 점, 점수가 모두 예측값이라는 점, 생성물이 시드를 닮게 만들어지므로 활성 모델이 유리하게 작동할 수 있다는 점을 쓴다. 다만 유사도와 예측 pIC50의 상관은 0.02로 거의 없었고 **통과율**만 시드와 닮을수록 올라갔다(유사도 0.5 미만 63.3%, 0.9 이상 94.7%)는 측정 결과를 근거로 함께 쓴다】

## 7. 결론과 한계

【작성: 결론 한 단락. ‘후속 검증 우선 후보’까지만 말한다. 사후 추가 후보 2개는 우선순위가 아니라 사후 결정이라고 한 문장으로 구분한다】

- 【작성: **한계는 6줄 이하**이고 한 줄은 70자 이내다. 각 줄은 ‘요점 — 어디서 나오는지 — 어디까지 했는지’ 세 가지만 쓰고 숫자는 항목당 하나 이하. 성격이 같은 것은 한 줄로 묶는다. 3절에서 옮긴 용해도 MLP, 활성 MLP, ADMET-AI, GNINA의 한계를 포함한다. 용해도 필터에서만 양성 대조 점검을 했고 활성·ADMET 필터는 하지 않았다는 점도 한 항목으로 쓴다. 최종 후보 사이의 구조 유사도는 낮게 측정됐으므로 ‘서로 비슷하다’는 한계는 쓰지 않는다】
- 【작성: 후속 연구 한 줄. 제외된 분자 중 추가 도킹에서 준비에 실패한 476개의 처리, 점수 변별력 개선, 용해도 필터에 쓴 양성 대조 점검을 활성·ADMET 필터에도 수행, 실험 검증】

【작성: 확인하지 않은 내용을 한 문장으로】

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
