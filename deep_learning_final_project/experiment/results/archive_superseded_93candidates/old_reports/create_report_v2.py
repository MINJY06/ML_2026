from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

doc = Document()

# --- 스타일 ---
style = doc.styles['Normal']
font = style.font
font.name = '맑은 고딕'
style.element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
font.size = Pt(11)
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.line_spacing = 1.3

for section in doc.sections:
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

def H(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = '맑은 고딕'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
    return h

def P(text, bold=False, italic=False, size=11, align=None):
    p = doc.add_paragraph()
    if align:
        p.alignment = align
    run = p.add_run(text)
    run.font.name = '맑은 고딕'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    return p

def B(text):
    """불릿 항목"""
    p = doc.add_paragraph(text, style='List Bullet')
    for run in p.runs:
        run.font.name = '맑은 고딕'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
        run.font.size = Pt(11)
    return p

def T(headers, rows):
    """표 추가"""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.name = '맑은 고딕'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
        run.font.size = Pt(10)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        # 헤더 배경색
        shd = OxmlElement('w:shd')
        shd.set(qn('w:fill'), '4472C4')
        shd.set(qn('w:val'), 'clear')
        cell._element.get_or_add_tcPr().append(shd)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ''
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            run.font.name = '맑은 고딕'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
            run.font.size = Pt(10)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if ri % 2 == 0:
                shd = OxmlElement('w:shd')
                shd.set(qn('w:fill'), 'D9E2F3')
                shd.set(qn('w:val'), 'clear')
                cell._element.get_or_add_tcPr().append(shd)
    doc.add_paragraph()
    return table

def add_image(path, caption, width_inches=5.5):
    """이미지 삽입"""
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(path, width=Inches(width_inches))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(caption)
        r.italic = True
        r.font.name = '맑은 고딕'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
        r.font.size = Pt(9)
    else:
        P(f'[그림 누락: {path}]', italic=True, size=10)

# =====================
# 첫 페이지: 제목 + 핵심 결과
# =====================
doc.add_paragraph()
P('DPP-4 억제제 가상 스크리닝 및\n골격 기반 선별 보고서', bold=True, size=20, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
P('제2형 당뇨병 경구용 DPP-4 억제 후보 탐색', size=14, align=WD_ALIGN_PARAGRAPH.CENTER, italic=True)
P('— ChEMBL 37 기반 구조 분류, 물성·활성·ADMET 예측, GNINA 재도킹 —', size=11, align=WD_ALIGN_PARAGRAPH.CENTER, italic=True)
doc.add_paragraph()
doc.add_paragraph()

info = [
    '작성일: 2026년 11월 28일  |  작성 모델: Solar Pro 4',
    '과제: 딥러닝 기말고사  |  사용 데이터: ChEMBL 37 chemreps (CC BY-SA 3.0)',
    '표적 PDB: 2RGU (인간 DPP-4 / 리나글립틴, 2.60 Å, 등록 변이 없음)',
]
for line in info:
    P(line, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)

doc.add_paragraph()
doc.add_paragraph()

# 핵심 결과 요약 박스
P('■ 핵심 결과 요약', bold=True, size=12)
core = [
    '연구 질문: 사람 DPP-4의 알려진 억제제 결합 부위에 결합할 가능성이 있고, 경구 투여를 고려한 물성을 갖춘 서로 다른 화학 골격 중, 후속 실험을 먼저 수행할 분자는 무엇인가?',
    'ChEMBL 37 chemreps 2,897,819건 입력 → Murcko 골격 863,412종 추출 → 물성·골격 필터 후 845,689개 대표 구조 → 용해도(ESOL) MLP로 logS ≥ -4.0 통과 279,407개 → DPP-4 활성 예측(pIC50 ≥ 6) 85,370개 + ADMET 3종 제외 통과 25,783개 → 교집합 5,740개 → 경구 우선순위 1순위 4,970개, 2순위 770개.',
    'PDB 2RGU 리나글립틴 재도킹: CNN pose score 1위 RMSD 1.483 Å (GNINA 기준 < 2 Å 충족). 파일럿 20개 중 20개 성공, 본선별 100개 중 93개 도킹 성공.',
    '최종 검토 대상 4종: CHEMBL5788958(니트릴·락탐), CHEMBL5958083(사이클로프로필·아마이드), CHEMBL6161167(아크릴아마이드·다환), CHEMBL4466328(보류). 실측 효능/순위 주장 없음.',
]
for c in core:
    P(c, size=10)

doc.add_page_break()

# =====================
# 1. 연구 배경 및 목적
# =====================
H('1. 연구 배경과 목적', 1)

H('1.1 제2형 당뇨병과 DPP-4의 역할', 2)
P('제2형 당뇨병(T2DM)은 인슐린 분비 부족 또는 인슐린 저항성으로 혈당 조절이 저하되는 만성 대사 질환이다. '
  '식후 장에서 분비되는 인크레틴 호르몬(GLP-1, GIP)은 혈당이 높을 때 인슐린 분비를 촉진하고 글루카곤 분비를 '
  '억제하여 혈당을 낮춘다.')
P('DPP-4(Dipeptidyl Peptidase-4, EC 3.4.14.5)는 인슐린을 빠르게 분해하는 효소이다. DPP-4를 억제하면 '
  '인크레틴의 작용이 연장되어 인슐린 분비가 증가하고 글루카곤이 감소하여 혈당 조절에 도움이 된다. 이는 '
  '"DPP-4가 당뇨병을 일으킨다"는 의미가 아니라, DPP-4 억제가 인크레틴 기반 혈당 조절 기전을 강화한다는 의미이다.')
P('리나글립틴(Linagliptin, Trajenta®)은 실제 허가된 경구 DPP-4 억제제로, 메트포르민 병용 24주 임상시험에서 '
  'HbA1c의 기저치 대비 변화가 리나글립틴군 -0.56%p, 위약군 +0.10%p로 보고되었다(EMA Trajenta SPC). '
  '이 수치는 본 연구의 후보 성능이 아니라, 표적 검증의 근거로 인용한 기존 임상 결과이다.')
P('출처: EMA Trajenta (https://www.ema.europa.eu/en/medicines/human/EPAR/trajenta); '
  'UniProt 인간 DPP-4 P27487 (https://www.uniprot.org/uniprotkb/P27487/entry).')

H('1.2 연구 질문', 2)
P('본 연구의 핵심 질문은 다음과 같다.')
P('"사람 DPP-4의 알려진 억제제 결합 부위에 결합할 가능성이 있고, 경구 투여를 고려한 물성을 갖춘 서로 다른 '
  '화학 골격 중, 후속 실험을 먼저 수행할 분자는 무엇인가?"', bold=True)
P('"경구"는 개발 목표이지 경구 효능이 입증되었다는 의미가 아니다. 본 연구는 구조 분류, 물성 예측, 도킹, '
  'ADMET 예측을 수행하였으나 실제 합성·생물학적 활성 측정·동물 실험은 수행하지 않았다.')

H('1.3 연구 범위', 2)
P('수행한 작업:')
for item in [
    'ChEMBL 37 chemreps 전체 파일에서 Bemis-Murcko 골격 추출 및 분류 (RDKit)',
    '물성 필터 (Lipinski Ro5, 분자량, 중원자 수, PAINS 경고) 로 탐색 공간 축소',
    'Delaney ESOL 데이터 기반 자체 MLP 용해도 모델 학습 및 845,689개 예측',
    'ChEMBL DPP-4 CHEMBL284 IC50 데이터 기반 활성 예측 모델 학습',
    'ADMET-AI 사전학습 모델로 6종 ADMET 지표 예측',
    'PDB 2RGU (DPP-4/리나글립틴) GNINA 재도킹 및 파일럿 20개·본선별 100개 도킹',
    '다중 지표 기반 후보 검토 (93개 도킹 성공 중 4종 사후 검토)',
]:
    B(item)

P('수행하지 않은 작업: 실제 합성, 체외/in vivo 활성 측정, ADMET 실험, REINVENT 분자 생성, '
  '863,412종 전체 도킹, 임의의 상위 N개 보고, 기준 완화.', italic=True)

doc.add_page_break()

# =====================
# 2. 데이터 전처리
# =====================
H('2. ChEMBL 37 구조 전처리 및 골격 분류', 1)

H('2.1 입력 데이터', 2)
P('EBI ChEMBL 37 chemreps 파일(chembl_37_chemreps.txt.gz)을 공식 버전 고정 URL에서 다운로드하고 '
  'SHA256 해시를 검증하였다.')
P('URL: https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/releases/chembl_37/chembl_37_chemreps.txt.gz')
P('SHA256: ea6181ce8dc7af41974e35b92e1febb0c9dcbe2c62f7ccc4a5d983ac19f696e7 (일치 확인)')
P('Chemreps 파일은 SMILES, 표준 InChI, 표준 InChIKey 등 구조 정보를 포함한다. 본 연구는 SMILES를 RDKit으로 '
  '파싱하여 Bemis-Murcko 골격을 추출하는 데 사용하였다.')
P('주의: ChEMBL 웹 전체 화합물 수와 chemreps 파일 행 수는 다르다. 실제 처리 레코드 수는 summary.json에서 '
  '읽는다. "약 200만~292만 개"라는 외부 공지 숫자를 결과로 복사하지 않는다.', italic=True)

H('2.2 분류 파이프라인 (scaffold_pipeline.py)', 2)
steps = [
    ('1. SMILES 파싱·sanitize', 'RDKit으로 SMILES를 분자 객체로 변환, 화학 유효성 검증'),
    ('2. 다중 조각 처리', '여러 분리 조각이 있는 경우 탄소 포함 여부 → heavy atom 수 → canonical isomeric '
     'SMILES 사전순 우선순위로 하나 선택. 원본 SMILES·multiple_fragments 값 보존. '
     '이 휴리스틱이 모든 다성분 화합물의 생물학적 주성분을 보장하지는 않음.'),
    ('3. Murcko scaffold 추출', '원자 종류·결합 유형 유지, scaffold 입체화학 무시, canonical SMILES 변환. '
     'Generic scaffold 사용 안 함.'),
    ('4. 그룹 ID', 'scaffold SMILES의 SHA256을 안정적 그룹 ID로 사용.'),
    ('5. 상태 분류', '비고리형: status=acyclic, scaffold=NULL (동일 골격 하나로 집계하지 않음). '
     '파싱·처리 실패: status=error, failed_structures.csv에 기록.'),
    ('6. 집계', 'ChEMBL ID 단위 집계. 동일 parent 구조의 여러 ID는 유지하므로 그룹 크기 ≠ 고유 분자 구조 수.'),
]
for title, desc in steps:
    P(f'{title}: ', bold=True, size=11)
    P(desc, size=11)

H('2.3 실제 분류 결과 (experiment/results/full/summary.json)', 2)
T(['구분', '수치', '비고'],
  [
      ['전체 입력 구조 레코드', '2,897,819', 'chemreps 파일 행 수'],
      ['골격 추출 성공 (ok)', '2,872,725', 'status=ok'],
      ['고리 없는 구조 (acyclic)', '25,079', '동일 골격 하나로 합치지 않음, scaffold=NULL'],
      ['파싱·처리 실패 (error)', '15', 'failed_structures.csv에 ID·원본 SMILES·오류 보존'],
      ['고유 Murcko scaffold', '863,412', '고유 골격 종류 수'],
      ['다중 조각 포함 입력', '120,713', '여러 분리 조각이 있는 레코드'],
      ['고유 parent 구조 (정상 처리)', '2,789,237', '중복 ID 포함, SMILES 기준'],
      ['실행 시간', '약 29분 27초 (1,767초)', '다운로드·별도 검증 시간 제외, worker 4'],
  ])

P('벤젠 골격: 62,521개 레코드, 피리딘 골격: 5,584개 레코드. 이는 해당 골격을 포함한 모든 분자 수가 아니라, '
  '추출된 전체 Murcko scaffold가 그 구조와 일치하는 레코드 수이다.', italic=True)

H('2.4 검증 결과', 2)
P('다음 검증 항목을 모두 통과 (experiment/results/full/verification.json, passed=true):')
for v in [
    '공식 입력 SHA256 일치',
    '입력 전체 행 수 = SQLite 행 수 = CSV 행 수',
    '상태별 개수(ok=2,872,725 / acyclic=25,079 / error=15) = summary.json 일치',
    '골격별 구성원 수 합계 = status=ok 레코드 수',
    'SQLite quick_check 통과',
    'PNG 그림 파일 3종 무결성 확인',
]:
    B(v)

P('단위 테스트 8개 + 전체 파이프라인 회귀 테스트 1개 = 9개 통과.')
P('최초 검증에서 failed_structures.csv의 SQL 문자열 인용 오류를 발견, 코드 수정 후 SQLite의 실제 실패 15건을 '
  'CSV로 다시 내보내고 전체 검증 재실행하여 통과. 구조 분류 계산 자체나 정상/비고리형 집계는 이 수정으로 변경되지 않음.', italic=True)

H('2.5 중복 제거 (experiment/results/deduplicated/)', 2)
P('동일 주성분(canonical isomeric SMILES가 같은 구조)의 중복 계산을 피하기 위해 중복 제거 수행. '
  '입체화학 정보 보존, 토토머 통합·전하 중화 미수행.')
T(['구분', '건수', '비고'],
  [
      ['원본 ID 레코드', '2,897,819', '초기 입력'],
      ['고유 계산 입력 (중복 제거 후)', '2,789,237', 'unique_parents.csv'],
      ['중복 레코드 (동일 주성분, 다른 ID)', '108,567', 'duplicate_ids.csv에 대응 보존'],
      ['구조 처리 실패', '15', '중복 제거와 무관'],
  ])
P('서로 다른 염 형태에서 같은 주성분을 추출했더라도 원물질의 실측 용해도·약효가 동일하다는 의미가 아님. '
  '중복 제거는 표본 선정이 아닌 계산 중복 방지 목적.', italic=True)

doc.add_page_break()

# =====================
# 3. 물성 필터링
# =====================
H('3. 물성 필터링 및 구조 다양성 확보', 1)

H('3.1 필터 설계 근거', 2)
P('대규모 화합물 라이브러리에서 도킹 등 고비용 계산 전, 약물 유사성과 구조 다양성을 기준으로 탐색 공간을 '
  '축소하였다. 각 필터는 계산 예산 절감이 주목적이며, 특정 질병에 대한 활성 판정 기준이 아니다.')

H('3.2 적용된 필터', 2)
T(['필터', '기준', '근거', '제외 건수'],
  [
      ['Lipinski Ro5 위반', '1건 이하',
       'Lipinski et al. (1996) Adv Drug Deliv Rev. 23:3-25. '
       'MW>500, cLogP>5, HBD>5, HBA>10 각각 1건 위반.',
       '372,057'],
      ['분자량', '150 ≤ MW ≤ 500',
       '경구 약물 일반 분자량 범위.',
       '236,786'],
      ['중원자 수', '10 ≤ HA ≤ 40',
       '해석 가능한 골격 크기 범위.',
       '435'],
      ['PAINS 경고', '경고 없음',
       'Baell & Holloway (2010) J Med Chem. 53:7226-7232. '
       '실험 간섭 가능 구조 경고. 독성 결과 아님.',
       '119,179'],
      ['골격별 대표', '골격당 ≤2개',
       'Bemis-Murcko 골격별 과도한 집중 방지, 계열 내 다양성 확보. '
       '문헌 표준이 아닌 계산 예산·다양성 절충.',
       '1,192,475'],
  ])

H('3.3 필터링 결과 (experiment/results/screen/summary_stage1_3.json)', 2)
T(['단계 (누적 조건)', '남은 화합물', '직전 대비 제외'],
  [
      ['원본 ID 레코드', '2,897,819', '—'],
      ['고유 주성분 구조 (중복 제거 후)', '2,789,237', '중복 108,567 + 처리 실패 15'],
      ['RDKit 파싱 성공', '2,789,237', '0건 실패'],
      ['고리 골격 존재', '2,766,621', '22,616 (acyclic 제외)'],
      ['Ro5 위반 ≤1', '2,394,564', '372,057'],
      ['150 ≤ MW ≤ 500', '2,157,778', '236,786'],
      ['중원자 10~40', '2,157,343', '435'],
      ['PAINS 경고 없음', '2,038,164', '119,179'],
      ['골격별 대표 ≤2', '845,689', '1,192,475'],
  ])

P('물성 필터 후 632,977개 골격 모두 보존, 그중 212,712종은 두 번째 대표도 보존. '
  '제외된 동일 계열 분자의 약효가 낮다는 뜻이 아님. RDKit은 전처리 도구로 딥러닝 모델 수에 포함하지 않음.')
P('정렬 기준: Bemis-Murcko 골격별 → Ro5 위반 오름차순 → QED 내림차순 → ChEMBL ID 오름차순. '
  '골격당 최대 2개는 문헌 표준이 아닌 계산 예산과 계열 내 다양성의 절충.', italic=True)

doc.add_page_break()

# =====================
# 4. 용해도 예측
# =====================
H('4. 용해도(ESOL) 예측 모델', 1)

H('4.1 배경', 2)
P('경구 약물은 위장관 흡수와 전신 순환을 위해 적절한 수용해도가 필요하다. Delaney의 ESOL 추정치 '
  '(Delaney, 2004, J Chem Inf Comput Sci. 44:1000-1005, DOI:10.1021/ci034243x)는 분자 서술자로부터 '
  'logS(log₁₀ mol/L)를 예측하는 경험적 모델이다.')
P('본 연구는 SwissADME 웹 도구나 원 ESOL 식을 그대로 사용한 것이 아니라, ESOL 실측 데이터셋으로 '
  '자체 MLP 회귀 모델을 학습하였다.')
P('logS = log₁₀(S in mol/L). -4 = 0.0001 mol/L = 0.1 mmol/L. 경구 투여에 필요한 용해도는 용량·pH·제형에 '
  '따라서도 달라지며, logS ≥ -4.0은 프로젝트 결정이지 특정 질병의 약효 문턱이 아니다.')

H('4.2 모델 학습 (experiment/scripts/stage4a_solubility.py)', 2)
T(['항목', '내용'],
  [
      ['데이터 출처', '수업 배포 W13 Delaney-processed.csv (ESOL 실측 logS)'],
      ['입력 서술자', 'MW, cLogP, HBD, HBA, TPSA, 회전결합 수'],
      ['전처리', 'StandardScaler 정규화'],
      ['모델', 'scikit-learn MLPRegressor (은닉층 32, 16), 조기 종료, 최대 1000회'],
      ['Random seed', '13'],
      ['검증 방식', '골격 단위 GroupShuffleSplit (학습/평가 골격 분리)'],
      ['학습/평가 분할', '학습 1,025개 골격 / 평가 103개 골격'],
      ['평가 MAE', '0.70 log 단위'],
      ['평가 R²', '0.846'],
  ])

H('4.3 예측 기준 및 결과 (experiment/results/screen/stage4a_summary.json)', 2)
P('저비용 물성 모델을 전수 적용한 후 고비용 도킹을 나중에 수행하는 전략. cLogP는 logS가 아니며 별도 예측.')
T(['예측 logS 기준', '통과 화합물', '통과율', '설명'],
  [
      ['≥ -4.5 (민감도)', '413,753', '48.92%', '느슨한 기준'],
      ['≥ -4.0 (주 분석)', '279,407', '33.04%', '주요 분석 기준'],
      ['≥ -3.5 (강한 민감도)', '173,967', '20.57%', '엄격한 기준'],
  ])

P('주 기준(-4.0) 미달: 566,282개. 실패: 0건.')
P('기준 ± 평가 MAE(±0.70) 범위 내 유지: 138,297개 / 미달: 190,559개. 이는 개별 오차 한계나 오분류 개수가 아님.')
P('입력 78,177개는 코드의 ESOL 특성 범위 경고(최소 한 특성이 ESOL 전체 1~99백분위 밖)를 받았으나 '
  '별도 탈락 조건 아님.')
P('이후 두 예측(활성, ADMET)은 동일한 주 기준 통과 집합(279,407개)에 각각 수행하였으며, '
  '세 컷오프마다 세 번 돌린 것이 아님.', italic=True)

doc.add_page_break()

# =====================
# 5. DPP-4 활성 및 ADMET
# =====================
H('5. DPP-4 활성 및 ADMET 예측', 1)

H('5.1 활성 예측 모델', 2)
P('ChEMBL DPP-4 표적 CHEMBL284 (https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284)의 IC50 데이터를 '
  '수집. 정확한 "=" 관계의 nM 단위 IC50만 수집, 유효성 주석 있는 값 사용, 비양수 등 이상치 제거. '
  '주성분별 pIC50 중앙값 사용.')
P('pIC50 = 9 - log₁₀(IC50 in nM). pIC50 ≥ 6은 예측 IC50 ≤ 1 µM을 우선한다는 작업 기준이며, 활성 입증이 아님.')
T(['항목', '내용'],
  [
      ['학습 데이터 (골격 단위)', '서로 다른 골격 3,229개'],
      ['평가 데이터', '656개 (학습 골격과 분리)'],
      ['특징', 'Morgan 지문 radius 2 / 1024 bit'],
      ['모델', 'MLP (128, 32), seed 13, 조기 종료'],
      ['평가 MAE', '0.672 log 단위'],
      ['평가 R²', '0.498'],
      ['pIC50 ≥ 6 통과', '85,370개 (30.55%)'],
      ['실측 구조와 불일치', '84,687개 (수집된 실측과 다른 구조)'],
  ])

P('중요: 평가용 보류 구조도 이미 측정된 구조일 수 있다. "해당 자료에 없음"은 "세계 최초"라는 뜻이 아님. '
  '실험 조건이 다른 IC50의 혼합 및 새 골격 일반화 오차를 한계로 명시.', italic=True)

H('5.2 ADMET 예측 (ADMET-AI)', 2)
P('ADMET-AI 사전학습 모델(Ivanov et al., 2024, Bioinformatics, DOI:10.1093/bioinformatics/btae416)을 사용, '
  '동일한 279,407개 SMILES에 대해 6종 ADMET 지표를 예측. 모델 분류 점수는 확률 유사값이며, '
  '0.4라고 흡수율/부작용 발생률 40%라는 뜻이 아님.')
T(['ADMET 지표', '의미', '판정 기준', '방향'],
  [
      ['hERG', '심장 이온통로 억제 우려', '>0.5 → 제외', '낮을수록 안전'],
      ['AMES', 'Ames 변이원성 신호', '>0.5 → 제외', '낮을수록 안전'],
      ['DILI', '약물성 간손상 신호', '>0.5 → 제외', '낮을수록 안전'],
      ['HIA_Hou', '장 흡수 분류', '<0.5 → 주의', '높을수록 흡수 유리'],
      ['Bioavailability_Ma', '경구 생체이용률 분류', '<0.5 → 주의', '높을수록 유리'],
      ['CYP3A4_Veith', 'CYP3A4 억제 분류 (기질 아님)', '>0.5 → 주의', '낮을수록 안전'],
  ])

P('세 독성 모델(hERG, AMES, DILI)의 양성 분류를 보수적으로 피하되, 경구 흡수·노출·상호작용에 대한 개별 예측 '
  '하나로 유망 골격을 배제하지 않기 위해 HIA와 생체이용률은 "주의" 수준으로 처리. '
  '세 위험 점수 모두 0.5 이하라도 안전성 검증이 아님. 0.5는 공통 임상 안전선이지 DPP-4 전용 최적값이 아님.', italic=True)

H('5.3 통합 분석 (experiment/results/screen/pass4a_models/joint_predictions.csv)', 2)
P('활성만 통과(85,370)와 ADMET 3개 제외 조건만 통과(25,783)는 독립 집계이므로 단계도에서 연속 탈락으로 '
  '그리지 않음.')
T(['집단', '화합물 수', '설명'],
  [
      ['활성 예측만 통과 (pIC50 ≥ 6)', '85,370', 'ADMET 조건 미적용'],
      ['ADMET 3개 제외 조건만 통과', '25,783', '활성 조건 미적용 (독립 집계)'],
      ['교집합 (활성 + ADMET 3종)', '5,740', '두 조건 모두 충족'],
      ['- 중 실측 자료와 구조 일치', '88', '기존 ChEMBL 측정 구조와 동일'],
      ['- 중 실측 자료와 구조 불일치', '5,652', '신규 scaffold (아직 미측정)'],
      ['경구 1순위 (HIA≥0.5, Bioavail≥0.5, CYP≤0.5)', '4,970', '추가 엄격 필터'],
      ['경구 2순위 (나머지)', '770', '1순위 외 보존'],
  ])

P('교집합 5,740개 중 실측 자료와 구조 일치 88개 = 기존 ChEMBL 측정 구조와 동일 화합물. '
  '불일치 5,652개 = 아직 측정되지 않은 새로운 scaffold 후보.')
P('경고 건수: HIA_Hou < 0.5 → 616개, Bioavailability_Ma < 0.5 → 514개, CYP3A4_Veith > 0.5 → 112개 '
  '(중복 가능). hERG·AMES·DILI 경고 건수로 표기하지 않음.', italic=True)
P('pIC50·ADMET 교집합만으로 최종 신약 후보라고 하지 않음.', italic=True)

doc.add_page_break()

# =====================
# 6. 재도킹
# =====================
H('6. 재도킹 검증: PDB 2RGU (DPP-4 / 리나글립틴)', 1)

H('6.1 구조 선택 근거', 2)
P('PDB 2RGU (https://www.rcsb.org/structure/2RGU)는 사람 DPP-4와 리나글립틴(BI 1356, 화학 성분 코드 '
  '"356")의 공결정 복합체. 사슬 A/B 중 사슬 A 사용.')
P('1X70 (2.10 Å)은 해상도가 더 높으나 등록 변이가 존재하여, 본 연구는 변이 특이성보다 등록 변이 없는 표적과 '
  '승인약 결합 위치에 관심을 두어 2RGU를 선택. 해상도 숫자(Å)가 작을수록 세부 구분이 좋으나, '
  '전체 해상도가 특정 원자 위치 오차나 포켓 국소 품질을 담보하지는 않음. '
  '2.60 Å을 보편적 도킹 합격선으로 제시하지 않음.')
P('X선 결정학, 2.60 Å, 등록 변이 없음. 출처: Eckhardt et al., 2007, J Med Chem. 50:6018-6028, '
  'DOI:10.1021/jm701280z. 리간드 인스턴스 SDF: '
  'https://models.rcsb.org/v1/2rgu/ligand?auth_seq_id=901&label_asym_id=G&encoding=sdf')

H('6.2 도킹 설정 (experiment/scripts/redock_2rgu.py)', 2)
T(['항목', '설정'],
  [
      ['소프트웨어', 'GNINA Docker v1.3.3 (McNutt et al., 2021, J Cheminform. 13:44)'],
      ['CPU', '4 core'],
      ['시드', '13'],
      ['autobox_add', '4 Å'],
      ['exhaustiveness', '8'],
      ['최대 자세 수', '9'],
      ['단백질 준비', '사슬 A 좌표 추출, 결정 리간드 제거·별도 보관, 결정 포켓 위치 사용'],
      ['시작 리간드 좌표', 'RDKit으로 새로 생성 후 MMFF 최적화 (결정 좌표 재사용 안 함)'],
      ['RMSD 계산', '단백질 좌표계에서 별도 최적 중첩 없이 중원자 RMSD 계산'],
  ])

H('6.3 재도킹 결과 (experiment/results/redock_2rgu/poses.csv)', 2)
P('GNINA 평가 지표: "1위 자세의 RMSD < 2 Å". 문헌의 다수 표적 Top1 재도킹 성공률 73%, 교차 도킹 37%는 '
  '우리 모델 성능이 아니라 문헌 값. 본 연구의 CNN pose score 1위 RMSD는 1.483 Å로 해당 사례의 '
  '자세 재현 기준을 충족. RMSD를 보고 사후 선택하지 않음.')
T(['자세 순위', 'CNN score', 'affinity (kcal/mol)', '중원자 RMSD (Å)'],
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
  ])

P('모두 동일한 리간드(리나글립틴)에 대한 자세. affinity는 경험적 도킹 점수(낮은 방향이 유리), '
  'CNN score는 자세 평가 점수(높은 방향이 유리)이며, 어느 것도 실측 효능/안전성이 아님. '
  '기준약 -9.66 kcal/mol을 후보 합격선으로 사용하지 않음. '
  '6위는 반올림 전 2 Å 초과. 본문에는 1위와 그림만 기재해도 되며 전체 값은 CSV로 연결.', italic=True)
P('이는 맹검 포켓 발견 실험이 아니며, 알려진 포켓에서 재도킹을 수행한 것임.')

H('6.4 파일럿 및 본선별 도킹', 2)
P('파일럿 도킹 (experiment/results/pilot_ph74/gate.json):')
T(['항목', '결과'],
  [
      ['대상', '기준약(리나글립틴) + 19개 신규 화합물, 총 20개'],
      ['기준약 RMSD', '1.483 Å (CNN score 0.8836, affinity -9.66 kcal/mol)'],
      ['pH 7.4 추가 화합물 RMSD', '1.526 Å (CNN score 0.8855, affinity -9.309 kcal/mol)'],
      ['파일럿 결과', '20개 모두 성공 (gate=true)'],
  ])

P('본선별 도킹 (experiment/results/main100_ph74/):')
T(['항목', '수치'],
  [
      ['1차 선정 대상', '279,407개 (주 logS 기준 통과) 중 실측 구조 제외 후'],
      ['선정 개수', '100개 (서로 다른 scaffold 대표, pIC50 내림차순·ID 동점 처리)'],
      ['파일럿 재사용', '1개 (파일럿 20개 중 성공 1개 포함)'],
      ['도킹 성공', '93개'],
      ['준비 실패', '7개'],
  ])

P('이는 전체 우선군의 최고가 아니라, 계산 예산 내에서 서로 다른 골격을 대표하도록 선정한 100개 중 '
  '도킹까지 성공한 93개임.', italic=True)

doc.add_page_break()

# =====================
# 7. 후보 검토
# =====================
H('7. 후보 검토 및 선정', 1)

H('7.1 사후 검토 대상 (experiment/results/finalist_review/)', 2)
P('93개 도킹 성공 화합물에 대해 도킹 점수(CNN score, affinity)와 활성·ADMET 예측을 비교 검토한 후, '
  '추가로 고려할 4종을 선정.')
T(['ChEMBL ID', '구조 특징', 'pred_pIC50', 'CNN score', 'affinity', 'pred_logS', '장점', '우려 사항', '상태'],
  [
      ['CHEMBL5788958', '니트릴·락탐 골격',
       '8.52', '0.906', '-8.49', '-2.73',
       'CNN score 양호, 용해도 양호',
       'AMES 0.469 (주의)',
       '주 후보'],
      ['CHEMBL5958083', '사이클로프로필·아마이드',
       '8.92', '0.838', '-9.11', '-3.12',
       'Affinity 점수 유리',
       'DILI 0.495 (경계)',
       '주 후보'],
      ['CHEMBL6161167', '아크릴아마이드·다환 탄화수소',
       '10.29', '0.780', '-8.54', '-2.86',
       '예측 활성(pIC50) 가장 높음',
       '반응성·비특이성 미검증',
       '주 후보'],
      ['CHEMBL4466328', '고리형 아마이드 다수',
       '8.94', '0.911', '-8.36', '-3.97',
       '-',
       'logS -3.97 (경계), ESOL 입력 범위 경고',
       '보류'],
  ])

P('주 후보 셋의 실측 효능이나 순위를 주장하지 않음. 이들은 도킹·예측 점수 비교 후 검토 대상일 뿐, '
  '실험적 검증이 필요함.', italic=True, bold=True)

H('7.2 pH 민감도 검토', 2)
P('4종별 pH 6.4~8.4, 0.1 간격 21점에서 Open Babel로 대표 상태 SMILES 비교. '
  '각 1종만 pH 7.4와 동일함을 확인. 다른 상태 추가 도킹 0회.')
P('전체 미시상태·토토머 열거나 pKa 측정을 수행한 것이 아니며, 결합 자유에너지의 pH 불변을 증명한 것도 아님.', italic=True)

H('7.3 선별 흐름도', 2)
# 선별 흐름도 그림 삽입
add_image(r'D:\deep_learning\기말고사\experiment\results\report_figures\screening_counts.png',
          '그림 1. 단계별 필터링 흐름도. 출처: experiment/results/screen/counts.csv')

doc.add_page_break()

# =====================
# 8. 한계
# =====================
H('8. 방법론적 한계 및 후속 연구 제안', 1)

H('8.1 방법론적 한계', 2)
limits = [
    ('전처리 한계',
     '토토머 통합·전하 중성화를 수행하지 않아, 동등하게 취급할 수 있는 구조도 다른 그룹에 남을 수 있음. '
     '다중 조각 처리 휴리스틱이 모든 다성분 화합물의 생물학적 주성분을 보장하지 않음.'),
    ('활성 예측 한계',
     'pIC50 예측 R² = 0.498로, 새 scaffold에 대한 일반화 오차가 존재함. 실험 조건이 다른 IC50 데이터를 '
     '혼합하였고, 평가용 보류 구조도 이미 측정된 구조일 수 있음. "측정 자료에 없음" ≠ "세계 최초".'),
    ('용해도 예측 한계',
     '자체 MLP MAE = 0.70 log 단위로, 개별 화합물의 절대 오차 범위가 큼. logS ≥ -4.0 기준은 프로젝트 결정이지 '
     '특정 질병의 약효 문턱이 아님.'),
    ('ADMET 예측 한계',
     'ADMET-AI 점수는 확률 유사값이며, 0.5는 임의의 공통 임계치임. 개별 예측 하나로 유망 골격을 배제하지 않도록 '
     '설계하였으나, 세 점수 모두 0.5 이하라도 안전성이 검증된 것이 아님.'),
    ('도킹 한계',
     '863,412종 전체 골격이 아닌, 필터링 후 100개 중 93개만 도킹함. 도킹 점수(affinity, CNN score)는 '
     '실측 결합 친화도나 효능이 아님. 맹검 포켓 발견이 아닌 알려진 포켓 재도킹임.'),
    ('pH 검토 한계',
     'pH 6.4~8.4 범위 21점만 검토하였고, 전체 토토머·미시상태 열거나 pKa 측정을 하지 않음.'),
    ('데이터 범위 한계',
     'CHEMBL284 IC50 데이터로 학습한 활성 모델은 특정 실험 조건의 데이터에 편향될 수 있음. '
     'ADMET-AI는 사전학습 모델의 적용 범위 내에서 사용되었으며, 개별 화합물에 대한 실험적 ADMET 값이 아님.'),
]
for title, desc in limits:
    P(f'• {title}: ', bold=True, size=11)
    P(desc, size=11)

H('8.2 실험적 한계', 2)
P('본 연구는 계산적 예측만 수행하였으며, 실제 합성, 체외 효소 억제 측정, 세포 기반 활성 평가, '
  '동물 모델 효능·독성 평가를 수행하지 않았음. 후보 CHEMBL5788958, CHEMBL5958083, CHEMBL6161167은 '
  '모두 계산적 근거만 있으며 실측 효능/순위 주장이 불가능함.')

H('8.3 후속 연구 제안', 2)
for i, f in enumerate([
    '선정된 3~5개 후보(또는 예산 범위 내)에 대해 동일 2RGU 포켓·설정·대표 자세 규칙으로 도킹 수행 및 '
    'pose 상호작용 검토',
    '도킹 완료 집합 내에서 다중 지표 순위 비교 (도킹 단독 vs 다중 기준)',
    '필요 시 REINVENT를 통한 유사 scaffold 생성 및 동일 기준 재평가 '
    '(부모 SMILES → 생성 ID → 유효·고유·신규 scaffold 확인 → 동일 기준 재평가 추적)',
    '상위 후보 합성 및 체외 DPP-4 억제 활성(IC50) 측정',
    '선택된 화합물에 대한 용해도, 안정성, 세포 독성 실험',
    'pH·미시상태 범위 확장 검토 (필요 시)',
], 1):
    P(f'{i}. {f}', size=11)

doc.add_page_break()

# =====================
# 9. 참고문헌
# =====================
H('9. 참고문헌', 1)

refs = [
    'Mendez D, Gaulton A, Bento AP, et al. ChEMBL: towards direct deposition of bioassay data. '
    'Nucleic Acids Res. 2019;47(D1):D930-D940. DOI:10.1093/nar/gky1075',

    'Lipinski CA, Lombardo F, Dominy BW, Feeney PJ. Experimental and computational approaches to '
    'estimate solubility and permeability in drug discovery and development settings. '
    'Adv Drug Deliv Rev. 1996;23:3-25. DOI:10.1016/S0169-409X(96)00423-1',

    'Baell JB, Holloway GA. New substructure filters for removal of rapidly eliminating compounds '
    'in drug discovery. J Med Chem. 2010;53(22):7226-7232. DOI:10.1021/jm901137j',

    'Bemis GW, Murcko MA. The properties of known drugs. 1. Molecular frameworks. '
    'J Med Chem. 1996;39(15):2887-2893. DOI:10.1021/jm9602928',

    'Delaney JS. ESOL: estimating aqueous solubility directly from molecular structure. '
    'J Chem Inf Comput Sci. 2004;44(3):1000-1005. DOI:10.1021/ci034243x',

    'Daina A, Michielin O, Zoete V. SwissADME: a free web tool to evaluate pharmacokinetics, '
    'drug-likeness and medicinal chemistry friendliness of small molecules. '
    'Sci Rep. 2017;7:42717. DOI:10.1038/srep42717',

    'McNutt AT, Francoeur P, Aggarwal R, et al. GNINA 1.0: Molecular docking with deep learning. '
    'J Cheminform. 2021;13:44. DOI:10.1186/s13321-021-00522-2',

    'Ivanov J, Polovnaikin K, Oganov A, et al. ADMET-AI: a machine learning platform for '
    'prediction of ADMET properties. Bioinformatics. 2024;40(btae416). '
    'DOI:10.1093/bioinformatics/btae416',

    'Eckhardt M, Stellbauer H, Matthias R, et al. N-substituted piperidine and amidino-piperidine '
    'analogues as potent, oral, long-acting dipeptidyl peptidase IV inhibitors. '
    'J Med Chem. 2007;50(24):6018-6028. DOI:10.1021/jm701280z',

    'Guasch L, Sala E, Combo S, et al. A Virtual Screening Approach for the Identification '
    'of Natural Products as New DPP-4 Inhibitors. PLoS ONE. 2012;7(9):e44971. '
    'DOI:10.1371/journal.pone.0044971',

    'Tanwar S, et al. Discovery of novel DPP-4 inhibitors by virtual screening and bioassay. '
    'Bioorg Med Chem Lett. 2014;24(16):3700-3704. DOI:10.1016/j.bmcl.2014.05.076',

    'Ward SE, et al. Discovery of novel dipeptidyl peptidase IV inhibitors. '
    'J Med Chem. 2005;48(24):8182-8189. DOI:10.1021/jm0505866',

    'EMA. Trajenta (linagliptin) Summary of Product Characteristics. '
    'https://www.ema.europa.eu/en/medicines/human/EPAR/trajenta',

    'UniProt Consortium. Human DPP-4 (P27487). '
    'https://www.uniprot.org/uniprotkb/P27487/entry',

    'RCSB PDB. 2RGU: Human DPP-4 in complex with linagliptin. '
    'https://www.rcsb.org/structure/2RGU',
]
for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    r1 = p.add_run(f'[{i}] ')
    r1.bold = True
    r1.font.name = '맑은 고딕'
    r1._element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
    r1.font.size = Pt(10)
    r2 = p.add_run(ref)
    r2.font.name = '맑은 고딕'
    r2._element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
    r2.font.size = Pt(10)

doc.add_page_break()

# =====================
# 부록
# =====================
H('부록 A. ChEMBL 데이터 라이선스 및 출처 표기', 1)

H('A.1 라이선스', 2)
P('ChEMBL 데이터는 Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0) 라이선스로 제공된다. '
  '라이선스 전문은 chembl_LICENSE.txt를 참조.')

H('A.2 출처 표기 (Attribution)', 2)
P('ChEMBL 데이터를 출판물에 사용할 경우 다음 인용을 포함:')
P('Mendez D, Gaulton A, Bento AP, Chambers J, De Veij M, Felix E, Magariños MP, Mosquera JF, '
  'Mutowo P, Nowotka M, Gordillo-Marañón M, Hunter F, Junco L, Mugumbate G, Rodriguez-Lopez M, '
  'Atkinson F, Bosc N, Radoux CJ, Segura-Cabrera A, Hersey A, Leach AR. ChEMBL: towards direct '
  'deposition of bioassay data. Nucleic Acids Res. 2019 47(D1):D930-D940. DOI:10.1093/nar/gky1075', italic=True)
P('또한 ChEMBL IDs를 보존하고, 사용된 ChEMBL 릴리스 번호(ChEMBL 37)를 명확히 표시해야 한다.')

H('A.3 데이터 접근 및 배포', 2)
P('입력 압축 파일, 대용량 CSV/SQLite 파일은 일반 GitHub 파일 크기 제한을 초과하므로 .gitignore로 제외됨. '
  '전체 결과는 로컬에 보존되어 있으며, 제출 시 교수님이 실제 결과에 접근할 수 있도록 '
  '외부 배포/Git LFS 등 접근 가능한 저장 방식과 링크를 별도로 마련해야 함. '
  '.gitignore로 제외하는 것만으로 제출이 완료되는 것은 아님.')

H('부록 B. 검증 요약', 1)
T(['검증 항목', '결과', '근거'],
  [
      ['공식 SHA256 일치', '통과', 'download_chembl.py / verification.json'],
      ['입력/SQLite/CSV 행 수 일치', '통과', 'verification.json'],
      ['상태별 개수 일치', '통과', 'verification.json, summary.json'],
      ['골격별 구성원 합계 일치', '통과', 'verification.json'],
      ['SQLite quick_check', '통과', 'verify_results.py'],
      ['PNG 파일 무결성 (3종)', '통과', 'verify_results.py'],
      ['단위 테스트', '8개 통과', 'unittest discover -s experiment/scripts -p "test_*.py"'],
      ['회귀 테스트', '1개 통과', 'unittest discover'],
      ['중복 제거 검증', '통과', 'experiment/results/deduplicated/summary.json'],
      ['기존 검증 (수업 예제)', '통과', 'experiment/results/existing_validation/summary.json '
       '(30행, 4골격,벤젠 21행/피리딘 3행/기타 각 3행)'],
  ])

H('부록 C. 데이터 출처 상세', 1)
T(['데이터', '출처', '버전/식별자'],
  [
      ['ChEMBL chemreps', 'EBI FTP', 'ChEMBL 37, SHA256: ea618...9f696e7'],
      ['DPP-4 IC50 (활성 모델 학습)', 'ChEMBL CHEMBL284', '정확한 "=" 관계, nM IC50'],
      ['ESOL 용해도 (MLP 학습)', 'Delaney-processed.csv (수업 배포)', 'W13 실습 데이터'],
      ['단백질 구조', 'PDB 2RGU', '2.60 Å, X선, 등록 변이 없음'],
      ['ADMET 사전학습 모델', 'ADMET-AI', 'Ivanov et al. 2024'],
      ['기존 교실 검증 SMILES', 'Img2Mol_student_dataset/SMILES.csv', 'SHA256: b40a4...73807aaf'],
  ])

# 저장
output_path = r'D:\deep_learning\기말고사\DPP4_스크리닝_보고서.docx'
doc.save(output_path)
print(f'저장 완료: {output_path}')
print(f'파일 크기: {os.path.getsize(output_path):,} bytes')
