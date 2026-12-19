"""Apply the SAME screening criteria as the main pipeline to the REINVENT-generated molecules (no docking).
Every value below is copied from an existing script, nothing is newly chosen:
  hard rules (stage 2)   filter_stage1_3.py : ring, Ro5 violations <= 1, 150 <= MW <= 500, 10-40 heavy atoms, no PAINS
  solubility (stage 4a)  stage4a_solubility.py / excluded_full_check.py : ESOL MLP retrained with the same data, split and seed 13; pred logS >= -4.
                         Rule B (current): a molecule below -4 that lies outside the ESOL descriptor box (1st-99th percentile of the 6 descriptors) is NOT removed, only flagged
  activity (stage 4c)    results/screen/pass4a_models/activity_model.joblib (Morgan r2, 1024 bits), predicted pIC50 >= 6
  ADMET (stage 4b)       ADMET-AI 2.0.1: hERG, AMES, DILI <= 0.5
  oral priority          HIA_Hou >= 0.5, Bioavailability_Ma >= 0.5, CYP3A4_Veith <= 0.5
The ESOL MLP must reproduce held-out MAE 0.70 / R2 0.846 (checked below); otherwise the environment differs from the main run and the script stops.
Input : results/reinvent/novelty.csv (seeds are kept and screened too, flagged is_seed, as a reference)
Output: results/reinvent/filter.csv, filter_counts.csv, filter_summary.json, admet_parts/ (resumable)
Usage : python -X utf8 experiment/scripts/reinvent_filter.py [--input generated.csv --seeds seed.smi]   (these two are only used to make novelty.csv if it is missing)"""
import argparse, json, subprocess, sys, time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import Crippen, Descriptors as D, Lipinski as L, rdFingerprintGenerator
from rdkit.Chem.FilterCatalog import FilterCatalog, FilterCatalogParams
from rdkit.Chem.Scaffolds import MurckoScaffold as M
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

RDLogger.DisableLog('rdApp.*')
SEED, CUT = 13, -4.0
R = Path('experiment/results'); S = R / 'screen'; OUT = R / 'reinvent'; PARTS = OUT / 'admet_parts'; PARTS.mkdir(parents=True, exist_ok=True)
ESOL = next(p for p in (Path('experiment/inputs/delaney-processed.csv'), Path('W13_학생실습_보고서예시포함/delaney-processed.csv')) if p.exists())
COLS = ['hERG', 'AMES', 'DILI', 'HIA_Hou', 'Bioavailability_Ma', 'CYP3A4_Veith']


