"""Dock all 4,970 oral-priority DPP-4 candidates (2RGU, fixed pocket, pH 7.4 prep).

- prep(): original pilot_ph74.prep, unchanged.
- dock(): same GNINA command as pilot_ph74.dock; only difference is GPU (--gpus all, no --no_gpu).
- Already-successful candidates from earlier runs (pilot_ph74/pilot.csv, and the first 100-candidate run if its folder is present) are reused, not recomputed.
  The committed results.csv already contains the merged outcome; without those folders a fresh run simply re-docks them.
- Prep failures from earlier runs keep their original reason.
- Results are saved per candidate; rerunning resumes from the last completed one.
"""
import argparse, csv, json, shutil, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pilot_ph74 as p
from rdkit import Chem

ROOT = p.root
SCREEN, PILOT, MAIN100, OUT = ROOT / 'screen', ROOT / 'pilot_ph74', ROOT / 'main100_ph74', ROOT / 'full4970'  # main100_ph74 (first 100-candidate run) is optional and not committed
USE_GPU = True


def rows(path):
    with path.open(newline='', encoding='utf-8') as f:
        yield from csv.DictReader(f)


def save(path, data):
    tmp = path.with_suffix('.tmp')
    fields = list(dict.fromkeys(k for r in data for k in r))
    with tmp.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(data)
    for i in range(10):
        try:
            tmp.replace(path); return
        except PermissionError:
            time.sleep(0.3 * (i + 1))
    tmp.replace(path)


def gpu_dock(k):
    out = p.out
    cmd = ['docker', 'run', '--rm'] + (['--gpus', 'all'] if USE_GPU else []) + [
        '-v', f'{out}:/work', '-w', '/work', 'gnina/gnina:v1.3.3', 'gnina',
        '-r', 'receptor.pdb', '-l', k + '_in.sdf', '--autobox_ligand', 'native.sdf',
        '--autobox_add', '4', '--seed', '13', '--cpu', '4'] + ([] if USE_GPU else ['--no_gpu']) + [
        '--exhaustiveness', '8', '--num_modes', '9', '-o', k + '_poses.sdf']
    with (out / (k + '.log')).open('w') as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=1800)
    poses = list(Chem.ForwardSDMolSupplier((out / (k + '_poses.sdf')).open('rb')))
    assert poses and all(poses)
    return max(poses, key=lambda q: float(q.GetProp('CNNscore')))


def candidates():
    elig = {r['chembl_id']: r for r in rows(SCREEN / 'pass4a_models/joint_predictions.csv')
            if r['pass_joint'] == 'True' and float(r['HIA_Hou']) >= .5
            and float(r['Bioavailability_Ma']) >= .5 and float(r['CYP3A4_Veith']) <= .5}
    assert len(elig) == 4970
    pool = {}
    for r in rows(SCREEN / 'stage3_representatives.csv'):
        k = r['chembl_id']
        if k in elig:
            assert k not in pool, f'duplicate key {k}'
            assert r['parent_smiles'], f'missing SMILES {k}'
            pool[k] = dict(chembl_id=k, scaffold=r['scaffold_id'], smiles=r['parent_smiles'],
                           pred_pIC50=elig[k]['pred_pIC50'])
    assert len(pool) == 4970
    return sorted(pool.values(), key=lambda r: (-float(r['pred_pIC50']), r['chembl_id']))


def prior():
    """Earlier outcomes: ok rows from pilot/main100 (reusable) and main100 failures (kept as-is)."""
    ok, failed = {}, {}
    for name, d, f in (('pilot', PILOT, 'pilot.csv'), ('main100', MAIN100, 'results.csv')):
        if not (d / f).exists(): continue
        for r in rows(d / f):
            k = r['chembl_id']
            if r['status'] == 'ok':
                assert all((d / (k + s)).exists() for s in ('_in.sdf', '_poses.sdf', '.log')), f'missing files {k}'
                ok.setdefault(k, (name, d, r))
            else:
                failed.setdefault(k, (name, d, r))
    for k in ok: failed.pop(k, None)
    return ok, failed


