"""Diagnose why docking scores did not separate DPP-4 actives from matched decoys (exploratory; not used to change selection rules)."""
import csv, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from sklearn.metrics import roc_auc_score
from rdkit import Chem, RDLogger
RDLogger.DisableLog('rdApp.*')
R = Path('experiment/results'); D = R / 'enrichment_dpp4'; A = R / 'full4970/analysis'
res = pd.read_csv(D / 'results.csv'); sel = pd.read_csv(D / 'selection.csv')[['chembl_id', 'pIC50']]
df = res.merge(sel, on='chembl_id', how='left'); df = df[df.status == 'ok'].reset_index(drop=True)
df['negaff'] = -df.affinity
rec = Chem.MolFromPDBBlock(open(D / 'receptor.pdb').read(), removeHs=True, sanitize=False)
rpos = rec.GetConformer().GetPositions(); rres = [(a.GetPDBResidueInfo().GetResidueName(), a.GetPDBResidueInfo().GetResidueNumber()) for a in rec.GetAtoms()]
tree = cKDTree(rpos)
def heavy_xyz(m): return np.array([m.GetConformer().GetPositions()[a.GetIdx()] for a in m.GetAtoms() if a.GetAtomicNum() > 1])
def contact_set(xyz, cut=4.0): return {rres[j] for l in tree.query_ball_point(xyz, cut) for j in l}
native = Chem.MolFromMolBlock(open(D / 'native.sdf').read().split('$$$$')[0], removeHs=True, sanitize=False)
nx = heavy_xyz(native); nres = contact_set(nx); ncent = nx.mean(0)
def best_pose(k):
    ms = [m for m in Chem.ForwardSDMolSupplier(open(D / (k + '_poses.sdf'), 'rb'), removeHs=False, sanitize=False) if m]
    return max(ms, key=lambda m: float(m.GetProp('CNNscore')))
jac, cd = [], []
for k in df.chembl_id:
    x = heavy_xyz(best_pose(k)); s = contact_set(x); jac.append(len(s & nres) / len(s | nres)); cd.append(np.linalg.norm(x.mean(0) - ncent))
df['jaccard'] = jac; df['cent_dist'] = cd
df.to_csv(D / 'enrichment_diagnostics.csv', index=False)
y = df.label.values; out = {}
def auc(m, col):
    yy = df.label[m]; 
    return round(roc_auc_score(yy, df[col][m]), 3) if yy.nunique() == 2 else None
print('--- 포켓 위치/접촉 (활성 vs decoy 평균) ---')
for c in ('cent_dist', 'jaccard'): print(c, '활성 %.2f | decoy %.2f' % (df[df.label == 1][c].mean(), df[df.label == 0][c].mean()))
print('활성 중 reference 접촉 잔기 Jaccard>=0.4: %.0f%% | decoy %.0f%%' % (100 * (df[df.label == 1].jaccard >= .4).mean(), 100 * (df[df.label == 0].jaccard >= .4).mean()))
print('AUC (jaccard, 탐색용): %.3f' % roc_auc_score(y, df.jaccard))
print('--- 활성 pIC50 구간별 AUC (해당 구간 활성 vs 전체 decoy) ---')
act = df.label == 1; dec = df.label == 0
for lo, hi in ((7, 8), (8, 9), (9, 20)):
    m = dec | (act & (df.pIC50 >= lo) & (df.pIC50 < hi)); n = int((act & (df.pIC50 >= lo) & (df.pIC50 < hi)).sum())
    print('pIC50 %s~%s (활성 %d): CNN AUC %s | -aff AUC %s' % (lo, hi if hi < 20 else '', n, auc(m, 'cnnscore'), auc(m, 'negaff')))
print('--- 전하별 (양전하 아민 +1 이상 vs 중성) ---')
for name, cond in (('양전하(charge>=1)', df.charge >= 1), ('중성/음전하', df.charge < 1)):
    m = cond; print('%s: 활성 %d, decoy %d | CNN AUC %s | -aff AUC %s' % (name, int((m & act).sum()), int((m & dec).sum()), auc(m, 'cnnscore'), auc(m, 'negaff')))
print('--- 활성 점수 분포 vs decoy (중앙값) ---')
for c in ('cnnscore', 'affinity'): print(c, '활성 %.3f | decoy %.3f' % (df[act][c].median(), df[dec][c].median()))
print('--- 최종 후보 5개 위치: 활성+decoy 579개 중 CNN 상위 백분율 / 활성 분포 대비 ---')
fin = pd.read_csv(A / 'scored_all.csv').set_index('chembl_id').loc[['CHEMBL3463330','CHEMBL4990373','CHEMBL4247833','CHEMBL4983542','CHEMBL1558522']]
for k, r in fin.iterrows():
    print(k, 'CNN %.3f: 활성의 %.0f%%, decoy의 %.0f%%보다 높음 | aff %.2f: 활성의 %.0f%%, decoy의 %.0f%%보다 강함' % (r.cnn, 100 * (df[act].cnnscore < r.cnn).mean(), 100 * (df[dec].cnnscore < r.cnn).mean(), r.aff, 100 * (df[act].affinity > r.aff).mean(), 100 * (df[dec].affinity > r.aff).mean()))