def feat(smi):
    m = Chem.MolFromSmiles(smi)
    return [D.MolWt(m), Crippen.MolLogP(m), L.NumHDonors(m), L.NumHAcceptors(m), D.TPSA(m), L.NumRotatableBonds(m)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--input', default='generated.csv'); ap.add_argument('--seeds', default='seed.smi'); ap.parse_args()
    t0 = time.time()
    if not (OUT / 'novelty.csv').exists():
        subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('reinvent_novelty.py'))], check=True)
    d = pd.read_csv(OUT / 'novelty.csv')
    d['mol'] = [Chem.MolFromSmiles(s) for s in d.canon]
    assert d.mol.notna().all()

    # ---- stage 2: hard rules (same code as filter_stage1_3.calc) ----
    p = FilterCatalogParams(); p.AddCatalog(FilterCatalogParams.FilterCatalogs.PAINS); fc = FilterCatalog(p)
    ring, viol, mw, ha, pains = [], [], [], [], []
    for m in d.mol:
        w, lp, hbd, hba = D.MolWt(m), Crippen.MolLogP(m), L.NumHDonors(m), L.NumHAcceptors(m)
        ring.append(m.GetRingInfo().NumRings() > 0); viol.append(int(w > 500) + int(lp > 5) + int(hbd > 5) + int(hba > 10)); mw.append(round(w, 2)); ha.append(m.GetNumHeavyAtoms()); pains.append(fc.HasMatch(m))
    d['has_ring'], d['ro5_violations'], d['mw'], d['heavy_atoms'], d['pains'] = ring, viol, mw, ha, pains
    d['pass_stage2'] = d.has_ring & (d.ro5_violations <= 1) & d.mw.between(150, 500) & d.heavy_atoms.between(10, 40) & ~d.pains

    # ---- stage 4a: ESOL MLP (retrained exactly as in the main pipeline) ----
    esol = pd.read_csv(ESOL); X = np.array([feat(s) for s in esol['smiles']]); y = esol['measured log solubility in mols per litre'].values
    grp = [M.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(s)) for s in esol['smiles']]
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED).split(X, y, grp))
    sol = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(32, 16), early_stopping=True, max_iter=1000, random_state=SEED)); sol.fit(X[tr], y[tr])
    mae, r2 = mean_absolute_error(y[te], sol.predict(X[te])), r2_score(y[te], sol.predict(X[te]))
    print(f'ESOL MLP held-out MAE {mae:.3f} R2 {r2:.3f} (main run: MAE 0.70, R2 0.846)', flush=True)
    assert round(mae, 2) == 0.70 and round(r2, 3) == 0.846, 'ESOL model differs from the main run; stop and check the environment'
    lo, hi = np.percentile(X, 1, axis=0), np.percentile(X, 99, axis=0)
    F = np.array([feat(s) for s in d.canon])
    d['pred_logS'] = np.round(sol.predict(F), 3)
    d['out_of_esol_range'] = ((F < lo) | (F > hi)).any(1)
    d['pass_logS_ruleA'] = (d.pred_logS >= CUT) & ~d.out_of_esol_range
    d['pass_logS'] = (d.pred_logS >= CUT) | d.out_of_esol_range          # rule B
    stats = json.load(open(S / 'stage4a_summary.json', encoding='utf-8')); border = float(stats['heldout_mae'])
    d['logS_border'] = (d.pred_logS >= CUT - border) & (d.pred_logS <= CUT + border)

    # ---- stage 4c: activity MLP ----
    act = joblib.load(S / 'pass4a_models/activity_model.joblib'); gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=1024)
    d['pred_pIC50'] = act.predict(np.array([gen.GetFingerprintAsNumPy(m) for m in d.mol], dtype=np.float32)).tolist()
    d['pass_act'] = d.pred_pIC50 >= 6

    # ---- stage 4b: ADMET-AI 2.0.1 ----
    from admet_ai import ADMETModel
    import torch
    torch.set_num_threads(6); am = ADMETModel(); paths = []
    for i in range(0, len(d), 1000):
        f = PARTS / f'{i:07d}.csv'; paths.append(f)
        if f.exists():
            continue
        b = d.iloc[i:i + 1000]; sm = b.canon.tolist(); a = am.predict(smiles=sm)[COLS].reindex(sm); a.insert(0, 'gen_id', b.gen_id.values)
        a.to_csv(f.with_suffix('.tmp'), index=False); f.with_suffix('.tmp').replace(f); print('admet', i + len(b), '/', len(d), f'{(time.time()-t0)/60:.1f}min', flush=True)
    a = pd.concat([pd.read_csv(f) for f in paths], ignore_index=True); assert a.gen_id.tolist() == d.gen_id.tolist()
    d = pd.concat([d.reset_index(drop=True), a.drop(columns='gen_id')], axis=1)
    d['pass_admet'] = (d[['hERG', 'AMES', 'DILI']] <= 0.5).all(axis=1)
    d['admet_max'] = d[['hERG', 'AMES', 'DILI']].max(axis=1)
    d['pass_joint'] = d.pass_act & d.pass_admet
    d['oral1'] = d.pass_joint & (d.HIA_Hou >= .5) & (d.Bioavailability_Ma >= .5) & (d.CYP3A4_Veith <= .5)
    # sequential funnel (same order as the main pipeline: stage 2 -> solubility -> activity AND ADMET -> oral priority)
    s2 = d.pass_stage2; sB = s2 & d.pass_logS; sA = s2 & d.pass_logS_ruleA
    seq = {}
    for tag, base in (('rule_B', sB), ('rule_A', sA)):
        seq[tag] = dict(solubility=int(base.sum()), activity=int((base & d.pass_act).sum()), admet=int((base & d.pass_admet).sum()),
                        joint=int((base & d.pass_joint).sum()), oral_priority=int((base & d.oral1).sum()))
    new = ~d.is_seed & ~d.in_chembl; seq_new = {}
    for tag, base in (('rule_B', sB), ('rule_A', sA)):
        b = base & new; seq_new[tag] = dict(solubility=int(b.sum()), activity=int((b & d.pass_act).sum()), admet=int((b & d.pass_admet).sum()), joint=int((b & d.pass_joint).sum()), oral_priority=int((b & d.oral1).sum()))
    d['pass_all_ruleB'] = sB & d.oral1; d['pass_all_ruleA'] = sA & d.oral1
    out = dict(esol_heldout_mae=round(mae, 3), esol_heldout_r2=round(r2, 3), unique_valid=len(d), seeds_in_output=int(d.is_seed.sum()), known_in_chembl=int(d.in_chembl.sum()),
               new_molecules=int(new.sum()), stage2_pass=int(s2.sum()), stage2_pass_new=int((s2 & new).sum()),
               sequential_all=seq, sequential_new_only=seq_new,
               pass_all_ruleB_new=int((d.pass_all_ruleB & new).sum()), elapsed_min=round((time.time() - t0) / 60, 1))
    d.drop(columns='mol').to_csv(OUT / 'filter.csv', index=False)
    pd.DataFrame([dict(stage=k, rule=t, n_all=v, n_new=seq_new[t][k]) for t, dd in seq.items() for k, v in dd.items()]).to_csv(OUT / 'filter_counts.csv', index=False)
    (OUT / 'filter_summary.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8'); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
