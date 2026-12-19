# -*- coding: utf-8 -*-
"""보고서에 적힌 선정 수치를 근거 파일에서 다시 계산해 대조한다.

`final_selection.py` 의 결과를 믿지 않고 `scored_all.csv` 한 장에서 선정 과정을
처음부터 다시 돌린다. 그래서 `selection_stdout.txt` 가 비어 있거나 깨져 있어도
13 개 골격 목록과 최종 후보 5 개가 근거에서 재생된다는 것을 보일 수 있다.

사용: python experiment/scripts/verify_report_numbers.py [scored_all.csv]
불일치가 하나라도 있으면 종료 코드 1 이다.
"""
import csv
import io
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / 'experiment/results/full4970/analysis/scored_all.csv'
ENRICH = ROOT / 'experiment/results/enrichment_dpp4_charge/enrichment_summary.json'

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

# ---- 보고서가 주장하는 값 (여기만 보고서와 맞추면 된다) ----
CLAIM = {
    '규칙 A 점수 있는 후보': 4673,
    '규칙 A Pareto 전선': 34,
    'ADMET 최대 0.45 이하': 20,
    'logS 경계 제외(13개 골격)': 13,
    '서로 다른 골격 수': 13,
    '규칙 B 포함 점수 있는 후보': 4866,
    '규칙 B Pareto 전선': 39,
    '설폭사이드 복구 건수': 15,
}
FINAL5 = ['CHEMBL3463330', 'CHEMBL4990373', 'CHEMBL36631', 'CHEMBL4247833', 'CHEMBL4983542']
RESERVE = 'CHEMBL1558522'
ADDED = ['CHEMBL3953432', 'CHEMBL5075094']        # 제외 풀 도킹에서 사후에 더한 2개
ADMET_CUT, TANIMOTO_CAP6, TANIMOTO_CAP8 = 0.45, 0.22, 0.24
# 2차(전하 맞춤) 대조 실험 — 보고서 4절과 그림 3(b)
ENRICH_CLAIM = {'n_active': 94, 'n_decoy': 470, 'CNNscore': 0.593, 'affinity': 0.601, '무작위': 0.500}
# REINVENT 확장 — 보고서 6절. 근거는 experiment/results/reinvent/
REINVENT_CLAIM = {
    '생성(유효·고유)': 4697,
    '신규(입체 포함 일치만 제외)': 4679,
    '신규(입체 무시해도 일치 없음)': 4566,
    '경구 우선까지 통과': 1477,
    '도킹 성공': 1444,
    'Pareto 전선': 31,
    'ADMET 0.45 이하': 23,
    'logS 경계 제외': 21,
    '골격당 하나': 16,
    '신규로 센 최종 수': 15,
}
RV = ROOT / 'experiment/results/reinvent'

res = []
def rec(ok, name, got, want=None):
    res.append((ok, name, got, want))

num = lambda r, k: float(r[k])
tru = lambda v: str(v).strip().lower() in ('1', 'true', 'yes', 'y', 't')
admet_max = lambda r: max(num(r, 'hERG'), num(r, 'AMES'), num(r, 'DILI'))


def pareto(rs):
    """CNNscore 높을수록, affinity 낮을수록, 예측 pIC50 높을수록 좋다.
    세 점수를 합산하지 않고, 세 값이 모두 자기보다 낫거나 같고 하나는 더 나은
    후보가 하나도 없는 분자만 남긴다."""
    keep = []
    for r in rs:
        c, a, p = num(r, 'cnn'), num(r, 'aff'), num(r, 'pic50')
        dominated = any(
            num(o, 'cnn') >= c and num(o, 'aff') <= a and num(o, 'pic50') >= p
            and (num(o, 'cnn') > c or num(o, 'aff') < a or num(o, 'pic50') > p)
            for o in rs)
        if not dominated:
            keep.append(r)
    return keep


def select(rs):
    """Pareto -> ADMET -> logS 경계 제외 -> 골격당 1개 -> CNNscore 순"""
    par = pareto(rs)
    adm = [r for r in par if admet_max(r) <= ADMET_CUT]
    cln = [r for r in adm if not tru(r['logS_border'])]
    best = {}
    for r in sorted(cln, key=lambda r: (-num(r, 'cnn'), r['chembl_id'])):
        best.setdefault(r['scaffold'], r)
    ranked = sorted(best.values(), key=lambda r: (-num(r, 'cnn'), r['chembl_id']))
    return par, adm, cln, ranked


