"""보고서 docx가 현재 스킬의 요구를 지켰는지 자동으로 점검한다.

**보고서를 쓰는 AI가 docx를 만든 뒤 반드시 실행한다.** FAIL이 남은 채로 사람에게 넘기지 않는다.

사용: python experiment/scripts/check_report.py [report.docx] [--pages]
  --pages  Word(Windows)로 쪽수를 센다. 없으면 쪽수는 점검하지 않는다.
FAIL이 하나라도 있으면 종료 코드 1이다. WARN은 사람이 확인할 항목이다.
"""
import hashlib
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from docx import Document

try:                                   # 윈도우 콘솔(cp949)에서 µ, − 같은 글자로 죽지 않게 한다
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]
OFFICIAL = [
    'experiment/results/report_figures/screening_counts.png',
    'experiment/results/redock_2rgu/overlay.png',
    'experiment/results/report_figures/docking_scatter.png',
    'experiment/results/report_figures/selection_steps.png',
    'experiment/results/report_figures/rule_ab_flow.png',
    'experiment/results/report_figures/rule_ab_passrate.png',
    'experiment/results/finalist_review/structures.png',
    'experiment/results/reinvent/reinvent_funnel.png',
    'experiment/results/reinvent/reinvent_scatter.png',
]
FINAL = ['CHEMBL3463330', 'CHEMBL4990373', 'CHEMBL36631', 'CHEMBL4247833', 'CHEMBL4983542', 'CHEMBL1558522', 'CHEMBL3953432', 'CHEMBL5075094']
LEAK = ['【작성', '[표]', '】', '|---', '![', '수업 예시', '출처를 붙였다', 'SKILL', '템플릿']   # 이 문구가 있으면 지침이 새어 나온 것
# 양식의 【작성】 브리프 6곳에 '쓰지 않는다'가 들어 있어 그 지시가 문장으로 새어 나온다.
# 경고로 두었더니 두 판 연속 샜고(한 번은 '이 숫자는 본문에 쓰지 않는다'라고 쓰면서
# 그 숫자를 본문에 다 적었다), 정당하게 쓰인 적은 세 판 중 한 번도 없었다. FAIL로 올린다.
BRIEF = ['쓰지 않는다', '한 행으로 넣는다']
SOFT = ['라고 쓴다']                      # 본문에 정당하게 쓰일 수 있어 사람이 확인한다
MUST = ['Why?', '규칙 A', '규칙 B', '용해도 미검증', '후속 검증 우선 후보', '1.526', '1.483', 'S1', 'S8', '사후', 'added', '로그값', '파란 선',
        '더 좋은 다른 후보가 없는', '1 µM', '양성 대조', 'priority', '0.557', '0.593', '0.500',
        'Mol2Mol', '4,697', '4,679', '4,566', 'GEN', '유래 시드']
OLD = [r'CHEMBL5788958', r'main100', r'Prioritized', r'Selected for docking', r'(?<![\d,.])93개']

res = []
def rec(level, name, detail=''): res.append((level, name, detail))

args = [a for a in sys.argv[1:] if not a.startswith('--')]
path = Path(args[0]) if args else ROOT / 'report/report.docx'
if not path.exists():
    sys.exit(f'파일이 없다: {path}')
doc = Document(str(path))
paras = [p.text for p in doc.paragraphs]
cells = [c.text for t in doc.tables for r in t.rows for c in r.cells]
body = '\n'.join(paras); alltext = body + '\n' + '\n'.join(cells)

# 그림: 공식 PNG 7개만, 모두 포함
z = zipfile.ZipFile(path)
got = [hashlib.md5(z.read(n)).hexdigest() for n in sorted(z.namelist()) if n.startswith('word/media/')]
off = {hashlib.md5((ROOT / f).read_bytes()).hexdigest(): f for f in OFFICIAL}
foreign = [h for h in got if h not in off]
missing = [f for h, f in off.items() if h not in got]
rec('FAIL' if foreign else 'PASS', '공식 그림만 사용', f'공식이 아닌 이미지 {len(foreign)}개' if foreign else '')
rec('FAIL' if missing else 'PASS', f'공식 그림 {len(OFFICIAL)}개 모두 포함', ', '.join(Path(m).name for m in missing))

# 글꼴과 크기
fonts, sizes = set(), {}
for p in doc.paragraphs:
    for r in p.runs:
        if r.text.strip():
            fonts.add(r.font.name)
            if r.font.size: sizes[r.font.size.pt] = sizes.get(r.font.size.pt, 0) + len(r.text)
