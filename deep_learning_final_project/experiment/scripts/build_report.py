"""report/report.md 를 report/report.docx 로 변환한다.

글은 마크다운으로 쓰고, 여백·표 열 폭·문단 간격·그림 삽입은 이 스크립트가 맡는다.
사용: python experiment/scripts/build_report.py [입력.md] [출력.docx]
(기본값: report/report.md -> report/report.docx, 경로 기준은 deep_learning_final_project/)

지원하는 마크다운:
  # 제목 / ## 절 제목 / ### 소제목
  일반 문단, **굵게**, - 글머리표
  | a | b | 표 (둘째 줄은 |---|---|), 바로 앞 줄에 `[표] 캡션` 을 쓰면 표 캡션
  ![그림 캡션](경로)   경로는 deep_learning_final_project/ 기준
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
FONT = '맑은 고딕'
PAGE_W, MARGIN = 21.0, 2.5            # A4 폭, 좌우 여백(cm) -> 본문 폭 16 cm
BODY_W = PAGE_W - 2 * MARGIN
NAVY, LIGHT = '1F3864', 'DCE6F1'
MAX_FIG_H = 7.0                       # 그림 최대 높이(cm). 9 이상이면 쪽 끝에 못 들어가 그림이 통째로 밀려 쪽수가 늘고, 너무 낮춰도 그만큼 쪽 끝이 비므로 7이 가장 적게 빈다
ALLOWED_FIGS = {                      # 보고서에 쓸 수 있는 그림은 이 아홉 개뿐이다
    'experiment/results/report_figures/screening_counts.png',
    'experiment/results/redock_2rgu/overlay.png',
    'experiment/results/report_figures/docking_scatter.png',
    'experiment/results/report_figures/rule_ab_flow.png',
    'experiment/results/report_figures/selection_steps.png',
    'experiment/results/report_figures/rule_ab_passrate.png',
    'experiment/results/finalist_review/structures.png',
    'experiment/results/reinvent/reinvent_funnel.png',
    'experiment/results/reinvent/reinvent_scatter.png',
}
OLD_MARKERS = ['CHEMBL5788958', 'CHEMBL5958083', 'CHEMBL4466328', 'CHEMBL5361167', '93개', '100개 중', 'pilot_ph74/main100']


def set_font(run, size=11, bold=None, color=None, italic=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def add_inline(par, text, size=11, color=None, bold=None):
    for i, part in enumerate(re.split(r'\*\*(.+?)\*\*', text)):
        if part:
            set_font(par.add_run(part), size, bold=True if (i % 2 or bold) else None, color=color)


def spacing(par, after=11, before=0, line=1.15):
    pf = par.paragraph_format
    pf.space_after, pf.space_before, pf.line_spacing = Pt(after), Pt(before), line
    pf.left_indent = pf.first_line_indent = Cm(0)


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def cell_margins(table, top=60, bottom=60, left=120, right=120):
    tblPr = table._tbl.tblPr
    mar = OxmlElement('w:tblCellMar')
    for k, v in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        e = OxmlElement(f'w:{k}'); e.set(qn('w:w'), str(v)); e.set(qn('w:type'), 'dxa'); mar.append(e)
    tblPr.append(mar)


def borders(table):
    tblPr = table._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for k in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{k}')
        e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4'); e.set(qn('w:space'), '0'); e.set(qn('w:color'), '000000')
        b.append(e)
    tblPr.append(b)


def text_len(s):
    """표시 폭 추정: 한글·전각은 2, 나머지는 1."""
    return sum(2 if ord(c) > 0x2E80 else 1 for c in s)


def col_widths(rows, fs=10.5):
    """열 폭(cm): 내용 길이에 비례, 합은 본문 폭. 2열 표는 첫 열을 좁게 고정한다."""
    n = len(rows[0])
    if n == 2:
        first = max(text_len(re.sub(r'\*\*', '', r[0])) for r in rows)
        w0 = min(max(first * 0.2 + 0.8, 2.4), BODY_W * 0.25)
        return [w0, BODY_W - w0]
    m = [max(min(text_len(re.sub(r'\*\*', '', r[i])), 45) for r in rows) for i in range(n)]
    m = [max(x, 6) for x in m]
    tot = sum(m)
    w = [BODY_W * x / tot for x in m]
    # 가장 긴 낱말이 줄바꿈으로 끊기지 않는 최소 폭(cm)을 보장하고 나머지를 다른 열에서 덜어 낸다
    char, pad = 0.0222 * fs, (0.45 if fs > 10 else 0.25)   # 영문 한 글자 폭과 칸 안쪽 여백(cm)
    need = [min(max(text_len(tok) for r in rows for tok in re.sub(r'\*\*', '', r[i]).split() or ['']) * char + pad, 3.6) for i in range(n)]
    widest = max(range(n), key=lambda i: m[i])   # 문장이 들어가는 가장 긴 열은 긴 낱말도 줄바꿈해도 되므로 최소 폭을 낮춘다
    need[widest] = 4.0 if n >= 7 else min(need[widest], 2.0)   # 이유가 들어가는 긴 열은 열이 많은 표에서도 4 cm 이상 확보
    for _ in range(n):
        short = [i for i in range(n) if w[i] < need[i]]
        if not short:
            break
        give = sum(need[i] - w[i] for i in short)
        rest = [i for i in range(n) if i not in short and w[i] > need[i]]
        room = sum(w[i] - need[i] for i in rest)
        if room <= 0:
            break
        f = min(1.0, give / room)
        for i in rest:
            w[i] -= (w[i] - need[i]) * f
        for i in short:
            w[i] = need[i] if give <= room else w[i] + (need[i] - w[i]) * room / give
    return w


def add_table(doc, rows):
    n = len(rows[0])
    fs = 8 if n >= 8 else (9 if n == 7 else 10.5)    # 열이 많으면 글자를 줄여 ID와 머리글이 끊기지 않게 한다
    widths = col_widths(rows, fs)
    t = doc.add_table(rows=len(rows), cols=n)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    borders(t); cell_margins(t, left=60, right=60) if n >= 7 else cell_margins(t)
    two_col = n == 2
    nch = sum(len(c) for r in rows for c in r)
    keep_all = len(rows) <= 4 and nch <= 300        # 행이 적고 글이 짧은 표만 쪽을 넘기지 않는다. 칸 글이 긴 표는 쪽 사이에서 나뉘어야 앞 쪽 아래가 비지 않는다
    for ri, tr in enumerate(t.rows):
        trPr = tr._tr.get_or_add_trPr()
        e = OxmlElement('w:cantSplit'); trPr.append(e)   # 한 행이 두 쪽에 걸쳐 잘리지 않게 한다
        if ri == 0:
            h = OxmlElement('w:tblHeader'); trPr.append(h)   # 표가 다음 쪽으로 이어지면 머리글을 반복한다
    for ri, row in enumerate(rows):
        for ci in range(n):
            c = t.cell(ri, ci)
            c.width = Cm(widths[ci])
            p = c.paragraphs[0]
            spacing(p, after=0, line=1.1)
            if keep_all and ri < len(rows) - 1 or not keep_all and (ri == 0 or ri >= len(rows) - 2):
                p.paragraph_format.keep_with_next = True   # 짧은 표는 통째로, 긴 표는 머리글+첫 행과 마지막 두 행만 붙여 쪽 사이에서 나뉘게 한다
            txt = row[ci] if ci < len(row) else ''
            if ri == 0:
                shade(c, NAVY); add_inline(p, txt, fs, color='FFFFFF', bold=True)
            elif two_col and ci == 0:
                shade(c, LIGHT); add_inline(p, txt, fs, bold=True)
            else:
                add_inline(p, txt, fs)
    for ci, w in enumerate(widths):
        t.columns[ci].width = Cm(w)
    return t


def caption(doc, text, before=0):
    p = doc.add_paragraph()
    spacing(p, after=11, before=before)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p.add_run(text), 9.5, italic=True)


def build(src, out):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(MARGIN)
    sec.top_margin = sec.bottom_margin = Cm(2.5)
    st = doc.styles['Normal']; st.font.name = FONT; st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), FONT)

    raw = src.read_text(encoding='utf-8')
    if '【작성' in raw:
        n = raw.count('【작성')
        raise SystemExit(f'양식의 빈칸 【작성…】이 {n}곳 남아 있다. 모두 내용으로 바꾼 뒤 다시 실행한다.')
    bad = [m for m in OLD_MARKERS if re.search(r'(?<![\d,.])' + re.escape(m), raw)]
    if bad:
        raise SystemExit(f'옛 93개 후보 결과의 표현이 들어 있다: {bad}. 지우고 다시 실행한다.')
    lines = raw.split('\n')
    i, pending_cap, n_tab, n_fig, in_refs = 0, None, 0, 0, False
    used_figs = set()
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1; continue
        if ln.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-{2,}:?', c) for c in cells):
                    rows.append(cells)
                i += 1
            width_n = len(rows[0])
            rows = [(r + [''] * width_n)[:width_n] for r in rows]
            if pending_cap:
                n_tab += 1
                p = doc.add_paragraph(); spacing(p, after=4)
                set_font(p.add_run(f'표 {n_tab}. {pending_cap}'), 10, bold=True)
                p.paragraph_format.keep_with_next = True
                pending_cap = None
            add_table(doc, rows)
            sp = doc.add_paragraph(); spacing(sp, after=6)
            continue
        m = re.match(r'\[표\]\s*(.+)', ln)
        if m:
            pending_cap = m.group(1); i += 1; continue
        m = re.match(r'!\[(.*?)\]\((.+?)\)', ln.strip())
        if m:
            cap, path = m.group(1), ROOT / m.group(2)
            if m.group(2).replace('\\', '/') not in ALLOWED_FIGS:
                raise SystemExit(f'허용되지 않은 그림: {m.group(2)}. 허용 목록: {sorted(ALLOWED_FIGS)}. 그림을 새로 그리지 않는다.')
            if not path.exists():
                raise SystemExit(f'그림 파일이 없다: {path}')
            n_fig += 1; used_figs.add(m.group(2).replace('\\', '/'))
            p = doc.add_paragraph(); spacing(p, after=4); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            from PIL import Image
            with Image.open(path) as im:
                w, h = im.size
            width = BODY_W
            if BODY_W * h / w > MAX_FIG_H:
                width = MAX_FIG_H * w / h
            p.add_run().add_picture(str(path), width=Cm(width))
            p.paragraph_format.keep_with_next = True
            caption(doc, f'그림 {n_fig}. {cap}')
            i += 1; continue
        if ln.startswith('# '):
            p = doc.add_paragraph(); spacing(p, after=14)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_font(p.add_run(ln[2:].strip()), 18, bold=True, color=NAVY)
        elif ln.startswith('## '):
            p = doc.add_paragraph(); spacing(p, after=8, before=10)
            set_font(p.add_run(ln[3:].strip()), 14, bold=True, color=NAVY)
            p.paragraph_format.keep_with_next = True
            in_refs = ln[3:].strip() == '참고문헌'
        elif ln.startswith('### '):
            p = doc.add_paragraph(); spacing(p, after=6, before=4)
            set_font(p.add_run(ln[4:].strip()), 12, bold=True)
            p.paragraph_format.keep_with_next = True
        elif re.match(r'[-*] ', ln):
            p = doc.add_paragraph(); spacing(p, after=2 if in_refs else 4)
            p.paragraph_format.left_indent = Cm(0.6); p.paragraph_format.first_line_indent = Cm(-0.4)
            if in_refs:
                add_inline(p, ln[2:].strip(), 9)   # 참고문헌은 9pt로 줄여 쪽수를 아낀다
            else:
                add_inline(p, '• ' + ln[2:].strip())
        else:
            p = doc.add_paragraph(); spacing(p, after=11)
            add_inline(p, ln.strip())
        i += 1
    missing = sorted(ALLOWED_FIGS - used_figs)
    if missing:
        raise SystemExit(f'본문에 넣지 않은 필수 그림이 있다: {missing}. 템플릿의 위치에 ![캡션](경로) 줄을 넣고 다시 실행한다.')
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out)
    print(f'saved {out}  (표 {n_tab}, 그림 {n_fig})')


if __name__ == '__main__':
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'report/report.md'
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / 'report/report.docx'
    build(src, out)
