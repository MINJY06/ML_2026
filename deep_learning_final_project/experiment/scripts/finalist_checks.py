"""Final-5 checks: (1) independent protonation (Dimorphite-DL, pH 6.4-8.4) vs docked Open Babel state; (2) size-stratified rank and ligand efficiency."""
import os
DOCK = os.environ.get('DOCK_DIR', 'full4970')  # review directory under experiment/results (default: the main docking run)
import csv
import sys
from pathlib import Path
import numpy as np, pandas as pd
from rdkit import Chem, RDLogger
from dimorphite_dl import protonate_smiles
RDLogger.DisableLog('rdApp.*')
A = Path(('experiment/results/' + DOCK + '/analysis'))
IDS = sys.argv[1:] or ['CHEMBL3463330', 'CHEMBL4990373', 'CHEMBL4247833', 'CHEMBL4983542', 'CHEMBL1558522']; SUFFIX = '_' + '_'.join(sys.argv[1:]) if sys.argv[1:] else ''
res = pd.read_csv(('experiment/results/' + DOCK + '/results.csv')).set_index('chembl_id')
sc = pd.read_csv(A / 'scored_all.csv')
def charge(s): return sum(a.GetFormalCharge() for a in Chem.MolFromSmiles(s).GetAtoms())
def canon(s):
    m = Chem.MolFromSmiles(s); return Chem.MolToSmiles(m) if m else None
print('=== 1. 독립 양성자화 비교 (Dimorphite-DL, pH 6.4~8.4) ===')
rows = []
for k in IDS:
    r = res.loc[k]; ob = r.ph_smiles if 'ph_smiles' in r else r['smi']
    dim = protonate_smiles(r.smiles, ph_min=6.4, ph_max=8.4, precision=1.0)
    dim74 = protonate_smiles(r.smiles, ph_min=7.4, ph_max=7.4, precision=0.0)
    states = sorted({(canon(s), charge(s)) for s in dim}); s74 = sorted({(canon(s), charge(s)) for s in dim74})
    same = canon(ob) in {x[0] for x in s74}
    rows.append(dict(chembl_id=k, docked_charge=charge(ob), dimorphite_74_charges=[c for _, c in s74], dimorphite_range_charges=sorted({c for _, c in states}), n_states_range=len(states), docked_state_equals_dimorphite_74=same))
    print(rows[-1])
pd.DataFrame(rows).to_csv(A / f'protonation_crosscheck{SUFFIX}.csv', index=False)
print('\n=== 2. 크기와 리간드 효율 ===')
sc['heavy'] = [Chem.MolFromSmiles(s).GetNumHeavyAtoms() for s in sc.smiles]
sc['LE'] = -sc.aff / sc.heavy
print('전체 4,673 중 중원자 중앙값 %d | LE 중앙값 %.3f' % (sc.heavy.median(), sc.LE.median()))
bins = [(0, 18), (19, 24), (25, 30), (31, 99)]
for k in IDS:
    r = sc[sc.chembl_id == k].iloc[0]; lo, hi = [b for b in bins if b[0] <= r.heavy <= b[1]][0]; g = sc[sc.heavy.between(lo, hi)]
    print('%s | 중원자 %d (구간 %d~%d, n=%d) | CNN 구간내 순위 %d/%d | aff 구간내 순위 %d | LE %.3f (전체 상위 %.0f%%)' % (k, r.heavy, lo, hi, len(g), (g.cnn > r.cnn).sum() + 1, len(g), (g.aff < r.aff).sum() + 1, r.LE, 100 * (sc.LE > r.LE).mean()))
