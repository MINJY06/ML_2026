"""Fixed-pocket pH 7.4 redocking gate followed by deterministic 20-compound timing pilot."""
from pathlib import Path
import csv,json,shutil,subprocess,time,statistics
import numpy as np
from openbabel import openbabel as ob
from rdkit import Chem,rdBase
from rdkit.Chem import AllChem, Descriptors

root=Path(__file__).resolve().parents[1]/'results'; ref=root/'redock_2rgu'; out=root/'pilot_ph74';out.mkdir(exist_ok=True)
if __name__ == '__main__':
    for f in ['native.sdf','receptor.pdb']: shutil.copyfile(ref/f,out/f)
def load(f):return Chem.MolFromMolBlock(f.read_text().split('$$$$')[0])
def smiles(m):return Chem.MolToSmiles(m,isomericSmiles=True)
def prep(s,f):
    cv=ob.OBConversion();cv.SetInAndOutFormats('smi','can');mol=ob.OBMol();assert cv.ReadString(mol,s);assert mol.CorrectForPH(7.4); state=cv.WriteString(mol).strip().split()[0];m=Chem.MolFromSmiles(state); orig=Chem.MolFromSmiles(s)
    assert m.GetNumHeavyAtoms()==orig.GetNumHeavyAtoms()
    # Compare parent identity with non-permanent charges neutralized, including stereo.
    from rdkit.Chem.MolStandardize import rdMolStandardize as S
    assert smiles(S.Uncharger().uncharge(orig))==smiles(S.Uncharger().uncharge(m)), 'Parent or stereo changed'
    h=Chem.AddHs(m);assert AllChem.EmbedMolecule(h,randomSeed=13)==0,'Embedding failed'; opt=AllChem.MMFFOptimizeMolecule(h,maxIters=1000);assert opt==0,f'MMFF status {opt}';f.write_text(Chem.MolToMolBlock(h)+'$$$$\n');return state,Chem.GetFormalCharge(m)
def dock(k):
    cmd=['docker','run','--rm','-v',f'{out}:/work','-w','/work','gnina/gnina:v1.3.3','gnina','-r','receptor.pdb','-l',k+'_in.sdf','--autobox_ligand','native.sdf','--autobox_add','4','--seed','13','--cpu','4','--no_gpu','--exhaustiveness','8','--num_modes','9','-o',k+'_poses.sdf'];
    with (out/(k+'.log')).open('w') as log: subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=1800)
    poses=list(Chem.ForwardSDMolSupplier(str(out/(k+'_poses.sdf')).encode() if False else (out/(k+'_poses.sdf')).open('rb')));assert poses and all(poses);return max(poses,key=lambda p:float(p.GetProp('CNNscore')))
def rms(p,n):
    from rdkit.Chem import rdFMCS
    match=rdFMCS.FindMCS([p,n],atomCompare=rdFMCS.AtomCompare.CompareElements,bondCompare=rdFMCS.BondCompare.CompareOrderExact,timeout=15);assert not match.canceled and match.numAtoms==p.GetNumAtoms()==n.GetNumAtoms() and match.numBonds==n.GetNumBonds();q=Chem.MolFromSmarts(match.smartsString);x=p.GetConformer().GetPositions();y=n.GetConformer().GetPositions();return min(float(np.sqrt(np.mean(np.sum((x[list(a)]-y[list(b)])**2,axis=1)))) for a in p.GetSubstructMatches(q,uniquify=False) for b in n.GetSubstructMatches(q,uniquify=False))
if __name__ == '__main__':
    n=load(out/'native.sdf');state,charge=prep(smiles(n),out/'reference_in.sdf');p=dock('reference');v=rms(p,n); baseline=next(csv.DictReader((ref/'poses.csv').open()));info=dict(openbabel=ob.OBReleaseVersion(),rdkit=rdBase.rdkitVersion,baseline_charge=Chem.GetFormalCharge(load(ref/'start.sdf')),baseline_rmsd=float(baseline['heavy_atom_RMSD_A_no_fit']),ph=7.4,ph_smiles=state,charge=charge,rmsd=v,cnnscore=float(p.GetProp('CNNscore')),affinity=float(p.GetProp('minimizedAffinity')),gate=v<2);(out/'gate.json').write_text(json.dumps(info,indent=2));print(info,flush=True)
    if v>=2:raise SystemExit('Reference gate failed; no pilot docking')
    screen=root/'screen'; eligible={r['chembl_id'] for r in csv.DictReader((screen/'pass4a_models/joint_predictions.csv').open()) if r['pass_joint']=='True' and float(r['HIA_Hou'])>=.5 and float(r['Bioavailability_Ma'])>=.5 and float(r['CYP3A4_Veith'])<=.5};assert len(eligible)==4970
    rows=[r for r in csv.DictReader((screen/'stage3_representatives.csv').open()) if r['chembl_id'] in eligible and r['parent_smiles']!=smiles(n)]; rows.sort(key=lambda r:(int(r['heavy_atoms']),r['chembl_id']));seen=set();pick=[]
    for i,g in enumerate(np.array_split(np.asarray(rows,dtype=object),4)):
        for r in g:r['rot']=Descriptors.NumRotatableBonds(Chem.MolFromSmiles(r['parent_smiles']))
        for j,h in enumerate(np.array_split(np.asarray(sorted(g,key=lambda r:(r['rot'],r['chembl_id'])),dtype=object),5)):
            order=sorted(range(len(h)),key=lambda k:(abs(k-(len(h)-1)/2),h[k]['chembl_id']));r=next(h[k] for k in order if h[k]['scaffold_id'] not in seen);seen.add(r['scaffold_id']);pick.append(dict(chembl_id=r['chembl_id'],smiles=r['parent_smiles'],scaffold=r['scaffold_id'],heavy=r['heavy_atoms'],rot=r['rot'],size_bin=i+1,flex_bin=j+1))
    def save(f,rows):
        with (out/f).open('w',newline='') as fp:w=csv.DictWriter(fp,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
    save('selection.csv',pick);res=[]
    for r in pick:
        k=r['chembl_id']; t=time.monotonic();stage='prep';u={**r}
        try:
            u['ph_smiles'],u['charge']=prep(r['smiles'],out/(k+'_in.sdf'));stage='dock';p=dock(k);u.update(status='ok',cnnscore=p.GetProp('CNNscore'),affinity=p.GetProp('minimizedAffinity'))
        except Exception as e:u.update(status=stage+'_failed',reason=repr(e))
        u['seconds']=round(time.monotonic()-t,2);res.append(u);save('pilot.csv',res);print(k,u['status'],u['seconds'],flush=True)
