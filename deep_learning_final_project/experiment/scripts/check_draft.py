# -*- coding: utf-8 -*-
"""docx 를 만들기 전에 `report/report.md` 를 검사한다. Word 를 쓰지 않아 0.2 초면 끝난다.

`check_report.py` 는 docx 를 만들고(0.8 초) 쪽수까지 보면(Word 자동화 12 초) 한 바퀴에 13 초가
걸린다. 분량이 넘쳐서 도는 바퀴는 대부분 글자 수 문제이고, 그것은 마크다운만 보고도 알 수 있다.
그래서 **이 검사가 통과할 때까지 여기서만 고치고**, 통과한 뒤에 한 번만 docx 를 만든다.

절별 한도는 `check_report.py` 의 BUDGET 을 그대로 읽어 온다(두 곳에 적어 두면 어긋난다).

사용: python -X utf8 experiment/scripts/check_draft.py [report/report.md]
한도를 넘긴 절이 있으면 종료 코드 1 이다.
"""
import ast
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]
TPL = ROOT / 'report/report_template.md'
CHECKER = ROOT / 'experiment/scripts/check_report.py'


def budget_from_checker():
    """check_report.py 소스에서 BUDGET 목록만 꺼낸다. 불러오면 docx 를 읽으려 해서 쓸 수 없다."""
    src = CHECKER.read_text(encoding='utf-8')
    m = re.search(r'^BUDGET = (\[.*?\])\n', src, re.S | re.M)
    if not m:
        sys.exit('check_report.py 에서 BUDGET 을 찾지 못했다. 두 파일이 어긋났다.')
    return ast.literal_eval(m.group(1))


def main(path):
    BUDGET = budget_from_checker()
    text = path.read_text(encoding='utf-8')
    tpl = TPL.read_text(encoding='utf-8')
    res = []
    rec = lambda ok, name, detail='': res.append((ok, name, detail))

    # 1) 빈칸이 남았는지
    slots = re.findall(r'【작성[^】]*】', text)
    rec(not slots, '양식의 빈칸 【작성…】이 모두 채워짐', f'{len(slots)}곳 남음' if slots else '')

    # 2) 양식이 정한 절 제목, 표 줄, 그림 줄이 그대로 있는지
    for label, pat in (('절 제목', r'^## .+$'), ('표 줄', r'^\[표\] .+$'), ('그림 줄', r'^!\[.+?\]\(.+?\)$')):
        want = re.findall(pat, tpl, re.M)
        got = re.findall(pat, text, re.M)
        miss = [x for x in want if x not in got]
        detail = '' if got == want else (
            ('빠짐: ' + ' / '.join(m[:40] for m in miss)) if miss else
            ('순서가 양식과 다르다' if sorted(got) == sorted(want) else f'{len(got)}개 있음'))
        rec(got == want, f'양식의 {label} {len(want)}개가 순서 그대로', detail)

    # 3) 절별 본문 글자 수 — check_report.py 와 같은 규칙(표·그림 줄·캡션·참고문헌 제외)
    heads = [b[0] for b in BUDGET[1:]]
    counts = {b[0]: 0 for b in BUDGET}
    cur, in_ref = BUDGET[0][0], False
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith('## '):
            title = line[3:].strip()
            if title == '참고문헌':
                in_ref = True
                continue
            in_ref = False
            cur = next((h for h in heads if title.startswith(h.split('.')[0] + '.')), cur)
            continue
        if in_ref or not line:
            continue
        if line.startswith(('|', '[표]', '![')):
            continue
        # `# 제목` 한 줄은 렌더러가 본문 문단으로 넣어 check_report.py 가 요약에 센다.
        if line.startswith('# '):
            line = line[2:].strip()
        elif line.startswith('#'):
            continue
        # 렌더러는 굵게 표시만 지운다. 백틱은 그대로 남으므로 빼지 않는다(실측으로 맞춘 값이다).
        counts[cur] += len(line.replace('**', ''))

    over = []
    for name, lim in BUDGET:
        n = counts[name]
        flag = '  ← 초과' if n > lim else ''
        print(f'  {name:28} {n:>6,} / {lim:,}{flag}')
        if n > lim:
            over.append(f'{name} {n - lim:,}자 초과')
    total, tlim = sum(counts.values()), sum(b[1] for b in BUDGET)
    print(f'  {"본문 합계":28} {total:>6,} / {tlim:,}')
    rec(not over, '절별 본문 글자 수 한도', ' / '.join(over))
    rec(total <= tlim, '본문 합계 한도', f'{total:,}자')

    print()
    bad = 0
    for ok, name, detail in res:
        bad += not ok
        print(('PASS' if ok else 'FAIL') + f'  {name}' + (f'  -> {detail}' if detail else ''))
    print(f'\nFAIL {bad}  PASS {len(res) - bad}')
    if not bad:
        print('\n다음: python -X utf8 experiment/scripts/build_report.py')
        return 0

    # 틀이 어긋난 것과 분량이 넘친 것은 할 일이 다르다. 어느 쪽인지 짚어 준다.
    structural = any(not ok for ok, name, _ in res if '순서 그대로' in name)
    if structural:
        print('\n이 초안은 지금 양식보다 오래되었다. 절 제목·표 줄·그림 줄은 손으로 더하지 말고,')
        print('  report/report_template.md 를 report/report.md 로 **다시 복사**한 뒤 빈칸을 처음부터 채운다.')
        print('  (빈 절만 끼워 넣으면 내용 없는 절이 그대로 보고서에 들어간다.)')
    if any(not ok for ok, name, _ in res if '글자 수' in name or '합계' in name):
        print('\n분량은 report.md 안에서 줄인다. 줄이는 순서는 SKILL.md 8절에 있다.')
    print('\n이 검사가 FAIL 0 이 될 때까지 build_report.py 를 돌리지 않는다.')
    return 1


if __name__ == '__main__':
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'report/report.md'
    if not p.exists():
        sys.exit(f'초안이 없다: {p}  (report_template.md 를 report.md 로 복사하고 빈칸을 채운다)')
    sys.exit(main(p))
