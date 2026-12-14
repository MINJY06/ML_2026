"""Post hoc shortlist; compare Open Babel representative states on a 0.1 pH grid, not exhaustive microstates."""
import csv,shutil
from rdkit.Chem import Draw
import pilot_ph74 as p
from rdkit import Chem
ids=['CHEMBL5958083','CHEMBL4466328','CHEMBL5788958','CHEMBL6161167'];root=p.root;out=root/'finalist_review';out.mkdir(exist_ok=True);main=root/'main100_ph74';p.out=out
for f in ['receptor.pdb','native.sdf']:shutil.copyfile(main/f,out/f)
def get(path):
 with path.open() as f:d={r['chembl_id']:r for r in csv.DictReader(f) if r['chembl_id'] in ids}
 assert set(d)==set(ids);return d
def save(path,rows):
 with path.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
a=get(main/'results.csv');b=get(root/'screen/pass4a_models/joint_predictions.csv');c=get(root/'screen/stage4a_solubility.csv');summary=[];grid=[];alts=[]
for k in ids:
 r=a[k];assert r['status']=='ok' and b[k]['pass_joint']=='True';baseline=Chem.MolToSmiles(Chem.MolFromSmiles(r['ph_smiles'])); unique={}
 for i in range(64,85):
  cv=p.ob.OBConversion();cv.SetInAndOutFormats('smi','can');m=p.ob.OBMol();assert cv.ReadString(m,r['smiles']) and m.CorrectForPH(i/10);state=Chem.MolToSmiles(Chem.MolFromSmiles(cv.WriteString(m).split()[0]));grid.append(dict(chembl_id=k,pH=i/10,state=state,charge=Chem.GetFormalCharge(Chem.MolFromSmiles(state)),same_as_primary=state==baseline));unique.setdefault(state,i/10)
  if i==74:assert state==baseline
 for j,state in enumerate(s for s in unique if s!=baseline):
  name=f'{k}_alt{j}';m=Chem.AddHs(Chem.MolFromSmiles(state));assert p.AllChem.EmbedMolecule(m,randomSeed=13)==0 and p.AllChem.MMFFOptimizeMolecule(m,maxIters=1000)==0;(out/(name+'_in.sdf')).write_text(Chem.MolToMolBlock(m)+'$$$$\n');pose=p.dock(name)
  with (main/(k+'_poses.sdf')).open('rb') as f:base=max(Chem.ForwardSDMolSupplier(f),key=lambda x:float(x.GetProp('CNNscore')))
  alts.append(dict(chembl_id=k,state=state,cnnscore=pose.GetProp('CNNscore'),affinity=pose.GetProp('minimizedAffinity'),pose_shift_A=p.rms(pose,base)))
 summary.append({**{q:r[q] for q in ['chembl_id','smiles','charge','pred_pIC50','cnnscore','affinity']},**{q:c[k][q] for q in ['pred_logS','borderline_logS','out_of_esol_range']},**{q:b[k][q] for q in ['hERG','AMES','DILI','HIA_Hou','Bioavailability_Ma','CYP3A4_Veith']},'representative_states':len(unique)})
save(out/'summary.csv',summary);save(out/'ph_grid.csv',grid)
if alts:save(out/'alternative_poses.csv',alts)
Draw.MolsToGridImage([Chem.MolFromSmiles(r['smiles']) for r in summary],molsPerRow=2,subImgSize=(420,320),legends=ids).save(out/'structures.png');assert len(grid)==84;print(summary,alts)
