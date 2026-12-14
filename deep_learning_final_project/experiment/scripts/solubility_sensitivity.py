"""Audit stage4a and resolve rounding ties with the original fitted-model recipe."""
import json
from pathlib import Path
import pandas as pd
import numpy as np
import stage4a_solubility as s

out=s.OUT
d=pd.read_csv(out/'stage4a_solubility.csv').set_index('chembl_id',verify_integrity=True)
summary=json.loads((out/'stage4a_summary.json').read_text(encoding='utf8'))
r=pd.read_csv(out/'stage3_representatives.csv',usecols=['chembl_id','parent_smiles']).set_index('chembl_id',verify_integrity=True)
assert d.index.equals(r.index) and len(d)==845689
valid=d.pred_logS.notna(); assert np.isfinite(d.pred_logS[valid]).all() and (~valid).sum()==summary['n_failed']
# Stored predictions have three decimals. Only exact displayed ties require reconstruction.
cuts=[-4.5,-4.,-3.5]; ties=d.pred_logS.isin(cuts)
es=pd.read_csv(s.ROOT.parent/'W13_학생실습_보고서예시포함'/'delaney-processed.csv'); X=np.array([s.feat(x) for x in es.smiles]); y=es['measured log solubility in mols per litre'].values
g=[s.M.MurckoScaffoldSmiles(mol=s.Chem.MolFromSmiles(x)) for x in es.smiles]; tr,te=next(s.GroupShuffleSplit(n_splits=1,test_size=.2,random_state=s.SEED).split(X,y,g)); model=s.make_pipeline(s.StandardScaler(),s.MLPRegressor(hidden_layer_sizes=(32,16),early_stopping=True,max_iter=1000,random_state=s.SEED));model.fit(X[tr],y[tr]); held=pd.read_csv(out/'stage4a_heldout_pred.csv');np.testing.assert_allclose(model.predict(X[te]),held.pred_logS,atol=1e-9)
p=d.pred_logS.copy()
if ties.any():
    full=model.predict(np.array([s.feat(x) for x in r.loc[ties,'parent_smiles']]));np.testing.assert_array_equal(np.round(full,3),p[ties]);p.loc[ties]=full
assert ((p>=-4)==d.pass_logS.astype(bool)).all()
rows=[dict(cutoff=c,input=len(d),successful=int(valid.sum()),failed=int((~valid).sum()),passed=int((p>=c).sum()),below=int((p<c).sum()),pass_pct=100*(p>=c).sum()/valid.sum()) for c in cuts]; tab=pd.DataFrame(rows);tab.to_csv(out/'stage4a_sensitivity.csv',index=False);print(tab.to_string(index=False));print(summary)
