"""Run from Windows with Docker Desktop and RDKit; inputs: RCSB 2RGU.pdb and native.sdf (356, auth A:901)."""
from pathlib import Path
import subprocess, csv, json
import numpy as np
from rdkit import Chem, rdBase
from rdkit.Chem import AllChem, rdMolAlign
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1] / 'results/redock_2rgu'
import os
os.chdir(root)
native = Chem.SDMolSupplier('native.sdf')[0]
pdb = (root/'2RGU.pdb').read_text().splitlines()
crystal = np.array([[float(s[k:k+8]) for k in (30,38,46)] for s in pdb if s.startswith('HETATM') and s[17:20]=='356' and s[21:26].strip()=='A 901' and s[76:78].strip()!='H'])
ref = native.GetConformer().GetPositions()
assert crystal.shape == ref.shape and np.linalg.norm(ref[:,None]-crystal,axis=2).min(axis=1).max()<0.02
protein = [s for s in pdb if s.startswith('ATOM  ') and s[21]=='A' and s[16] in ' A']
assert protein
(root/'receptor.pdb').write_text('\n'.join(protein+['END'])+'\n')
m = Chem.AddHs(native); m.RemoveAllConformers()
assert AllChem.EmbedMolecule(m,randomSeed=13)==0
AllChem.MMFFOptimizeMolecule(m,maxIters=1000)
with Chem.SDWriter('start.sdf') as w: w.write(m)
cmd=['docker','run','--rm','-v',f'{root}:/work','-w','/work','gnina/gnina:v1.3.3','gnina','-r','receptor.pdb','-l','start.sdf','--autobox_ligand','native.sdf','--autobox_add','4','--seed','13','--cpu','4','--no_gpu','--exhaustiveness','8','--num_modes','9','-o','poses.sdf']
(root/'settings.json').write_text(json.dumps({'command':cmd,'rdkit':rdBase.rdkitVersion,'reference':'https://models.rcsb.org/v1/2rgu/ligand?auth_seq_id=901&label_asym_id=G&encoding=sdf','pdb':'https://files.rcsb.org/download/2RGU.pdb'},indent=2))
with (root/'gnina.log').open('w') as log: subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True)
poses=list(Chem.SDMolSupplier('poses.sdf')); rows=[]
for rank,p in enumerate(poses,1):
    assert p and p.GetNumHeavyAtoms()==native.GetNumHeavyAtoms()
    rows.append([rank,rdMolAlign.CalcRMS(p,native),p.GetProp('minimizedAffinity'),p.GetProp('CNNscore')])
with (root/'poses.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['output_rank','heavy_atom_RMSD_A_no_fit','affinity_kcal_mol','CNNscore']);w.writerows(rows)
fig,ax=plt.subplots(1,2,figsize=(9,4));
for a,(u,v) in zip(ax,[(0,1),(0,2)]):
    for mol,color,name in [(native,'#2277aa','Crystal'),(poses[0],'#d74b26','GNINA rank 1')]:
        xyz=mol.GetConformer().GetPositions(); assert np.isfinite(xyz).all()
        for i,b in enumerate(mol.GetBonds()):
            ends=[b.GetBeginAtomIdx(),b.GetEndAtomIdx()];a.plot(xyz[ends,u],xyz[ends,v],color=color,alpha=.8,label=name if i==0 else None)
    a.set_aspect('equal');a.set_xlabel('X (Å)');a.set_ylabel('XYZ'[v]+' (Å)');a.legend(fontsize=8)
fig.suptitle(f'2RGU linagliptin | rank 1 RMSD {rows[0][1]:.2f} Å');fig.tight_layout();fig.savefig(root/'overlay.png',dpi=180);print(rows)
