"""Dock the REINVENT-generated molecules that passed every screening criterion (reinvent_filter.py, rule B, oral priority, not a seed, not in ChEMBL).
Same receptor, pocket, GNINA v1.3.3 GPU command, seed 13 and pH 7.4 prep as dock_full4970.py (its functions are imported, not copied).
If GNINA finishes but RDKit rejects the pose file (sulfoxide notation etc.), the best-CNN pose is read unsanitized and the row is marked recovered=1, as for the main run.
Output: results/reinvent/dock/ (results.csv, per-molecule _in.sdf/_poses.sdf/.log). Resumable; rerun to continue. No score = no row value (never 0).
Usage: python dock_reinvent.py [--limit N]   (use the RDKit 2026.03.6 environment, like all docking in this project)"""
import argparse, json, shutil, sys, time
from pathlib import Path

import pandas as pd
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dock_full4970 as m
import pilot_ph74 as p

OUT = m.ROOT / 'reinvent/dock'


def candidates():
    f = pd.read_csv(m.ROOT / 'reinvent/filter.csv')
    f = f[f.pass_all_ruleB & ~f.is_seed & ~f.in_chembl].sort_values(['pred_pIC50', 'gen_id'], ascending=[False, True])
    return [dict(chembl_id=r.gen_id, scaffold=MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(r.canon)), smiles=r.canon, pred_pIC50=r.pred_pIC50) for r in f.itertuples()]


def recover(k):
    poses = [q for q in Chem.ForwardSDMolSupplier((OUT / (k + '_poses.sdf')).open('rb'), sanitize=False) if q is not None]
    assert poses
    return max(poses, key=lambda q: float(q.GetProp('CNNscore')))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--limit', type=int, default=0); a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True); p.out = OUT
    for fn in ('receptor.pdb', 'native.sdf'):
        shutil.copyfile(m.OUT / fn, OUT / fn)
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
            try:
                q = m.gpu_dock(k); u['recovered'] = 0
            except AssertionError:
                q = recover(k); u['recovered'] = 1
            u.update(cnnscore=q.GetProp('CNNscore'), affinity=q.GetProp('minimizedAffinity'), source='reinvent', backend='gpu', status='ok')
        except Exception as e:
            u.update(source='reinvent', backend='gpu', status=stage + '_failed', reason=repr(e))
        u['seconds'] = round(time.monotonic() - t, 2)
        results.append(u); done.add(k); m.save(res_path, results)
        if len(done) % 25 == 0:
            n_ok = sum(r['status'] == 'ok' for r in results)
            print(f'[{len(done)}/{len(cand)}] ok={n_ok} fail={len(done) - n_ok} | {(time.time() - t_wall) / 60:.1f}min', flush=True)
    n_ok = sum(r['status'] == 'ok' for r in results)
    print(f'done {len(results)}: ok {n_ok} prep_failed {sum(r["status"] == "prep_failed" for r in results)} dock_failed {sum(r["status"] == "dock_failed" for r in results)}', flush=True)


if __name__ == '__main__':
    main()
