"""Docking-only vs multi-criteria comparison on the docked set.
Version 2 (rule B): the docked set = 4,970 representatives passing the original solubility cut (rule A) + extra oral-priority molecules that the
solubility MLP could not judge (outside the ESOL descriptor range) and that rule B no longer removes. 'ESOL range' is now a flag column
(solubility_unverified), not an exclusion. Version 1 outputs are kept in full4970/analysis_v1_ruleA/."""
import csv, json
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[1] / 'results'; D = R / 'full4970'; A = D / 'analysis'; A.mkdir(exist_ok=True)
def rows(p):
    with open(p, newline='', encoding='utf-8') as f: yield from csv.DictReader(f)

res = list(rows(D / 'results.csv')); RB = D.parent / 'ruleB_extra_dock' / 'results.csv'
extra_ids = set()
if RB.exists():
    rb = list(rows(RB)); extra_ids = {r['chembl_id'] for r in rb}; res += rb
rec = {r['chembl_id']: r for r in rows(D / 'dock_failed_recovered.csv')}
RBREC = D.parent / 'ruleB_extra_dock' / 'dock_failed_recovered.csv'
if RBREC.exists(): rec.update({r['chembl_id']: r for r in rows(RBREC)})
adm = {r['chembl_id']: r for r in rows(R / 'screen/pass4a_models/joint_predictions.csv')}
adm.update({r['chembl_id']: r for r in rows(R / 'screen/ruleB_extra/ruleB_extra_predictions.csv')})
sol = {r['chembl_id']: r for r in rows(R / 'screen/stage4a_solubility.csv')}
data = []
for r in res:
    k = r['chembl_id']
    if r['status'] == 'ok': s = r; src = r['backend']
    elif k in rec: s = rec[k]; src = 'recovered'
    else: continue
    a, l = adm[k], sol[k]
    data.append(dict(chembl_id=k, smiles=r['smiles'], scaffold=r['scaffold'], charge=s['charge'], cnn=float(s['cnnscore']), aff=float(s['affinity']),
        pic50=float(r['pred_pIC50']), hERG=float(a['hERG']), AMES=float(a['AMES']), DILI=float(a['DILI']), HIA=float(a['HIA_Hou']),
        F=float(a['Bioavailability_Ma']), CYP3A4=float(a['CYP3A4_Veith']), logS=float(l['pred_logS']), logS_border=int(l['borderline_logS']),
        solubility_unverified=int(l['out_of_esol_range']), rule=('B_extra' if k in extra_ids else 'A'), source=src))
n = len(data); print('scored', n)
cnn = np.array([d['cnn'] for d in data]); aff = np.array([d['aff'] for d in data]); pic = np.array([d['pic50'] for d in data])
# objectives all as "larger is better"
O = np.c_[cnn, -aff, pic]
order = np.argsort(-O[:, 0]); front = []
# Pareto: not dominated by any other point
for i in range(n):
    dom = np.all(O >= O[i], axis=1) & np.any(O > O[i], axis=1)
    if not dom.any(): front.append(i)
for i, d in enumerate(data): d['dock_rank'] = int((cnn > d['cnn']).sum()) + 1; d['pareto'] = int(i in set(front))
print('pareto front size', len(front))
ADMET_CUT = 0.45  # primary rule: flag if max(hERG, AMES, DILI) > ADMET_CUT. 0.50 = model pass boundary; sensitivity for 0.30-0.50 is written to selection_sensitivity.csv
def flags(d):
    f = []
    if max(d['hERG'], d['AMES'], d['DILI']) > ADMET_CUT: f.append(f'ADMET경계(>{ADMET_CUT}):' + ','.join(k for k in ('hERG', 'AMES', 'DILI') if d[k] > ADMET_CUT))
    if d['logS_border']: f.append('logS경계')
    return ';'.join(f)
for d in data: d['flags'] = flags(d)
def best_per_scaffold(items, key):
    seen = {}; 
    for d in sorted(items, key=key):
        seen.setdefault(d['scaffold'], d)
    return list(seen.values())
dock_only = sorted(best_per_scaffold(data, lambda d: (-d['cnn'], d['chembl_id'])), key=lambda d: (-d['cnn'], d['chembl_id']))[:5]
pf = [d for d in data if d['pareto']]
multi = sorted(best_per_scaffold([d for d in pf if not d['flags']], lambda d: (-d['cnn'], d['chembl_id'])), key=lambda d: (-d['cnn'], d['chembl_id']))
for name, L in (('dock_only_top5', dock_only), ('multi_clean_pareto', multi[:10])):
    print('\n==', name, len(L))
    for d in L: print(d['chembl_id'], 'cnn %.3f aff %.2f pIC50 %.2f hERG %.2f AMES %.2f DILI %.2f logS %.2f rank %d pareto %d %s' % (d['cnn'], d['aff'], d['pic50'], d['hERG'], d['AMES'], d['DILI'], d['logS'], d['dock_rank'], d['pareto'], d['flags']))
print('\ndock-only top5 not in clean pareto:', [d['chembl_id'] for d in dock_only if d['chembl_id'] not in {m['chembl_id'] for m in multi}])
fields = list(data[0]); 
with open(A / 'scored_all.csv', 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(data)
sens = []
for cut in (0.30, 0.35, 0.40, 0.45, 0.50):
    cl = sorted(best_per_scaffold([d for d in pf if max(d['hERG'], d['AMES'], d['DILI']) <= cut and not d['logS_border']], lambda d: (-d['cnn'], d['chembl_id'])), key=lambda d: (-d['cnn'], d['chembl_id']))
    sens.append(dict(admet_cut=cut, clean_pareto_scaffolds=len(cl), top5=' '.join(d['chembl_id'] for d in cl[:5])))
with open(A / 'selection_sensitivity.csv', 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, fieldnames=list(sens[0])); w.writeheader(); w.writerows(sens)
print('\nADMET cut sensitivity'); [print(x) for x in sens]
json.dump(dict(scored=n, pareto=len(front), admet_cut=ADMET_CUT, pareto_clean_scaffolds=len(multi), final5=[d['chembl_id'] for d in multi[:5]], reserve=[d['chembl_id'] for d in multi[5:6]], dock_only_top5=[d['chembl_id'] for d in dock_only]), open(A / 'selection_summary.json', 'w'), indent=1)
