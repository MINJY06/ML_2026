# 타겟 선정 근거: DPP-4 (제2형 당뇨병)

| 항목 | 내용 | 출처(재확인용) | 로컬 원본 |
|---|---|---|---|
| 질병 | type 2 diabetes mellitus (MONDO_0005148) | Open Targets Platform | raw/ot_ids.json |
| 타겟 | DPP4 (ENSG00000197635), 사람, UniProt P27487, 766 aa, EC 3.4.14.5 | Open Targets, UniProt REST | raw/uniprot_P27487.json |
| 질병-타겟 연관 점수 | 전체 0.641, 질병 연관 타겟 10,206개 중 29위 (clinical 0.998, literature 0.971, animal_model 0.332) | Open Targets GraphQL `disease.associatedTargets` | raw/ot_assoc.json |
| 임상 근거 | DPP-4 억제제 21건 (승인: sitagliptin, evogliptin, gemigliptin, saxagliptin, teneligliptin, trelagliptin / Phase 4: alogliptin, anagliptin, linagliptin, omarigliptin, vildagliptin) | Open Targets `drugAndClinicalCandidates` | raw/ot_drugs.json |
| 작용 | 사람 DPP-4는 N-말단 디펩타이드를 절단(Pro 선호)하는 효소. 촉매 3잔기 Ser630, Asp708, His740 | UniProt P27487 | raw/uniprot_P27487.json |
| 근거 해석 | 임상 근거가 매우 높고 동물모델 근거는 낮다. 연관 점수 순위는 정렬된 목록 위치이다 | | |

## PDB 구조 비교 (RCSB, 직접 조회)

| 항목 | 3W2T | 4A5S |
|---|---|---|
| 해상도 | 2.36 Å | 1.62 Å |
| 단백질 | 사람 DPP-4, 사슬 A·B, P27487 | 사람 DPP-4, 사슬 A·B |
| 변이 | 없음 (wild type, His 태그만 있음) | S437I 1곳 (포켓 밖) |
| 리간드 | LF7 (vildagliptin 유래, 22 원자) | N7F (비공유, 37 원자) |
| 결합 방식 | **Ser630과 공유결합** (LINK 1.45 Å) | 비공유 (Ser630 OG까지 3.95 Å) |
| 탐색 상자 중심 (Å) | 54.816, 63.511, 35.870 | 14.136, 35.866, 54.839 |
| 상자 크기 (Å) | 24.1 × 20.4 × 23.0 | 28.5 × 26.0 × 20.7 |
| 포켓 잔기 (4.5 Å 이내) | 14개 | 20개 |

상자 규칙: 사슬 A의 리간드 좌표 범위에 사방 8 Å 여유. 포켓 잔기: 리간드 원자 4.5 Å 이내.
공통 포켓 잔기: ARG125, GLU205, PHE357, TYR547, SER630, TYR631, VAL656, TRP659, TYR662, TYR666, VAL711, HIS740.

## 한계
- 3W2T의 LF7은 Ser630에 공유결합한 상태라, GNINA(비공유 도킹)로 같은 리간드를 재도킹하면 원래 자세를 그대로 재현하지 못할 수 있다.
- 두 구조의 좌표계가 달라 중심 좌표는 구조마다 따로 쓴다.
- 점수와 순위는 Open Targets 현재 버전 기준이며, 갱신되면 달라질 수 있다.

## 결정: 도킹 기준 구조 = 4A5S (사슬 A, 리간드 N7F)
- 이유: N7F가 비공유 결합이라 GNINA 재도킹 검증(RMSD)이 의미 있고, 해상도(1.62 Å)가 더 좋다.
- S437I(포켓 밖, 포켓 잔기 목록에 없음)는 wild type 이탈이므로 보고서에 명시한다.
- 3W2T는 wild type 확인과 포켓 위치 교차 확인용으로만 남긴다.
- 사용 파일: receptor_4A5S_A.pdb, ligand_N7F_4A5S_A.pdb, pocket_4A5S.json
