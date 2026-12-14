"""Re-dock the 112 previously CPU-docked candidates on GPU using the SAME input SDF; reconfirm the 7 prep failures.
CPU originals are untouched (pilot_ph74/, archive_superseded_93candidates/main100_ph74/, full4970/ CPU rows are kept as cpu_* columns later)."""
import csv, shutil, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dock_full4970 as d
import pilot_ph74 as p

OUT = d.ROOT / 'full4970' / 'gpu_rerun_119'; OUT.mkdir(exist_ok=True); p.out = OUT
for f in ('receptor.pdb', 'native.sdf'): shutil.copyfile(d.PILOT / f, OUT / f)
d.USE_GPU = True
res_path = OUT / 'results.csv'
res = list(d.rows(res_path)) if res_path.exists() else []; done = {r['chembl_id'] for r in res}
ok, failed = d.prior()
for k, (name, src, r) in sorted(ok.items()):
    if k in done: continue
    t = time.monotonic()
    shutil.copyfile(src / (k + '_in.sdf'), OUT / (k + '_in.sdf'))      # identical input as CPU run
    u = dict(chembl_id=k, source=name, cpu_cnnscore=r['cnnscore'], cpu_affinity=r['affinity'], ph_smiles=r['ph_smiles'], charge=r['charge'])
    try:
        q = d.gpu_dock(k); u.update(gpu_cnnscore=q.GetProp('CNNscore'), gpu_affinity=q.GetProp('minimizedAffinity'), status='ok')
    except Exception as e:
        u.update(status='dock_failed', reason=repr(e))
    u['seconds'] = round(time.monotonic() - t, 2); res.append(u); d.save(res_path, res)
    print(len(res), k, u['status'], u['seconds'], flush=True)
# 7 prep failures: GPU is irrelevant (fails before docking); reconfirm the same reason in the pinned env
chk = []
for k, (name, src, r) in sorted(failed.items()):
    smi = next(x['smiles'] for x in d.rows(src / ('selection.csv')) if x['chembl_id'] == k)
    try: p.prep(smi, OUT / (k + '_in.sdf')); now = 'prep_ok'
    except Exception as e: now = repr(e)
    chk.append(dict(chembl_id=k, original_reason=r.get('reason', ''), reproduced=now, same=(now == r.get('reason', ''))))
d.save(OUT / 'prep_failure_recheck.csv', chk)
print('done', len(res), 'recheck', len(chk), 'same reason', sum(c['same'] for c in chk))