def gate():
    """Re-validate the reference drug with the GPU settings before any candidate is docked."""
    g = OUT / 'gate_gpu.json'
    if g.exists():
        return json.loads(g.read_text())['gate']
    n = p.load(OUT / 'native.sdf')
    state, charge = p.prep(p.smiles(n), OUT / 'reference_in.sdf')
    q = gpu_dock('reference'); v = p.rms(q, n)
    cpu = json.loads((PILOT / 'gate.json').read_text())
    info = dict(backend='gpu', ph_smiles=state, charge=charge, rmsd=v, cnnscore=float(q.GetProp('CNNscore')),
                affinity=float(q.GetProp('minimizedAffinity')), cpu_rmsd=cpu['rmsd'], cpu_cnnscore=cpu['cnnscore'],
                cpu_affinity=cpu['affinity'], gate=v < 2)
    g.write_text(json.dumps(info, indent=2)); print('GPU reference gate:', info, flush=True)
    return info['gate']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0, help='dock at most N new candidates, then stop')
    ap.add_argument('--no-gpu', action='store_true')
    a = ap.parse_args()
    global USE_GPU
    USE_GPU = not a.no_gpu
    assert json.loads((PILOT / 'gate.json').read_text())['gate']
    OUT.mkdir(exist_ok=True); p.out = OUT
    for f in ('receptor.pdb', 'native.sdf'):
        shutil.copyfile(PILOT / f, OUT / f)
    if USE_GPU and not gate():
        raise SystemExit('GPU reference gate failed (RMSD >= 2 A); no candidate docking')
    cand = candidates(); save(OUT / 'selection.csv', cand)
    ok, failed = prior()
    res_path = OUT / 'results.csv'
    results = list(rows(res_path)) if res_path.exists() else []
    done = {r['chembl_id'] for r in results}
    print(f'candidates {len(cand)} | prior ok {len(ok)} (in set {sum(k in ok for k in [c["chembl_id"] for c in cand])}) '
          f'| prior failed {len(failed)} | already in results {len(done)}', flush=True)
    t_wall, new = time.time(), 0
    for c in cand:
        k = c['chembl_id']
        if k in done: continue
        if a.limit and k not in ok and k not in failed and new >= a.limit: continue
        u = dict(c); t = time.monotonic(); stage = 'prep'
        try:
            if k in ok:
                name, d, r = ok[k]
                for s in ('_in.sdf', '_poses.sdf', '.log'): shutil.copyfile(d / (k + s), OUT / (k + s))
                u.update({x: r[x] for x in ('ph_smiles', 'charge', 'cnnscore', 'affinity')}); u.update(source=name, backend='cpu', status='ok')
            elif k in failed:
                name, d, r = failed[k]
                u.update(source=name, backend='cpu', status=r['status'], reason=r.get('reason', ''))
            else:
                new += 1
                u['ph_smiles'], u['charge'] = p.prep(c['smiles'], OUT / (k + '_in.sdf')); stage = 'dock'
                q = gpu_dock(k)
                u.update(cnnscore=q.GetProp('CNNscore'), affinity=q.GetProp('minimizedAffinity'),
                         source='full4970', backend='gpu' if USE_GPU else 'cpu', status='ok')
        except Exception as e:
            u.update(source='full4970', backend='gpu' if USE_GPU else 'cpu', status=stage + '_failed', reason=repr(e))
        u['seconds'] = round(time.monotonic() - t, 2)
        results.append(u); done.add(k); save(res_path, results)
        if k not in ok and k not in failed or len(done) % 50 == 0:
            n_ok = sum(r['status'] == 'ok' for r in results)
            print(f'[{len(done)}/{len(cand)}] {k} {u["status"]} {u["seconds"]}s | ok={n_ok} fail={len(done) - n_ok} '
                  f'| {(time.time() - t_wall) / 60:.1f}min', flush=True)
    n_ok = sum(r['status'] == 'ok' for r in results)
    n_pf = sum(r['status'] == 'prep_failed' for r in results); n_df = sum(r['status'] == 'dock_failed' for r in results)
    print(f'done {len(results)}: ok {n_ok} prep_failed {n_pf} dock_failed {n_df} | check {n_ok + n_pf + n_df == len(results)}', flush=True)


if __name__ == '__main__':
    main()
