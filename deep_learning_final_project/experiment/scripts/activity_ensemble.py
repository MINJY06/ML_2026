"""Uncertainty of the activity MLP: retrain it with 10 different seeds on the SAME train/test split (seed 13 reproduces the saved model),
report hold-out error of the ensemble mean, whether the between-seed spread tracks the real error, and the prediction range for the 6 finalists.
Output: results/finalist_review/activity_ensemble.{csv,json}. Usage: python activity_ensemble.py"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold as M
from scipy.stats import spearmanr
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor

RDLogger.DisableLog('rdApp.*')
R = Path('experiment/results'); O = R / 'screen/pass4a_models'; SEEDS = list(range(13, 23))
a = pd.read_csv(O / 'chembl284_ic50.csv'); a = a[a.data_validity_comment.isna() & (a.standard_value > 0)].dropna(subset=['canonical_smiles'])
gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=1024)
def key(m):
    fr = Chem.GetMolFrags(m, asMols=True); return Chem.MolToSmiles(max(fr, key=lambda f: f.GetNumHeavyAtoms()))
a['key'] = [key(m) if (m := Chem.MolFromSmiles(s)) else None for s in a.canonical_smiles]; a['pIC50'] = 9 - np.log10(a.standard_value)
t = a.groupby('key').pIC50.median(); mol = [Chem.MolFromSmiles(s) for s in t.index]
x = np.array([gen.GetFingerprintAsNumPy(m) for m in mol], dtype=np.float32); g = [M.MurckoScaffoldSmiles(mol=m) for m in mol]
tr, te = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=13).split(x, t, g)); y = t.values
print('train', len(tr), 'test', len(te), flush=True)

fin = pd.read_csv(R / 'finalist_review/summary.csv'); sc = pd.read_csv(R / 'full4970/analysis_v1_ruleA/scored_all.csv').set_index('chembl_id')
xf = np.array([gen.GetFingerprintAsNumPy(Chem.MolFromSmiles(sc.loc[k, 'smiles'])) for k in fin.chembl_id], dtype=np.float32)
P_te, P_f = [], []
for sd in SEEDS:
    m = MLPRegressor(hidden_layer_sizes=(128, 32), random_state=sd, early_stopping=True, max_iter=500).fit(x[tr], y[tr])
    P_te.append(m.predict(x[te])); P_f.append(m.predict(xf))
    print('seed', sd, 'MAE %.3f R2 %.3f' % (mean_absolute_error(y[te], P_te[-1]), r2_score(y[te], P_te[-1])), flush=True)
P_te, P_f = np.array(P_te), np.array(P_f); mean, sd_ = P_te.mean(0), P_te.std(0, ddof=1); err = np.abs(mean - y[te])
out = dict(seeds=SEEDS, n_train=len(tr), n_test=len(te),
           per_seed_mae=[round(float(mean_absolute_error(y[te], p)), 3) for p in P_te], per_seed_r2=[round(float(r2_score(y[te], p)), 3) for p in P_te],
           ensemble_mae=round(float(mean_absolute_error(y[te], mean)), 3), ensemble_r2=round(float(r2_score(y[te], mean)), 3),
           spread_vs_abs_error_spearman=round(float(spearmanr(sd_, err)[0]), 3), median_seed_sd=round(float(np.median(sd_)), 3),
           frac_test_within_1=round(float((err <= 1.0).mean()), 3), frac_test_within_05=round(float((err <= 0.5).mean()), 3))
fin_out = pd.DataFrame(dict(chembl_id=fin.chembl_id, saved_model_pIC50=fin.pred_pIC50.values if 'pred_pIC50' in fin else np.nan,
                            ens_mean=P_f.mean(0).round(2), ens_sd=P_f.std(0, ddof=1).round(2), ens_min=P_f.min(0).round(2), ens_max=P_f.max(0).round(2)))
fin_out.to_csv(R / 'finalist_review/activity_ensemble.csv', index=False)
(R / 'finalist_review/activity_ensemble.json').write_text(json.dumps(out, indent=1), encoding='utf-8'); print(json.dumps(out, indent=1)); print(fin_out.to_string())
