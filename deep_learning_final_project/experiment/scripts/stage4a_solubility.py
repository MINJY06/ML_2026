"""4a 용해도 필터: ESOL(Delaney) MLP 학습 -> 3단계 대표 전체의 logS 예측 -> 기준 적용.
기준: 예측 logS >= -4 통과. 경계(-4 +- MAE)는 borderline 표시(제외하지 않음).
입력: results/screen/stage3_representatives.csv, W13_학생실습_보고서예시포함/delaney-processed.csv
출력: results/screen/stage4a_solubility.csv, stage4a_heldout_pred.csv, stage4a_summary.json
"""
import json, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors as D, Crippen, Lipinski as L
from rdkit.Chem.Scaffolds import MurckoScaffold as M
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score
import sklearn

RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "screen"
SEED, CUT = 13, -4.0


def feat(smi):
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return [np.nan] * 6
    return [D.MolWt(m), Crippen.MolLogP(m), L.NumHDonors(m), L.NumHAcceptors(m), D.TPSA(m), L.NumRotatableBonds(m)]


def main():
    t0 = time.time()
    esol = pd.read_csv(ROOT.parent / "W13_학생실습_보고서예시포함" / "delaney-processed.csv")
    X = np.array([feat(s) for s in esol["smiles"]])
    y = esol["measured log solubility in mols per litre"].values
    grp = [M.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(s)) for s in esol["smiles"]]
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED).split(X, y, grp))
    model = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(32, 16), early_stopping=True,
                                                         max_iter=1000, random_state=SEED))
    model.fit(X[tr], y[tr])
    ph = model.predict(X[te])
    mae = float(mean_absolute_error(y[te], ph)); r2 = float(r2_score(y[te], ph))
    pd.DataFrame({"smiles": esol["smiles"].values[te], "measured_logS": y[te], "pred_logS": ph}).to_csv(
        OUT / "stage4a_heldout_pred.csv", index=False)
    print(f"ESOL train {len(tr)} heldout {len(te)} MAE {mae:.3f} R2 {r2:.3f}", flush=True)

    reps = pd.read_csv(OUT / "stage3_representatives.csv", usecols=["chembl_id", "parent_smiles", "scaffold_id"])
    with Pool(4) as p:
        F = np.array(p.map(feat, reps.parent_smiles.tolist(), chunksize=5000))
    print("features done", f"{time.time()-t0:.0f}s", flush=True)
    ok = ~np.isnan(F).any(1)
    pred = np.full(len(reps), np.nan)
    pred[ok] = model.predict(F[ok])
    reps["pred_logS"] = np.round(pred, 3)
    reps["tpsa"] = np.round(F[:, 4], 2); reps["rot_bonds"] = F[:, 5]
    reps["pass_logS"] = (pred >= CUT).astype(int)
    reps["borderline_logS"] = ((pred >= CUT - mae) & (pred <= CUT + mae)).astype(int)
    # ESOL 학습 분자와의 특성 범위 이탈 표시 (외삽 경고)
    lo, hi = np.percentile(X, 1, axis=0), np.percentile(X, 99, axis=0)
    reps["out_of_esol_range"] = (((F < lo) | (F > hi)).any(1)).astype(int)
    reps.drop(columns=["parent_smiles"]).to_csv(OUT / "stage4a_solubility.csv", index=False)

    n_in = len(reps); n_pass = int(reps.pass_logS.sum())
    summary = dict(sklearn=sklearn.__version__, seed=SEED, cutoff=CUT, esol_train=len(tr), esol_heldout=len(te),
                   heldout_mae=round(mae, 3), heldout_r2=round(r2, 3), n_input=n_in, n_failed=int((~ok).sum()),
                   n_pass=n_pass, n_removed=n_in - n_pass,
                   n_pass_borderline=int(((reps.pass_logS == 1) & (reps.borderline_logS == 1)).sum()),
                   n_removed_borderline=int(((reps.pass_logS == 0) & (reps.borderline_logS == 1)).sum()),
                   n_out_of_esol_range=int(reps.out_of_esol_range.sum()),
                   pred_logS_quantiles={str(q): round(float(np.nanquantile(pred, q)), 2) for q in (.01, .25, .5, .75, .99)},
                   elapsed_seconds=round(time.time() - t0, 1))
    (OUT / "stage4a_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
