"""4단계 모델 속도 측정. 3단계 대표에서 고정 시드로 표본을 뽑아 ESOL MLP와 ADMET-AI의 처리 시간을 잰다.
사용: python benchmark_stage4.py --n 10000
결과: experiment/results/screen/benchmark_stage4.json, benchmark_admet_sample.csv
"""
import argparse, json, time, platform
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "screen"
SEED = 13

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=10000)
ap.add_argument("--skip-admet", action="store_true")
a = ap.parse_args()

reps = pd.read_csv(OUT / "stage3_representatives.csv", usecols=["chembl_id", "parent_smiles"])
sample = reps.sample(n=a.n, random_state=SEED).reset_index(drop=True)
smiles = sample.parent_smiles.tolist()
bench = dict(n=a.n, seed=SEED, population=len(reps), python=platform.python_version())

# ---- ESOL MLP: 학습 + 예측 시간 ----
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors as D, Crippen, Lipinski as L
from rdkit.Chem.Scaffolds import MurckoScaffold as M
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error
RDLogger.DisableLog("rdApp.*")


def feat(m):
    return [D.MolWt(m), Crippen.MolLogP(m), L.NumHDonors(m), L.NumHAcceptors(m), D.TPSA(m), L.NumRotatableBonds(m)]


esol = pd.read_csv(ROOT.parent / "W13_학생실습_보고서예시포함" / "delaney-processed.csv")
ms = [Chem.MolFromSmiles(s) for s in esol["smiles"]]
X = np.array([feat(m) for m in ms]); y = esol["measured log solubility in mols per litre"].values
grp = [M.MurckoScaffoldSmiles(mol=m) for m in ms]
tr, te = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED).split(X, y, grp))
t = time.time()
model = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(32, 16), early_stopping=True, max_iter=1000, random_state=SEED))
model.fit(X[tr], y[tr])
bench["esol_train_seconds"] = round(time.time() - t, 2)
bench["esol_heldout_mae"] = round(float(mean_absolute_error(y[te], model.predict(X[te]))), 3)
t = time.time()
feats = [feat(Chem.MolFromSmiles(s)) for s in smiles]
t_feat = time.time() - t
t = time.time()
pred = model.predict(feats)
t_pred = time.time() - t
bench["esol_feature_seconds"] = round(t_feat, 2)
bench["esol_predict_seconds"] = round(t_pred, 3)
bench["esol_pass_logS_ge_-4_fraction"] = round(float((pred >= -4).mean()), 4)
bench["esol_borderline_fraction(-4.7~-3.3)"] = round(float(((pred >= -4.7) & (pred <= -3.3)).mean()), 4)
bench["esol_est_full_minutes_single_core"] = round((t_feat + t_pred) / a.n * len(reps) / 60, 1)
print("ESOL", bench, flush=True)

# ---- ADMET-AI ----
if not a.skip_admet:
    t = time.time()
    from admet_ai import ADMETModel
    am = ADMETModel()
    bench["admet_load_seconds"] = round(time.time() - t, 2)
    t = time.time()
    preds = am.predict(smiles=smiles)
    el = time.time() - t
    bench["admet_predict_seconds"] = round(el, 2)
    bench["admet_ms_per_molecule"] = round(el / a.n * 1000, 2)
    bench["admet_est_full_hours"] = round(el / a.n * len(reps) / 3600, 2)
    bench["admet_columns"] = len(preds.columns)
    bench["admet_columns_named"] = [c for c in preds.columns if any(k in c for k in ("hERG", "AMES", "DILI", "HIA", "Bioavailability", "CYP3A4"))]
    preds.insert(0, "chembl_id", sample.chembl_id.values)
    preds.to_csv(OUT / "benchmark_admet_sample.csv", index=False)
    print("ADMET", {k: v for k, v in bench.items() if k.startswith("admet")}, flush=True)

(OUT / "benchmark_stage4.json").write_text(json.dumps(bench, indent=2, ensure_ascii=False), encoding="utf-8")
