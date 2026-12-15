"""Sanity check of the environment used by excluded_sample_check.py: re-predict 600 representatives whose values are already stored
(solubility flag, activity pIC50, ADMET scores) and compare with the stored values."""
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import Crippen, Descriptors as D, Lipinski as L, rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold as M
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

RDLogger.DisableLog('rdApp.*')
R = Path('experiment/results'); S = R / 'screen'; SEED = 13
ESOL = next(p for p in (Path('experiment/inputs/delaney-processed.csv'), Path('W13_학생실습_보고서예시포함/delaney-processed.csv')) if p.exists())


def feat(smi):
    m = Chem.MolFromSmiles(smi)
    return [np.nan] * 6 if m is None else [D.MolWt(m), Crippen.MolLogP(m), L.NumHDonors(m), L.NumHAcceptors(m), D.TPSA(m), L.NumRotatableBonds(m)]


rep = pd.read_csv(S / 'stage3_representatives.csv', usecols=['chembl_id', 'parent_smiles'])
sol0 = pd.read_csv(S / 'stage4a_solubility.csv', usecols=['chembl_id', 'pred_logS', 'pass_logS'])
jp = pd.read_csv(S / 'pass4a_models/joint_predictions.csv', usecols=['chembl_id', 'pred_pIC50', 'hERG', 'AMES', 'DILI', 'HIA_Hou', 'Bioavailability_Ma', 'CYP3A4_Veith'])
smp = jp.sample(600, random_state=SEED).merge(rep, on='chembl_id').merge(sol0, on='chembl_id', suffixes=('_old', '')).reset_index(drop=True)

esol = pd.read_csv(ESOL); X = np.array([feat(s) for s in esol['smiles']]); y = esol['measured log solubility in mols per litre'].values
grp = [M.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(s)) for s in esol['smiles']]
tr, te = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED).split(X, y, grp))
sol = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(32, 16), early_stopping=True, max_iter=1000, random_state=SEED)); sol.fit(X[tr], y[tr])
new_sol = sol.predict(np.array([feat(s) for s in smp.parent_smiles]))
act = joblib.load(S / 'pass4a_models/activity_model.joblib'); gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=1024)
new_act = act.predict(np.array([gen.GetFingerprintAsNumPy(Chem.MolFromSmiles(s)) for s in smp.parent_smiles], dtype=np.float32))
from admet_ai import ADMETModel
import torch
torch.set_num_threads(4); m = ADMETModel(); cols = ['hERG', 'AMES', 'DILI', 'HIA_Hou', 'Bioavailability_Ma', 'CYP3A4_Veith']
sm = smp.parent_smiles.tolist(); a = m.predict(smiles=sm)[cols].reindex(sm)
out = dict(n=len(smp),
           solubility_max_abs_diff=float(np.abs(new_sol - smp.pred_logS).max()), solubility_flag_agreement=float(((new_sol >= -4.0) == (smp.pass_logS == 1)).mean()),
           activity_max_abs_diff=float(np.abs(new_act - smp.pred_pIC50).max()),
           admet_max_abs_diff={c: float(np.abs(a[c].values - smp[c].values).max()) for c in cols})
Path(S / 'excluded_sample/env_check.json').write_text(json.dumps(out, indent=1), encoding='utf-8'); print(json.dumps(out, indent=1))
