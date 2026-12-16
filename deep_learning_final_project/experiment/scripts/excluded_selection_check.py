"""Does docking the excluded-pool oral candidates (excluded_oral_dock/) change the final 5?
1) recover docking-read failures (GNINA finished, RDKit rejected the pose file) like full4970/dock_failed_recovered.csv;
2) add the scored excluded molecules to the already scored set and repeat the SAME selection rule as final_selection.py
   (Pareto on CNNscore, -affinity, predicted pIC50; max(hERG, AMES, DILI) <= 0.45; not logS-borderline; one per scaffold; top 5 by CNNscore).
Rule A = original rule (molecules outside the ESOL range removed); rule B = flag only (as in the current final selection).
Output: excluded_oral_dock/dock_failed_recovered.csv, excluded_oral_dock/selection_check.json. Nothing in full4970/ is modified."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem

R = Path(__file__).resolve().parents[1] / 'results'; X = R / 'excluded_oral_dock'
res = pd.read_csv(X / 'results.csv')

# 1) recover docking-read failures
rec = []
for r in res[res.status == 'dock_failed'].itertuples():
    sup = Chem.ForwardSDMolSupplier((X / (r.chembl_id + '_poses.sdf')).open('rb'), sanitize=False, removeHs=False)
    best = max((m for m in sup if m is not None), key=lambda m: float(m.GetProp('CNNscore')), default=None)
    if best is not None:
        rec.append(dict(chembl_id=r.chembl_id, charge=r.charge, cnnscore=float(best.GetProp('CNNscore')), affinity=float(best.GetProp('minimizedAffinity'))))
rec = pd.DataFrame(rec); rec.to_csv(X / 'dock_failed_recovered.csv', index=False)
print('dock_failed', int((res.status == 'dock_failed').sum()), '-> recovered', len(rec))

# 2) scored excluded molecules with their properties
ok = res[res.status == 'ok'][['chembl_id', 'charge', 'cnnscore', 'affinity']]
sc = pd.concat([ok, rec], ignore_index=True).rename(columns={'cnnscore': 'cnn', 'affinity': 'aff'})
pred = pd.read_csv(R / 'screen/excluded_full/excluded_predictions.csv').rename(columns={'pred_pIC50': 'pic50', 'pred_logS': 'logS'})
# the excluded run did not store the logS-border and ESOL-range flags, so they are recomputed exactly as in stage4a_solubility.py
from rdkit.Chem import Crippen, Descriptors as D, Lipinski as L
from rdkit.Chem.Scaffolds import MurckoScaffold
mae = json.load(open(R / 'screen/stage4a_summary.json', encoding='utf-8'))['heldout_mae']
ESOL = next(q for q in (R.parent / 'inputs/delaney-processed.csv', R.parents[1] / 'W13_학생실습_보고서예시포함/delaney-processed.csv') if q.exists())
def feat(smi):
    m = Chem.MolFromSmiles(smi)
    return [D.MolWt(m), Crippen.MolLogP(m), L.NumHDonors(m), L.NumHAcceptors(m), D.TPSA(m), L.NumRotatableBonds(m)]
box = np.array([feat(s) for s in pd.read_csv(ESOL)['smiles']]); lo, hi = np.percentile(box, 1, axis=0), np.percentile(box, 99, axis=0)
smi = pd.read_csv(X / 'selection.csv').set_index('chembl_id').smiles
ex = sc.merge(pred[['chembl_id', 'pic50', 'logS', 'hERG', 'AMES', 'DILI']], on='chembl_id')
F = np.array([feat(smi[k]) for k in ex.chembl_id])
ex['logS_border'] = ((ex.logS >= -4 - mae) & (ex.logS <= -4 + mae)).astype(int)
ex['solubility_unverified'] = ((F < lo) | (F > hi)).any(1).astype(int)
ex['scaffold'] = [MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(smi[k])) for k in ex.chembl_id]
ex['rule'] = 'excluded'
print('excluded scored', len(ex), '| outside ESOL range', int(ex.solubility_unverified.sum()))

base = pd.read_csv(R / 'full4970/analysis/scored_all.csv')
base['scaffold'] = [MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(x)) for x in base.smiles]
cols = ['chembl_id', 'scaffold', 'charge', 'cnn', 'aff', 'pic50', 'hERG', 'AMES', 'DILI', 'logS', 'logS_border', 'solubility_unverified', 'rule']
FINAL = ['CHEMBL3463330', 'CHEMBL4990373', 'CHEMBL36631', 'CHEMBL4247833', 'CHEMBL4983542']


def select(d, drop_unverified):
    d = d.reset_index(drop=True)
    O = np.c_[d.cnn.values, -d.aff.values, d.pic50.values]
    front = np.array([not ((O >= O[i]).all(1) & (O > O[i]).any(1)).any() for i in range(len(d))])
    p = d[front].copy(); p['mx'] = p[['hERG', 'AMES', 'DILI']].max(axis=1)
    c = p[(p.mx <= 0.45) & (p.logS_border == 0)]
    if drop_unverified: c = c[c.solubility_unverified == 0]
    c = c.sort_values(['cnn', 'chembl_id'], ascending=[False, True]).drop_duplicates('scaffold')
    return dict(scored=len(d), pareto=int(front.sum()), admet_ok=int((p.mx <= 0.45).sum()), clean_scaffolds=len(c),
                final5=list(c.chembl_id.head(5)), reserve=list(c.chembl_id.iloc[5:6]), top8=list(c.chembl_id.head(8)),
                from_excluded=[k for k in c.chembl_id.head(6) if k in set(ex.chembl_id)]), p


out = {}
for name, bset, drop in (('rule_A', base[base.rule == 'A'], True), ('rule_B', base, False)):
    exs = ex[ex.solubility_unverified == 0] if drop else ex
    before, _ = select(bset[cols], drop)
    after, p = select(pd.concat([bset[cols], exs[cols]], ignore_index=True), drop)
    after['final5_same_as_current'] = after['final5'] == FINAL
    after['excluded_on_pareto'] = int(p.chembl_id.isin(set(ex.chembl_id)).sum())
    out[name] = dict(before=before, after=after)
    print('\n==', name); print(' before:', before['scored'], 'pareto', before['pareto'], before['final5'])
    print(' after :', after['scored'], 'pareto', after['pareto'], after['final5'], '| same as current:', after['final5_same_as_current'],
          '| excluded molecules on Pareto:', after['excluded_on_pareto'], '| in top 6:', after['from_excluded'])
json.dump(out, open(X / 'selection_check.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
