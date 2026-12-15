"""Dock the extra oral-priority candidates added by rule B (outside the ESOL range; see ruleB_predict.py).
Same receptor, pocket, GNINA v1.3.3 GPU command, seed and pH 7.4 prep as dock_full4970.py (its functions are imported, not copied).
Output: results/ruleB_extra_dock/ (results.csv, per-candidate _in.sdf/_poses.sdf/.log). Resumable.
Usage: python dock_ruleB_extra.py [--limit N]"""
import argparse, json, shutil, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dock_full4970 as m
import pilot_ph74 as p

OUT = m.ROOT / 'ruleB_extra_dock'


def candidates():
    ex = {r['chembl_id']: r for r in m.rows(m.SCREEN / 'ruleB_extra/ruleB_extra_predictions.csv') if r['oral1'] == 'True'}
    pool = []
    for r in m.rows(m.SCREEN / 'stage3_representatives.csv'):
        k = r['chembl_id']
        if k in ex:
            assert r['parent_smiles'], k
            pool.append(dict(chembl_id=k, scaffold=r['scaffold_id'], smiles=r['parent_smiles'], pred_pIC50=ex[k]['pred_pIC50']))
    assert len(pool) == len(ex)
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
            u.update(cnnscore=q.GetProp('CNNscore'), affinity=q.GetProp('minimizedAffinity'), source='ruleB_extra', backend='gpu', status='ok')
        except Exception as e:
            u.update(source='ruleB_extra', backend='gpu', status=stage + '_failed', reason=repr(e))
        u['seconds'] = round(time.monotonic() - t, 2)
        results.append(u); done.add(k); m.save(res_path, results)
        if len(done) % 25 == 0:
            n_ok = sum(r['status'] == 'ok' for r in results)
            print(f'[{len(done)}/{len(cand)}] ok={n_ok} fail={len(done) - n_ok} | {(time.time() - t_wall) / 60:.1f}min', flush=True)
    n_ok = sum(r['status'] == 'ok' for r in results)
    print(f'done {len(results)}: ok {n_ok} prep_failed {sum(r["status"] == "prep_failed" for r in results)} dock_failed {sum(r["status"] == "dock_failed" for r in results)}', flush=True)


if __name__ == '__main__':
    main()
