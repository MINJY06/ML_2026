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
sc = pd.read_csv(A / 'scored_all.csv'); check('scored candidates', len(sc), 4673); check('scored ids are unique', sc.chembl_id.is_unique, True)
check('prep-failed ids not in scored set', set(res[res.status == 'prep_failed'].chembl_id).isdisjoint(sc.chembl_id), True)
s = json.load(open(A / 'selection_summary.json', encoding='utf-8'))
check('Pareto front size', s['pareto'], 34); check('ADMET cut (primary rule)', s['admet_cut'], 0.45); check('clean Pareto scaffolds', s['pareto_clean_scaffolds'], 13)
check('final 5', s['final5'], ['CHEMBL3463330', 'CHEMBL4990373', 'CHEMBL36631', 'CHEMBL4247833', 'CHEMBL4983542']); check('reserve', s['reserve'], ['CHEMBL1558522'])
check('dock-only top 5', s['dock_only_top5'], ['CHEMBL3500857', 'CHEMBL3463330', 'CHEMBL3492440', 'CHEMBL4990373', 'CHEMBL3974540'])
fin = pd.read_csv(R / 'finalist_review/summary.csv'); check('finalist_review/summary.csv ids', list(fin.chembl_id), s['final5'] + s['reserve'])
joint = pd.read_csv(R / 'screen/pass4a_models/joint_predictions.csv', usecols=['pass_joint', 'HIA_Hou', 'Bioavailability_Ma', 'CYP3A4_Veith'])
jp = joint[joint.pass_joint.astype(str) == 'True']; check('activity AND ADMET pass', len(jp), 5740)
check('oral priority', int(((jp.HIA_Hou >= .5) & (jp.Bioavailability_Ma >= .5) & (jp.CYP3A4_Veith <= .5)).sum()), 4970)
e = json.load(open(R / 'enrichment_dpp4/enrichment_summary.json', encoding='utf-8'))
check('control actives / decoys docked', (e['n_active'], e['n_decoy']), (94, 485)); check('CNNscore AUC', e['CNNscore']['auc'], 0.557); check('affinity AUC', e['affinity (낮을수록 강함, 부호 반전)']['auc'], 0.568)
e2 = json.load(open(R / 'enrichment_dpp4_charge/enrichment_summary.json', encoding='utf-8'))
check('charge-matched control actives / decoys', (e2['n_active'], e2['n_decoy']), (94, 470)); check('charge-matched CNNscore AUC', e2['CNNscore']['auc'], 0.593); check('charge-matched affinity AUC', e2['affinity (낮을수록 강함, 부호 반전)']['auc'], 0.601)
gate = json.load(open(R / 'full4970/gate_gpu.json', encoding='utf-8')); check('reference-drug gate passed (RMSD < 2 A)', (gate['gate'], round(gate['rmsd'], 3)), (True, 1.526))
for f in ('screening_counts.png', 'docking_scatter.png'): check(f'figure exists: report_figures/{f}', (R / 'report_figures' / f).exists(), True)
check('figure exists: finalist_review/structures.png', (R / 'finalist_review/structures.png').exists(), True)
print('\nALL OK' if not bad else f'\nMISMATCH: {bad}'); sys.exit(1 if bad else 0)
