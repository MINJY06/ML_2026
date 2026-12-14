"""필터 1~3단계 (experiment/filter_design.md 기준).
1 중복·오류: results/deduplicated/unique_parents.csv (이미 중복 제거됨) 입력 행 수를 기록
2 하드 규칙: 고리 포함, Ro5 위반<=1, 150<=MW<=500, 10<=중원자<=40, PAINS 없음
3 골격 대표: 골격당 최대 2개 (Ro5 위반 수 오름차순 -> QED 내림차순 -> ID 오름차순)
사용: python filter_stage1_3.py [--limit N] [--out DIR]
"""
import argparse, csv, json, time
from multiprocessing import Pool
from pathlib import Path
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, Crippen, Lipinski, QED
from rdkit.Chem.FilterCatalog import FilterCatalog, FilterCatalogParams

RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[1]
PER_SCAFFOLD = 2
_fc = None


def _init():
    global _fc
    p = FilterCatalogParams()
    p.AddCatalog(FilterCatalogParams.FilterCatalogs.PAINS)
    _fc = FilterCatalog(p)


def calc(row):
    cid, smi = row
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return (cid, None)
    mw, lp = Descriptors.MolWt(m), Crippen.MolLogP(m)
    hbd, hba = Lipinski.NumHDonors(m), Lipinski.NumHAcceptors(m)
    viol = int(mw > 500) + int(lp > 5) + int(hbd > 5) + int(hba > 10)
    try:
        qed = QED.qed(m)
    except Exception:
        qed = float("nan")
    return (cid, (round(mw, 2), round(lp, 2), hbd, hba, viol, m.GetNumHeavyAtoms(),
                  int(_fc.HasMatch(m)), round(qed, 4)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default=str(ROOT / "results" / "screen"))
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    src = ROOT / "results" / "deduplicated" / "unique_parents.csv"
    df = pd.read_csv(src, dtype=str, keep_default_na=False)
    if a.limit:
        df = df.iloc[: a.limit].copy()
    n_in = len(df)
    print("stage1 input rows", n_in, flush=True)

    with Pool(7, initializer=_init) as pool:
        res = pool.imap(calc, zip(df.chembl_id, df.parent_smiles), chunksize=2000)
        recs = []
        for i, r in enumerate(res, 1):
            recs.append(r)
            if i % 200000 == 0:
                print(i, f"{time.time()-t0:.0f}s", flush=True)
    cols = ["mw", "logp", "hbd", "hba", "ro5_violations", "heavy_atoms", "pains", "qed"]
    parse_fail = [c for c, v in recs if v is None]
    ok = {c: v for c, v in recs if v is not None}
    d = pd.DataFrame.from_dict(ok, orient="index", columns=cols)
    d.index.name = "chembl_id"
    d = d.reset_index().merge(df[["chembl_id", "scaffold_id"]], on="chembl_id", how="left")
    d["is_cyclic"] = (d.scaffold_id != "").astype(int)
    d["pass_ro5"] = (d.ro5_violations <= 1).astype(int)
    d["pass_mw"] = d.mw.between(150, 500).astype(int)
    d["pass_heavy"] = d.heavy_atoms.between(10, 40).astype(int)
    d["pass_pains"] = (d.pains == 0).astype(int)
    d["pass_stage2"] = (d.is_cyclic & d.pass_ro5 & d.pass_mw & d.pass_heavy & d.pass_pains).astype(int)

    s2 = d[d.pass_stage2 == 1].copy()
    s2 = s2.sort_values(["scaffold_id", "ro5_violations", "qed", "chembl_id"],
                        ascending=[True, True, False, True], na_position="last")
    s2["rank_in_scaffold"] = s2.groupby("scaffold_id").cumcount() + 1
    s3 = s2[s2.rank_in_scaffold <= PER_SCAFFOLD].merge(
        df[["chembl_id", "parent_smiles"]], on="chembl_id", how="left")
    d["is_representative"] = d.chembl_id.isin(set(s3.chembl_id)).astype(int)

    d.to_csv(out / "stage2_descriptors.csv", index=False)
    s3.to_csv(out / "stage3_representatives.csv", index=False)
    pd.Series(parse_fail, name="chembl_id").to_csv(out / "parse_failures.csv", index=False)

    counts = [
        ("0 입력(중복 제거 후 고유 부모 구조)", n_in),
        ("1 RDKit 파싱 성공", len(d)),
        ("2a 고리 포함", int(d.is_cyclic.sum())),
        ("2b +Ro5 위반<=1", int((d.is_cyclic & d.pass_ro5).sum())),
        ("2c +MW 150~500", int((d.is_cyclic & d.pass_ro5 & d.pass_mw).sum())),
        ("2d +중원자 10~40", int((d.is_cyclic & d.pass_ro5 & d.pass_mw & d.pass_heavy).sum())),
        ("2e +PAINS 없음 (2단계 통과)", int(d.pass_stage2.sum())),
        ("3 골격 대표(골격당 최대 2)", len(s3)),
    ]
    pd.DataFrame(counts, columns=["stage", "n"]).to_csv(out / "counts.csv", index=False, encoding="utf-8-sig")
    summary = dict(limit=a.limit, per_scaffold=PER_SCAFFOLD, parse_failures=len(parse_fail),
                   scaffolds_after_stage2=int(s2.scaffold_id.nunique()),
                   scaffolds_with_2_reps=int((s2.groupby("scaffold_id").size() >= 2).sum()),
                   elapsed_seconds=round(time.time() - t0, 1), counts=dict(counts))
    (out / "summary_stage1_3.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
