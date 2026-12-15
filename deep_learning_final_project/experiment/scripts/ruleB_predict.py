"""Rule B (applied after the first selection, to fix a documented flaw of the solubility pre-filter):
representatives whose solubility prediction is below the cut-off BUT that lie outside the ESOL descriptor range
(1st-99th percentile box of the 6 descriptors) are no longer removed, because the solubility model was never validated there.
This script applies the SAME activity MLP, ADMET-AI 2.0.1 and cut-offs to those 68,697 extra molecules (no docking).
Original files are left untouched. Output: results/screen/ruleB_extra/
Usage: python ruleB_predict.py   (resumable; ADMET written in chunks of 1,000)"""
import json, time
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import rdFingerprintGenerator

RDLogger.DisableLog('rdApp.*')
S = Path('experiment/results/screen'); OUT = S / 'ruleB_extra'; PARTS = OUT / 'admet_parts'; PARTS.mkdir(parents=True, exist_ok=True)
COLS = ['hERG', 'AMES', 'DILI', 'HIA_Hou', 'Bioavailability_Ma', 'CYP3A4_Veith']


def main():
    t0 = time.time()
    sol = pd.read_csv(S / 'stage4a_solubility.csv', usecols=['chembl_id', 'pred_logS', 'pass_logS', 'out_of_esol_range'])
    assert len(sol) == 845689 and int(sol.pass_logS.sum()) == 279407
    new = sol[(sol.out_of_esol_range == 1) & (sol.pass_logS == 0)]
    assert len(new) == 68697
    reps = pd.read_csv(S / 'stage3_representatives.csv', usecols=['chembl_id', 'parent_smiles'])
    d = new.merge(reps, on='chembl_id', validate='one_to_one').reset_index(drop=True)
    act = joblib.load(S / 'pass4a_models/activity_model.joblib'); gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=1024); pr = []
    for i in range(0, len(d), 5000):
        v = np.array([gen.GetFingerprintAsNumPy(Chem.MolFromSmiles(s)) for s in d.parent_smiles.iloc[i:i + 5000]], dtype=np.float32); pr.extend(act.predict(v).tolist())
    d['pred_pIC50'] = pr
    print('activity done', f'{time.time()-t0:.0f}s', 'pIC50>=6', int((d.pred_pIC50 >= 6).sum()), flush=True)

    from admet_ai import ADMETModel
    import torch
    torch.set_num_threads(6); m = ADMETModel(); paths = []
    for i in range(0, len(d), 1000):
        f = PARTS / f'{i:07d}.csv'; paths.append(f)
        if f.exists():
            continue
        b = d.iloc[i:i + 1000]; sm = b.parent_smiles.tolist(); a = m.predict(smiles=sm)[COLS].reindex(sm); a.insert(0, 'chembl_id', b.chembl_id.values)
        a.to_csv(f.with_suffix('.tmp'), index=False); f.with_suffix('.tmp').replace(f)
        print('admet', i + len(b), '/', len(d), f'{(time.time()-t0)/60:.1f}min', flush=True)
    a = pd.concat([pd.read_csv(f) for f in paths], ignore_index=True); assert a.chembl_id.tolist() == d.chembl_id.tolist()
    d = pd.concat([d.reset_index(drop=True), a.drop(columns='chembl_id')], axis=1)
    d['pass_act'] = d.pred_pIC50 >= 6
    d['pass_admet'] = (d[['hERG', 'AMES', 'DILI']] <= 0.5).all(axis=1)
    d['pass_joint'] = d.pass_act & d.pass_admet
    d['oral1'] = d.pass_joint & (d.HIA_Hou >= .5) & (d.Bioavailability_Ma >= .5) & (d.CYP3A4_Veith <= .5)
    d.drop(columns='parent_smiles').to_csv(OUT / 'ruleB_extra_predictions.csv', index=False)
    out = dict(extra_total=len(d), activity_pass=int(d.pass_act.sum()), admet_pass=int(d.pass_admet.sum()), joint_pass=int(d.pass_joint.sum()), oral_priority=int(d.oral1.sum()),
               elapsed_min=round((time.time() - t0) / 60, 1))
    (OUT / 'ruleB_extra_summary.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8'); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