def verify_reinvent():
    """보고서 6절의 수치를 reinvent/ 폴더에서 다시 센다. 폴더가 없으면 건너뛴다."""
    nov, flt, dock = RV / 'novelty.csv', RV / 'filter.csv', RV / 'dock/results.csv'
    if not (nov.exists() and flt.exists() and dock.exists()):
        rec(True, 'REINVENT 확장(근거 폴더 없음, 건너뜀)', '-')
        return
    rows = lambda f: list(csv.DictReader(io.open(f, encoding='utf-8-sig')))
    n = rows(nov)
    got = {'생성(유효·고유)': len(n)}
    loose = [r for r in n if not tru(r['is_seed']) and not tru(r['in_chembl'])]
    strict = [r for r in loose if not tru(r['seed_flat_match']) and not tru(r['in_chembl_flat_only'])]
    got['신규(입체 포함 일치만 제외)'] = len(loose)
    got['신규(입체 무시해도 일치 없음)'] = len(strict)

    f = rows(flt)
    got['경구 우선까지 통과'] = sum(1 for r in f
                                   if tru(r['pass_all_ruleB']) and not tru(r['is_seed']) and not tru(r['in_chembl']))
    d = {r['chembl_id']: r for r in rows(dock) if r['status'] == 'ok'}
    got['도킹 성공'] = len(d)

    # 본 선별과 같은 네 단계를 여기서 처음부터 다시 돌린다
    m = [dict(r, **d[r['gen_id']]) for r in f if r['gen_id'] in d]
    obj = [(num(r, 'cnnscore'), -num(r, 'affinity'), num(r, 'pred_pIC50')) for r in m]
    front = [i for i, a in enumerate(obj)
             if not any(all(b[k] >= a[k] for k in range(3)) and any(b[k] > a[k] for k in range(3)) for b in obj)]
    got['Pareto 전선'] = len(front)
    p1 = [m[i] for i in front if admet_max(m[i]) <= ADMET_CUT]
    got['ADMET 0.45 이하'] = len(p1)
    p2 = [r for r in p1 if not tru(r['logS_border'])]
    got['logS 경계 제외'] = len(p2)
    seen, p3 = set(), []
    for r in sorted(p2, key=lambda r: (-num(r, 'cnnscore'), r['gen_id'])):
        if r['scaffold'] not in seen:
            seen.add(r['scaffold']); p3.append(r)
    got['골격당 하나'] = len(p3)
    got['신규로 센 최종 수'] = sum(1 for r in p3 if not tru(r['is_seed']) and not tru(r['in_chembl'])
                                   and not tru(r['seed_flat_match']) and not tru(r['in_chembl_flat_only']))

    for k, want in REINVENT_CLAIM.items():
        rec(got[k] == want, f'REINVENT {k}', got[k], want)
    rec(len({r['scaffold'] for r in p3}) == len(p3), 'REINVENT 최종 후보의 골격이 모두 다름',
        f"{len({r['scaffold'] for r in p3})}종 / {len(p3)}개")


