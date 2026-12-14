"""Dock the charge-matched control (actives + charge-matched decoys). Same prep and GPU settings; resumable.
Rows already docked in the first control (same prep, same settings) are carried over unchanged."""
import sys, shutil, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dock_full4970 as d
import pilot_ph74 as p

OLD = d.ROOT / 'enrichment_dpp4'; OUT = d.ROOT / 'enrichment_dpp4_charge'; p.out = OUT; d.USE_GPU = True
for f in ('receptor.pdb', 'native.sdf'): shutil.copyfile(d.PILOT / f, OUT / f)
sel = list(d.rows(OUT / 'selection.csv'))
res_path = OUT / 'results.csv'
if res_path.exists():
    res = list(d.rows(res_path))
else:
    old = {r['chembl_id']: r for r in d.rows(OLD / 'results.csv') if r['status'] == 'ok'}
    res = []
    for s in sel:
        if s['chembl_id'] in old:
            u = dict(old[s['chembl_id']]); u['label'] = s['label']; u['matched_to'] = s['matched_to']; res.append(u)
    d.save(res_path, res)
    print('carried over', len(res), flush=True)
done = {r['chembl_id'] for r in res}
t0 = time.time()
for s in sel:
    k = s['chembl_id']
    if k in done: continue
    u = dict(chembl_id=k, label=s['label'], matched_to=s['matched_to'], smiles=s['smiles'], heavy=s['heavy']); t = time.monotonic(); stage = 'prep'
    try:
        u['ph_smiles'], u['charge'] = p.prep(s['smiles'], OUT / (k + '_in.sdf')); stage = 'dock'
        q = d.gpu_dock(k); u.update(cnnscore=q.GetProp('CNNscore'), affinity=q.GetProp('minimizedAffinity'), status='ok')
    except Exception as e:
        u.update(status=stage + '_failed', reason=repr(e))
    u['seconds'] = round(time.monotonic() - t, 2); res.append(u); done.add(k); d.save(res_path, res)
    if len(res) % 25 == 0: print(len(res), '/', len(sel), 'ok', sum(r['status'] == 'ok' for r in res), f'{(time.time()-t0)/60:.1f}min', flush=True)
print('done', len(res), 'ok', sum(r['status'] == 'ok' for r in res), 'prep_failed', sum(r['status'] == 'prep_failed' for r in res), 'dock_failed', sum(r['status'] == 'dock_failed' for r in res), flush=True)
