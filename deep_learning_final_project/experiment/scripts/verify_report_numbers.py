"""Check that the headline numbers used in the report match the committed result files. Exit code 1 on any mismatch. Run from the repository root."""
import json
import sys
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[1] / 'results'; A = R / 'full4970/analysis'
bad = []
def check(name, got, want):
    ok = got == want; print(('OK   ' if ok else 'FAIL ') + f'{name}: {got}' + ('' if ok else f' (expected {want})'))
    if not ok: bad.append(name)

res = pd.read_csv(R / 'full4970/results.csv'); sel = pd.read_csv(R / 'full4970/selection.csv')
check('docking targets (rows in results.csv)', len(res), 4970); check('selection.csv ids == results.csv ids', set(sel.chembl_id) == set(res.chembl_id) and res.chembl_id.is_unique, True)
vc = res.status.value_counts().to_dict(); check('status ok / prep_failed / dock_failed', (vc['ok'], vc['prep_failed'], vc['dock_failed']), (4658, 297, 15))
rec = pd.read_csv(R / 'full4970/dock_failed_recovered.csv'); check('recovered dock_failed rows', len(rec), 15)
A1 = R / 'full4970/analysis_v1_ruleA'; sc = pd.read_csv(A1 / 'scored_all.csv'); check('scored candidates', len(sc), 4673); check('scored ids are unique', sc.chembl_id.is_unique, True)
check('prep-failed ids not in scored set', set(res[res.status == 'prep_failed'].chembl_id).isdisjoint(sc.chembl_id), True)
s = json.load(open(A1 / 'selection_summary.json', encoding='utf-8'))
check('Pareto front size', s['pareto'], 34); check('ADMET cut (primary rule)', s['admet_cut'], 0.45); check('clean Pareto scaffolds', s['pareto_clean_scaffolds'], 13)
check('final 5', s['final5'], ['CHEMBL3463330', 'CHEMBL4990373', 'CHEMBL36631', 'CHEMBL4247833', 'CHEMBL4983542']); check('reserve', s['reserve'], ['CHEMBL1558522'])
check('dock-only top 5', s['dock_only_top5'], ['CHEMBL3500857', 'CHEMBL3463330', 'CHEMBL3492440', 'CHEMBL4990373', 'CHEMBL3974540'])
# ---- rule B (second selection: out-of-ESOL-range molecules are flagged, not removed) ----
s2 = json.load(open(A / 'selection_summary.json', encoding='utf-8')); sc2 = pd.read_csv(A / 'scored_all.csv')
check('[rule B] scored candidates (A 4,673 + B 193)', (len(sc2), sc2.rule.value_counts().to_dict()), (4866, {'A': 4673, 'B_extra': 193}))
check('[rule B] Pareto front size', s2['pareto'], 39); check('[rule B] clean Pareto scaffolds', s2['pareto_clean_scaffolds'], 16)
check('[rule B] final 5 unchanged', s2['final5'], s['final5']); check('[rule B] reserve unchanged', s2['reserve'], s['reserve'])
rb = json.load(open(R / 'screen/ruleB_extra/ruleB_extra_summary.json', encoding='utf-8'))
check('[rule B] extra molecules / activity / ADMET / joint / oral', (rb['extra_total'], rb['activity_pass'], rb['admet_pass'], rb['joint_pass'], rb['oral_priority']), (68697, 46481, 849, 499, 229))
rbd = pd.read_csv(R / 'ruleB_extra_dock/results.csv'); rvc = rbd.status.value_counts().to_dict()
check('[rule B] docking status ok / prep_failed / dock_failed', (rvc['ok'], rvc['prep_failed'], rvc['dock_failed']), (193, 35, 1))
ex = json.load(open(R / 'screen/excluded_full/excluded_full_summary.json', encoding='utf-8'))
check('[excluded pool] full run: total / solubility / activity / ADMET / joint / oral', (ex['excluded_total'], ex['solubility_pass'], ex['activity_pass'], ex['admet_pass'], ex['joint_pass'], ex['oral_priority']), (1192475, 368855, 77069, 51947, 6837, 4937))
ae = json.load(open(R / 'finalist_review/activity_ensemble.json', encoding='utf-8')); check('activity ensemble: seed 13 reproduces saved MAE / ensemble MAE / R2', (ae['per_seed_mae'][0], ae['ensemble_mae'], ae['ensemble_r2']), (0.672, 0.637, 0.541))
fin = pd.read_csv(R / 'finalist_review/summary.csv'); check('finalist_review/summary.csv ids (final 5 + 2 added post hoc + reserve)', list(fin.chembl_id), s['final5'] + ['CHEMBL3953432', 'CHEMBL5075094'] + s['reserve'])
joint = pd.read_csv(R / 'screen/pass4a_models/joint_predictions.csv', usecols=['pass_joint', 'HIA_Hou', 'Bioavailability_Ma', 'CYP3A4_Veith'])
jp = joint[joint.pass_joint.astype(str) == 'True']; check('activity AND ADMET pass', len(jp), 5740)
check('oral priority', int(((jp.HIA_Hou >= .5) & (jp.Bioavailability_Ma >= .5) & (jp.CYP3A4_Veith <= .5)).sum()), 4970)
e = json.load(open(R / 'enrichment_dpp4/enrichment_summary.json', encoding='utf-8'))
check('control actives / decoys docked', (e['n_active'], e['n_decoy']), (94, 485)); check('CNNscore AUC', e['CNNscore']['auc'], 0.557); check('affinity AUC', e['affinity (낮을수록 강함, 부호 반전)']['auc'], 0.568)
e2 = json.load(open(R / 'enrichment_dpp4_charge/enrichment_summary.json', encoding='utf-8'))
check('charge-matched control actives / decoys', (e2['n_active'], e2['n_decoy']), (94, 470)); check('charge-matched CNNscore AUC', e2['CNNscore']['auc'], 0.593); check('charge-matched affinity AUC', e2['affinity (낮을수록 강함, 부호 반전)']['auc'], 0.601)
gate = json.load(open(R / 'full4970/gate_gpu.json', encoding='utf-8')); check('reference-drug gate passed (RMSD < 2 A)', (gate['gate'], round(gate['rmsd'], 3)), (True, 1.526))
import pandas as _pd
check('neutral-state redock baseline RMSD (pilot gate.json)', round(json.load(open(R / 'pilot_ph74/gate.json', encoding='utf-8'))['baseline_rmsd'], 3), 1.483)
_h = _pd.read_csv(R / 'screen/pass4a_models/activity_holdout.csv'); _hh = _h[_h.observed >= 7]
check('activity gate recall on held-out actives (n, pass rate)', (len(_hh), round(float((_hh.pred >= 6).mean()), 3)), (371, 0.962))
# 선정 근거 문장의 수치: 다른 점수로 5개를 자르면 최종 5개와 몇 개가 같은가, 최종 6개의 구조 유사도
_a = _pd.read_csv(R / 'full4970/analysis/scored_all.csv'); _a = _a[_a.rule.eq('A')]
import numpy as _np
_X = _np.c_[_a.cnn.values, -_a.aff.values, _a.pic50.values]
_dom = _np.array([((_X >= _X[i]).all(1) & (_X > _X[i]).any(1)).any() for i in range(len(_a))])
_p = _a[~_dom].copy(); _p['mx'] = _p[['hERG', 'AMES', 'DILI']].max(axis=1)
_q = _p[(_p.mx <= 0.45) & (_p.logS_border == 0) & (_p.solubility_unverified == 0)]
_f5 = ['CHEMBL3463330', 'CHEMBL4990373', 'CHEMBL36631', 'CHEMBL4247833', 'CHEMBL4983542']
check('pareto / ADMET / pool sizes (rule A)', (len(_p), int((_p.mx <= 0.45).sum()), len(_q)), (34, 20, 13))
check('top5 overlap with final: affinity, pIC50', (len(set(_q.sort_values('aff').head(5).chembl_id) & set(_f5)), len(set(_q.sort_values('pic50', ascending=False).head(5).chembl_id) & set(_f5))), (2, 1))
try:
    import itertools
    from rdkit import Chem, DataStructs
    from rdkit.Chem import rdFingerprintGenerator
    _g = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    _s = _a.drop_duplicates('chembl_id').set_index('chembl_id')
    _s = pd.concat([_s, fin.reset_index().drop_duplicates('chembl_id').set_index('chembl_id')[['smiles']]]).loc[lambda d: ~d.index.duplicated()]
    _ids = _f5 + ['CHEMBL3953432', 'CHEMBL5075094', 'CHEMBL1558522']
    _fp = {i: _g.GetFingerprint(Chem.MolFromSmiles(_s.loc[i, 'smiles'])) for i in _ids}
    _mx = max(DataStructs.TanimotoSimilarity(_fp[x], _fp[y]) for x, y in itertools.combinations(_ids, 2))
    check('max pairwise Tanimoto among final 5 + 2 added + reserve (Morgan r2, 2048)', round(_mx, 2), 0.24)
