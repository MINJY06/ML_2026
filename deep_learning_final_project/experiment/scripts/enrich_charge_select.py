"""Charge-matched decoy control for the docking enrichment test (DPP-4). Design fixed BEFORE docking.

Why: in the first control, 94% of docked actives were cationic at pH 7.4 but only 33% of decoys, and charge alone gave AUC 0.80.
Rule (unchanged from enrich_select.py except the added charge condition):
  - actives: the same 94 actives that docked ok in the first control (no re-selection of actives)
  - decoys: K=5 per active from the same pool, nearest in z-scored (mw, logp, hbd, hba) AND the same charge class
    (pos: charge>=1, neu: 0, neg: <=-1) after the same Open Babel pH 7.4 preparation used for docking
  - decoys already docked in the first control are reused as-is (same prep, same GPU settings)
Output: experiment/results/enrichment_dpp4_charge/selection.csv
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from rdkit import RDLogger

RDLogger.DisableLog('rdApp.*')
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pilot_ph74 as p

R = Path('experiment/results'); OLD = R / 'enrichment_dpp4'; OUT = R / 'enrichment_dpp4_charge'; OUT.mkdir(exist_ok=True)
p.out = OUT
K = 5


def cls(c):
    c = float(c)
    return 'pos' if c >= 1 else ('neg' if c <= -1 else 'neu')


sel0 = pd.read_csv(OLD / 'selection.csv'); res0 = pd.read_csv(OLD / 'results.csv')
ok0 = res0[res0.status == 'ok'].copy(); ok0['cls'] = ok0.charge.map(cls)
act = sel0[(sel0.label == 1) & sel0.chembl_id.isin(ok0.chembl_id)].copy()
act['cls'] = act.chembl_id.map(ok0.set_index('chembl_id').cls)
print('actives', len(act), act.cls.value_counts().to_dict())
old_dec_cls = ok0[ok0.label == 0].set_index('chembl_id').cls.to_dict()

st = pd.read_csv(R / 'screen/stage3_representatives.csv', usecols=['chembl_id', 'mw', 'logp', 'hbd', 'hba', 'heavy_atoms', 'parent_smiles', 'scaffold_id'])
jp = pd.read_csv(R / 'screen/pass4a_models/joint_predictions.csv', usecols=['chembl_id', 'in_training', 'known_measured'])
raw = pd.read_csv('experiment/inputs/dpp4_enrichment/chembl284_ic50_raw.csv')
ours = set(pd.read_csv(R / 'full4970/selection.csv').chembl_id)
known = set(raw.chembl_id) | set(jp[(jp.in_training) | (jp.known_measured)].chembl_id)
pool = st[~st.chembl_id.isin(ours | known | set(sel0[sel0.label == 1].chembl_id))].reset_index(drop=True)
cols = ['mw', 'logp', 'hbd', 'hba']; mu, sd = pool[cols].mean(), pool[cols].std()
Z = ((pool[cols] - mu) / sd).to_numpy()
cache = dict(old_dec_cls); used = set(); dec = []


def charge_class(i):
    cid = pool.chembl_id[i]
    if cid not in cache:
        try:
            cache[cid] = cls(p.prep(pool.parent_smiles[i], OUT / '_tmp_in.sdf')[1])
        except Exception:
            cache[cid] = 'fail'
    return cache[cid]


for n, (_, a) in enumerate(act.iterrows()):
    za = ((sel0.set_index('chembl_id').loc[a.chembl_id, cols].astype(float) - mu) / sd).to_numpy()
    d = np.linalg.norm(Z - za, axis=1); got = 0
    for j in np.argsort(d):
        cid = pool.chembl_id[j]
        if cid in used: continue
        if charge_class(j) != a.cls: continue
        used.add(cid); r = pool.iloc[j]
        dec.append(dict(chembl_id=cid, smiles=r.parent_smiles, scaffold=r.scaffold_id, label=0, matched_to=a.chembl_id, mw=r.mw, logp=r.logp, hbd=r.hbd, hba=r.hba, heavy=r.heavy_atoms))
        got += 1
        if got == K: break
    if n % 10 == 0: print(n, len(dec), flush=True)
out = pd.concat([act.drop(columns='cls'), pd.DataFrame(dec)], ignore_index=True)
out.to_csv(OUT / 'selection.csv', index=False)
reused = sum(x['chembl_id'] in old_dec_cls for x in dec)
print('actives', int((out.label == 1).sum()), '| decoys', int((out.label == 0).sum()), '| reused from first control', reused, '| duplicate ids', int(out.chembl_id.duplicated().sum()))
print('decoy charge classes', pd.Series([cache[x['chembl_id']] for x in dec]).value_counts().to_dict())
Path(OUT / '_tmp_in.sdf').unlink(missing_ok=True)
