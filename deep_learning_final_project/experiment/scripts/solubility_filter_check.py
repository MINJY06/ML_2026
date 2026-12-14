"""Does the logS >= -4 filter (ESOL MLP, trained on 1,128 molecules) wrongly remove known DPP-4 actives?
Re-trains the same model (same data, split and seed as stage4a_solubility.py), checks that heldout MAE/R2 reproduce,
then applies it to (a) all ChEMBL DPP-4 actives (pIC50 >= 7) and (b) approved gliptins. Writes analysis CSV/JSON."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import Crippen, Descriptors as D, Lipinski as L
from rdkit.Chem.Scaffolds import MurckoScaffold as M
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

RDLogger.DisableLog('rdApp.*')
SEED, CUT = 13, -4.0
R = Path('experiment/results')
ESOL = next(p for p in (Path('experiment/inputs/delaney-processed.csv'), Path('W13_학생실습_보고서예시포함/delaney-processed.csv')) if p.exists())


def feat(smi):
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return [np.nan] * 6
    return [D.MolWt(m), Crippen.MolLogP(m), L.NumHDonors(m), L.NumHAcceptors(m), D.TPSA(m), L.NumRotatableBonds(m)]


esol = pd.read_csv(ESOL)
X = np.array([feat(s) for s in esol['smiles']]); y = esol['measured log solubility in mols per litre'].values
grp = [M.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(s)) for s in esol['smiles']]
tr, te = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED).split(X, y, grp))
model = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(32, 16), early_stopping=True, max_iter=1000, random_state=SEED))
model.fit(X[tr], y[tr]); ph = model.predict(X[te])
mae, r2 = mean_absolute_error(y[te], ph), r2_score(y[te], ph)
print(f'reproduced heldout MAE {mae:.3f} R2 {r2:.3f} (reported 0.70 / 0.846)')
lo, hi = np.percentile(X, 1, axis=0), np.percentile(X, 99, axis=0)

raw = pd.read_csv('experiment/inputs/dpp4_enrichment/chembl284_ic50_raw.csv')
raw = raw[raw.validity.isna() & (raw.value_nM > 0)]
g = raw.groupby('chembl_id').agg(smiles=('smiles', 'first'), nM=('value_nM', 'median')).reset_index()
g['pIC50'] = 9 - np.log10(g.nM); act = g[g.pIC50 >= 7].copy()
gl = {'sitagliptin': 'C1CN2C(=NN=C2C(F)(F)F)CN1C(=O)C[C@@H](CC3=CC(=C(C=C3F)F)F)N',
      'linagliptin': 'CC#CCN1C2=C(N=C1N3CCC[C@H](C3)N)N(C(=O)N(C2=O)CC4=NC5=CC=CC=C5C(=N4)C)C',
      'vildagliptin': 'C1CC(N(C1)C(=O)CNC23CC4CC(C2)CC(C4)(C3)O)C#N',
      'alogliptin': 'CC1=CC(=O)N(C(=O)N1CC2=CC=CC=C2C#N)CC3=NC=CC=C3',
      'saxagliptin': 'C1C2CC2N(C1C#N)C(=O)C(C34CC5CC(C3)CC(C5)(C4)O)N'}
rows = []
for name, smi in [(a.chembl_id, a.smiles) for a in act.itertuples()] + list(gl.items()):
    f = np.array(feat(smi))
    if np.isnan(f).any():
        continue
    rows.append(dict(id=name, group='gliptin' if name in gl else 'chembl_active', pred_logS=float(model.predict(f.reshape(1, -1))[0]), out_of_esol_range=int(((f < lo) | (f > hi)).any())))
df = pd.DataFrame(rows); df['pass_logS'] = (df.pred_logS >= CUT).astype(int)
df.to_csv(R / 'screen/solubility_filter_check.csv', index=False)
a = df[df.group == 'chembl_active']
out = dict(heldout_mae=round(mae, 3), heldout_r2=round(r2, 3), n_actives=len(a), actives_pass=int(a.pass_logS.sum()), actives_pass_pct=round(100 * a.pass_logS.mean(), 1),
           actives_out_of_esol_range_pct=round(100 * a.out_of_esol_range.mean(), 1),
           gliptins={r.id: dict(pred_logS=round(r.pred_logS, 2), passes=bool(r.pass_logS)) for r in df[df.group == 'gliptin'].itertuples()},
           library_pass_pct=33.04, library_out_of_esol_range_n=None)
(R / 'screen/solubility_filter_check.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out, ensure_ascii=False, indent=1))