except ImportError:
    print('SKIP  Tanimoto check (RDKit not installed in this Python)')
for f in ('screening_counts.png', 'docking_scatter.png', 'rule_ab_flow.png', 'selection_steps.png', 'rule_ab_passrate.png'): check(f'figure exists: report_figures/{f}', (R / 'report_figures' / f).exists(), True)
ex = json.load(open(R / 'excluded_oral_dock/selection_check.json', encoding='utf-8'))['rule_B']['after']
er = pd.read_csv(R / 'excluded_oral_dock/results.csv'); check('excluded pool: oral docked / ok / prep_failed / dock_failed', (len(er), *[int((er.status == k).sum()) for k in ('ok', 'prep_failed', 'dock_failed')]), (4937, 4426, 476, 35))
check('excluded pool: scored (ok + recovered 35), combined rule B pool / Pareto', (4426 + len(pd.read_csv(R / 'excluded_oral_dock/dock_failed_recovered.csv')), ex['scored'], ex['pareto']), (4461, 9327, 48))
check('excluded pool: combined top 5 gains the 2 added, from_excluded', (sorted(ex['from_excluded']), sorted(set(ex['final5']) - set(s['final5']))), (['CHEMBL3953432', 'CHEMBL5075094'],) * 2)
check('figure exists: finalist_review/structures.png', (R / 'finalist_review/structures.png').exists(), True)
print('\nALL OK' if not bad else f'\nMISMATCH: {bad}'); sys.exit(1 if bad else 0)