def main(path):
    rows = list(csv.DictReader(io.open(path, encoding='utf-8-sig')))
    A = [r for r in rows if r['rule'] == 'A']
    par, adm, cln, ranked = select(A)

    rec(len(A) == CLAIM['규칙 A 점수 있는 후보'], '규칙 A 점수 있는 후보', len(A), CLAIM['규칙 A 점수 있는 후보'])
    rec(len(par) == CLAIM['규칙 A Pareto 전선'], '규칙 A Pareto 전선', len(par), CLAIM['규칙 A Pareto 전선'])
    rec(len(adm) == CLAIM['ADMET 최대 0.45 이하'], 'ADMET 최대 0.45 이하', len(adm), CLAIM['ADMET 최대 0.45 이하'])
    rec(len(cln) == CLAIM['logS 경계 제외(13개 골격)'], 'logS 경계 제외', len(cln), CLAIM['logS 경계 제외(13개 골격)'])
    nsc = len({r['scaffold'] for r in cln})
    rec(nsc == CLAIM['서로 다른 골격 수'], '13개가 모두 다른 골격', nsc, CLAIM['서로 다른 골격 수'])
    rec(len(cln) == len(ranked), '골격당 1개 규칙으로 빠진 후보 없음', f'{len(cln)} -> {len(ranked)}')

    got5 = [r['chembl_id'] for r in ranked[:5]]
    rec(got5 == FINAL5, '최종 후보 5개와 순서', ', '.join(got5))
    rec(ranked[5]['chembl_id'] == RESERVE, '예비 후보(6번째)', ranked[5]['chembl_id'], RESERVE)

    rec(len(rows) == CLAIM['규칙 B 포함 점수 있는 후보'], '규칙 B 포함 점수 있는 후보', len(rows), CLAIM['규칙 B 포함 점수 있는 후보'])
    nrec = sum(1 for r in rows if r['source'] == 'recovered')
    rec(nrec == CLAIM['설폭사이드 복구 건수'], '설폭사이드 표기 복구 건수', nrec, CLAIM['설폭사이드 복구 건수'])
    parB = [r for r in rows if tru(r['pareto'])]
    rec(len(parB) == CLAIM['규칙 B Pareto 전선'], '규칙 B Pareto 전선', len(parB), CLAIM['규칙 B Pareto 전선'])
    rankedB = select(rows)[3]
    rec([r['chembl_id'] for r in rankedB[:5]] == FINAL5,
        '규칙 B로 다시 골라도 최종 5개 같음', ', '.join(r['chembl_id'] for r in rankedB[:5]))

    missing = [c for c in ADDED if c not in {r['chembl_id'] for r in rows}]
    rec(len(missing) == 2, '사후 추가 2개는 이 풀에 없음(제외 풀에서 옴)', f'{len(missing)}/2')

    # 다른 점수로 자르면 목록이 달라진다 — 보고서 5절의 주장
    byaff = {r['chembl_id'] for r in sorted(cln, key=lambda r: num(r, 'aff'))[:5]}
    bypic = {r['chembl_id'] for r in sorted(cln, key=lambda r: -num(r, 'pic50'))[:5]}
    rec(len(byaff & set(FINAL5)) == 2, 'affinity 상위 5개와 겹치는 수', len(byaff & set(FINAL5)), 2)
    rec(len(bypic & set(FINAL5)) == 1, '예측 pIC50 상위 5개와 겹치는 수', len(bypic & set(FINAL5)), 1)

    # ADMET 기준 민감도
    print('\n  ADMET 기준 민감도 (보고서: 0.30~0.50 에서 목록이 달라진다)')
    for cut in (0.30, 0.40, 0.45, 0.50):
        sub = [r for r in pareto(A) if admet_max(r) <= cut and not tru(r['logS_border'])]
        best = {}
        for r in sorted(sub, key=lambda r: (-num(r, 'cnn'), r['chembl_id'])):
            best.setdefault(r['scaffold'], r)
        top = [r['chembl_id'] for r in sorted(best.values(), key=lambda r: -num(r, 'cnn'))[:5]]
        print('    %.2f: 골격 %2d개, 상위 5개 중 최종 후보와 같은 것 %d개' % (cut, len(best), len(set(top) & set(FINAL5))))

    # 대조 실험 AUC (2차, 전하 맞춤)
    if ENRICH.exists():
        e = json.load(io.open(ENRICH, encoding='utf-8'))
        key = lambda pre: next((k for k in e if k.startswith(pre)), None)
        rec(e.get('n_active') == ENRICH_CLAIM['n_active'], '대조: 알려진 활성 수',
            e.get('n_active'), ENRICH_CLAIM['n_active'])
        rec(e.get('n_decoy') == ENRICH_CLAIM['n_decoy'], '대조: 비교 분자 수',
            e.get('n_decoy'), ENRICH_CLAIM['n_decoy'])
        for pre, want in (('CNNscore', ENRICH_CLAIM['CNNscore']),
                          ('affinity', ENRICH_CLAIM['affinity']),
                          ('무작위', ENRICH_CLAIM['무작위'])):
            k = key(pre)
            got = e[k]['auc'] if k else None
            rec(got == want, f'대조 AUC: {pre}', got, want)
        cnn = e[key('CNNscore')]
        rec(cnn['ci'][0] > 0.5, '대조: CNNscore 신뢰구간 하한 > 0.5(무작위보다는 나음)',
            f"{cnn['ci'][0]}~{cnn['ci'][1]}")
        rec(cnn['auc'] < 0.7, '대조: AUC 0.7 미만(변별력이 약하다는 결론과 맞음)', cnn['auc'])
        ksz = key('중원자')
        if ksz:
            print('\n  참고: 크기만 쓴 대조(중원자 수) AUC %.3f — 점수가 단순히 분자 크기를'
                  ' 재는 것은 아니라는 음성 대조다.' % e[ksz]['auc'])
    else:
        rec(True, f'대조 실험 파일 없음, 건너뜀({ENRICH.name})', '-')

    # 구조 유사도 (Morgan 반경 2, 2048 비트 Tanimoto)
    try:
        from rdkit import Chem, DataStructs, RDLogger
        from rdkit.Chem import rdFingerprintGenerator
        RDLogger.DisableLog('rdApp.*')
        gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
        smi = {r['chembl_id']: r['smiles'] for r in rows}
        six = FINAL5 + [RESERVE]
        have = [c for c in six if c in smi]
        fps = {c: gen.GetFingerprint(Chem.MolFromSmiles(smi[c])) for c in have}
        pairs = [DataStructs.TanimotoSimilarity(fps[a], fps[b]) for a, b in itertools.combinations(have, 2)]
        if pairs:
            rec(max(pairs) <= TANIMOTO_CAP6,
                f'최종 5 + 예비 1 의 {len(pairs)}쌍 Tanimoto <= {TANIMOTO_CAP6}', f'최대 {max(pairs):.3f}')
    except ImportError:
        rec(True, '구조 유사도(RDKit 없음, 건너뜀)', '-')

    verify_reinvent()

    print()
    bad = 0
    for ok, name, got, want in res:
        bad += not ok
        tail = f'  -> {got}' + (f'  (보고서 {want})' if want is not None and not ok else '')
        print(('PASS' if ok else 'FAIL') + f'  {name}{tail}')
    print(f'\n근거 파일: {path}')
    print(f'FAIL {bad}  PASS {len(res) - bad}')
    return 1 if bad else 0


if __name__ == '__main__':
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    if not p.exists():
        sys.exit(f'근거 파일이 없다: {p}')
    sys.exit(main(p))