rec('PASS' if fonts <= {'맑은 고딕'} else 'FAIL', '글꼴 맑은 고딕', f'{fonts}')
main = max(sizes, key=sizes.get) if sizes else None
rec('PASS' if main == 11 else 'FAIL', '본문 11pt', f'가장 많은 글자 크기 {main}pt')

# 남은 빈칸·지침 문장
bad = [k for k in LEAK if k in alltext]
rec('FAIL' if bad else 'PASS', '빈칸·지침 문장 없음', ', '.join(bad))
brief = [k for k in BRIEF if k in alltext]
rec('FAIL' if brief else 'PASS', '작성 지시 문구가 본문에 없음',
    (', '.join(brief) + ' — 양식의 브리프를 문장으로 옮긴 것이다. 지시가 아니라 사실을 서술한다') if brief else '')
soft = [k for k in SOFT if k in alltext]
rec('WARN' if soft else 'PASS', '지침 문장(‘…라고 쓴다’ 등)이 본문에 없음', ', '.join(soft) + ' (문맥 확인)' if soft else '')
old = [k for k in OLD if re.search(k, alltext)]
rec('FAIL' if old else 'PASS', '옛 93개 후보 흔적 없음', ', '.join(old))

# 필수 내용
miss = [k for k in MUST if k not in alltext]
rec('FAIL' if miss else 'PASS', '필수 문구와 수치', ', '.join(miss))
missid = [k for k in FINAL if k not in alltext]
rec('FAIL' if missid else 'PASS', '최종 후보 5개, 사후 추가 2개, 예비 1개의 ID', ', '.join(missid))
rec('FAIL' if re.search(r'골격당 하나를 남겨|골격당 1개\(13개\)', alltext) else 'PASS', '‘골격당 하나로 13개’ 표현 없음')
rec('FAIL' if re.search(r'무작위[^.\n]{0,25}0\.56', alltext) else 'PASS', '무작위 기준선 0.500(0.56 아님)')
rec('FAIL' if ('56.8' in body or '8.7%' in body) else 'PASS', '통과율 56.8·8.7은 그림에만(본문 반복 없음)')
rec('FAIL' if re.search(r'1\.483[^.\n]{0,30}(기준|충족)', body) and '1.526' not in body else 'PASS', '검증 RMSD는 pH 7.4 값(1.526) 포함')

# 구조: 그림·표 번호, 표 수, 참고문헌
nfig = len(re.findall(r'^그림 \d+\.', body, re.M)); ntab = len(re.findall(r'^표 \d+\.', body, re.M))
rec('PASS' if nfig == len(OFFICIAL) else 'FAIL', f'그림 캡션 {len(OFFICIAL)}개', f'{nfig}개')
# 표·그림은 양식(report_template.md)이 정한 것이 그 순서 그대로 있어야 한다.
# 개수만 세면 표가 빠져도 통과한다(실제로 참조 구조표와 GNINA 설정표가 빠진 채 PASS가 났다).
TPL = (ROOT / 'report/report_template.md').read_text(encoding='utf-8')
for label, want, got in (
        ('표', re.findall(r'^\[표\] (.+?)\s*$', TPL, re.M), re.findall(r'^표 \d+\. (.+?)\s*$', body, re.M)),
        ('그림', re.findall(r'^!\[(.+?)\]\(', TPL, re.M), re.findall(r'^그림 \d+\. (.+?)\s*$', body, re.M))):
    miss = [x for x in want if x not in got]
    extra = [x for x in got if x not in want]
    if miss or extra:
        detail = ('빠짐: ' + ', '.join(miss) if miss else '') + (('  없는 것: ' + ', '.join(extra)) if extra else '')
    elif got != want:
        detail = '순서가 양식과 다르다'
    else:
        detail = f'{len(got)}개'
    rec('PASS' if got == want else 'FAIL', f'양식이 정한 {label} {len(want)}개가 순서대로 있음', detail)
longest = max((len(c) for c in cells), default=0)
rec('WARN' if longest > 40 else 'PASS', '표 한 칸 40자 이하(긴 칸은 좁은 열에서 접혀 표를 두 쪽으로 늘린다)', f'최장 {longest}자')
i = max((k for k, t in enumerate(paras) if t.strip() == '참고문헌'), default=-1)
refs = [t for t in paras[i + 1:] if t.strip()] if i >= 0 else []
cited = {int(m) for m in re.findall(r'\[(\d+)\]', '\n'.join((paras[:i] if i >= 0 else paras) + cells))}
rec('PASS' if len(refs) >= 10 else 'FAIL', '참고문헌 10개 이상', f'{len(refs)}개')
unref = sorted(cited - set(range(1, len(refs) + 1)))
rec('FAIL' if unref else 'PASS', '본문 인용 번호가 목록에 있음', str(unref))
notcited = sorted(set(range(1, len(refs) + 1)) - cited)
# 경고로 두었더니 네 번의 재현에서 네 번 다 무시됐다. 19개 중 2개만 인용한 채로 끝났다.
rec('FAIL' if notcited else 'PASS', '목록의 모든 문헌이 본문에서 인용됨(9절의 배치표대로)',
    f'인용 안 된 번호 {notcited}' if notcited else '')

