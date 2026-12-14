---
name: dpp4-screening-report
description: 제2형 당뇨병 경구용 DPP-4 억제 후보 프로젝트의 근거 감사 및 Solar Pro 4 보고서 재생에 사용한다. 실제 계산과 선별 근거, 문헌 및 미실행 단계를 구분한다.
---

# 사용 순서와 중단 조건

1. 저장소 루트 기준 상대경로를 사용한다. 여기서 루트는 `deep_learning_final_project/` 폴더이다(ML_2026 저장소의 하위 폴더). 이 파일은 **보고서 본문이 아니라 보고서 작성 지침**이다. 대화나 사용자의 PC 절대경로에 의존하지 않는다. `references/수업근거와_실행가이드.md`는 수업·녹취 위치와 초기 계획, `references/DPP4_설계안.md`는 학습용 설계, `references/scaffold_results.txt`는 초기 전처리 기록이다. 계획서의 ‘앞으로 할 일’과 가상 후보 예시를 최신 실적으로 옮기지 않는다.
2. 아래 표의 실제 파일을 읽고 단계별 분모·분자·실패 수를 재계산한 뒤 서술한다. 이 지침의 숫자는 **대조용 스냅샷**이지 누락 파일을 대신하는 데이터가 아니다. Git에서 제외된 대형 파일은 자료 제공 경로/체크섬 또는 재생성 절차를 확인한다. 파일이 없거나 ID·집계가 다르면 해당 결과를 쓰지 말고 누락 파일·불일치 수치를 반환한다.
3. 근거 우선순위: 실제 계산 파일과 실행 코드 → 실험 구조·원 논문·공식 DB → 수업 예시 → 설계안. 특히 `experiment/filter_design.md`의 4A5S/N7F, `extract_pocket.py` 기본 3W2T/LF7은 이번 재도킹 구조가 아니다. 초기 설계의 PyTorch 용해도 모델이나 기준약 4종 도킹 계획도 실적이 아니다.
4. **최신 실적(이전 계획과 옛 93개 결과보다 우선).** 옛 파일럿 100개·93개·4종 사후 검토(CHEMBL5788958 등)는 폐기되어 이 저장소에 없다. 그 결론, ID, 분모(93, 100)를 보고서에 쓰지 않는다.
   - **도킹 대상:** 경구 우선군 **4,970개 전수**(`experiment/results/full4970/selection.csv`). 임의 상위 N 선택이 아니다. 조건은 5절의 `joint_predictions.csv`에서 `pass_joint=True` 그리고 HIA_Hou ≥ 0.5, Bioavailability_Ma ≥ 0.5, CYP3A4_Veith ≤ 0.5.
   - **도킹 결과:** `full4970/results.csv` 4,970행 = 성공 4,658 + 준비 실패 297 + 도킹 후 읽기 실패 15. 읽기 실패 15개는 GNINA가 정상 종료했고 RDKit이 설폭사이드 표기(`[S+][O-]`)를 거부한 것이라 `full4970/dock_failed_recovered.csv`에서 최고 CNN 자세로 복구했다. 그래서 **점수가 있는 후보는 4,673개**(분모)이다. 준비 실패 297개는 점수가 없고(0이 아님) 비교에서 제외한다. 사유는 `reason` 열: Open Babel pH SMILES를 RDKit이 거부(NoneType) 229, 3D 임베딩 실패 55, MMFF 실패 9, 부모/입체 변화 4.
   - **도킹 설정:** `scripts/dock_full4970.py`. GNINA Docker v1.3.3, GPU(RTX 4060), seed 13, 2RGU 결정 리간드 기준 autobox_add 4, exhaustiveness 8, 최대 9자세. 3D 입력 준비는 원래의 `scripts/pilot_ph74.py`의 `prep`(Open Babel pH 7.4)을 그대로 사용. **RDKit 2026.03.6 고정**(최신 RDKit은 같은 seed에서 다른 입체 배좌를 만들어 기준약 검사가 RMSD 2.39 Å로 실패했다). 기준약 검사 `full4970/gate_gpu.json`: RMSD 1.526 Å(< 2 Å), CPU 값과 일치. 이전 CPU 성공 112개를 같은 입력으로 GPU 재도킹해 CNNscore 차이 ≤ 0.0004, affinity 동일을 확인(`full4970/gpu_rerun_119/`). 점수가 있는 4,673행의 `backend`는 모두 gpu이고 CPU 값은 `cpu_cnnscore`, `cpu_affinity` 열에 남겼다.
   - **선정 규칙:** `scripts/final_selection.py`, 결과 `full4970/analysis/{scored_all.csv, selection_summary.json, selection_sensitivity.csv, selection_stdout.txt}`. CNNscore(높을수록 자세가 그럴듯함), −affinity(kcal/mol, 낮을수록 강한 예측), 예측 pIC50의 **세 점수를 합산하지 않고** Pareto 전선을 구한다(4,673개 중 **34개**). 이 중 max(hERG, AMES, DILI) ≤ **0.45**, logS 경계 아님, ESOL 범위 밖 아님인 후보에서 골격당 1개(**13개**), CNNscore 상위 **5개**가 최종 후보다. 0.45는 분석자가 정한 여유값이며 모델의 통과 경계(0.5)나 문헌 표준이 아니다. 이 값을 결과 보기 전에 고정했다는 기록은 없으므로 **‘사전 고정’이라고 쓰지 않고**, `selection_sensitivity.csv`의 0.30~0.50 민감도를 함께 보인다. 도킹 단독 순위(골격당 1개, CNNscore 상위 5개: CHEMBL3500857, CHEMBL3463330, CHEMBL3492440, CHEMBL4990373, CHEMBL3974540)와 비교한다. 세 개(3500857, 3492440, 3974540)는 Pareto 전선 밖이거나 ADMET 경계(3500857의 DILI 0.49)로 다중 기준 목록에서 빠진다.
