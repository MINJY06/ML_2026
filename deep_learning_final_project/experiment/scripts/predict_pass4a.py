"""Usage: python predict_pass4a.py activity|admet. Only stage4a pass flags are used."""
from pathlib import Path
import sys,json
import numpy as np
import pandas as pd
P=Path(__file__).resolve().parents[1]/'results/screen'; O=P/'pass4a_models'; O.mkdir(exist_ok=True)

def cohort():
    s=pd.read_csv(P/'stage4a_solubility.csv',usecols=['chembl_id','pass_logS']); r=pd.read_csv(P/'stage3_representatives.csv',usecols=['chembl_id','parent_smiles']); d=s[s.pass_logS==1].merge(r,validate='one_to_one'); assert len(d)==279407 and d.parent_smiles.is_unique; return d

def admet(d):
    from admet_ai import ADMETModel
    import torch,importlib.metadata
    torch.set_num_threads(4); m=ADMETModel(); sub=O/'admet_parts';sub.mkdir(exist_ok=True); cols=['hERG','AMES','DILI','HIA_Hou','Bioavailability_Ma','CYP3A4_Veith'];paths=[]
    for i in range(0,len(d),1000):
        b=d.iloc[i:i+1000]; f=sub/f'{i:06}.csv';paths.append(f)
        if f.exists(): assert pd.read_csv(f,usecols=['chembl_id']).chembl_id.tolist()==b.chembl_id.tolist();continue
        sm=b.parent_smiles.tolist(); y=m.predict(smiles=sm)[cols];assert y.index.is_unique and set(y.index)<=set(sm); y=y.reindex(sm); y.insert(0,'chembl_id',b.chembl_id.values); y.to_csv(f.with_suffix('.tmp'),index=False);f.with_suffix('.tmp').replace(f)
        print(i+len(b),flush=True)
    a=pd.concat([pd.read_csv(f) for f in paths],ignore_index=True);assert a.chembl_id.tolist()==d.chembl_id.tolist();a.to_csv(O/'admet.csv',index=False); print('DONE',len(a),a[cols].isna().any(axis=1).sum(),importlib.metadata.version('admet-ai'),flush=True)

def activity(d):
    import requests,joblib
    from rdkit import Chem,DataStructs
    from rdkit.Chem import rdFingerprintGenerator
    from rdkit.Chem.Scaffolds import MurckoScaffold as M
    from sklearn.model_selection import GroupShuffleSplit
    from sklearn.neural_network import MLPRegressor
    from sklearn.metrics import mean_absolute_error,r2_score
    data=O/'chembl284_ic50.csv';fields=['activity_id','molecule_chembl_id','canonical_smiles','standard_value','data_validity_comment','assay_type']; url='https://www.ebi.ac.uk/chembl/api/data/activity.json'
    if not data.exists():
        rows=[];params=dict(target_chembl_id='CHEMBL284',standard_type='IC50',standard_relation='=',standard_units='nM',limit=500,only=','.join(fields),order_by='activity_id');
        while True:
            q=requests.get(url,params=dict(params,offset=len(rows)),timeout=120);q.raise_for_status();page=q.json();rows.extend(page['activities']);
            if not page['page_meta']['next']:break
        assert len(rows)==page['page_meta']['total_count'];pd.DataFrame(rows)[fields].to_csv(data,index=False)
    a=pd.read_csv(data);a=a[a.data_validity_comment.isna() & (a.standard_value>0)].dropna(subset=['canonical_smiles']);gen=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=1024)
    def key(m):
        fr=Chem.GetMolFrags(m,asMols=True);return Chem.MolToSmiles(max(fr,key=lambda f:f.GetNumHeavyAtoms()))
    a['key']=[key(m) if (m:=Chem.MolFromSmiles(s)) else None for s in a.canonical_smiles];a['pIC50']=9-np.log10(a.standard_value);t=a.groupby('key').pIC50.median(); mol=[Chem.MolFromSmiles(s) for s in t.index];x=np.array([gen.GetFingerprintAsNumPy(m) for m in mol],dtype=np.float32);g=[M.MurckoScaffoldSmiles(mol=m) for m in mol];tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=13).split(x,t,g));model=MLPRegressor(hidden_layer_sizes=(128,32),random_state=13,early_stopping=True,max_iter=500);model.fit(x[tr],t.values[tr]);y=model.predict(x[te]);pd.DataFrame(dict(smiles=t.index[te],observed=t.values[te],pred=y)).to_csv(O/'activity_holdout.csv',index=False);joblib.dump(model,O/'activity_model.joblib');metrics=dict(train=len(tr),test=len(te),mae=mean_absolute_error(t.values[te],y),r2=r2_score(t.values[te],y));print(metrics,flush=True)
    train=set(t.index[tr]); known=set(t.index); preds=[]
    for i in range(0,len(d),2000):
        v=np.array([gen.GetFingerprintAsNumPy(Chem.MolFromSmiles(s)) for s in d.parent_smiles.iloc[i:i+2000]],dtype=np.float32);preds.extend(model.predict(v).tolist())
    z=d[['chembl_id']].copy();z['pred_pIC50']=preds;z['in_training']=d.parent_smiles.isin(train);z['known_measured']=d.parent_smiles.isin(known);assert np.isfinite(preds).all();z.to_csv(O/'activity.csv',index=False);metrics.update(input=len(z),passed=int((z.pred_pIC50>=6).sum()),passed_not_measured=int(((z.pred_pIC50>=6)&~z.known_measured).sum()));(O/'activity_summary.json').write_text(json.dumps(metrics,indent=2));print(metrics,flush=True)

if __name__=='__main__': {'admet':admet,'activity':activity}[sys.argv[1]](cohort())
