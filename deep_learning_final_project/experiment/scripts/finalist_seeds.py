"""Re-dock the final 5 with different GNINA seeds (same prepared input, same GPU settings) to test pose/score reproducibility."""
import os
DOCK = os.environ.get('DOCK_DIR', 'full4970')  # review directory under experiment/results (default: the main docking run)
import shutil, subprocess, csv, sys
from pathlib import Path
import numpy as np
from rdkit import Chem, RDLogger
from rdkit.Chem import rdMolAlign
RDLogger.DisableLog('rdApp.*')
D = Path(('experiment/results/' + DOCK + '')).resolve(); O = D / 'analysis' / 'seed_repeat'; O.mkdir(parents=True, exist_ok=True)
IDS = sys.argv[1:] or ['CHEMBL3463330', 'CHEMBL4990373', 'CHEMBL4247833', 'CHEMBL4983542', 'CHEMBL1558522']; SUFFIX = '_' + '_'.join(sys.argv[1:]) if sys.argv[1:] else ''; SEEDS = [1, 2, 3, 4, 5, 6, 7, 8]
for f in ('receptor.pdb', 'native.sdf'): shutil.copyfile(D / f, O / f)
def best(path):
    ms = [m for m in Chem.ForwardSDMolSupplier(open(path, 'rb'), removeHs=True) if m]; return max(ms, key=lambda m: float(m.GetProp('CNNscore')))
rows = []
for k in IDS:
    shutil.copyfile(D / (k + '_in.sdf'), O / (k + '_in.sdf')); ref = best(D / (k + '_poses.sdf'))
    for s in [13] + SEEDS:
        if s == 13: b = ref; rms = 0.0
        else:
            out = f'{k}_s{s}_poses.sdf'
            cmd = ['docker', 'run', '--rm', '--gpus', 'all', '-v', f'{O}:/work', '-w', '/work', 'gnina/gnina:v1.3.3', 'gnina', '-r', 'receptor.pdb', '-l', k + '_in.sdf', '--autobox_ligand', 'native.sdf', '--autobox_add', '4', '--seed', str(s), '--cpu', '4', '--exhaustiveness', '8', '--num_modes', '9', '-o', out]
            with open(O / f'{k}_s{s}.log', 'w') as lg: subprocess.run(cmd, stdout=lg, stderr=subprocess.STDOUT, check=True, timeout=1800)
            b = best(O / out); rms = rdMolAlign.CalcRMS(b, ref)
        rows.append(dict(chembl_id=k, seed=s, cnnscore=float(b.GetProp('CNNscore')), affinity=float(b.GetProp('minimizedAffinity')), rmsd_to_seed13=round(rms, 2)))
        print(rows[-1], flush=True)
with open(O / f'seed_summary{SUFFIX}.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('\n후보 | CNN 평균±SD (범위) | affinity 평균±SD | 자세 RMSD 중앙/최대 | RMSD<2A')
for k in IDS:
    r = [x for x in rows if x['chembl_id'] == k]; c = np.array([x['cnnscore'] for x in r]); a = np.array([x['affinity'] for x in r]); m = np.array([x['rmsd_to_seed13'] for x in r if x['seed'] != 13])
    print(k, '| %.3f±%.3f (%.3f~%.3f) | %.2f±%.2f | %.1f / %.1f A | %d/%d' % (c.mean(), c.std(ddof=1), c.min(), c.max(), a.mean(), a.std(ddof=1), np.median(m), m.max(), (m < 2).sum(), len(m)))