5. **도킹 점수 자체의 검증(대조 실험).** `experiment/results/enrichment_dpp4/`, 스크립트 `scripts/enrich_{fetch_actives,select,dock,analyze,diagnose}.py`. ChEMBL DPP-4 활성(pIC50 ≥ 7) 중 구조 필터를 통과하고 골격이 다른 100개와, 물성(분자량, logP, HBD, HBA)을 맞춘 비교 분자(decoy) 500개를 같은 설정으로 도킹했다. DUD-E 서버가 응답하지 않아(502) ChEMBL에서 직접 만들었으므로 decoy가 실제 비활성이라는 보장은 없다. 도킹 성공 활성 94, decoy 485. **ROC AUC: CNNscore 0.557(95% 신뢰구간 0.488~0.628), affinity 0.568(0.505~0.628), 무작위 점수 0.562**. 즉 이 도킹 점수는 활성과 비슷한 크기의 일반 분자를 구별한다고 확인되지 않았다(`enrichment_summary.json`). 진단(`enrichment_diagnostics.csv`, 결과를 본 뒤의 탐색 분석이다): 활성의 94%가 양전하 아민이고 decoy는 33%이며 전하 하나만으로 AUC 0.80. 양전하 분자끼리는 CNN AUC 0.583. 기준 리간드와의 접촉 잔기 겹침(Jaccard)은 활성 0.52 대 decoy 0.42. CNNscore ≥ 0.90 구간은 활성 15, decoy 13(활성 비율 54%, 전체 16%)이지만 이 기준은 결과를 본 뒤 잡았고 개수가 적어 가설 수준이다. **이 결과를 최종 후보의 강한 한계로 반드시 쓴다.**
6. **최종 후보 5개와 예비 1개.** 근거표 `experiment/results/finalist_review/summary.csv`(모든 값의 출처), 그림 `finalist_review/structures.png`, 점검 파일 `full4970/analysis/{finalist_pose_check.csv, seed_repeat/seed_summary*.csv, protonation_crosscheck*.csv, ph_grid_finalists.csv, ph_grid_all.csv}`. 선정은 5번의 규칙(주 기준)이고, 아래 구분(priority, additional, hold)은 **선정 후 추가 근거를 보고 붙인 판단이며 선정 규칙이 아니다**.
   - 점검 내용: 최고 CNN 자세가 포켓 안(기준 리간드 중심과 2.3~4.9 Å)이고 접촉 잔기 8~11개를 리나글립틴과 공유. seed 1~8 반복 도킹에서 모든 후보의 1위 자세가 2 Å 안(최대 1.38 Å)에 재현됨(재현성이지 정확성이 아님). Open Babel의 pH 6.4~8.4 21점 대표 상태는 후보 모두 1종이고 pH 7.4와 동일(대표 상태이지 pKa 측정이나 미시상태 열거가 아님). Dimorphite-DL(pH 7.4)이 도킹 입력과 같은 전하를 줌. 같은 크기 구간 내 CNN 순위 상위(크기 효과만이 아님).
   - 후보별 요약(전하는 도킹 입력 기준): **CHEMBL4990373**(priority) +1 아민, CNN 0.965, affinity −7.41, pIC50 6.60, ADMET 최대 0.20, ADMET 기준 0.30~0.50 모두에서 선정, affinity는 같은 크기 구간 중간 수준. **CHEMBL4983542**(priority) +1 아민, CNN 0.950, affinity −6.83, 중원자 18, hERG 0.37, SMILES에 입체 중심 하나 미지정, seed 반복에서 CNN 0.907~0.953. **CHEMBL3463330**(additional) 중성, CNN 0.971, affinity −8.68, AMES 0.38, CNN과 affinity가 모두 상위권. **CHEMBL36631**(additional, 주의) 중성 트라이펩타이드 구조, CNN 0.959, affinity −8.95, 접촉 겹침 0.69, AMES·DILI 모두 0.43(경계), 경구 투여 시 분해 우려. **CHEMBL4247833**(hold) 중성, 중원자 13, pIC50 8.91은 외삽 가능성, 수산기 달린 고리 케톤이라 음전하 상태를 배제하지 못함(Dimorphite-DL 범위에서 −1 상태 출현). **CHEMBL1558522**(reserve) 주 규칙의 6번째, 중성, 접촉 겹침 0.62.
   - 구분의 근거: 알려진 DPP-4 활성 분자의 94%가 양전하 아민이므로 아민 후보 2개를 priority로 두고 중성 후보는 근거가 한 겹 적다고 쓴다(탈락이 아님). 후보의 실측 효능·순위를 주장하지 않는다.
