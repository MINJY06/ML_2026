"""Select up to 100 unmeasured scaffold representatives by descending predicted pIC50, then dock."""
import csv,json,shutil,time
import pilot_ph74 as p

def rows(path):
    with path.open(newline='') as f: yield from csv.DictReader(f)

def save(path,data):
    tmp=path.with_suffix('.tmp');fields=list(dict.fromkeys(k for r in data for k in r))
    with tmp.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)
    tmp.replace(path)

pilot=p.out;out=p.root/'main100_ph74';out.mkdir(exist_ok=True);p.out=out
assert json.loads((pilot/'gate.json').read_text())['gate'];screen=p.root/'screen'
for f in ('receptor.pdb','native.sdf'):shutil.copyfile(pilot/f,out/f)
elig=[r for r in rows(screen/'pass4a_models/joint_predictions.csv') if r['pass_joint']=='True' and float(r['HIA_Hou'])>=.5 and float(r['Bioavailability_Ma'])>=.5 and float(r['CYP3A4_Veith'])<=.5];assert len(elig)==4970
lookup={r['chembl_id']:r for r in elig if r['in_training']=='False' and r['known_measured']=='False'};pool=[]
for r in rows(screen/'stage3_representatives.csv'):
    k=r['chembl_id'];
    if k in lookup:pool.append(dict(chembl_id=k,scaffold=r['scaffold_id'],smiles=r['parent_smiles'],pred_pIC50=lookup[k]['pred_pIC50']))
assert len(pool)==len(lookup);seen=set();pick=[]
for r in sorted(pool,key=lambda r:(-float(r['pred_pIC50']),r['chembl_id'])):
    if r['scaffold'] in seen:continue
    seen.add(r['scaffold']);pick.append(r)
    if len(pick)==100:break
assert len(pick)==100;save(out/'selection.csv',pick)
old={r['chembl_id']:r for r in rows(pilot/'pilot.csv')};results=list(rows(out/'results.csv')) if (out/'results.csv').exists() else [];done={r['chembl_id'] for r in results}
for r in pick:
    k=r['chembl_id'];u=dict(r);t=time.monotonic();stage='prep'
    if k in done:continue
    try:
        if k in old and old[k]['status']=='ok':
            for suffix in ['_in.sdf','_poses.sdf','.log']:shutil.copyfile(pilot/(k+suffix),out/(k+suffix))
            u.update({key:old[k][key] for key in ['ph_smiles','charge','cnnscore','affinity']});u['source']='pilot'
        else:
            u['ph_smiles'],u['charge']=p.prep(r['smiles'],out/(k+'_in.sdf'));stage='dock';mol=p.dock(k);u.update(cnnscore=mol.GetProp('CNNscore'),affinity=mol.GetProp('minimizedAffinity'),source='main')
        u['status']='ok'
    except Exception as e:u.update(status=stage+'_failed',reason=repr(e))
    results.append(dict(u,seconds=round(time.monotonic()-t,2)));save(out/'results.csv',results)
assert len(results)==len({r['chembl_id'] for r in results})==100;print('success',sum(r['status']=='ok' for r in results),'reused',sum(r.get('source')=='pilot' for r in results),'eligible unmeasured',len(pool))
