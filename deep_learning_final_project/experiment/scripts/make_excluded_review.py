"""Prepare results/excluded_review/: the molecules from the excluded-pool docking (excluded_oral_dock/) that entered the top 5 when the
same selection rule was re-run on the combined scored set (excluded_selection_check.py -> selection_check.json, rule B).
The directory mirrors full4970/ (receptor, reference ligand, results.csv, per-candidate files, analysis/scored_all.csv, analysis/selection_summary.json)
so that finalist_poses.py, finalist_seeds.py, finalist_checks.py and ph_grid_all.py run on it unchanged with DOCK_DIR=excluded_review.
Nothing in full4970/ is modified."""
import json, shutil
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold

R = Path(__file__).resolve().parents[1] / 'results'; X = R / 'excluded_oral_dock'; F = R / 'full4970'; O = R / 'excluded_review'; (O / 'analysis').mkdir(parents=True, exist_ok=True)
chk = json.load(open(X / 'selection_check.json', encoding='utf-8'))['rule_B']['after']
CURRENT = json.load(open(F / 'analysis/selection_summary.json', encoding='utf-8'))['final5']
new_ids = [k for k in chk['final5'] if k not in CURRENT]
print('new in the combined top 5:', new_ids, '| dropped:', [k for k in CURRENT if k not in chk['final5']])

for f in ('receptor.pdb', 'native.sdf'): shutil.copyfile(F / f, O / f)
res = pd.read_csv(X / 'results.csv'); rec = pd.read_csv(X / 'dock_failed_recovered.csv').set_index('chembl_id')
r = res[res.chembl_id.isin(new_ids)].copy(); assert (r.status == 'ok').all(), 'a new candidate needed pose recovery: handle explicitly'
r.to_csv(O / 'results.csv', index=False)
for k in new_ids:
    for s in ('_in.sdf', '_poses.sdf', '.log'): shutil.copyfile(X / (k + s), O / (k + s))

# scored_all of the review directory = the current scored set + the new candidates (same columns), ranks recomputed over the combined set
base = pd.read_csv(F / 'analysis/scored_all.csv')
pred = pd.read_csv(R / 'screen/excluded_full/excluded_predictions.csv').set_index('chembl_id')
rows = []
for k in new_ids:
    q = r[r.chembl_id == k].iloc[0]; p = pred.loc[k]
    rows.append(dict(chembl_id=k, smiles=q.smiles, scaffold=MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(q.smiles)), charge=int(q.charge), cnn=float(q.cnnscore), aff=float(q.affinity),
                     pic50=float(q.pred_pIC50), hERG=p.hERG, AMES=p.AMES, DILI=p.DILI, HIA=p.HIA_Hou, F=p.Bioavailability_Ma, CYP3A4=p.CYP3A4_Veith, logS=p.pred_logS,
                     logS_border=0, solubility_unverified=0, rule='excluded', source='gpu', pareto=1, flags=''))
sa = pd.concat([base, pd.DataFrame(rows)], ignore_index=True)
ex_all = pd.read_csv(X / 'results.csv'); ex_all = ex_all[ex_all.status == 'ok']
allcnn = np.r_[base.cnn.values, ex_all.cnnscore.values]
sa['dock_rank'] = [int((allcnn > c).sum()) + 1 for c in sa.cnn]   # rank by CNNscore over base + excluded scored (ok rows); not comparable to the 4,866-set rank of the other candidates
sa.to_csv(O / 'analysis/scored_all.csv', index=False)
json.dump(dict(final5=new_ids, reserve=[]), open(O / 'analysis/selection_summary.json', 'w'), indent=1)
print('excluded_review ready:', new_ids)

# measured-IC50 flag as in predict_pass4a.py: is the parent structure (largest fragment, canonical) among the CHEMBL284 measured IC50 structures?
a = pd.read_csv(R / 'screen/pass4a_models/chembl284_ic50.csv'); a = a[a.data_validity_comment.isna() & (a.standard_value > 0)].dropna(subset=['canonical_smiles'])
def _key(smi):
    m = Chem.MolFromSmiles(smi); fr = Chem.GetMolFrags(m, asMols=True); return Chem.MolToSmiles(max(fr, key=lambda f: f.GetNumHeavyAtoms()))
known = {_key(s) for s in a.canonical_smiles}
par = pd.read_csv(R / 'deduplicated/unique_parents.csv', usecols=['chembl_id', 'parent_smiles']).set_index('chembl_id').parent_smiles
mc = {k: dict(known_measured=bool(par[k] in known), in_training=False) for k in new_ids}  # training set is a subset of the measured structures: False when not measured
print('measured IC50 flags:', mc); json.dump(mc, open(O / 'analysis/measured_check.json', 'w'), indent=1)