7. **반드시 쓸 한계.** (a) 점수는 계산 추정이며 실측 효능이 아니고, 대조 실험에서 변별력이 확인되지 않았다. (b) 활성 모델 R² 0.498, MAE 0.672. 소분자의 높은 pIC50은 외삽일 수 있다. (c) ADMET 0.45 기준은 분석자가 정한 값이고 후보 목록이 이 값에 민감하다(민감도표). (d) 준비 실패 297개(6.0%)는 점수가 없고 결과가 없는 것이지 나쁜 점수가 아니다. (e) 읽기 실패 15개는 복구한 자세다. (f) 작은 분자가 CNNscore에서 유리한 경향(스피어만 상관: CNN-중원자 −0.37, affinity-중원자 −0.45). (g) 단백질 구조 하나(2RGU), 고정 포켓, 대표 상태 하나로만 도킹. (h) 대조 실험의 decoy는 ChEMBL 임의 분자이고 활성 94개로 표본이 작다. (i) REINVENT와 실험은 수행하지 않았다. 결론은 ‘후속 검증 우선 후보’까지이며 ‘신약 발견’이나 ‘억제함’이라고 쓰지 않는다.

## 1. 무엇을 찾고 왜 이 질병을 택했나

질문: **사람 DPP-4의 알려진 억제제 결합 부위에 결합할 가능성이 있고 경구 투여를 고려한 물성을 갖춘 서로 다른 화학 골격 중, 후속 실험을 먼저 할 분자는 무엇인가?** 경구는 개발 목표이지 경구 효능이 입증됐다는 뜻이 아니다.

