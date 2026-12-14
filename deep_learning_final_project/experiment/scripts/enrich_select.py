"""Pre-registered selection for the docking enrichment control (DPP-4). Rules fixed before docking."""
import csv
from pathlib import Path
import numpy as np, pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, Crippen, Lipinski, rdMolDescriptors
from rdkit.Chem.Scaffolds import MurckoScaffold as M
from rdkit.Chem.SaltRemover import SaltRemover
from rdkit.Chem.MolStandardize import rdMolStandardize
RDLogger.DisableLog('rdApp.*')
R = Path('experiment/results'); IN = Path('experiment/inputs/dpp4_enrichment'); OUT = R / 'enrichment_dpp4'; OUT.mkdir(exist_ok=True)
SEED, N_ACT, K = 13, 100, 5
raw = pd.read_csv(IN / 'chembl284_ic50_raw.csv')
raw = raw[raw.validity.isna() & (raw.value_nM > 0)]
g = raw.groupby('chembl_id').agg(smiles=('smiles', 'first'), nM=('value_nM', 'median')).reset_index()
g['pIC50'] = 9 - np.log10(g.nM)
act = g[g.pIC50 >= 7].copy()
lf = rdMolStandardize.LargestFragmentChooser()
def prop(smi):
    m = Chem.MolFromSmiles(smi)
    if m is None: return None
    m = lf.choose(m)
    return dict(parent=Chem.MolToSmiles(m), mw=Descriptors.MolWt(m), logp=Crippen.MolLogP(m), hbd=Lipinski.NumHDonors(m), hba=Lipinski.NumHAcceptors(m),
                heavy=m.GetNumHeavyAtoms(), rings=rdMolDescriptors.CalcNumRings(m), viol=sum([Descriptors.MolWt(m) > 500, Crippen.MolLogP(m) > 5, Lipinski.NumHDonors(m) > 5, Lipinski.NumHAcceptors(m) > 10]),
                scaffold=M.MurckoScaffoldSmiles(mol=m))
P = [prop(s) for s in act.smiles]; keep = [i for i, p in enumerate(P) if p]
act = pd.concat([act.iloc[keep].reset_index(drop=True), pd.DataFrame([P[i] for i in keep])], axis=1)
n0 = len(act)
act = act[(act.rings > 0) & (act.viol <= 1) & act.mw.between(150, 500) & act.heavy.between(10, 40)]
act = act.drop_duplicates('scaffold')
print('활성 pIC50>=7:', n0, '| 구조 필터 통과·골격 고유:', len(act))
act = act.sample(n=min(N_ACT, len(act)), random_state=SEED).sort_values('chembl_id').reset_index(drop=True)
# decoy pool: stage3 representatives (same structural filters) minus our docked 4,970, minus any known/training DPP-4 structure, minus actives
jp = pd.read_csv(R / 'screen/pass4a_models/joint_predictions.csv', usecols=['chembl_id', 'in_training', 'known_measured', 'pass_joint', 'HIA_Hou', 'Bioavailability_Ma', 'CYP3A4_Veith'])
ours = set(pd.read_csv(R / 'full4970/selection.csv').chembl_id)
st = pd.read_csv(R / 'screen/stage3_representatives.csv', usecols=['chembl_id', 'mw', 'logp', 'hbd', 'hba', 'heavy_atoms', 'parent_smiles', 'scaffold_id'])
known = set(raw.chembl_id) | set(jp[(jp.in_training) | (jp.known_measured)].chembl_id)
pool = st[~st.chembl_id.isin(ours | known | set(act.chembl_id))].reset_index(drop=True)
print('decoy pool', len(pool))
cols = ['mw', 'logp', 'hbd', 'hba']; mu, sd = pool[cols].mean(), pool[cols].std()
Z = ((pool[cols] - mu) / sd).to_numpy(); used = set(); dec = []
for _, a in act.iterrows():
    za = ((a[cols].astype(float) - mu) / sd).to_numpy(); d = np.linalg.norm(Z - za, axis=1)
    for j in np.argsort(d):
        if j in used or pool.chembl_id[j] in used: continue
        used.add(j); r = pool.iloc[j]; dec.append(dict(chembl_id=r.chembl_id, smiles=r.parent_smiles, scaffold=r.scaffold_id, label=0, matched_to=a.chembl_id, mw=r.mw, logp=r.logp, hbd=r.hbd, hba=r.hba, heavy=r.heavy_atoms))
        if sum(x['matched_to'] == a.chembl_id for x in dec) == K: break
sel = [dict(chembl_id=a.chembl_id, smiles=a.parent, scaffold=a.scaffold, label=1, matched_to='', mw=a.mw, logp=a.logp, hbd=a.hbd, hba=a.hba, heavy=a.heavy, pIC50=round(a.pIC50, 2)) for _, a in act.iterrows()] + dec
df = pd.DataFrame(sel); df.to_csv(OUT / 'selection.csv', index=False)
print('활성', (df.label == 1).sum(), '| decoy', (df.label == 0).sum(), '| 중복 ID', df.chembl_id.duplicated().sum())
for c in ('mw', 'logp', 'hbd', 'hba', 'heavy'): print(c, '활성 평균 %.2f | decoy 평균 %.2f' % (df[df.label == 1][c].mean(), df[df.label == 0][c].mean()))
