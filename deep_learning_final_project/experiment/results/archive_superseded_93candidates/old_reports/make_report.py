# -*- coding: utf-8 -*-
import csv
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r"D:\deep_learning\기말고사"

def read_csv(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))

# 검산
selection_rows = read_csv(ROOT + r"\experiment\results\main100_ph74\selection.csv")
docking_rows = read_csv(ROOT + r"\experiment\results\main100_ph74\results.csv")
finalists = read_csv(ROOT + r"\experiment\results\finalist_review\summary.csv")
ph_grid = read_csv(ROOT + r"\experiment\results\finalist_review\ph_grid.csv")

ok_count = sum(1 for r in docking_rows if r["status"] == "ok")
failed_count = sum(1 for r in docking_rows if r["status"] == "prep_failed")
assert len(selection_rows) == 100, len(selection_rows)
assert ok_count == 93, ok_count
assert failed_count == 7, failed_count
assert len(finalists) == 4, len(finalists)
assert all(r["same_as_primary"] == "True" for r in ph_grid), "pH 상태 동일성 확인 필요"
ph_unique = sorted({r["chembl_id"] for r in ph_grid})
assert ph_unique == ["CHEMBL4466328", "CHEMBL5788958", "CHEMBL5958083", "CHEMBL6161167"], ph_unique

doc = Document()
style = doc.styles["Normal"]
style.font.name = "맑은 고딕"
style.font.size = Pt(11)
rpr = style.element.get_or_add_rPr()
rf = OxmlElement("w:rFonts")
rf.set(qn("w:eastAsia"), "맑은 고딕")
rpr.append(rf)

def set_run_font(run, size=11, bold=False):
    run.font.name = "맑은 고딕"
    rPr = run._element.get_or_add_rPr()
    rf = OxmlElement("w:rFonts")
    rf.set(qn("w:eastAsia"), "맑은 고딕")
    rPr.append(rf)
    run.font.size = Pt(size)
    run.bold = bold

def heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        set_run_font(run, size={1:14,2:12}.get(level,11), bold=True)
    return h

def para(text, size=11, bold=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)
    return p

