"""Dock the oral-priority candidates among the molecules excluded by the scaffold-representative step (4,937; not docked before).
Same receptor, pocket, GNINA v1.3.3 GPU command, seed and pH 7.4 prep as dock_full4970.py (its functions are imported, not copied).
Candidates: results/screen/excluded_full/excluded_predictions.csv with oral1 == True; SMILES from results/deduplicated/unique_parents.csv.
Output: results/excluded_oral_dock/ (results.csv, per-candidate _in.sdf/_poses.sdf/.log). Resumable; rerun to continue.
Usage: python dock_excluded_oral.py [--limit N]"""
import argparse, json, shutil, sys, time
from pathlib import Path

import pandas as pd
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dock_full4970 as m
import pilot_ph74 as p

OUT = m.ROOT / 'excluded_oral_dock'


def candidates():
    pred = pd.read_csv(m.SCREEN / 'excluded_full/excluded_predictions.csv')
    pred = pred[pred.oral1.astype(str) == 'True']
    assert len(pred) == 4937, len(pred)
    par = pd.read_csv(m.ROOT / 'deduplicated/unique_parents.csv', usecols=['chembl_id', 'parent_smiles']).set_index('chembl_id')
    pool = []
    for r in pred.itertuples():
        smi = par.loc[r.chembl_id, 'parent_smiles']
        assert isinstance(smi, str) and smi, r.chembl_id
        pool.append(dict(chembl_id=r.chembl_id, scaffold=MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(smi)),
                         smiles=smi, pred_pIC50=r.pred_pIC50))
    return sorted(pool, key=lambda r: (-float(r['pred_pIC50']), r['chembl_id']))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--limit', type=int, default=0); a = ap.parse_args()
    OUT.mkdir(exist_ok=True); p.out = OUT
    for f in ('receptor.pdb', 'native.sdf'):
        shutil.copyfile(m.OUT / f, OUT / f)
    assert json.loads((m.OUT / 'gate_gpu.json').read_text())['gate']
    cand = candidates(); m.save(OUT / 'selection.csv', cand)
    res_path = OUT / 'results.csv'
    results = list(m.rows(res_path)) if res_path.exists() else []
    done = {r['chembl_id'] for r in results}
    print(f'candidates {len(cand)} | already in results {len(done)}', flush=True)
    t_wall, new = time.time(), 0
    for c in cand:
        k = c['chembl_id']
        if k in done:
            continue
        if a.limit and new >= a.limit:
            break
        new += 1; u = dict(c); t = time.monotonic(); stage = 'prep'
        try:
            u['ph_smiles'], u['charge'] = p.prep(c['smiles'], OUT / (k + '_in.sdf')); stage = 'dock'
            q = m.gpu_dock(k)
            u.update(cnnscore=q.GetProp('CNNscore'), affinity=q.GetProp('minimizedAffinity'), source='excluded_oral', backend='gpu', status='ok')
        except Exception as e:
            u.update(source='excluded_oral', backend='gpu', status=stage + '_failed', reason=repr(e))
        u['seconds'] = round(time.monotonic() - t, 2)
        results.append(u); done.add(k); m.save(res_path, results)
        if len(done) % 25 == 0:
            n_ok = sum(r['status'] == 'ok' for r in results)
            print(f'[{len(done)}/{len(cand)}] ok={n_ok} fail={len(done) - n_ok} | {(time.time() - t_wall) / 60:.1f}min', flush=True)
    n_ok = sum(r['status'] == 'ok' for r in results)
    print(f'done {len(results)}: ok {n_ok} prep_failed {sum(r["status"] == "prep_failed" for r in results)} dock_failed {sum(r["status"] == "dock_failed" for r in results)}', flush=True)


if __name__ == '__main__':
    main()
