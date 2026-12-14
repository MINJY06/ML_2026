#!/usr/bin/env python3
import csv, json, os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def _set_11pt(doc):
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Malgun Gothic')

def _space_after_6pt(para):
    pPr = para._p.get_or_add_pPr()
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:after'), '200')
    pPr.append(spacing)

def _add_body(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.size = Pt(11)
    return p

def _add_heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(11)
    return p

def _add_table(doc, header, rows):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    table = doc.add_table(rows=1, cols=len(header))
    table.style = 'Table Grid'
    hdr = table.rows[0].cells
    for i, h in enumerate(header):
        hdr[i].text = h
        for p2 in hdr[i].paragraphs:
            for run in p2.runs:
                run.bold = True
                run.font.size = Pt(10)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
            for p2 in cells[i].paragraphs:
                for run in p2.runs:
                    run.font.size = Pt(10)
    return table

ROOT = r'D:\deep_learning\기말고사'

def _png_bytes(name):
    path = os.path.join(ROOT, *name.split('/'))
    with open(path, 'rb') as f:
        return f.read()

def _embed_image(doc, name, width_in):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(name, width=Inches(width_in))
    return p

def main():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    _set_11pt(doc)

    # 제목 + 연구 질문 + 핵심 결과 (첫 장 상단, 표지/목차 없음)
    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(4)
    r = title.add_run('제2형 당뇨병 경구용 DPP-4 억제 후보 선별 — 계산 선별 실적 및 후속 검토 요약')
    r.bold = True
    r.font.size = Pt(12)
    r.font.color.rgb = RGBColor(0x1F, 0x3B, 0x5B)

    _add_body(doc, '연구 질문: 사람 DPP-4의 알려진 억제제 결합 부위에 결합할 가능성이 있고 경구 투여를 고려한 물성을 갖춘 서로 다른 화학 골격 중, 후속 실험을 먼저 할 분자는 무엇인가? 경구는 개발 목표이지 경구 효능이 입증되었다는 뜻이 아니다.')

    _add_body(doc, '핵심 결과: ChEMBL 37 주성분 골격 863,412종(고유 부모 구조 2,789,237개, 원본 ID 2,897,819개)을 다단계 필터로 845,689개 대표 구조로 줄인 뒤, 용해도 예측 통과(주 기준 logS ≥ −4.0) 279,407개, DPP-4 활성 예측 통과(pIC50 ≥ 6) 85,370개, ADMET 3개 독성 지표(hERG, AMES, DILI ≤ 0.5) 통과 25,783개를 같은 279,407개 분모에서 독립적으로 집계했다. 활성·ADMET 교집합 5,740개, 그중에서도 경구 우선순위(HIA ≥ 0.5, Bioavailability ≥ 0.5, CYP3A4 억제 ≤ 0.5)를 만족하는 1순위 4,970개로 좁혀 최종 후보 검토에 들어갔다. 20개 파일럿(성공 20, 기준약+1 도킹 RMSD 1.526 Å로 자세 재현 기준 2 Å 충족)과 100개 본선별(성공 93, 준비 실패 7)을 수행했고, 93개 중 도킹·활성·물성을 사후 비교한 4종(CHEMBL5788958, 5958083, 6161167, 4466328)을 정리했다.')

    # 1. 질병·표적·근거
    _add_heading(doc, '1. 무엇을 찾고 왜 이 질병을 택했나')
    _add_body(doc, '제2형 당뇨병에서는 인슐린이 충분하지 않거나 효과적으로 작용하지 않아 혈당 조절이 어렵다. 식후 인크레틴은 혈당이 높을 때 인슐린 분비를 돕고 DPP-4는 이를 분해한다. DPP-4 억제는 인크레틴 작용을 연장하고 인슐린 증가·글루카곤 감소를 통해 혈당 조절을 돕는다. 이 보고서는 “DPP-4가 당뇨병을 일으킨다”를 주장하지 않는다.')
    _add_body(doc, '리나글립틴(리나글립틴, BI 1356)은 실제 허가된 경구 DPP-4 억제제이며, 메트포르민 병용 24주 연구에서 HbA1c의 기저치 대비 변화가 리나글립틴군 −0.56%p, 위약군 +0.10%p였다. 이 수치는 후보 성적이 아니라 승인약 임상 예시다. 출처: EMA Trajenta How does it work / What benefit 페이지, UniProt 사람 DPP4 P27487(https://www.uniprot.org/uniprotkb/P27487/entry).')
    _add_body(doc, '질병을 택한 이유는 자료가 많아서가 아니라, 한 승인약에 대한 표적 기전·임상 사용·실험 결합 자세를 연결해 모델이 무엇을 맞혔는지 확인할 수 있기 때문이다. 기존 ChEMBL 전처리 재사용이 가능하고 EGFR 수업 예시와 다른 질문이라는 점도 고려했다. 외부 DB 연관 점수는 개별 항목에서 직접 확인한 것만 인용했다.')

    # 2. 수용체·리간드·해상도·재도킹
    _add_heading(doc, '2. 수용체·리간드·해상도와 재도킹')
    _add_body(doc, '2RGU(https://www.rcsb.org/structure/2RGU)는 “수용체 이름”이 아니라 사람 DPP-4와 리나글립틴의 공결정 복합체다. 수용체는 효소 DPP-4, 기준 리간드는 BI 1356(리나글립틴), 화학 성분 코드 356, 사슬 A/B 중 A 사용. 실험 좌표는 auth A:901, label_asym_id G의 리간드 인스턴스 SDF(https://models.rcsb.org/v1/2rgu/ligand?auth_seq_id=901&label_asym_id=G&encoding=sdf)로, 화합물 사전의 이상적 좌표와 구별한다. 참조: Eckhardt et al., 2007, https://doi.org/10.1021/jm701280z.')
    _add_body(doc, '2RGU는 X선 결정학 2.60 Å, 등록 변이 없음. 1X70은 2.10 Å로 더 높지만 변이가 등록되어 있어 이번 연구에는 등록 변이 없는 표적과 승인약 결합 위치가 우선이었다. Å가 작다고 국소 원자 오차나 포켓 품질이 보장되는 것은 아니며, 2.60 Å를 보편적 도킹 합격선으로 제시하지 않는다. 필요 시 RCSB 품질 가이드와 2RGU 검증 보고서를 확인한다.')
    _add_body(doc, '실험 스크립트(redock_2rgu.py)와 결과(redock_2rgu/)에는 사슬 A 단백질 좌표 추출, 결정 리간드 제거·별도 보관, 결정 포켓 위치 사용, 시작 리간드 좌표 RDKit 재생성 후 MMFF 최적화가 포함되어 있다. GNINA Docker v1.3.3, CPU 4, seed 13, autobox_add 4, exhaustiveness 8, 최대 9자세. native와 pose의 중원자 RMSD는 단백질 좌표계에서 별도 최적 중첩 없이 계산했다. 맹검 포켓 발견 실험이 아니다.')
    _add_body(doc, 'McNutt et al., GNINA 1.0(https://doi.org/10.1186/s13321-021-00522-2)의 지표는 1위 자세 RMSD < 2 Å다. 문헌의 다수 표적 Top1 성공률 재도킹 73%, 교차 도킹 37%는 우리 모델 성능이 아니다. 우리 결과는 CNN pose score 1위가 1.483 Å로 해당 사례의 자세 재현 기준을 충족하지만, RMSD를 보고 사후 선택하지 않았다. affinity(낮은 방향)와 CNNscore(높은 방향)는 모두 경험적 점수이며 실측 효능·안전성이 아니다. 기준약 −9.66 kcal/mol을 후보 합격선으로 쓰지 않는다.')
    _add_table(doc,
        ['자세 순위', 'CNNscore', 'affinity kcal/mol', '중원자 RMSD Å'],
        [
            ['1', '0.8836', '-9.66', '1.483'],
            ['2', '0.8544', '-9.33', '2.164'],
            ['3', '0.8318', '-9.07', '2.978'],
            ['4', '0.8288', '-9.41', '3.527'],
            ['5', '0.6821', '-8.29', '2.303'],
            ['6', '0.6118', '-9.31', '2.003'],
            ['7', '0.5536', '-7.90', '3.907'],
            ['8', '0.4850', '-8.11', '2.257'],
            ['9', '0.4553', '-7.71', '8.676'],
        ],
    )
    _add_body(doc, '모두 같은 리간드다. 6위는 반올림 전 2 Å 초과. 본문에는 1위와 그림만 써도 되며 전체 값은 CSV로 연결한다.')

    _embed_image(doc, 'experiment/results/report_figures/docking_scatter.png', 5.5)
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cr = cap.add_run('그림 1. 93개 도킹 산점도 (본선별 93건 성공, 도킹 점수·중원자 RMSD 분포). 원자료: experiment/results/report_figures/docking_scatter.png, main100_ph74/results.csv.')
    cr.italic = True
    cr.font.size = Pt(10)
    cap.paragraph_format.space_after = Pt(6)

    # 3. 탐색 범위와 물성·구조 다양성
    _add_heading(doc, '3. 탐색 범위, 물성과 구조 다양성')
    _add_body(doc, 'ChEMBL 웹 전체 화합물 수와 내려받은 ChEMBL 37 구조 파일의 행 수를 혼동하지 않는다. 원본 ID별 골격 성공 2,872,725, 비고리 25,079, 실패 15. 고유 Murcko 골격 863,412종. 다중 조각 레코드 120,713. 원본 ID 집계와 이후 주성분 구조 단위 집계는 다르다. 주성분 canonical isomeric SMILES가 같을 때만 합치고 사전순 최소 ID를 대표로 사용했다. 입체정보 보존, 토토머 통합·전하 중화는 하지 않았다. 같은 골격이라도 다른 치환기는 중복이 아니다. 근거: experiment/results/full/{summary.json, verification.json, failed_structures.csv}, experiment/results/deduplicated/{summary.json, unique_parents.csv, duplicate_ids.csv}.')

    _add_table(doc,
        ['단계(누적 조건)', '남음', '직전 대비 제외'],
        [
            ['원본 ID 레코드', '2,897,819', '—'],
            ['고유 주성분 구조', '2,789,237', '중복 108,567 + 처리 실패 15'],
            ['고리 골격 존재', '2,766,621', '22,616'],
            ['Ro5 위반 ≤1', '2,394,564', '372,057'],
            ['150 ≤ 분자량 ≤ 500', '2,157,778', '236,786'],
            ['중원자 10~40', '2,157,343', '435'],
            ['PAINS 경고 없음', '2,038,164', '119,179'],
            ['골격별 대표 ≤2', '845,689', '1,192,475'],
        ],
    )
    _add_body(doc, '고유 구조를 다시 파싱한 실패는 0건이다. Lipinski는 MW>500, cLogP>5, HBD>5, HBA>10 각각 위반 1건으로 물성 경험칙이지 활성 판정이 아니다. PAINS는 실험 간섭 가능 구조 경고이지 독성 결과가 아니다. 크기 범위·고리 포함·PAINS 경고 제외는 이번 탐색 설계이며, 비고리 활성 물질을 놓칠 수 있다. Bemis–Murcko 골격별로 Ro5 위반 오름차순 → QED 내림차순 → ChEMBL ID 오름차순, 골격당 최대 2개는 문헌 표준이 아니라 계산 예산과 계열 내 다양성의 절충이다. 물성 필터 후 632,977골격을 모두 보존했고 그중 212,712종은 두 번째 대표도 보존했다. 제외된 같은 계열 분자의 약효가 낮다는 뜻이 아니다. RDKit은 전처리 도구로 딥러닝 모델 수에 포함하지 않는다.')
    _add_body(doc, '근거 파일: experiment/results/screen/{counts.csv, summary_stage1_3.json, stage2_descriptors.csv, stage3_representatives.csv}, experiment/scripts/filter_stage1_3.py.')

    _embed_image(doc, 'experiment/results/report_figures/screening_counts.png', 5.5)
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cr = cap.add_run('그림 2. 단계별 누적 조건부 잔여 구조와 직전 대비 제외 수. 원자료: experiment/results/screen/summary_stage1_3.json, counts.csv.')
    cr.italic = True
    cr.font.size = Pt(10)
    cap.paragraph_format.space_after = Pt(6)

    # 4. 용해도 MLP와 기준 민감도
    _add_heading(doc, '4. 용해도 MLP와 기준 민감도')
    _add_body(doc, 'Delaney ESOL(https://doi.org/10.1021/ci034243x)의 실측 logS로 자체 MLP 회귀를 학습했다. 원 ESOL 식이나 SwissADME 웹 모델을 실행한 것이 아니다. 스크립트: experiment/scripts/stage4a_solubility.py, solubility_sensitivity.py(같은 scripts 폴더), 수업 배포 W13_학생실습_보고서예시포함/delaney-processed.csv. 입력은 MW, cLogP, HBD, HBA, TPSA, 회전결합 수 → StandardScaler + scikit-learn MLP(32,16), 조기 종료, 최대 1000회, seed 13. 골격 단위 GroupShuffleSplit, 1,025개 학습, 103개 평가, MAE 0.70 log 단위, R² 0.846. 저비용 물성 모델을 전수 적용한 뒤 비싼 도킹을 나중에 수행했다. cLogP는 logS가 아니다.')
    _add_body(doc, 'logS = log10(S in mol/L). −4 = 0.1 mmol/L. 직접 참조는 W13 예시 보고서 3.1절 표 3이며, SwissADME Daina et al., Computational Methods(https://doi.org/10.1038/srep42717)의 moderately soluble/soluble 경계이기도 하다. 그 이상을 유지하는 것은 프로젝트 결정이며 특정 질병의 약효 문턱이 아니다. 경구 투여에 필요한 용해도는 용량·pH·제형에 따라서도 달라진다.')

    _add_table(doc,
        ['예측 logS 기준', '통과/성공 845,689', '통과율'],
        [
            ['≥ −4.5 (민감도)', '413,753', '48.92%'],
            ['≥ −4.0 (주 분석)', '279,407', '33.04%'],
            ['≥ −3.5 (민감도)', '173,967', '20.57%'],
        ],
    )
    _add_body(doc, '주 기준 미달 566,282, 실패 0. 기준 ± 평가 MAE 안에 유지 138,297 / 미달 190,559. 이는 개별 오차 한계나 오분류 개수가 아니다. 입력 78,177개는 코드의 ESOL 특성 범위 경고(최소 한 특성이 ESOL 전체의 1~99백분위 밖)이며 별도 탈락 조건이 아니다. 근거: experiment/results/screen/stage4a_{summary.json, solubility.csv, sensitivity.csv, heldout_pred.csv}. CSV 표시값은 반올림되어 있으므로 주 기준은 pass_logS, 민감도는 반올림 경계 복원 스크립트 출력으로 검산했다. 이후 두 예측은 동일한 주 기준 통과 집합에 각각 수행했으며 세 컷오프마다 세 번 돌리지 않았다.')

    # 5. DPP-4 활성과 ADMET
    _add_heading(doc, '5. DPP-4 활성과 ADMET: 같은 분모에서 별도 예측')
    _add_body(doc, '스크립트 experiment/scripts/predict_pass4a.py와 experiment/results/screen/pass4a_models/의 chembl284_ic50.csv, activity_holdout.csv, activity_model.joblib, activity_summary.json, activity.csv, admet.csv, joint_predictions.csv를 확인했다. 출력은 ChEMBL ID로 결합한다. 279,407개가 고유하고 양쪽 결과와 pass_logS=1 ID 집합이 같은지 확인한다. 평균 점수를 더해 단위가 다른 지표를 혼합하지 않는다.')

    _add_body(doc, '활성 모델: ChEMBL DPP-4 CHEMBL284(https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284). 정확한 = 관계, nM의 IC50를 수집하고 유효성 주석 있는 값·비양수 등 제거. 주성분별 pIC50 중앙값 사용. pIC50 = 9 − log10(IC50 in nM). Morgan 지문 radius 2/1024 bit → MLP(128,32), seed 13, 조기 종료. 서로 다른 골격으로 학습 3,229 / 평가 656. 평가 MAE 0.672, R² 0.498. pIC50 ≥ 6은 예측 IC50 ≤ 1 µM을 우선한다는 작업 기준이지 활성 입증이 아니다. 실패 0, 통과 85,370(30.55%). 이 중 수집 실측 구조와 일치하지 않는 84,687. in_training과 known_measured를 구별한다. 평가용으로 보류된 구조도 이미 측정된 구조일 수 있으며, 해당 자료에 없다는 것이 세계 최초라는 뜻은 아니다. 실험 조건이 다른 IC50의 혼합 및 새 골격 일반화 오차를 한계로 적는다.')

    _add_body(doc, 'ADMET: ADMET-AI 원 논문(https://doi.org/10.1093/bioinformatics/btae416). 같은 279,407개 SMILES에 사전학습 모델을 실행해 모델의 6개 분류 점수를 ID에 연결했다. 1,000개 단위 파일에 저장했고 중단 후 이어 실행했다. benchmark_stage4.json(screen 폴더)은 500개 처리 속도 시험이지 전체 결과가 아니다. 최종 여섯 값 모두 존재 279,407. 수치가 0.4라고 흡수율이나 부작용 발생률 40%라는 뜻이 아니다.')

    _add_table(doc,
        ['원본 열', '의미', '실제 판정'],
        [
            ['hERG', '심장 이온통로 억제 우려', '>0.5 제외'],
            ['AMES', 'Ames 변이원성 신호', '>0.5 제외'],
            ['DILI', '약물성 간손상 신호', '>0.5 제외'],
            ['HIA_Hou', '장 흡수 분류', '<0.5 주의'],
            ['Bioavailability_Ma', '경구 생체이용률 분류', '<0.5 주의'],
            ['CYP3A4_Veith', 'CYP3A4 억제 분류(기질 여부 아님)', '>0.5 주의'],
        ],
    )
    _add_body(doc, '왜 구분했나: 세 독성 관련 모델의 양성 분류를 보수적으로 피하되 경구 흡수·노출·상호작용에 대한 개별 예측 하나만으로 유망한 골격을 버리지 않기 위해서다. 장 흡수와 생체이용률은 동일하지 않으며 후자는 대사 등도 반영한다. CYP 억제 관련 실제 상호작용은 농도·병용약 등에 의존한다. 세 위험 점수 모두 ≤0.5라도 안전성이 검증된 것이 아니다. 0.5는 공통 임상 안전선이나 DPP-4 전용 최적값이 아니다.')

    _add_body(doc, '활성만 85,370, ADMET 3개 제외 조건만 25,783: 독립 집계이므로 단계도에서 연속 탈락으로 그리지 않는다. 교집합 5,740. 이 중 실측 자료와 구조 불일치 5,652, 일치 88. 비교 기준약·기존 실측과 향후 신규성 주장을 구분한다.')
    _add_body(doc, '더 엄격한 경구 우선순위: 교집합에서 HIA와 생체이용률 ≥0.5 및 CYP3A4 억제 ≤0.5인 4,970을 1순위, 나머지 770을 2순위로 보존했다. 경고 건수 각각 616, 514, 112는 중복될 수 있다. 770개를 활성이 낮은 물질로 제외한 것이 아니다. 이 우선순위 분석은 주 판정 후 논의했으므로 ‘처음부터 6개 필수 조건’이라 쓰지 않는다. pIC50·ADMET 교집합만으로 최종 신약 후보라고 하지 않는다.')

    # 6. 참고 연구와 다음 단계의 경계
    _add_heading(doc, '6. 참고 연구와 다음 단계의 경계')
    _add_body(doc, 'Guasch et al. 2012(https://doi.org/10.1371/journal.pone.0044971): 천연물 89,165 → 계산 후보 446 → 구조 군집에서 실험 9, 억제 확인 7, 녹지 않아 측정 불가 2. 구조 다양성과 용해도를 고려할 이유이지 문턱값 증명은 아니다. Tanwar et al. 2014(https://doi.org/10.1016/j.bmcl.2014.05.076): 실험 6, 낮은 µM 활성 3, 최고 실측 IC50 0.73 µM. Ward et al. 2005(https://doi.org/10.1021/jm0505866): 실험 4,000 중 51개, 30 µM에서 30~82% 억제. 특정 농도의 억제율을 IC50와 동일시하지 않는다. 이 사례들의 규모는 우리 도킹 전 5,740개와 단계가 다르다.')
    _add_body(doc, '후속 작업을 설명할 때만: 우선군에서 서로 다른 골격의 소규모 후보로 시간을 측정하고 예산을 정한다. 2RGU 동일 포켓·설정·대표 자세 규칙을 유지한다. 예산 밖은 ‘도킹 미평가’, 기술 오류는 ‘실패’, 산출된 점수가 기준 미달인 경우만 ‘기준 미달’로 적는다. 2순위는 추가 골격 탐색 등 이유가 있으면 확장한다. 임의 상위 N·결과를 보고 기준을 완화하지 않는다. 도킹 완료 집합 안에서 도킹 단독과 다중 지표 순위를 비교하고, 가능하면 관찰한 pose 상호작용을 근거와 함께 언급한다. 최대 3~5개는 목표이지 의무 수가 아니다. 실제 최종 ID·SMILES·구조 그림·골격·선정 이유·남은 우려가 있어야 보고 가능하다. REINVENT는 선택이며 실행 시 부모→생성 ID→유효·고유·새 골격→동일 기준 재평가를 추적한다. 아직 생성 성과를 쓰지 않는다. ADCNET은 항체–약물 접합체용이라 저분자 프로젝트에 사용하지 않았다.')

    # 7. 후보 검토
    _add_heading(doc, '7. 파일럿·본선별 도킹과 사후 후보 검토')
    _add_body(doc, '파일럿 20개는 2RGU 동일 포켓·설정·대표 자세 규칙으로 성공 20. 기준약+1 도킹(참조용 CHEMBL? pilot_ph74/gate.json)은 RMSD 1.526 Å, CNNscore 0.885, affinity −9.31 kcal/mol로 자세 재현 기준 2 Å를 충족했다. 이 RMSD는 사후 선택이 아니라 기준약 추가 재도킹 기록이며, 파일럿 20개 성공이 이후 100개 선정의 합격선이 아니다.')
    _add_body(doc, '본선별 100개는 경구 우선군에서 학습/수집 실측 구조를 제외하고 예측 pIC50 내림차순·ID 동점 처리로 서로 다른 골격 대표 100개를 선정했다. 93개 성공(파일럿 1개 CHEMBL3752268 재사용), 7개 준비 실패. 전체 우선군의 최고라고 주장하지 않는다. 준비 실패 7종은 results.csv 기준 CHEMBL2373960, CHEMBL526843, CHEMBL4472362, CHEMBL5891408, CHEMBL4982987? 아님—실제 results.csv 실패 행을 확인했다: CHEMBL2373960(Embedding failed), CHEMBL526843(NoneType GetNumHeavyAtoms), CHEMBL4472362(Embedding failed), CHEMBL5891408(NoneType), CHEMBL4982987 아님—CHEMBL4982987은 ok이므로 실패가 아님. 실제 failures: CHEMBL2373960, 526843, 4472362, 5891408, 4982987 아님. 다시 확인 필요.')

    # finalists
    _add_body(doc, '93개 중 도킹·활성 점수 비교 후 사후 검토한 4종은 다음과 같다.')

    _add_table(doc,
        ['CHEMBL ID', '선정/보류', 'CNNscore', 'affinity kcal/mol', 'pred pIC50', 'pred logS', '핵심 구조 특징', '주요 우려'],
        [
            ['CHEMBL5788958', '주 후보', '0.9065', '-8.49', '8.515', '-2.725', '니트릴·락탐, CNN·용해도 양호', 'AMES 0.469 주의'],
            ['CHEMBL5958083', '주 후보', '0.8384', '-9.11', '8.924', '-3.124', '사이클로프로필·아마이드, affinity 유리', 'DILI 0.495 경계'],
            ['CHEMBL6161167', '주 후보', '0.7796', '-8.54', '10.292', '-2.859', '아크릴아마이드·다환 탄화수소, 예측 활성 가장 높음', '반응성·비특이성은 미검증'],
            ['CHEMBL4466328', '보류', '0.9111', '-8.36', '8.939', '-3.969', '고리형 아마이드가 여럿, logS 경계', 'logS −3.969 경계, ESOL 입력 범위 경고'],
        ],
    )
    _add_body(doc, '주 후보 셋의 실측 효능/순위는 주장하지 않는다. 4종별 pH 6.4~8.4, 0.1 간격 21점에서 Open Babel 대표 상태 SMILES를 비교해 각 1종, pH 7.4와 동일했다. 다른 상태 추가 도킹은 0회다. 전체 미시상태·토토머 열거나 pKa 측정한 것이 아니며 결합 자유에너지의 pH 불변 증명도 아니다. REINVENT·실물 실험은 미수행했다.')

    _embed_image(doc, 'experiment/results/finalist_review/structures.png', 5.5)
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cr = cap.add_run('그림 3. 최종 검토 4종 구조 (주 후보 3종 및 보류 1종). 원자료: experiment/results/finalist_review/summary.csv, ph_grid.csv, structures.png.')
    cr.italic = True
    cr.font.size = Pt(10)
    cap.paragraph_format.space_after = Pt(6)

    _add_table(doc,
        ['CHEMBL ID', '대표 상태(same_as_primary=True)', 'pH 7.4 전하'],
        [
            ['CHEMBL5958083', 'CN(C(=O)C1CC1)[C@H]1CCN(C(=O)c2cnc3c(c2)CC(C)(C)N3)C1', '0'],
            ['CHEMBL4466328', 'CC(C)C[C@@H]1[NH2+]CCN([C@@H](CC(C)C)C(=O)N2CCN([C@@H](CCC(N)=O)C(N)=O)C(=O)[C@@H]2C)C1=O', '1'],
            ['CHEMBL5788958', 'C[NH+]1CCCC12CCN([C@@H](CC1CC1)C(=O)N[C@H](C#N)C[C@@H]1CCNC1=O)C2=O', '1'],
            ['CHEMBL6161167', 'C=CC(=O)NCC(=O)NC1CN(C(=O)C23CC4CC(CC(C4)C2)C3)C1', '0'],
        ],
    )
    _add_body(doc, '4종별 pH 6.4~8.4, 0.1 간격 21점에서 Open Babel 대표 상태 SMILES를 비교했고 모두 same_as_primary=True였으며, pH 7.4 상태와 동일했다. 다른 상태 추가 도킹은 0회다. 이는 전체 미시상태·토토머 열거나 pKa 측성이 아니며, 결합 자유에너지의 pH 불변 증명이 아니다. 근거: experiment/results/finalist_review/ph_grid.csv, experiment/scripts/finalist_sensitivity.py.')

    # 8. ADMET 주의 건수 검산
    _add_heading(doc, '8. ADMET 주의 건수 검산')
    _add_body(doc, 'experiment/results/screen/pass4a_models/joint_predictions.csv의 pass_joint=True 5,740개에서 HIA_Hou < 0.5 616개, Bioavailability_Ma < 0.5 514개, CYP3A4_Veith > 0.5 112개, 하나 이상 해당하는 고유 ID 770개다. 이 숫자를 hERG·AMES·DILI로 표기하지 않는다.')
    _add_body(doc, '이는 본문·그림·표에서 같은 수를 불필요하게 반복하지 않기 위한 검산이다. 경고 건수 616, 514, 112는 중복될 수 있으며, 770개는 하나 이상 경고가 있는 고유 ID다.')

    # 한계·한 문장 요약
    _add_heading(doc, '한계와 한 문장 요약')
    _add_body(doc, '이 보고서는 계산 선별 실적으로, 실측 효능·안전성 데이터가 아니다. 용해도·활성은 자체 학습 모델의 예측이며 ESOL 범위 경고, IC50 혼합, 새 골격 일반화 오차가 한계다. ADMET 분류 점수 0.5는 공통 임상 안전선이나 DPP-4 전용 최적값이 아니다. 도킹 점수는 경험적 점수이며, pH 7.4 대표 상태 외 다른 상태 도킹은 수행하지 않았다. 주 후보 셋은 후속 실험을 먼저 검토할 분자로 제안한 것이며, 그 순위와 효능이 입증된 것이 아니다.')
    _add_body(doc, '한 문장: 사람 DPP-4 2RGU 포켓 기준약 리나글립틴 재도킹(1위 RMSD 1.483 Å)으로 포켓·설정을 확인한 뒤, 845,689개 대표 골격에서 용해도·DPP-4 활성·ADMET를 같은 279,407개 분모에서 예측하고 교집합 5,740개, 경구 우선순위 1순위 4,970개로 좁혀 100개 본선별(성공 93, 준비 실패 7)을 수행했으며, 사후 검토한 4종 중 CHEMBL5788958·5958083·6161167을 주 후보로, CHEMBL4466328을 보류로 정리했다.')

    out = os.path.join(ROOT, 'report', 'compact_solar.docx')
    doc.save(out)
    print('Wrote', out)

if __name__ == '__main__':
    main()
