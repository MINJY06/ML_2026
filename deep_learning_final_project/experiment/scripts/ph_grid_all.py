"""Open Babel representative protonation state on a pH 6.4-8.4 grid (0.1 step) for every candidate. Not pKa measurement, not microstate enumeration."""
import os
DOCK = os.environ.get('DOCK_DIR', 'full4970')  # review directory under experiment/results (default: the main docking run)
import csv
from collections import Counter
from pathlib import Path
from openbabel import openbabel as ob
from rdkit import Chem, RDLogger
RDLogger.DisableLog('rdApp.*')
D = Path(('experiment/results/' + DOCK + '')); A = D / 'analysis'
GRID = [round(6.4 + 0.1 * i, 1) for i in range(21)]
FIN = ['CHEMBL3463330', 'CHEMBL4990373', 'CHEMBL4247833', 'CHEMBL4983542', 'CHEMBL1558522']
if DOCK != 'full4970': FIN = [r['chembl_id'] for r in csv.DictReader(open(D / 'results.csv', encoding='utf-8'))]  # review directory: every docked row is a finalist
rows = list(csv.DictReader(open(D / 'results.csv', encoding='utf-8')))
cv = ob.OBConversion(); cv.SetInAndOutFormats('smi', 'can')
def state(smi, ph):
    m = ob.OBMol(); cv.ReadString(m, smi); m.CorrectForPH(ph); return cv.WriteString(m).strip().split()[0]
def charge(s):
    m = Chem.MolFromSmiles(s); return Chem.GetFormalCharge(m) if m else None
out, fin_detail, mism = [], [], 0
for r in rows:
    k, smi = r['chembl_id'], r['smiles']
    st = [state(smi, p) for p in GRID]
    base = st[GRID.index(7.4)]
    if r.get('ph_smiles') and r['status'] == 'ok' and base != r['ph_smiles']: mism += 1
    ch = [charge(s) for s in st]
    out.append(dict(chembl_id=k, status=r['status'], n_states=len(set(st)), changes_vs_74=sum(s != base for s in st), charge_min=min(c for c in ch if c is not None) if any(c is not None for c in ch) else '', charge_max=max(c for c in ch if c is not None) if any(c is not None for c in ch) else '', unparsable=sum(c is None for c in ch)))
    if k in FIN: fin_detail.append(dict(chembl_id=k, **{f'pH{p}': s for p, s in zip(GRID, st)}))
def save(p, rows_):
    with open(p, 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, fieldnames=list(rows_[0])); w.writeheader(); w.writerows(rows_)
save(A / 'ph_grid_all.csv', out); save(A / 'ph_grid_finalists.csv', fin_detail)
sc = {r['chembl_id'] for r in csv.DictReader(open(A / 'scored_all.csv', encoding='utf-8'))}
S = [o for o in out if o['chembl_id'] in sc]
print('전체', len(out), '| 점수 있는 후보', len(S), '| 도킹 입력(pH7.4 상태) 재현 불일치', mism)
print('점수 있는 후보: 대표 상태 1종', sum(o['n_states'] == 1 for o in S), '| 2종', sum(o['n_states'] == 2 for o in S), '| 3종 이상', sum(o['n_states'] >= 3 for o in S))
print('7.4와 다른 지점이 있는 후보 비율 %.1f%%' % (100 * sum(o['changes_vs_74'] > 0 for o in S) / len(S)))
for r in fin_detail:
    sts = [r[f'pH{p}'] for p in GRID]; c = Counter(sts)
    ch = sorted({charge(s) for s in sts}); b = r['pH7.4']
    diff = [p for p, s in zip(GRID, sts) if s != b]
    print(r['chembl_id'], '| 상태 수', len(c), '| 형식전하', ch, '| 7.4와 다른 pH:', (f'{diff[0]}~{diff[-1]} ({len(diff)}점)' if diff else '없음'))
