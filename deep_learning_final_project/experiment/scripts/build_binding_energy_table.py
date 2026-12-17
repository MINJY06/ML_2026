"""Write the binding-energy tables from existing result files.

Outputs (results/finalist_review/):
  binding_energy_candidates.csv  one row per final-review candidate
  binding_energy_by_run.csv      affinity distribution per docking run

Score directions, as GNINA prints them:
  affinity (minimizedAffinity, kcal/mol)  lower (more negative) = stronger
  CNNscore (0-1)                          higher = pose more plausible (NOT binding strength)
  CNNaffinity (pK-like)                   higher = stronger
CNNaffinity is not kept in results.csv; it is read back from the pose SDF files.
"""
import csv
from pathlib import Path
from statistics import median

from rdkit import Chem, RDLogger

RDLogger.DisableLog('rdApp.*')
R = Path(__file__).resolve().parents[1] / 'results'
OUT = R / 'finalist_review'


def rows(p):
    with open(p, newline='', encoding='utf-8') as f:
        yield from csv.DictReader(f)


def best_pose(path):
    """CNNaffinity of the pose with the highest CNNscore, matching how the run picked its pose."""
    ms = [m for m in Chem.SDMolSupplier(str(path), removeHs=False) if m]
    if not ms:
        return None
    b = max(ms, key=lambda m: float(m.GetProp('CNNscore')))
    return dict(cnnaffinity=float(b.GetProp('CNNaffinity')),
                cnnaffinity_variance=float(b.GetProp('CNNaffinity_variance')),
                n_poses=len(ms))


# --- per-candidate table ---
poses = {}
for d in (R / 'full4970', R / 'excluded_review'):
    for p in sorted(d.glob('CHEMBL*_poses.sdf')):
        got = best_pose(p)
        if got:
            got['pose_file'] = p.relative_to(R).as_posix()
            poses[p.name.replace('_poses.sdf', '')] = got

cand = []
for r in rows(OUT / 'summary.csv'):
    k = r['chembl_id']
    aff, ha = float(r['affinity']), int(r['heavy_atoms'])
    p = poses.get(k, {})
    cand.append(dict(
        chembl_id=k, role=r['role'], charge_docked=int(r['charge_docked']), heavy_atoms=ha,
        affinity_kcal_mol=round(aff, 2), cnnscore=round(float(r['cnnscore']), 3),
        cnnaffinity=p.get('cnnaffinity'), cnnaffinity_variance=p.get('cnnaffinity_variance'),
        ligand_efficiency_kcal_per_heavy_atom=round(-aff / ha, 3),
        pred_pIC50=round(float(r['pred_pIC50']), 2), pose_file=p.get('pose_file', '')))
cand.sort(key=lambda d: d['affinity_kcal_mol'])

with open(OUT / 'binding_energy_candidates.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(cand[0]))
    w.writeheader()
    w.writerows(cand)

# --- per-run distribution ---
RUNS = [('full4970 (main screen)', 'full4970/results.csv', 'affinity'),
        ('excluded_oral_dock (excluded pool)', 'excluded_oral_dock/results.csv', 'affinity'),
        ('enrichment_dpp4 (control)', 'enrichment_dpp4/results.csv', 'affinity'),
        ('enrichment_dpp4_charge (charge-matched control)', 'enrichment_dpp4_charge/results.csv', 'affinity'),
        ('ruleB_extra_dock', 'ruleB_extra_dock/results.csv', 'affinity'),
        ('pilot_ph74 (pilot)', 'pilot_ph74/pilot.csv', 'affinity'),
        ('redock_2rgu (native ligand, reference)', 'redock_2rgu/poses.csv', 'affinity_kcal_mol')]

runs = []
for name, rel, col in RUNS:
    vals = []
    for r in rows(R / rel):
        try:
            vals.append(float(r[col]))
        except (ValueError, KeyError):
            pass
    if not vals:
        continue
    pos = [v for v in vals if v > 0]
    neg = [v for v in vals if v <= 0]
    runs.append(dict(run=name, file=rel, n_scored=len(vals),
                     min_kcal_mol=round(min(vals), 2), median_kcal_mol=round(median(vals), 2),
                     max_kcal_mol=round(max(vals), 2),
                     max_excluding_positive=round(max(neg), 2) if neg else '',
                     n_positive_affinity=len(pos)))

with open(OUT / 'binding_energy_by_run.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(runs[0]))
    w.writeheader()
    w.writerows(runs)

missing = [d['chembl_id'] for d in cand if d['cnnaffinity'] is None]
print(f'candidates: {len(cand)}  runs: {len(runs)}  CNNaffinity missing: {missing or "none"}')
print('wrote', OUT / 'binding_energy_candidates.csv')
print('wrote', OUT / 'binding_energy_by_run.csv')