제2형 당뇨병에서는 인슐린이 충분하지 않거나 효과적으로 작용하지 않아 혈당 조절이 어렵다. 식후 인크레틴은 혈당이 높을 때 인슐린 분비를 돕고 DPP-4는 이를 분해한다. DPP-4 억제는 인크레틴 작용을 연장하고 인슐린 증가·글루카곤 감소를 통해 혈당 조절을 돕는다. ‘DPP-4가 당뇨병을 일으킨다’가 아니다. 리나글립틴은 실제 허가된 경구 DPP-4 억제제다. 메트포르민 병용 24주 연구에서 HbA1c의 기저치 대비 변화가 리나글립틴군 −0.56%p, 위약군 +0.10%p였다. 이 수치는 후보 성적이 아니다. 출처: [EMA Trajenta, How does it work/What benefit](https://www.ema.europa.eu/en/medicines/human/EPAR/trajenta), [UniProt 사람 DPP4 P27487](https://www.uniprot.org/uniprotkb/P27487/entry).

질병을 택한 이유는 단순히 자료가 많아서가 아니다. **한 승인약에 대한 표적 기전, 임상 사용, 실험 결합 자세를 연결**할 수 있어 모델이 무엇을 맞혔는지 확인할 수 있다. 기존 ChEMBL 전처리를 재사용할 수 있고, EGFR 수업 예시와 다른 질문이다. 질병–표적 근거는 실제 확인한 출처를 해당 문장 옆에 붙인다. Open Targets 등 다른 DB를 인용하려면 실제 개별 항목에서 확인한다. 확인하지 않은 연관 점수 금지.

## 2. 수용체·리간드·해상도와 재도킹

- [2RGU](https://www.rcsb.org/structure/2RGU)는 ‘수용체 이름’이 아니라 **사람 DPP-4와 리나글립틴의 공결정 복합체**다. 수용체는 효소 DPP-4, 기준 리간드는 BI 1356(리나글립틴), 화학 성분 코드 `356`. 사슬 A/B 중 A 사용. 실험 좌표는 `auth A:901`, `label_asym_id G`의 [리간드 인스턴스 SDF](https://models.rcsb.org/v1/2rgu/ligand?auth_seq_id=901&label_asym_id=G&encoding=sdf). 화합물 사전의 이상적 좌표와 구별. [Eckhardt et al., 2007](https://doi.org/10.1021/jm701280z).
- 2RGU: X선 결정학, 2.60 Å, 등록 변이 없음. [1X70](https://www.rcsb.org/structure/1X70)은 2.10 Å로 더 높은 해상도이지만 변이가 등록되어 있다. 이번 연구는 변이 특이성이 아닌 등록 변이 없는 표적과 승인약 결합 위치에 관심을 두었다. Å 숫자가 작을수록 세부 구분이 좋지만 전체 해상도는 특정 원자의 위치 오차 또는 포켓의 국소 품질이 아니다. 보편적 도킹 합격선으로 2.60 Å를 제시하지 않는다. 필요시 [RCSB 품질 가이드](https://www.rcsb.org/docs/general-help/assessing-the-quality-of-3d-structures) 및 [2RGU 검증 보고서](https://files.rcsb.org/validation/view/2rgu_full_validation.pdf)를 확인한다.
- `experiment/scripts/redock_2rgu.py`, `experiment/results/redock_2rgu/{2RGU.pdb,native.sdf,receptor.pdb,start.sdf,settings.json,gnina.log,poses.sdf,poses.csv,overlay.png}`. 사슬 A 단백질 좌표를 추출하고 결정 리간드는 제거·별도 보관. 결정 포켓 위치를 사용하되 시작 리간드의 좌표는 RDKit으로 새로 생성 후 MMFF 최적화. GNINA Docker v1.3.3, CPU 4, seed 13, autobox_add 4, exhaustiveness 8, 최대 9자세. native와 pose의 중원자 RMSD는 단백질 좌표계에서 별도 최적 중첩 없이 계산했다. 맹검 포켓 발견 실험이 아니다.
- [McNutt et al., GNINA 1.0](https://doi.org/10.1186/s13321-021-00522-2)의 지표는 **1위 자세의 RMSD < 2 Å**. 알려진 포켓에서 문헌의 다수 표적 Top1 성공률 재도킹 73%, 교차 도킹 37%는 **우리 모델 성능이 아니다**. 우리 결과는 CNN pose score 1위가 1.483 Å로 해당 사례의 자세 재현 기준을 충족. RMSD를 보고 사후 선택하지 않았다. affinity는 경험적 도킹 점수(낮은 방향), CNNscore는 자세 평가(높은 방향), 어느 것도 실측 효능/안전성이 아니다. 기준약 −9.66 kcal/mol을 후보 합격선으로 쓰지 않는다.

|자세 순위|CNNscore|affinity kcal/mol|중원자 RMSD Å|
|---:|---:|---:|---:|
|1|0.8836|−9.66|1.483|
|2|0.8544|−9.33|2.164|
|3|0.8318|−9.07|2.978|
|4|0.8288|−9.41|3.527|
|5|0.6821|−8.29|2.303|
|6|0.6118|−9.31|2.003|
|7|0.5536|−7.90|3.907|
|8|0.4850|−8.11|2.257|
|9|0.4553|−7.71|8.676|

모두 같은 리간드다. 6위는 반올림 전 2 Å 초과. 본문에는 1위와 그림만 써도 되며 전체 값은 CSV로 연결한다.

## 3. 탐색 범위, 물성과 구조 다양성

ChEMBL 웹 전체 화합물 수와 내려받은 ChEMBL 37 구조 파일의 행 수를 혼동하지 말 것. 원본 ID별 골격 성공 2,872,725, 비고리 25,079, 실패 15. 고유 Murcko 골격 863,412종. 다중 조각 레코드 120,713. 원본 ID 집계와 이후 주성분 구조 단위 집계는 다르다. 주성분 canonical isomeric SMILES가 같을 때만 합치고 사전순 최소 ID를 대표로 사용. 입체정보 보존, 토토머 통합·전하 중화는 하지 않았다. 같은 골격이라도 다른 치환기는 중복이 아니다. 근거: `experiment/results/full/{summary.json,verification.json,failed_structures.csv}`, `experiment/results/deduplicated/{summary.json,unique_parents.csv,duplicate_ids.csv}`.

|단계(누적 조건)|남음|직전 대비 제외|
|---|---:|---:|
|원본 ID 레코드|2,897,819|—|
|고유 주성분 구조|2,789,237|중복 108,567 + 처리 실패 15|
|고리 골격 존재|2,766,621|22,616|
|Ro5 위반 ≤1|2,394,564|372,057|
|150 ≤ 분자량 ≤ 500|2,157,778|236,786|
|중원자 10~40|2,157,343|435|
|PAINS 경고 없음|2,038,164|119,179|
|골격별 대표 ≤2|845,689|1,192,475|

`experiment/results/screen/{counts.csv,summary_stage1_3.json,stage2_descriptors.csv,stage3_representatives.csv}`와 `experiment/scripts/filter_stage1_3.py`를 읽는다. 고유 구조를 다시 파싱한 실패는 0건. [Lipinski](https://doi.org/10.1016/S0169-409X(96)00423-1) MW>500, cLogP>5, HBD>5, HBA>10 각각 위반 1건. 물성 경험칙이지 활성 판정이 아니다. [PAINS](https://doi.org/10.1021/jm901137j)는 실험 간섭 가능 구조 경고이지 독성 결과가 아니다. 크기 범위, 고리 포함 및 PAINS 경고 제외는 이번 탐색 설계. 비고리 활성 물질도 놓칠 수 있다. [Bemis–Murcko 골격](https://doi.org/10.1021/jm9602928)별로 Ro5 위반 오름차순 → [QED](https://doi.org/10.1038/nchem.1243) 내림차순 → ChEMBL ID 오름차순. 골격당 최대 2개는 문헌 표준이 아니라 계산 예산과 계열 내 다양성의 절충. 물성 필터 후 632,977골격을 모두 보존했고 그중 212,712종은 두 번째 대표도 보존했다. 제외된 같은 계열 분자의 약효가 낮다는 뜻이 아니다. RDKit은 전처리 도구로 딥러닝 모델 수에 포함하지 않는다.

## 4. 용해도 MLP와 기준 민감도

[Delaney ESOL](https://doi.org/10.1021/ci034243x)의 **실측 logS**로 자체 MLP 회귀를 학습. 원 ESOL 식이나 SwissADME 웹 모델을 실행한 게 아니다. `experiment/scripts/stage4a_solubility.py`, `solubility_sensitivity.py`(같은 scripts 폴더), 수업 배포 자료를 복사한 `experiment/inputs/delaney-processed.csv`. MW, cLogP, HBD, HBA, TPSA, 회전결합 수 → StandardScaler + scikit-learn MLP(32,16), 조기 종료, 최대 1000회, seed 13. 골격 단위 GroupShuffleSplit, 1,025개 학습, 103개 평가, MAE 0.70 log 단위, R² 0.846. 저비용 물성 모델을 전수 적용한 뒤 비싼 도킹을 나중에 수행한다. cLogP는 logS가 아니다.

logS = log10(S in mol/L). −4 = 0.1 mmol/L. 기준은 수업 예시 보고서(이 저장소에는 포함하지 않음)의 용해도 기준을 따랐고; [SwissADME, Daina et al., Computational Methods](https://doi.org/10.1038/srep42717)의 moderately soluble/soluble 경계이기도 하다. 그 이상을 유지한다는 것은 **프로젝트 결정**이며 특정 질병의 약효 문턱이 아니다. 경구 투여에 필요한 용해도는 용량·pH·제형에 따라서도 달라진다.

|예측 logS 기준|통과/성공 845,689|통과율|
|---|---:|---:|
|≥ −4.5 (민감도)|413,753|48.92%|
|≥ −4.0 (주 분석)|279,407|33.04%|
|≥ −3.5 (민감도)|173,967|20.57%|

주 기준 미달 566,282, 실패 0. 기준 ± 평가 MAE 안에 유지 138,297 / 미달 190,559. 이는 개별 오차한계나 오분류 개수가 아니다. 입력 78,177개는 코드의 ESOL 특성 범위 경고(최소 한 특성이 ESOL 전체의 1~99백분위 밖); 별도 탈락 조건 아님. `experiment/results/screen/stage4a_{summary.json,solubility.csv,sensitivity.csv,heldout_pred.csv}` 확인. CSV 표시값은 반올림돼 있으므로 주 기준은 `pass_logS`, 민감도는 반올림 경계 복원 스크립트 출력으로 검산. **이후 두 예측은 동일한 주 기준 통과 집합에 각각 수행**했지 세 컷오프마다 세 번 돌리지 않았다.

## 5. DPP-4 활성과 ADMET: 같은 분모에서 별도 예측

`experiment/scripts/predict_pass4a.py`와 `experiment/results/screen/pass4a_models/`의 `chembl284_ic50.csv`, `activity_holdout.csv`, `activity_model.joblib`, `activity_summary.json`, `activity.csv`, `admet.csv`, `joint_predictions.csv` 확인. 출력은 ChEMBL ID로 결합. 279,407개가 고유하고 양쪽 결과와 `pass_logS=1` ID 집합이 같은지 확인한다. 평균 점수를 더해 단위가 다른 지표를 혼합하지 않는다.

**활성 모델**: [ChEMBL DPP-4 CHEMBL284](https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284). 정확한 `=` 관계, nM의 IC50를 수집하고 유효성 주석 있는 값·비양수 등 제거. 주성분별 pIC50 중앙값 사용. `pIC50 = 9 − log10(IC50 in nM)`. Morgan 지문 radius 2/1024 bit → MLP(128,32), seed 13, 조기 종료. 서로 다른 골격으로 학습 3,229 / 평가 656. 평가 MAE 0.672, R² 0.498. pIC50 ≥6은 예측 IC50 ≤1 µM을 우선한다는 작업 기준이지 활성 입증이 아니다. 실패 0, 통과 85,370(30.55%). 이 중 수집 실측 구조와 일치하지 않는 84,687. `in_training`과 `known_measured`를 구별. 평가용으로 보류된 구조도 이미 측정된 구조일 수 있다. 해당 자료에 없다는 것은 세계 최초라는 뜻이 아니다. 실험 조건이 다른 IC50의 혼합 및 새 골격 일반화 오차를 한계로 적는다.

**ADMET**: [ADMET-AI 원 논문](https://doi.org/10.1093/bioinformatics/btae416). 같은 279,407개 SMILES에 사전학습 모델을 실행, 모델의 6개 분류 점수를 ID에 연결. 1,000개 단위 파일에 저장했고 중단 후 이어 실행했다. `benchmark_stage4.json`(screen 폴더)은 500개 처리속도 시험이지 전체 결과가 아니다. 최종 여섯 값 모두 존재 279,407. 수치가 0.4라고 흡수율/부작용 발생률 40%라는 뜻이 아니다.

|원본 열|의미|실제 판정|
|---|---|---|
|hERG|심장 이온통로 억제 우려|>0.5 제외|
|AMES|Ames 변이원성 신호|>0.5 제외|
|DILI|약물성 간손상 신호|>0.5 제외|
|HIA_Hou|장 흡수 분류|<0.5 주의|
|Bioavailability_Ma|경구 생체이용률 분류|<0.5 주의|
|CYP3A4_Veith|CYP3A4 억제 분류(기질 여부 아님)|>0.5 주의|

왜 구분했나: 세 독성 관련 모델의 양성 분류를 보수적으로 피하되 경구 흡수·노출·상호작용에 대한 개별 예측 하나만으로 유망한 골격을 버리지 않기 위해서다. 장 흡수와 생체이용률은 동일하지 않으며 후자는 대사 등도 반영한다. CYP 억제 관련 실제 상호작용은 농도·병용약 등에 의존한다. 세 위험 점수 모두 ≤0.5라도 안전성이 검증된 것이 아니다. 0.5는 공통 임상 안전선이나 DPP-4 전용 최적값이 아니다.

- 활성만 85,370, ADMET 3개 제외 조건만 25,783: **독립 집계**이므로 단계도에서 연속 탈락으로 그리지 않는다. 교집합 **5,740**. 이 중 실측 자료와 구조 불일치 **5,652**, 일치 88. 비교 기준약·기존 실측과 향후 신규성 주장을 구분한다.
- 더 엄격한 경구 우선순위: 교집합에서 HIA와 생체이용률 ≥0.5 및 CYP3A4 억제 ≤0.5인 **4,970**을 1순위, 나머지 **770**을 2순위로 보존. 경고 건수 각각 616, 514, 112는 중복될 수 있다. 770개를 활성이 낮은 물질로 제외한 것이 아니다. 이 우선순위 분석은 주 판정 후 논의했으므로 ‘처음부터 6개 필수 조건’이라 쓰지 않는다. pIC50·ADMET 교집합만으로 최종 신약 후보라고 하지 않는다.

## 6. 참고 연구와 다음 단계의 경계

[Guasch et al. 2012](https://doi.org/10.1371/journal.pone.0044971): 천연물 89,165 → 계산 후보 446 → 구조 군집에서 실험 9, 억제 확인 7, 녹지 않아 측정 불가 2. 구조 다양성과 용해도를 고려할 이유이지 문턱값 증명은 아니다. [Tanwar et al. 2014](https://doi.org/10.1016/j.bmcl.2014.05.076): 실험 6, 낮은 µM 활성 3, 최고 실측 IC50 0.73 µM. [Ward et al. 2005](https://doi.org/10.1021/jm0505866): 실험 4,000 중 51개, 30 µM에서 30~82% 억제. 특정 농도의 억제율을 IC50와 동일시하지 않는다. 이 사례들의 규모는 우리 **도킹 전** 5,740개와 단계가 다르다.

후속 작업의 실제 범위(4~6번 항목): 우선군 4,970개 전수 도킹과 점수가 있는 4,673개의 도킹 단독 순위 대 다중 지표 순위 비교, 활성-decoy 대조 실험, 최종 후보의 자세·seed·상태 점검을 수행했다. 실행하지 않은 것: REINVENT(선택 단계), 실험, 다른 단백질 구조와의 교차 도킹, 활성 모델의 적용 범위(학습 구조와의 유사도) 분석. 임의 상위 N·결과를 보고 기준 완화는 하지 않았다. 최대 3~5개는 목표이지 의무 수가 아니다. 실제 최종 ID·SMILES·구조 그림·골격·선정 이유·남은 우려가 있어야 보고 가능하다. ADCNET은 항체–약물 접합체용이라 저분자 프로젝트에 사용하지 않았다.

## 7. Solar Pro 4 출력 계약

- 수업 예시(EGFR/1M17: 512→453→442→121)는 이 저장소에 포함하지 않았다. 전처리와 예측·오차 설명의 형식 참고용이었을 뿐이며, 그 결과나 실습 표본 추출 규칙을 DPP-4 실적으로 섞지 않는다. 녹취·배점·제출 체크리스트는 첨부 가이드 참고. 모델 다양성 30/가독성 30/스킬 재현성 20/추가 20. 모델 설명은 알고리즘 장황한 설명보다 ‘입력 → 출력 → 선택 이유 → 판단의 한계’로 쓴다.
- `experiment/`는 근거, `skill/`은 지침, `report/`는 최종 파일. 정식 작성 모델은 Solar Pro 4. 본문 11pt, 최대 20쪽, 5~7쪽 권장. 사람이 Word 문구를 고치지 말고 스킬 수정 후 새 세션에서 재생한다. 수치에는 파일·열·분모, 외부 사실에는 개별 URL/DOI. 대표 구조에는 ID. matplotlib 그림은 `experiment/scripts/report_plots.py`로 원자료에서 재생성: (1) 순차 필터와 병렬 평가의 선별 흐름(`screening_counts.png`), (2) 후보 도킹 산점도와 활성 대 decoy ROC 대조(`docking_scatter.png`), (3) 최종 후보 구조(`finalist_review/structures.png`). 표·그림에서 똑같은 수를 불필요하게 반복하지 않는다.
- 새 clone + 새 Solar 세션에서 숫자·ID·근거 일치를 확인한다. 수업에서 제공한 AI 검증 로그 양식(hwpx, 이 저장소에는 포함하지 않음)에는 실제 사용 도구·프롬프트·파일 및 직접 검산한 사례를 기록. API 키·토큰 금지. **이 스킬을 작성한 것은 Solar 보고서 생성이나 교수님의 재생 시험에 성공했다는 뜻이 아니다.**

## 8. 보고서 편집 규칙 및 출력 검수

- 본문 11pt, 최대 20쪽, 목표 5~7쪽. 별도 표지와 독립 목차 없이 첫 페이지에 제목·연구 질문·핵심 결과를 함께 배치한다. 분량을 맞추려고 글자나 여백을 줄이지 않는다.
- 장마다 강제 페이지 나눔을 넣지 않는다. 다음 절은 앞 절에서 이어 쓰고 제목과 바로 다음 문단만 같은 페이지에 유지한다. 빈 문단을 연속 삽입하지 말고 문단 간격을 사용한다.
- 표를 늘어놓지 않는다. 선별 흐름은 그림, 도킹 점수 비교는 산점도, 최종 후보는 구조 그림과 짧은 선정·보류 이유 표로 제시한다. 같은 숫자를 본문·그림·표에 반복하지 않는다.
- 다음 PNG 세 개를 해당 해석 문단 가까이에 **문서 내부 이미지로 삽입**한다. 파일명이나 링크만 적지 않는다. 캡션에 원자료 경로를 적는다.
  - `experiment/results/report_figures/screening_counts.png`
  - `experiment/results/report_figures/docking_scatter.png`
  - `experiment/results/finalist_review/structures.png`
- ADMET 주의 건수의 열 이름을 검산한다. `experiment/results/screen/pass4a_models/joint_predictions.csv`의 `pass_joint=True` 5,740개에서 `HIA_Hou < 0.5` 616개, `Bioavailability_Ma < 0.5` 514개, `CYP3A4_Veith > 0.5` 112개, 하나 이상 해당하는 고유 ID 770개다. 이 숫자를 hERG·AMES·DILI로 표기하지 않는다.
- 생성 후 DOCX에 세 그림이 실제 포함됐는지 확인하고 인쇄 미리보기에서 본문 11pt, 쪽수, 제목만 남은 페이지, 짧은 표 뒤 반쪽 이상의 불필요한 여백, 잘린 그림과 읽기 어려운 축·후보 ID를 점검한다. 미리보기를 확인할 수 없으면 그 사실을 기록한다. 수정은 Word 본문이 아니라 스킬 지침과 재생성으로 처리한다.


## 9. 보고서 구성 예시(권장 뼈대)

수업 예시 보고서(EGFR, 이 저장소에는 포함하지 않음)의 구성을 DPP-4 결과에 맞춰 옮긴 뼈대이다. 형식만 따르고 내용·숫자는 위 1~8절과 근거 파일에서 읽는다. 쪽수는 목표 5~7쪽 기준의 대략적 배분이다.

**제목과 요약 상자(첫 페이지, 약 0.6쪽).** 제목은 결과를 한 줄로 쓴다(예: 경구 DPP-4 억제 후보 스크리닝: 우선군 4,970개 도킹에서 후속 검증 후보 5개 선별). 바로 아래 2열 표 형태의 요약 상자에 네 행을 둔다.

| 행 | 쓸 내용 |
|---|---|
| 한 일 | 표적(DPP-4)과 판정 흐름을 두 문장으로. 도킹 대상 수와 점수가 있는 후보 수(분모). |
| 후보 수 | 단계별 수를 화살표 한 줄로. 최종 후보 수와 ID. |
| 도킹 점수 검증 | 활성 대 비교 분자 대조 실험의 AUC와 그 의미(변별력 확인되지 않음)를 한 문장으로. |
| 말할 수 있는 범위 | ‘후속 검증 우선 후보’까지. 약효, 안전성, 신약 발견은 말할 수 없음. |

**1. 질병과 표적(약 0.7쪽).** 제2형 당뇨병과 DPP-4의 관계, 허가된 약물 리나글립틴, 참조 구조 2RGU(분해능과 리간드)를 짧은 표(항목·내용·출처 열)로 쓴다. 출처 번호 [1], [2]…를 문장 옆에 붙이고 끝에 URL/DOI 목록을 둔다.

**2. 후보 선별 흐름(약 1쪽).** 그림 1(`screening_counts.png`)과 한 단락. 순차 필터(ChEMBL 37 → … → 용해도 통과 279,407)와 같은 집합에서 병렬로 판정한 활성·ADMET·경구 기준(5,740 → 4,970)을 구분해 설명한다. 단계별 기준과 이유는 표로 중복하지 말고 그림 아래 짧은 문장으로 쓴다.

**3. 사용한 모델과 판단 기준(약 1쪽).** 모델마다 ‘입력 → 출력 → 선택 이유 → 판단의 한계’ 순서로 한 단락씩: 용해도 MLP(ESOL 1,128개, MAE 0.70), 활성 MLP(ChEMBL DPP-4, R² 0.498), ADMET-AI(6개 분류 점수와 판정 방향), GNINA(CNNscore와 affinity의 단위와 방향). 항목·내용 2열 표 하나로 모델 설정을 모으고 알고리즘 설명은 줄인다.

**4. 도킹 결과와 점수 검증(약 1.3쪽).** 그림 2(`docking_scatter.png`)의 (a)로 후보 4,673개의 분포와 Pareto 전선을, (b)로 대조 실험 ROC를 해석한다. 기준약 재도킹(RMSD < 2 Å), 준비 실패 297개와 복구 15개의 처리, 활성 94 대 비교 분자 485의 AUC와 전하 차이를 쓴다. 좋은 결과만 고르지 말고 AUC가 무작위 수준임을 먼저 쓴다.

**5. 최종 후보(약 1.5쪽).** 도킹 단독 순위와 다중 기준 순위의 차이를 **순위가 바뀐 예 하나**로 보인다(예: 도킹 단독 1위인 CHEMBL3500857이 DILI 0.49로 다중 기준 목록에서 빠지고, 도킹 순위 10위인 CHEMBL36631이 들어옴). 그림 3(`structures.png`) 아래에 선정·보류 이유 표를 둔다.

| ID | 구분 | 전하 | CNNscore | affinity | 예측 pIC50 | ADMET 최대 | 선정 또는 보류 이유 |
|---|---|---:|---:|---:|---:|---:|---|

구분은 priority, additional, hold, reserve이며 이것은 선정 규칙이 아니라 추가 점검 후의 판단이라고 밝힌다. 값은 `finalist_review/summary.csv`에서 옮기고 본문에는 같은 수를 반복하지 않는다. 자세·seed 반복·상태 점검 결과는 표 아래에 두세 문장으로 요약한다.

**6. 결론과 한계(약 0.8쪽).** 결론은 한 단락(‘후속 검증 우선 후보’). 이어서 한계 목록(7번 항목의 (a)~(i))을 문장으로 풀지 말고 항목별 한 줄로 쓴다. ‘확인하지 않은 내용’을 별도 문장으로 명시한다(실측 효능, 안전성, 다른 구조에서의 일관성, REINVENT, 실험).

**참고문헌(약 0.4쪽).** 번호 순서로 URL 또는 DOI. 계산 결과는 문헌이 아니라 본문 캡션의 파일 경로로 근거를 밝힌다.

**부록 선택 사항.** 분량이 남을 때만, 다중 기준 통과 13개 골격의 전체 목록(`selection_stdout.txt` 또는 `scored_all.csv`)과 ADMET 기준 민감도표(`selection_sensitivity.csv`)를 표 하나로 둔다. 본문 한도(20쪽)를 넘기지 않는다.
