"""3W2T(사람 DPP-4 + vildagliptin 유래 LF7)에서 리간드 좌표, 탐색 상자, 포켓 잔기를 추출한다.
사용: python extract_pocket.py <PDB_ID> <사슬> <리간드ID>  (기본 3W2T A LF7). 입력: experiment/target/raw/<PDB_ID>.pdb (RCSB). 출력: experiment/target/ 아래 파일들.
"""
import json, math, sys
from pathlib import Path
import numpy as np

PDB, CH, LIG = (sys.argv[1:4] if len(sys.argv) >= 4 else ("3W2T", "A", "LF7"))
PAD, CUT = 8.0, 4.5
root = Path(__file__).resolve().parents[1] / "target"
lines = (root / "raw" / f"{PDB}.pdb").read_text().splitlines()

def key(l): return (l[21], l[22:26].strip())
prot = [l for l in lines if l.startswith("ATOM") and l[21] == CH]
lig = [l for l in lines if l.startswith("HETATM") and l[17:20] == LIG and l[21] == CH]
xyz = lambda l: np.array([float(l[30:38]), float(l[38:46]), float(l[46:54])])
L = np.array([xyz(l) for l in lig])
center = L.mean(0); lo, hi = L.min(0), L.max(0)
size = (hi - lo) + 2 * PAD

# 포켓 잔기: 리간드 원자 4.5 Å 이내
res = {}
for l in prot:
    d = np.linalg.norm(L - xyz(l), axis=1).min()
    k = (l[17:20], int(l[22:26]))
    res[k] = min(res.get(k, 99), d)
pocket = sorted([(n, i, round(d, 2)) for (n, i), d in res.items() if d <= CUT], key=lambda x: x[1])

# 공유결합 확인 (LINK 레코드 + 최근접 단백질 원자)
links = [l for l in lines if l.startswith("LINK") and LIG in l]
ser = [l for l in prot if l[17:20] == "SER" and l[22:26].strip() == "630" and l[12:16].strip() == "OG"][0]
dmin = min(np.linalg.norm(L - xyz(ser), axis=1))

(root / f"receptor_{PDB}_{CH}.pdb").write_text("\n".join(prot + ["END"]) + "\n")
(root / f"ligand_{LIG}_{PDB}_{CH}.pdb").write_text("\n".join(lig + ["END"]) + "\n")
info = dict(pdb=PDB, chain=CH, ligand=LIG, n_ligand_atoms=len(lig), n_protein_atoms=len(prot),
            center_xyz=[round(float(x), 3) for x in center], box_size_xyz=[round(float(x), 1) for x in size],
            box_rule=f"ligand bbox + {PAD} A padding each side",
            pocket_cutoff_A=CUT, n_pocket_residues=len(pocket),
            pocket_residues=[f"{n}{i}" for n, i, _ in pocket],
            catalytic_triad=["SER630", "ASP708", "HIS740"],
            link_records=links, min_dist_SER630_OG_to_ligand_A=round(float(dmin), 2))
(root / f"pocket_{PDB}.json").write_text(json.dumps(info, indent=2, ensure_ascii=False))
print(json.dumps(info, indent=2, ensure_ascii=False))