# 절별 본문 글자 수(표·그림 캡션·참고문헌 제외) — 스킬 8절의 한도
BUDGET = [('요약', 450), ('1. 질병과 표적', 800), ('2. 후보 선별 흐름', 1000), ('3. 사용한 모델과 판단 기준', 550),
          ('4. 도킹 결과와 점수 검증', 1800), ('5. 최종 후보', 3100),
          ('6. 신규 구조 생성(REINVENT)', 1500), ('7. 결론과 한계', 1400)]
# 절별 한도는 한 절이 독식하는 것만 막는 느슨한 울타리다(합은 10,600자).
# 분량을 실제로 묶는 것은 아래 합계 한도이고, 이 값이 18쪽에 해당한다.
# 절마다 빠듯하게 조였더니 판마다 걸리는 절이 달라 깎는 바퀴만 늘었다
# (실측: 1절이 한 판 393자, 다른 판 710자. 같은 스킬·같은 근거인데도 1.8배).
TOTAL = 9400
HEADS = [b[0] for b in BUDGET[1:]]
counts = {b[0]: 0 for b in BUDGET}
bullets6 = 0
len6 = []
cur = '요약'
for t in paras:
    txt = t.strip()
    if not txt:
        continue
    hit = next((h for h in HEADS if txt == h or txt == h.split('. ')[1]), None)
    if hit:
        cur = hit
        continue
    if txt == '참고문헌':
        cur = None
        continue
    if cur is None or re.match(r'^(그림|표) \d+\.', txt):
        continue
    if cur == '7. 결론과 한계' and txt.startswith('•'):
        bullets6 += 1
        len6.append(len(txt))
    counts[cur] += len(txt)

over = [f'{k} {counts[k]:,}/{lim:,}' for k, lim in BUDGET if counts[k] > lim]
total, tlim = sum(counts.values()), TOTAL
rec('FAIL' if over else 'PASS', '절별 본문 글자 수 한도', ', '.join(over))
rec('FAIL' if total > tlim else 'PASS', f'본문 합계 {tlim:,}자 이하', f'{total:,}자')
print('      절별 본문 글자 수: ' + '  '.join(f'{k.split(".")[0]}={counts[k]:,}' for k, _ in BUDGET))
rec('FAIL' if bullets6 > 7 else 'PASS', '7절(결론과 한계) 글머리표 7줄 이하(한계 6 + 후속 연구 1)', f'{bullets6}줄')
# 줄 수만 세면 줄이 길어져도 통과한다(실측: 6줄이 795자로 한도 950의 결론 절을 혼자 넘겼다)
over6 = [n for n in len6 if n > 70]
rec('WARN' if over6 else 'PASS', '7절(결론과 한계) 글머리표 한 줄 70자 이하(스킬 8절. 절 한도를 넘겼을 때 먼저 줄일 곳)',
    (f'{len(over6)}줄 초과, 최장 {max(len6)}자' if over6 else (f'최장 {max(len6)}자' if len6 else '')))

# 쪽수(선택)
if '--pages' in sys.argv:
    out = Path(tempfile.gettempdir()) / 'check_report.pdf'
    ps = (f"$w=New-Object -ComObject Word.Application;$w.Visible=$false;$d=$w.Documents.Open('{path.resolve()}');"
          f"$d.Repaginate();$n=$d.ComputeStatistics(2);$d.Close(0);$w.Quit();Write-Output $n")
    try:
        n = int(subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True, timeout=180).stdout.strip())
        rec('FAIL' if n > 18 else 'PASS', '쪽수(한도 18쪽. 과제 한도는 20쪽)', f'{n}쪽')
    except Exception as e:
        rec('WARN', '쪽수 계산 실패', str(e)[:80])

for lv, nm, dt in res:
    print(f'{lv:4}  {nm}' + (f'  -> {dt}' if dt else ''))
nf = sum(1 for r in res if r[0] == 'FAIL'); nw = sum(1 for r in res if r[0] == 'WARN')
print(f'\nFAIL {nf}  WARN {nw}  PASS {len(res) - nf - nw}')
sys.exit(1 if nf else 0)
