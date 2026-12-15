"""How many candidates did the 'max 2 per scaffold' step (stage 3) leave out that would pass the same three models?
Random sample of the molecules that passed stage 2 (hard rules) but were NOT kept as scaffold representatives.
Applies the same solubility MLP (retrained identically), activity MLP (saved model) and ADMET-AI 2.0.1 with the same cut-offs,
then compares pass rates with the representatives (5,740 joint pass of 845,689). No docking.
Usage: python excluded_sample_check.py [N]   (default N=30000, seed 13)"""
import json, sys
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
N = int(sys.argv[1]) if len(sys.argv) > 1 else 30000
SEED, CUT = 13, -4.0
R = Path('experiment/results'); S = R / 'screen'; OUT = S / 'excluded_sample'; OUT.mkdir(exist_ok=True)
ESOL = next(p for p in (Path('experiment/inputs/delaney-processed.csv'), Path('W13_학생실습_보고서예시포함/delaney-processed.csv')) if p.exists())


def feat(smi):
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return [np.nan] * 6
    return [D.MolWt(m), Crippen.MolLogP(m), L.NumHDonors(m), L.NumHAcceptors(m), D.TPSA(m), L.NumRotatableBonds(m)]


# ---- 표본 추출: 2단계 통과, 골격 대표가 아닌 분자 ----
st2 = pd.read_csv(S / 'stage2_descriptors.csv', usecols=['chembl_id', 'pass_stage2', 'is_representative'])
exc = st2[(st2.pass_stage2 == 1) & (st2.is_representative == 0)]
reps = st2[(st2.pass_stage2 == 1) & (st2.is_representative == 1)]
print('stage2 pass', int(st2.pass_stage2.sum()), '| representatives', len(reps), '| excluded', len(exc), flush=True)
smp = exc.sample(n=N, random_state=SEED)
up = pd.read_csv(R / 'deduplicated/unique_parents.csv', usecols=['chembl_id', 'parent_smiles']).set_index('chembl_id')
smp = smp.assign(parent_smiles=up.loc[smp.chembl_id, 'parent_smiles'].values).reset_index(drop=True)

# ---- 용해도 MLP: 같은 ESOL 자료, 분할, seed로 재학습(MAE 0.70, R2 0.846 재현은 solubility_filter_check.py에서 확인) ----
esol = pd.read_csv(ESOL)
X = np.array([feat(s) for s in esol['smiles']]); y = esol['measured log solubility in mols per litre'].values
grp = [M.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(s)) for s in esol['smiles']]
tr, te = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED).split(X, y, grp))
sol = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(32, 16), early_stopping=True, max_iter=1000, random_state=SEED)); sol.fit(X[tr], y[tr])
F = np.array([feat(s) for s in smp.parent_smiles]); ok = ~np.isnan(F).any(1)
pred = np.full(len(smp), np.nan); pred[ok] = sol.predict(F[ok]); smp['pred_logS'] = pred; smp['pass_logS'] = (pred >= CUT)
print('solubility pass', int(smp.pass_logS.sum()), 'of', len(smp), flush=True)

# ---- 활성 MLP: 저장된 모델 ----
d = smp[smp.pass_logS].copy()
act = joblib.load(S / 'pass4a_models/activity_model.joblib'); gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=1024)
v = np.array([gen.GetFingerprintAsNumPy(Chem.MolFromSmiles(s)) for s in d.parent_smiles], dtype=np.float32)
d['pred_pIC50'] = act.predict(v)

# ---- ADMET-AI 2.0.1 ----
from admet_ai import ADMETModel
import torch
torch.set_num_threads(4); m = ADMETModel(); cols = ['hERG', 'AMES', 'DILI', 'HIA_Hou', 'Bioavailability_Ma', 'CYP3A4_Veith']
parts = []
for i in range(0, len(d), 1000):
    f = OUT / f'admet_{i:06d}.csv'
    if not f.exists():
        sm = d.parent_smiles.iloc[i:i + 1000].tolist(); a = m.predict(smiles=sm)[cols]; a = a.reindex(sm); a.insert(0, 'chembl_id', d.chembl_id.iloc[i:i + 1000].values); a.to_csv(f, index=False)
    parts.append(pd.read_csv(f)); print('admet', i + 1000, flush=True)
a = pd.concat(parts, ignore_index=True); d = d.merge(a, on='chembl_id', how='left')
d['pass_act'] = d.pred_pIC50 >= 6
d['pass_admet'] = (d[['hERG', 'AMES', 'DILI']] <= 0.5).all(axis=1)
d['pass_joint'] = d.pass_act & d.pass_admet
d['oral1'] = d.pass_joint & (d.HIA_Hou >= .5) & (d.Bioavailability_Ma >= .5) & (d.CYP3A4_Veith <= .5)
d.drop(columns=['pass_stage2', 'is_representative']).to_csv(OUT / 'sample_predictions.csv', index=False)

n_exc = len(exc); n = len(smp); k = len(d)
def ci(p, n):  # Wilson 95% 신뢰구간
    z = 1.96; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return [max(0, c - h), c + h]
out = dict(sample=n, excluded_total=n_exc, solubility_pass=int(k), solubility_pass_pct=round(100 * k / n, 2),
           activity_pass_of_sol=int(d.pass_act.sum()), admet_pass_of_sol=int(d.pass_admet.sum()), joint_pass=int(d.pass_joint.sum()), oral_priority=int(d.oral1.sum()),
           rates_per_sample=dict(joint_pct=round(100 * d.pass_joint.sum() / n, 3), oral_pct=round(100 * d.oral1.sum() / n, 3)),
           estimated_joint_pass_in_excluded=int(round(n_exc * d.pass_joint.sum() / n)), estimated_oral_priority_in_excluded=int(round(n_exc * d.oral1.sum() / n)),
           oral_rate_ci95_pct=[round(100 * x, 3) for x in ci(d.oral1.sum() / n, n)],
           representatives=dict(n=845689, solubility_pass=279407, activity_pass=85370, admet_pass=25783, joint_pass=5740, oral_priority=4970,
                                joint_pct=round(100 * 5740 / 845689, 3), oral_pct=round(100 * 4970 / 845689, 3)))
(OUT / 'excluded_sample_summary.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out, ensure_ascii=False, indent=1))
