"""Final-5 review: structure drawing + best-CNN-pose geometry vs receptor and vs the reference ligand (2RGU, linagliptin)."""
import os
DOCK = os.environ.get('DOCK_DIR', 'full4970')  # review directory under experiment/results (default: the main docking run)
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np
from rdkit import Chem, RDLogger
from rdkit.Chem import Draw, Descriptors, rdMolDescriptors

RDLogger.DisableLog('rdApp.*')
R = Path('experiment/results'); D = R / ('' + DOCK + ''); A = D / 'analysis'
import json
_sel = json.load(open(A / 'selection_summary.json')); IDS = _sel['final5'] + _sel['reserve']  # final 5 by the primary rule + 1 reserve
rows = {r['chembl_id']: r for r in csv.DictReader(open(D / 'results.csv', encoding='utf-8'))}
sc = {r['chembl_id']: r for r in csv.DictReader(open(A / 'scored_all.csv', encoding='utf-8'))}

rec = Chem.MolFromPDBBlock(open(D / 'receptor.pdb').read(), removeHs=True, sanitize=False)
conf = rec.GetConformer(); rpos = conf.GetPositions()
rinfo = [(a.GetPDBResidueInfo().GetResidueName(), a.GetPDBResidueInfo().GetResidueNumber(), a.GetSymbol()) for a in rec.GetAtoms()]
native = Chem.MolFromMolBlock(open(D / 'native.sdf').read().split('$$$$')[0], removeHs=True)
def contacts(mol, cut=4.0):
    x = mol.GetConformer().GetPositions(); el = [a.GetSymbol() for a in mol.GetAtoms()]
    dm = np.linalg.norm(x[:, None] - rpos[None], axis=2)
    res = defaultdict(float); pol = []
    for i, j in zip(*np.where(dm <= cut)):
        res[(rinfo[j][0], rinfo[j][1])] = min(res.get((rinfo[j][0], rinfo[j][1]), 9), dm[i, j])
    for i, j in zip(*np.where(dm <= 3.5)):
        if el[i] in 'NO' and rinfo[j][2] in 'NO': pol.append((rinfo[j][0], rinfo[j][1], el[i] + '...' + rinfo[j][2], round(float(dm[i, j]), 2)))
    return set(res), pol, dm.min()
nres, npol, _ = contacts(native); ncent = native.GetConformer().GetPositions().mean(0)
print('reference contact residues (<=4A):', len(nres), sorted(nres, key=lambda t: t[1]))
print('reference polar contacts:', sorted({(p[0], p[1]) for p in npol}, key=lambda t: t[1]))

def best_pose(k):
    ms = list(Chem.ForwardSDMolSupplier(open(D / (k + '_poses.sdf'), 'rb'), removeHs=True, sanitize=True))
    assert ms and all(ms), k
    return max(ms, key=lambda m: float(m.GetProp('CNNscore')))
out = []; mols = []; legends = []
for k in IDS:
    r = rows[k]; assert r['status'] == 'ok', (k, r['status'])
    m = best_pose(k); x = m.GetConformer().GetPositions()
    res, pol, dmin = contacts(m)
    cdist = float(np.linalg.norm(x.mean(0) - ncent))
    jac = len(res & nres) / len(res | nres)
    out.append(dict(chembl_id=k, backend=r['backend'], cnn=m.GetProp('CNNscore'), aff=m.GetProp('minimizedAffinity'), n_heavy=m.GetNumHeavyAtoms(),
        centroid_to_ref_A=round(cdist, 2), min_contact_A=round(float(dmin), 2), n_contact_res=len(res), shared_with_ref=len(res & nres), jaccard_ref=round(jac, 2),
        polar=';'.join(sorted({f'{a}{b}' for a, b, _, _ in pol}, key=lambda s: int(''.join(c for c in s if c.isdigit())))), smiles=r['smiles'], charge=r['charge'],
        mw=round(Descriptors.MolWt(Chem.MolFromSmiles(r['smiles'])), 1), scaffold=sc[k]['scaffold'][:10]))
    mols.append(Chem.MolFromSmiles(r['smiles'])); legends.append(f"{k}\nCNN {float(m.GetProp('CNNscore')):.3f} / aff {m.GetProp('minimizedAffinity')} / pIC50 {float(sc[k]['pic50']):.2f}")
    print(k, {a: b for a, b in out[-1].items() if a not in ('smiles',)})
with open(A / 'finalist_pose_check.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
Draw.MolsToGridImage(mols, molsPerRow=3, subImgSize=(430, 330), legends=legends).save(str(A / 'finalists_structures.png'))
