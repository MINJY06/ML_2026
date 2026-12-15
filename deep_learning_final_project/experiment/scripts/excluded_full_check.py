"""Apply the solubility MLP, activity MLP and ADMET-AI to ALL molecules that passed stage 2 but were not kept as scaffold representatives
(1,192,475). Same models and cut-offs as the main pipeline. No docking. Resumable (ADMET is written in chunks of 1,000).
Usage: python excluded_full_check.py"""
import json, sys, time
from multiprocessing import Pool
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import Crippen, Descriptors as D, Lipinski as L, rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold as M
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

RDLogger.DisableLog('rdApp.*')
SEED, CUT = 13, -4.0
R = Path('experiment/results'); S = R / 'screen'; OUT = S / 'excluded_full'; PARTS = OUT / 'admet_parts'; PARTS.mkdir(parents=True, exist_ok=True)
ESOL = next(p for p in (Path('experiment/inputs/delaney-processed.csv'), Path('W13_학생실습_보고서예시포함/delaney-processed.csv')) if p.exists())


def feat(smi):
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return [np.nan] * 6
    return [D.MolWt(m), Crippen.MolLogP(m), L.NumHDonors(m), L.NumHAcceptors(m), D.TPSA(m), L.NumRotatableBonds(m)]


def main():
    t0 = time.time()
    st2 = pd.read_csv(S / 'stage2_descriptors.csv', usecols=['chembl_id', 'pass_stage2', 'is_representative'])
    exc = st2[(st2.pass_stage2 == 1) & (st2.is_representative == 0)][['chembl_id']]
    up = pd.read_csv(R / 'deduplicated/unique_parents.csv', usecols=['chembl_id', 'parent_smiles'])
    exc = exc.merge(up, on='chembl_id', validate='one_to_one').reset_index(drop=True)
    print('excluded molecules', len(exc), flush=True)
    assert len(exc) == 1192475

    # 용해도 MLP(같은 자료·분할·seed로 재학습)
    esol = pd.read_csv(ESOL); X = np.array([feat(s) for s in esol['smiles']]); y = esol['measured log solubility in mols per litre'].values
    grp = [M.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(s)) for s in esol['smiles']]
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED).split(X, y, grp))
    sol = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(32, 16), early_stopping=True, max_iter=1000, random_state=SEED)); sol.fit(X[tr], y[tr])
    sol_path = OUT / 'solubility.csv'
    if sol_path.exists():
        so = pd.read_csv(sol_path)
    else:
        with Pool(6) as p:
            F = np.array(p.map(feat, exc.parent_smiles.tolist(), chunksize=5000))
        ok = ~np.isnan(F).any(1); pred = np.full(len(exc), np.nan); pred[ok] = sol.predict(F[ok])
        so = pd.DataFrame(dict(chembl_id=exc.chembl_id, pred_logS=np.round(pred, 3), pass_logS=(pred >= CUT).astype(int))); so.to_csv(sol_path, index=False)
    print('solubility done', f'{time.time()-t0:.0f}s', 'pass', int(so.pass_logS.sum()), flush=True)
    d = exc.merge(so[so.pass_logS == 1], on='chembl_id').reset_index(drop=True)

    # 활성 MLP
    act = joblib.load(S / 'pass4a_models/activity_model.joblib'); gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=1024); pr = []
    for i in range(0, len(d), 5000):
        v = np.array([gen.GetFingerprintAsNumPy(Chem.MolFromSmiles(s)) for s in d.parent_smiles.iloc[i:i + 5000]], dtype=np.float32); pr.extend(act.predict(v).tolist())
    d['pred_pIC50'] = pr
    print('activity done', f'{time.time()-t0:.0f}s', 'pIC50>=6', int((d.pred_pIC50 >= 6).sum()), flush=True)

    # ADMET-AI 2.0.1 (1,000개씩 저장, 이어서 실행 가능)
    from admet_ai import ADMETModel
    import torch
    torch.set_num_threads(6); m = ADMETModel(); cols = ['hERG', 'AMES', 'DILI', 'HIA_Hou', 'Bioavailability_Ma', 'CYP3A4_Veith']; paths = []
    for i in range(0, len(d), 1000):
        f = PARTS / f'{i:07d}.csv'; paths.append(f)
        if f.exists():
            continue
        b = d.iloc[i:i + 1000]; sm = b.parent_smiles.tolist(); a = m.predict(smiles=sm)[cols].reindex(sm); a.insert(0, 'chembl_id', b.chembl_id.values)
        a.to_csv(f.with_suffix('.tmp'), index=False); f.with_suffix('.tmp').replace(f)
        if (i // 1000) % 20 == 0:
            print('admet', i + len(b), '/', len(d), f'{(time.time()-t0)/60:.1f}min', flush=True)
    a = pd.concat([pd.read_csv(f) for f in paths], ignore_index=True); assert a.chembl_id.tolist() == d.chembl_id.tolist()
    d = pd.concat([d.reset_index(drop=True), a.drop(columns='chembl_id')], axis=1)
    d['pass_act'] = d.pred_pIC50 >= 6
    d['pass_admet'] = (d[['hERG', 'AMES', 'DILI']] <= 0.5).all(axis=1)
    d['pass_joint'] = d.pass_act & d.pass_admet
    d['oral1'] = d.pass_joint & (d.HIA_Hou >= .5) & (d.Bioavailability_Ma >= .5) & (d.CYP3A4_Veith <= .5)
    d.drop(columns='parent_smiles').to_csv(OUT / 'excluded_predictions.csv', index=False)
    out = dict(excluded_total=len(exc), solubility_pass=len(d), activity_pass=int(d.pass_act.sum()), admet_pass=int(d.pass_admet.sum()), joint_pass=int(d.pass_joint.sum()), oral_priority=int(d.oral1.sum()),
               elapsed_min=round((time.time() - t0) / 60, 1),
               representatives=dict(n=845689, solubility_pass=279407, activity_pass=85370, admet_pass=25783, joint_pass=5740, oral_priority=4970))
    (OUT / 'excluded_full_summary.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8'); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