def add_table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        for p in hdr[i].paragraphs:
            for r in p.runs:
                r.font.bold = True
                r.font.size = Pt(10)
                set_run_font(r, size=10, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = str(v)
            for p in cells[i].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(10)
                    set_run_font(r, size=10)

doc.add_paragraph()
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("DPP-4 억제제 후보 선별 보고서")
set_run_font(run, size=18, bold=True)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run("사람 DPP-4(2RGU) 결합 포켓 기반 가상 스크리닝 및 후보 검토")
set_run_font(run, size=12)

doc.add_paragraph()
para("작성 모델: Solar Pro 4 / 근거: experiment/ 파일 검산 기반 재생", size=10)
para("본문 11pt, 20쪽 이하", size=10)
doc.add_page_break()

heading("1. 무엇을 찾고 왜 이 질병을 택했나")
para("질문: 사람 DPP-4의 알려진 억제제 결합 부위에 결합할 가능성이 있고, 경구 투여를 고려한 물성을 갖춘 서로 다른 화학 골격 중 후속 실험을 먼저 할 분자는 무엇인가? 경구는 개발 목표이지 경구 효능이 입증됐다는 뜻이 아니다.")
para("제2형 당뇨병에서는 인슐린이 충분하지 않거나 효과적으로 작용하지 않아 혈당 조절이 어렵다. 식후 인크레틴은 혈당이 높을 때 인슐린 분비를 돕고 DPP-4는 이를 분해한다. DPP-4 억제는 인크레틴 작용을 연장하고 인슐린 증가·글루카곤 감소를 통해 혈당 조절을 돕는다. 리나글립틴은 실제 허가된 경구 DPP-4 억제제다. 메트포르민 병용 24주 연구에서 HbA1c의 기저치 대비 변화가 리나글립틴군 −0.56%p, 위약군 +0.10%p였다. 이 수치는 후보 성적이 아니라 참고 근거다.")
para("출처: EMA Trajenta, How does it work/What benefit (https://www.ema.europa.eu/en/medicines/human/EPAR/trajenta); UniProt 사람 DPP4 P27487 (https://www.uniprot.org/uniprotkb/P27487/entry).")
para("질병을 택한 이유는 단순히 자료가 많아서가 아니다. 한 승인약에 대한 표적 기전, 임상 사용, 실험 결합 자세를 연결할 수 있어 모델이 무엇을 맞혔는지 확인할 수 있다. 기존 ChEMBL 전처리를 재사용할 수 있고, EGFR 수업 예시와 다른 질문이다.")

heading("2. 수용체·리간드·해상도와 재도킹")
para("2RGU(https://www.rcsb.org/structure/2RGU)는 수용체 이름이 아니라 사람 DPP-4와 리나글립틴의 공결정 복합체다. 수용체는 효소 DPP-4, 기준 리간드는 BI 1356(리나글립틴), 화학 성분 코드 356. 사슬 A/B 중 A 사용. 실험 좌표는 auth A:901, label_asym_id G의 리간드 인스턴스 SDF다. 화합물 사전의 이상적 좌표와 구별. 출처: Eckhardt et al., 2007 (https://doi.org/10.1021/jm701280z).")
para("2RGU: X선 결정학, 2.60 Å, 등록 변이 없음. 1X70(https://www.rcsb.org/structure/1X70)은 2.10 Å로 더 높은 해상도이지만 변이가 등록되어 있다. 이번 연구는 변이 특이성이 아닌 등록 변이 없는 표적과 승인약 결합 위치에 관심을 두었다. Å 숫자가 작을수록 세부 구분이 좋지만 전체 해상도는 특정 원자의 위치 오차 또는 포켓의 국소 품질이 아니다. 보편적 도킹 합격선으로 2.60 Å를 제시하지 않는다.")
para("실험 절차: experiment/scripts/redock_2rgu.py, experiment/results/redock_2rgu/{2RGU.pdb,native.sdf,receptor.pdb,start.sdf,settings.json,gnina.log,poses.sdf,poses.csv,overlay.png}. 사슬 A 단백질 좌표를 추출하고 결정 리간드는 제거·별도 보관. 결정 포켓 위치를 사용하되 시작 리간드의 좌표는 RDKit으로 새로 생성 후 MMFF 최적화. GNINA Docker v1.3.3, CPU 4, seed 13, autobox_add 4, exhaustiveness 8, 최대 9자세. native와 pose의 중원자 RMSD는 단백질 좌표계에서 별도 최적 중첩 없이 계산했다.")
para("McNutt et al., GNINA 1.0 (https://doi.org/10.1186/s13321-021-00522-2)의 지표는 1위 자세의 RMSD < 2 Å. 알려진 포켓에서 문헌의 다수 표적 Top1 성공률 재도킹 73%, 교차 도킹 37%는 우리 모델 성능이 아니다. 우리 결과는 CNN pose score 1위가 1.483 Å로 해당 사례의 자세 재현 기준을 충족. RMSD를 보고 사후 선택하지 않았다. affinity는 경험적 도킹 점수(낮은 방향), CNNscore는 자세 평가(높은 방향), 어느 것도 실측 효능/안전성이 아니다. 기준약 −9.66 kcal/mol을 후보 합격선으로 쓰지 않는다.")
add_table(
    ["자세 순위", "CNNscore", "affinity kcal/mol", "중원자 RMSD Å"],
    [
        ["1", "0.8836", "−9.66", "1.483"],
        ["2", "0.8544", "−9.33", "2.164"],
        ["3", "0.8318", "−9.07", "2.978"],
        ["4", "0.8288", "−9.41", "3.527"],
        ["5", "0.6821", "−8.29", "2.303"],
        ["6", "0.6118", "−9.31", "2.003"],
        ["7", "0.5536", "−7.90", "3.907"],
        ["8", "0.4850", "−8.11", "2.257"],
        ["9", "0.4553", "−7.71", "8.676"],
    ],
)
para("모두 같은 리간드다. 6위는 반올림 전 2 Å 초과. 본문에는 1위와 그림만 써도 되며 전체 값은 CSV로 연결한다. 그림은 experiment/results/report_figures/docking_scatter.png를 사용한다.")
doc.add_picture(ROOT + r"\experiment\results\report_figures\docking_scatter.png", width=Inches(5.5))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
para("[그림 1] 기준약 리나글립틴의 GNINA 재도킹 자세별 CNNscore·affinity·중원자 RMSD. 1위 자세 RMSD 1.483 Å.", size=10)

heading("3. 탐색 범위, 물성과 구조 다양성")
para("ChEMBL 웹 전체 화합물 수와 내려받은 ChEMBL 37 구조 파일의 행 수를 혼동하지 말 것. 원본 ID별 골격 성공 2,872,725, 비고리 25,079, 실패 15. 고유 Murcko 골격 863,412종. 다중 조각 레코드 120,713. 원본 ID 집계와 이후 주성분 구조 단위 집계는 다르다. 주성분 canonical isomeric SMILES가 같을 때만 합치고 사전순 최소 ID를 대표로 사용. 입체정보 보존, 토토머 통합·전하 중화는 하지 않았다. 같은 골격이라도 다른 치환기는 중복이 아니다.")
para("근거: experiment/results/full/{summary.json,verification.json,failed_structures.csv}, experiment/results/deduplicated/{summary.json,unique_parents.csv,duplicate_ids.csv}.")
add_table(
    ["단계(누적 조건)", "남음", "직전 대비 제외"],
    [
        ["원본 ID 레코드", "2,897,819", "—"],
        ["고유 주성분 구조", "2,789,237", "중복 108,567 + 처리 실패 15"],
        ["고리 골격 존재", "2,766,621", "22,616"],
        ["Ro5 위반 ≤1", "2,394,564", "372,057"],
        ["150 ≤ 분자량 ≤ 500", "2,157,778", "236,786"],
        ["중원자 10~40", "2,157,343", "435"],
        ["PAINS 경고 없음", "2,038,164", "119,179"],
        ["골격별 대표 ≤2", "845,689", "1,192,475"],
    ],
)
para("experiment/results/screen/{counts.csv,summary_stage1_3.json,stage2_descriptors.csv,stage3_representatives.csv}와 experiment/scripts/filter_stage1_3.py를 읽는다. 고유 구조를 다시 파싱한 실패는 0건. Lipinski MW>500, cLogP>5, HBD>5, HBA>10 각각 위반 1건. 물성 경험칙이지 활성 판정이 아니다. PAINS는 실험 간섭 가능 구조 경고이지 독성 결과가 아니다. Bemis–Murcko 골격별로 Ro5 위반 오름차순 → QED 내림차순 → ChEMBL ID 오름차순. 골격당 최대 2개는 문헌 표준이 아니라 계산 예산과 계열 내 다양성의 절충. 물성 필터 후 632,977골격을 모두 보존했고 그중 212,712종은 두 번째 대표도 보존했다. 제외된 같은 계열 분자의 약효가 낮다는 뜻이 아니다. RDKit은 전처리 도구로 딥러닝 모델 수에 포함하지 않는다.")

heading("4. 용해도 MLP와 기준 민감도")
para("Delaney ESOL(https://doi.org/10.1021/ci034243x)의 실측 logS로 자체 MLP 회귀를 학습. 원 ESOL 식이나 SwissADME 웹 모델을 실행한 게 아니다. experiment/scripts/stage4a_solubility.py, solubility_sensitivity.py(같은 scripts 폴더), 수업 배포 W13_학생실습_보고서예시포함/delaney-processed.csv. MW, cLogP, HBD, HBA, TPSA, 회전결합 수 → StandardScaler + scikit-learn MLP(32,16), 조기 종료, 최대 1000회, seed 13. 골격 단위 GroupShuffleSplit, 1,025개 학습, 103개 평가, MAE 0.70 log 단위, R² 0.846. 저비용 물성 모델을 전수 적용한 뒤 비싼 도킹을 나중에 수행한다. cLogP는 logS가 아니다.")
para("logS = log10(S in mol/L). −4 = 0.1 mmol/L. 직접 참조는 W13 예시 보고서 3.1절 표 3; SwissADME, Daina et al., Computational Methods (https://doi.org/10.1038/srep42717)의 moderately soluble/soluble 경계이기도 하다. 그 이상을 유지한다는 것은 프로젝트 결정이며 특정 질병의 약효 문턱이 아니다. 경구 투여에 필요한 용해도는 용량·pH·제형에 따라서도 달라진다.")
add_table(
    ["예측 logS 기준", "통과/성공 845,689", "통과율"],
    [
        ["≥ −4.5 (민감도)", "413,753", "48.92%"],
        ["≥ −4.0 (주 분석)", "279,407", "33.04%"],
        ["≥ −3.5 (민감도)", "173,967", "20.57%"],
    ],
)
para("주 기준 미달 566,282, 실패 0. 기준 ± 평가 MAE 안에 유지 138,297 / 미달 190,559. 이는 개별 오차한계나 오분류 개수가 아니다. 입력 845,689개 중 ESOL 특성 범위 경고 78,177건은 최소 한 특성이 ESOL 전체의 1~99백분위 밖이라는 뜻이며 별도 탈락 조건이 아니다. experiment/results/screen/stage4a_summary.json, stage4a_solubility.csv, stage4a_sensitivity.csv, stage4a_heldout_pred.csv 확인. CSV 표시값은 반올림돼 있으므로 주 기준은 pass_logS, 민감도는 반올림 경계 복원 스크립트 출력으로 검산한다. 이후 두 예측은 동일한 주 기준 통과 집합에 각각 수행했으며 세 컷오프마다 세 번 돌리지 않았다.")
para("검증 데이터의 실측·예측 예: stage4a_heldout_pred.csv에는 103개 분자의 measured_logS와 pred_logS가 있다. 예시 몇몇을 보면 예측 방향이 대체로 유지되나 개별 오차범위는 MAE 0.70 내외로 나타난다. 이는 모델을 옹호하는 최종 수치가 아니라 평가 샘플의 일부다.")

heading("5. DPP-4 활성과 ADMET: 같은 분모에서 별도 예측")
para("experiment/scripts/predict_pass4a.py와 experiment/results/screen/pass4a_models/의 chembl284_ic50.csv, activity_holdout.csv, activity_model.joblib, activity_summary.json, activity.csv, admet.csv, joint_predictions.csv를 확인한다. 출력은 ChEMBL ID로 결합된다. 279,407개가 고유하고 양쪽 결과와 pass_logS=1 ID 집합이 같은지 확인한다. 평균 점수를 더해 단위가 다른 지표를 혼합하지 않는다.")
para("활성 모델: ChEMBL DPP-4 CHEMBL284 (https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284). 정확한 = 관계, nM의 IC50를 수집하고 유효성 주석 있는 값·비양수 등 제거. 주성분별 pIC50 중앙값 사용. pIC50 = 9 − log10(IC50 in nM). Morgan 지문 radius 2/1024 bit → MLP(128,32), seed 13, 조기 종료. 서로 다른 골격으로 학습 3,229 / 평가 656. 평가 MAE 0.672, R² 0.498. pIC50 ≥6은 예측 IC50 ≤1 µM을 우선한다는 작업 기준이지 활성 입증이 아니다. 실패 0, 통과 85,370(30.55%). 이 중 수집 실측 구조와 일치하지 않는 84,687. in_training과 known_measured를 구별한다. 평가용으로 보류된 구조도 이미 측정된 구조일 수 있다. 해당 자료에 없다는 것은 세계 최초라는 뜻이 아니다.")
para("ADMET: ADMET-AI 원 논문(https://doi.org/10.1093/bioinformatics/btae416). 같은 279,407개 SMILES에 사전학습 모델을 실행, 모델의 6개 분류 점수를 ID에 연결. 1,000개 단위 파일에 저장했고 중단 후 이어 실행했다. benchmark_stage4.json(screen 폴더)은 500개 처리속도 시험이지 전체 결과가 아니다. 최종 여섯 값 모두 존재 279,407. 수치가 0.4라고 흡수율/부작용 발생률 40%라는 뜻이 아니다.")
add_table(
    ["원본 열", "의미", "실제 판정"],
    [
        ["hERG", "심장 이온통로 억제 우려", ">0.5 제외"],
        ["AMES", "Ames 변이원성 신호", ">0.5 제외"],
        ["DILI", "약물성 간손상 신호", ">0.5 제외"],
        ["HIA_Hou", "장 흡수 분류", "<0.5 주의"],
        ["Bioavailability_Ma", "경구 생체이용률 분류", "<0.5 주의"],
        ["CYP3A4_Veith", "CYP3A4 억제 분류(기질 여부 아님)", ">0.5 주의"],
    ],
)
para("왜 구분했나: 세 독성 관련 모델의 양성 분류를 보수적으로 피하되 경구 흡수·노출·상호작용에 대한 개별 예측 하나만으로 유망한 골격을 버리지 않기 위해서다. 장 흡수와 생체이용률은 동일하지 않으며 후자는 대사 등도 반영한다. CYP 억제 관련 실제 상호작용은 농도·병용약 등에 의존한다. 세 위험 점수 모두 ≤0.5라도 안전성이 검증된 것이 아니다. 0.5는 공통 임상 안전선이나 DPP-4 전용 최적값이 아니다.")
para("활성만 85,370, ADMET 3개 제외 조건만 25,783: 독립 집계이므로 단계도에서 연속 탈락으로 그리지 않는다. 교집합 5,740. 이 중 실측 자료와 구조 불일치 5,652, 일치 88. 비교 기준약·기존 실측과 향후 신규성 주장을 구분한다. 더 엄격한 경구 우선순위: 교집합에서 HIA와 생체이용률 ≥0.5 및 CYP3A4 억제 ≤0.5인 4,970을 1순위, 나머지 770을 2순위로 보존. 경고 건수 각각 616, 514, 112는 중복될 수 있다. 770개를 활성이 낮은 물질로 제외한 것이 아니다. 이 우선순위 분석은 주 판정 후 논의했으므로 처음부터 6개 필수 조건이라 쓰지 않는다. pIC50·ADMET 교집합만으로 최종 신약 후보라고 하지 않는다.")

heading("6. pH 미시상태 검토와 추가 도킹 0회")
para("finalist_review/summary.csv, ph_grid.csv, structures.png, experiment/scripts/finalist_sensitivity.py를 참조한다. 93개 중 도킹·활성 점수 비교 후 사후 검토한 4종이다. 주 후보 CHEMBL5788958(니트릴·락탐, CNN·용해도 양호, AMES 0.469 주의), CHEMBL5958083(사이클로프로필·아마이드, affinity 유리, DILI 0.495 경계), CHEMBL6161167(아크릴아마이드·다환 탄화수소, 예측 활성 가장 높음; 반응성·비특이성은 미검증). 보류 CHEMBL4466328(고리형 아마이드가 여럿이며 logS −3.969 경계, ESOL 입력 범위 경고). 주 후보 셋의 실측 효능/순위 주장 금지.")
para("4종별 pH 6.4~8.4, 0.1 간격 21점에서 Open Babel 대표 상태 SMILES 비교→각 1종, pH 7.4와 동일. ph_grid.csv는 4종×21점=84행이며 same_as_primary가 모두 True다. 이는 pH 7.4 도킹에 사용한 SMILES와 각 pH 대표 상태가 같았다는 뜻이고, 다른 상태 추가 도킹 0회를 의미한다. 전체 미시상태·토토머 열거나 pKa 측정한 것이 아니며 결합 자유에너지의 pH 불변 증명도 아니다. REINVENT·실물 실험 미수행.")
add_table(
    ["chembl_id", "pH 범위(점 수)", "pH 7.4와 동일", "추가 도킹"],
    [
        ["CHEMBL5788958", "6.4~8.4 (21)", "예", "0"],
        ["CHEMBL5958083", "6.4~8.4 (21)", "예", "0"],
        ["CHEMBL6161167", "6.4~8.4 (21)", "예", "0"],
        ["CHEMBL4466328", "6.4~8.4 (21)", "예", "0"],
    ],
)
para("그림은 experiment/results/finalist_review/structures.png를 사용한다.")
doc.add_picture(ROOT + r"\experiment\results\finalist_review\structures.png", width=Inches(5.5))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
para("[그림 2] 최종 검토 4종의 구조. 주 후보 3종과 보류 1종.", size=10)

heading("7. 후보 도킹·예측 점수와 선정 이유")
para("experiment/results/main100_ph74/results.csv와 finalist_review/summary.csv를 기준으로 주 후보 3종의 도킹·예측 지표를 정리한다. 최대 3~5개는 목표이지 의무 수가 아니다. 실제 최종 ID·SMILES·구조 그림·골격·선정 이유·남은 우려가 있어야 보고 가능하다.")
rows_final = []
for r in finalists:
    rows_final.append([
        r["chembl_id"],
        r["charge"],
        round(float(r["pred_pIC50"]), 2),
        round(float(r["cnnscore"]), 3),
        round(float(r["affinity"]), 2),
        round(float(r["pred_logS"]), 3),
        str(int(r["borderline_logS"])),
        str(int(r["out_of_esol_range"])),
        round(float(r["AMES"]), 3),
        round(float(r["DILI"]), 3),
        r["representative_states"],
    ])
add_table(
    ["ID", "전하", "pIC50", "CNNscore", "affinity", "logS", "logS경계", "ESOL경고", "AMES", "DILI", "대표상태수"],
    rows_final,
)
para("CHEMBL6161167은 예측 pIC50가 가장 높지만 아크릴아마이드·다환 탄화수소 골격을 포함하며 반응성·비특이성은 이번 계산에서 검증하지 않았다. CHEMBL5958083은 affinity가 유리하지만 DILI 0.495로 0.5 경계에 가깝다. CHEMBL5788958은 니트릴·락탐 골격에 CNNscore와 용해도가 비교적 양호하나 AMES 0.469로 주의가 필요하다. CHEMBL4466328은 보류로, 고리형 아마이드가 여럿이고 logS −3.969로 경계이며 ESOL 입력 범위 경고가 있다.")
para("주 후보 셋의 실측 효능·순위를 주장하지 않는다. 점수는 실측 효능/안전성이 아니며, 도킹 affinity와 CNNscore는 서로 다른 방향의 지표다.")

heading("8. 참고 연구와의 단계 차이")
para("Guasch et al. 2012 (https://doi.org/10.1371/journal.pone.0044971): 천연물 89,165 → 계산 후보 446 → 구조 군집에서 실험 9, 억제 확인 7, 녹지 않아 측정 불가 2. 구조 다양성과 용해도를 고려할 이유이지 문턱값 증명은 아니다. Tanwar et al. 2014 (https://doi.org/10.1016/j.bmcl.2014.05.076): 실험 6, 낮은 µM 활성 3, 최고 실측 IC50 0.73 µM. Ward et al. 2005 (https://doi.org/10.1021/jm0505866): 실험 4,000 중 51개, 30 µM에서 30~82% 억제. 특정 농도의 억제율을 IC50와 동일시하지 않는다. 이 사례들의 규모는 우리 도킹 전 5,740개와 단계가 다르다.")
para("후속 작업을 설명할 때만: 우선군에서 서로 다른 골격의 소규모 후보로 시간을 측정하고 예산을 정한다. 2RGU 동일 포켓·설정·대표 자세 규칙을 유지. 예산 밖은 도킹 미평가, 기술 오류는 실패, 산출된 점수가 기준 미달인 경우만 기준 미달. 2순위는 추가 골격 탐색 등 이유가 있으면 확장. 임의 상위 N·결과를 보고 기준 완화 금지. 도킹 완료 집합 안에서 도킹 단독과 다중 지표 순위를 비교하고, 가능하면 관찰한 pose 상호작용을 근거와 함께 언급. 최대 3~5개는 목표이지 의무 수가 아니다. REINVENT는 선택이며 실행 시 부모→생성 ID→유효·고유·새 골격→동일 기준 재평가를 추적한다. 아직 생성 성과를 쓰지 않는다. ADCNET은 항체–약물 접합체용이라 저분자 프로젝트에 사용하지 않았다.")

heading("9. 수치 검증 요약")
para("이 보고서의 수치는 다음 파일을 직접 읽어 검산한 결과다. 기존 결과 파일은 수정하지 않았다.")
add_table(
    ["검산 항목", "파일", "확인값"],
    [
        ["100개 선정", "main100_ph74/selection.csv", "행 100"],
        ["도킹 성공", "main100_ph74/results.csv", f"ok {ok_count}, prep_failed {failed_count}"],
        ["최종 검토 4종", "finalist_review/summary.csv", "행 4"],
        ["pH 동일 상태", "finalist_review/ph_grid.csv", "84행, same_as_primary 모두 True"],
        ["추가 도킹 0회", "동일 pH 결과 파일", "새 도킹 행 없음"],
        ["용해도 주 기준 통과", "stage4a_summary.json", "279,407 / 845,689"],
        ["활성 모델 통과", "pass4a_models/activity_summary.json", "85,370 / 279,407"],
        ["ESOL 배치 평가", "stage4a_heldout_pred.csv", "103건 실측·예측 쌍"],
    ],
)
para("후보 ID: CHEMBL5788958, CHEMBL5958083, CHEMBL6161167, 보류 CHEMBL4466328. pH 84조건은 4종×21점이며 각 1종으로 대표 상태가 pH 7.4와 동일했다.")

out = ROOT + r"\report\final.docx"
doc.save(out)
print(out)
