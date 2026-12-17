"""Regenerate the report figures from result files (run from any directory). Numbers are asserted against the files."""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, roc_auc_score
from rdkit import Chem, RDLogger
from rdkit.Chem import Draw
from rdkit.Chem.Scaffolds import MurckoScaffold
RDLogger.DisableLog('rdApp.*')
R = Path(__file__).resolve().parents[1] / 'results'; A = R / 'full4970/analysis_v1_ruleA'; F = R / 'report_figures'; F.mkdir(exist_ok=True)
sel = json.load(open(A / 'selection_summary.json')); fin = pd.read_csv(R / 'finalist_review/summary.csv').set_index('chembl_id')
sc = pd.read_csv(A / 'scored_all.csv'); res = pd.read_csv(R / 'full4970/results.csv'); enr = pd.read_csv(R / 'enrichment_dpp4/enrichment_diagnostics.csv')
ids = sel['final5']; reserve = sel['reserve']
# molecules that entered the combined top 5 after the excluded-pool docking (excluded_review/, same selection rule); shown next to the 5 and the reserve
X = R / 'excluded_review/analysis'; extra = json.load(open(X / 'selection_summary.json'))['final5']
scx = pd.concat([sc, pd.read_csv(X / 'scored_all.csv').query('chembl_id in @extra')]).set_index('chembl_id')
plt.rcParams['font.family'] = 'DejaVu Sans'

# ---- Figure 1: screening flow (activity, ADMET and oral rules are evaluated on the same 279,407 solubility-pass set) ----
cnt = pd.read_csv(R / 'screen/counts.csv', encoding='utf-8-sig'); n_sol = json.load(open(R / 'screen/stage4a_summary.json'))['n_pass']
j = pd.read_csv(R / 'screen/pass4a_models/joint_predictions.csv', usecols=['pass_joint', 'HIA_Hou', 'Bioavailability_Ma', 'CYP3A4_Veith'])
joint = j[j.pass_joint.astype(str) == 'True']
oral = joint[(joint.HIA_Hou >= .5) & (joint.Bioavailability_Ma >= .5) & (joint.CYP3A4_Veith <= .5)]
n_scored = len(sc)
stages = [('ChEMBL 37 records', 2897819), ('Unique parent structures', int(cnt.n.iloc[0])),
          ('Property filters (ring, Ro5, MW, size, PAINS)', int(cnt.n.iloc[6])), ('Scaffold representatives (<=2 per scaffold)', int(cnt.n.iloc[7])),
          ('Solubility pass (pred. logS >= -4)', int(n_sol)), ('Activity AND ADMET pass', len(joint)), ('Oral priority (HIA, F, CYP3A4)', len(oral)),
          ('Docked: poses scored', n_scored), ('Pareto front (CNN, affinity, pIC50)', sel['pareto']),
          ('ADMET/logS clean, 1 per scaffold', sel['pareto_clean_scaffolds']), ('Final candidates (top 5 by CNN)', len(ids))]
assert [v for _, v in stages][-6:] == [5740, 4970, 4673, 34, 13, 5], stages
assert len(res) == 4970
labels, vals = zip(*stages)
w = np.log10(np.array(vals, float)) / np.log10(max(vals))  # funnel half-width ~ log10(count): the counts span 7 orders of magnitude
colors = ['#287f79'] * 7 + ['#096b55', '#ae5a16', '#ae5a16', '#8c2d19']
fig, ax = plt.subplots(figsize=(8.2, 5.6)); n = len(vals); H = 0.86
for i in range(n):
    top, bot = w[i], (w[i + 1] if i + 1 < n else w[i] * 0.8)
    ax.fill([-top, top, bot, -bot], [-i, -i, -i - H, -i - H], color=colors[i], alpha=.92, lw=0)
    ax.text(0, -i - H / 2, f'{vals[i]:,}', ha='center', va='center', color='white', fontsize=9, fontweight='bold')
    ax.text(-1.04, -i - H / 2, labels[i], ha='right', va='center', fontsize=8.5)
ax.set_xlim(-1.04, 1.04); ax.set_ylim(-n, 0.1); ax.axis('off')
ax.set_title('DPP-4 screening funnel (width = log10 of count)', fontsize=9)
fig.subplots_adjust(left=0.42, right=0.99, top=0.93, bottom=0.02)
fig.savefig(F / 'screening_counts.png', dpi=200); plt.close(fig)

# ---- Figure 2: (a) all scored candidates; (b) ROC of actives vs matched decoys (docking control) ----
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw=dict(width_ratios=[1.25, 1]))
a.scatter(sc.aff, sc.cnn, s=5, c='#b9c4c8', label=f'scored candidates (n={len(sc):,})', rasterized=True)
p = sc[sc.pareto == 1]; a.scatter(p.aff, p.cnn, s=26, c='#ae5a16', label=f'Pareto front (n={len(p)})')
OFF = [(10, 8), (8, 18), (10, -14), (-46, -14), (26, -26), (-34, 22), (-62, 8), (-42, -36)]
for (k, mk), off in zip([(k, 'D') for k in ids] + [(k, '^') for k in extra] + [(k, 's') for k in reserve], OFF):
    r = scx.loc[k]; a.scatter(r.aff, r.cnn, s=60, c={'D': '#096b55', '^': '#ae5a16', 's': 'white'}[mk], edgecolor='k', marker=mk, zorder=5)
    a.annotate(k.replace('CHEMBL', ''), (r.aff, r.cnn), xytext=off, textcoords='offset points', fontsize=7, arrowprops=dict(arrowstyle='-', lw=.4))
a.set(xlabel='GNINA affinity (kcal/mol; lower = stronger predicted)', ylabel='GNINA CNN pose score (higher = more plausible pose)', ylim=(.2, 1.1))
a.invert_xaxis(); a.legend(fontsize=7, loc='lower left'); a.set_title('(a) Candidates: diamonds = final 5, triangles = 2 added after\nexcluded-pool docking (not in the 4,673), square = reserve', fontsize=8.5)
enr2 = pd.read_csv(R / 'enrichment_dpp4_charge/results.csv'); enr2 = enr2[enr2.status == 'ok']
y1, y2 = enr.label.values, enr2.label.values
S = [('CNNscore, control 1', y1, enr.cnnscore.values, '#096b55', '--', 1.1), ('affinity, control 1', y1, -enr.affinity.values, '#ae5a16', '--', 1.1),
     ('CNNscore, charge-matched', y2, enr2.cnnscore.values, '#096b55', '-', 1.8), ('affinity, charge-matched', y2, -enr2.affinity.values, '#ae5a16', '-', 1.8)]
for n, yy, s, c, ls, lw in S:
    fpr, tpr, _ = roc_curve(yy, s); b.plot(fpr, tpr, c=c, ls=ls, lw=lw, label=f'{n}  AUC {roc_auc_score(yy, s):.3f}')
b.plot([0, 1], [0, 1], 'k:', lw=.8, label='chance AUC 0.500'); b.set(xlabel='False positive rate', ylabel='True positive rate'); b.legend(fontsize=6.5, loc='lower right')
b.set_title(f'(b) Control: {int(y2.sum())} actives vs decoys\ndashed: {int((1 - y1).sum())} decoys, solid: {int((1 - y2).sum())} charge-matched decoys', fontsize=8.5)
fig.tight_layout(); fig.savefig(F / 'docking_scatter.png', dpi=200); plt.close(fig)

# ---- Figure 3: final 5 + 2 added after the excluded-pool docking + reserve ----
order = ids + extra + reserve; mols = [Chem.MolFromSmiles(fin.loc[k, 'smiles']) for k in order]
# highlight each molecule's Murcko scaffold (computed from its SMILES; summary.csv `scaffold` is only a hash id); labels S1..S8 follow this order and are reused in the final-candidate table
hl = []
for m, k in zip(mols, order):
    q = MurckoScaffold.GetScaffoldForMol(m); match = m.GetSubstructMatch(q)
    assert match, f'scaffold not found in {k}'; hl.append(list(match))
leg = [f"S{i + 1}  {k} [{fin.loc[k, 'role']}]\nCNN {scx.loc[k, 'cnn']:.3f}  aff {scx.loc[k, 'aff']:.2f}  pIC50 {scx.loc[k, 'pic50']:.2f}" for i, k in enumerate(order)]
Draw.MolsToGridImage(mols, molsPerRow=3, subImgSize=(430, 330), legends=leg, highlightAtomLists=hl).save(str(R / 'finalist_review/structures.png'))

# ---- Figure 4: rule A vs rule B at the solubility filter (Korean text; needs a Korean font such as Malgun Gothic) ----
from matplotlib.patches import FancyBboxPatch, Rectangle, Ellipse, FancyArrowPatch
plt.rcParams['font.family'] = ['Malgun Gothic', 'NanumGothic', 'AppleGothic', 'DejaVu Sans']; plt.rcParams['axes.unicode_minus'] = False
INK, MUTE, LINE = '#22313f', '#6b7a88', '#b9c4cf'
OK_FC, OK_EC = '#dff1ea', '#2a8071'
NO_FC, NO_EC = '#f8e3dc', '#b8553a'
HIL = '#fff4d6'
NAVY = '#2c4a6b'

fig = plt.figure(figsize=(10.6, 4.9), facecolor='white')
a = fig.add_axes([0, 0, 1, 1]); a.set_xlim(0, 16); a.set_ylim(0, 10.5); a.axis('off')


def chip(x, y, w, h, text, fc, ec, fs=11.5, sub=None):
    a.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=f'round,pad=0,rounding_size={h / 2.4}', fc=fc, ec=ec, lw=1.7, zorder=3))
    if sub:
        a.text(x, y + 0.2, text, ha='center', va='center', fontsize=fs, color=ec, fontweight='bold', zorder=4)
        a.text(x, y - 0.33, sub, ha='center', va='center', fontsize=8.6, color=ec, zorder=4)
    else:
        a.text(x, y, text, ha='center', va='center', fontsize=fs, color=ec, fontweight='bold', zorder=4)


a.text(0.3, 10.0, '용해도 필터에서 규칙 A와 규칙 B가 갈라지는 곳', fontsize=12.5, fontweight='bold', color=INK, ha='left', va='center')

# column headers
XA, XB = 11.6, 14.55
for x, t in ((XA, '규칙 A'), (XB, '규칙 B')):
    a.add_patch(FancyBboxPatch((x - 1.3, 8.15), 2.6, 0.85, boxstyle='round,pad=0,rounding_size=0.3', fc=NAVY, ec=NAVY, zorder=3))
    a.text(x, 8.575, t, ha='center', va='center', fontsize=12, color='white', fontweight='bold', zorder=4)
a.text(1.6, 8.575, '후보 분자', ha='center', va='center', fontsize=11, color='white', fontweight='bold', zorder=4,
       bbox=dict(boxstyle='round,pad=0.55,rounding_size=0.8', fc=INK, ec=INK))

rows = [6.35, 4.2, 2.05]
H = 1.85
cases = ['예측 logS가 -4 이상', '예측 logS가 -4 미만이고\n용해도 모델의 학습 범위 안', '예측 logS가 -4 미만이고\n용해도 모델의 학습 범위 밖']
for k, (y, txt) in enumerate(zip(rows, cases)):
    fc = HIL if k == 2 else ('#f6f8fa' if k % 2 == 0 else 'white')
    a.add_patch(Rectangle((0.15, y - H / 2), 15.7, H, fc=fc, ec='none', zorder=0))
    a.add_patch(FancyBboxPatch((2.7, y - 0.62), 6.4, 1.24, boxstyle='round,pad=0,rounding_size=0.3', fc='white', ec=NAVY, lw=1.5, zorder=3))
    a.text(5.9, y, txt, ha='center', va='center', fontsize=10.6, color=INK, fontweight='bold', linespacing=1.45, zorder=4)

# backbone with numbered nodes
a.plot([1.6, 1.6], [8.1, rows[2] + 0.35], color=LINE, lw=2.2, zorder=1)
for k, y in enumerate(rows):
    a.add_patch(Ellipse((1.6, y), 2 * 0.296, 2 * 0.42, fc=NAVY, ec='white', lw=2, zorder=4))
    a.text(1.6, y, str(k + 1), ha='center', va='center', color='white', fontsize=11, fontweight='bold', zorder=5)
    a.add_patch(FancyArrowPatch((2.05, y), (2.65, y), arrowstyle='-|>', mutation_scale=12, lw=1.5, color=MUTE, zorder=2))
a.text(1.85, (rows[0] + rows[1]) / 2, '아니오', ha='left', va='center', fontsize=9.5, color=MUTE, fontweight='bold')
a.text(1.85, (rows[1] + rows[2]) / 2, '밖', ha='left', va='center', fontsize=9.5, color=MUTE, fontweight='bold')

# results
for x in (XA, XB):
    chip(x, rows[0], 2.6, 1.05, '통과', OK_FC, OK_EC)
    chip(x, rows[1], 2.6, 1.05, '탈락', NO_FC, NO_EC)
chip(XA, rows[2], 2.6, 1.05, '탈락', NO_FC, NO_EC)
chip(XB, rows[2], 2.6, 1.25, '통과', OK_FC, OK_EC, sub='‘용해도 미검증’ 표시')
for x in (XA, XB):
    a.add_patch(FancyArrowPatch((8.4, rows[0]), (x - 1.5, rows[0]), arrowstyle='-', lw=0, color='none'))

a.text(0.3, 0.5, '최종 선정에서도 학습 범위 밖 분자는 규칙 A는 제외하고 규칙 B는 ‘용해도 미검증’ 표시만 붙인다. 나머지 기준은 같다.',
       fontsize=9.3, color=MUTE, ha='left', va='center')

fig.savefig(F / 'rule_ab_flow.png', dpi=200, bbox_inches='tight', facecolor='white'); plt.close(fig)

# ---- Figure 5: how the 4,673 scored candidates become the final 5 (rule A, v1 numbers computed from scored_all.csv) ----
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
_p = sc[sc.pareto == 1]; _a = _p[_p[['hERG', 'AMES', 'DILI']].max(axis=1) <= 0.45]; _b = _a[_a.logS_border == 0]
assert (len(sc), len(_p), len(_a), len(_b), _b.scaffold.nunique(), len(ids)) == (4673, 34, 20, 13, 13, 5), (len(sc), len(_p), len(_a), len(_b))
INK, MUTE = '#22313f', '#6b7a88'
NAVY, TEAL, ORG, RED = '#2c4a6b', '#2a8071', '#c17a1f', '#b8553a'


steps = [
    (f'{len(sc):,}', '도킹 점수가\n있는 후보', '도킹 4,970개 중\n점수가 나온 것', NAVY, None),
    (str(len(_p)), 'Pareto 전선', '세 점수(CNNscore, affinity,\n예측 pIC50)가 모두 더 좋은\n다른 후보가 없는 것', NAVY, None),
    (str(len(_a)), 'ADMET 통과', 'hERG, AMES, DILI의\n최댓값이 0.45 이하', ORG, '분석자가 정한 값'),
    (str(len(_b)), '용해도 경계 제외', '예측 logS가 -4 기준\n±0.70(모델 오차) 안인\n후보 제외', ORG, '분석자가 정한 기준'),
    (str(len(ids)), '최종 후보', 'CNNscore 상위 5개\n(예비 1개는 6번째)', TEAL, '후속 검토 분량'),
]
fig = plt.figure(figsize=(11.2, 3.9), facecolor='white')
a = fig.add_axes([0, 0, 1, 1]); a.set_xlim(0, 29); a.set_ylim(0, 9.8); a.axis('off')
a.text(0.2, 9.35, '도킹 점수가 있는 후보에서 최종 후보 5개까지', fontsize=12.5, fontweight='bold', color=INK, ha='left', va='center')
W, GAP = 4.7, 1.12
x0 = 0.3
drops = {1: '-4,639', 2: '−14', 3: '−7', 4: '−8'}
for i, (n, title, rule, col, tag) in enumerate(steps):
    x = x0 + i * (W + GAP)
    a.add_patch(FancyBboxPatch((x, 3.9), W, 3.6, boxstyle='round,pad=0,rounding_size=0.45', fc='white', ec=col, lw=2.0, zorder=2))
    a.add_patch(FancyBboxPatch((x, 5.95), W, 1.55, boxstyle='round,pad=0,rounding_size=0.45', fc=col, ec=col, lw=2.0, zorder=3))
    a.add_patch(plt.Rectangle((x + 0.03, 5.95), W - 0.06, 0.5, fc=col, ec='none', zorder=3))
    a.text(x + W / 2, 6.72, n, ha='center', va='center', fontsize=21, color='white', fontweight='bold', zorder=4)
    a.text(x + W / 2, 5.1, title, ha='center', va='center', fontsize=10.8, color=INK, fontweight='bold', zorder=4)
    a.text(x + W / 2, 2.35, rule, ha='center', va='center', fontsize=8.9, color=INK, linespacing=1.4, zorder=4)
    if tag:
        a.add_patch(FancyBboxPatch((x + 0.35, 0.35), W - 0.7, 0.8, boxstyle='round,pad=0,rounding_size=0.3', fc='#fdf3df' if col == ORG else '#e1f2ec', ec='none', zorder=3))
        a.text(x + W / 2, 0.75, tag, ha='center', va='center', fontsize=9, color=col, fontweight='bold', zorder=4)
    if i:
        a.add_patch(FancyArrowPatch((x - GAP + 0.05, 5.7), (x - 0.05, 5.7), arrowstyle='-|>', mutation_scale=14, lw=1.8, color=MUTE, zorder=5))
fig.savefig(F / 'selection_steps.png', dpi=200, bbox_inches='tight', facecolor='white'); plt.close(fig)

# ---- Figure 6: pass rate of known DPP-4 actives through rule A's solubility filter, by solubility-model training range ----
_chk = pd.read_csv(R / 'screen/solubility_filter_check.csv'); _act = _chk[_chk.group == 'chembl_active']
_g = _act.groupby('out_of_esol_range').pass_logS.agg(['size', 'mean'])
assert (len(_act), int(_g.loc[0, 'size']), int(_g.loc[1, 'size'])) == (2244, 1610, 634)
_vals = [100 * _g.loc[0, 'mean'], 100 * _g.loc[1, 'mean']]; _ns = [int(_g.loc[0, 'size']), int(_g.loc[1, 'size'])]
assert [round(v, 1) for v in _vals] == [56.8, 8.7]
OK_EC, NO_EC = '#2a8071', '#b8553a'
fig = plt.figure(figsize=(5.6, 4.6), facecolor='white'); b = fig.add_axes([0.2, 0.2, 0.75, 0.6])
bars = b.bar(['학습 범위 안', '학습 범위 밖'], _vals, color=[OK_EC, NO_EC], width=0.5)
for r_, v, n in zip(bars, _vals, _ns):
    b.text(r_.get_x() + r_.get_width() / 2, v + 2.0, f'{v:.1f}%', ha='center', fontsize=12.5, fontweight='bold', color=INK)
    b.text(r_.get_x() + r_.get_width() / 2, -9.5, f'n = {n:,}', ha='center', fontsize=9, color=MUTE)
b.set_ylim(0, 70); b.set_yticks([0, 20, 40, 60]); b.set_ylabel('규칙 A 용해도 필터 통과율 (%)', fontsize=9.5, color=INK); b.set_xlim(-0.6, 1.6)
fig.text(0.02, 0.955, f'왜 고쳤나: 알려진 DPP-4 활성 {len(_act):,}개의 통과율', fontsize=12, fontweight='bold', color=INK, ha='left', va='center')
fig.text(0.02, 0.885, '도킹 결과와 무관한 점검이다. 범위 밖 활성이 많이 탈락했다.', fontsize=9.5, color=MUTE, ha='left', va='center')
for s_ in ('top', 'right', 'left'): b.spines[s_].set_visible(False)
b.spines['bottom'].set_color(MUTE); b.yaxis.grid(True, color='#e3e8ed', lw=1); b.set_axisbelow(True)
b.tick_params(axis='y', length=0, labelsize=9, colors=MUTE); b.tick_params(axis='x', length=0, labelsize=10.5, colors=INK)
fig.savefig(F / 'rule_ab_passrate.png', dpi=200, bbox_inches='tight', facecolor='white'); plt.close(fig)

# ---- Figure 6: where the known actives fall around the -4 solubility cut (positive control, independent of docking) ----
_chk = pd.read_csv(R / 'screen/solubility_filter_check.csv')
_act6 = _chk[_chk.group == 'chembl_active']
_v = _act6.pred_logS.values
_keep, _drop = _v[_v >= -4], _v[_v < -4]
_mae = json.load(open(R / 'screen/stage4a_summary.json'))['heldout_mae']
_band = ((_v >= -4 - _mae) & (_v <= -4 + _mae)).sum()
assert len(_act6) == 2244 and len(_keep) == 969, (len(_act6), len(_keep))
_bins = np.arange(np.floor(_v.min() * 2) / 2, 0.5, 0.5)
fig = plt.figure(figsize=(8.0, 3.4), facecolor='white'); a = fig.add_axes([0.08, 0.22, 0.90, 0.60])
a.axvspan(-4 - _mae, -4 + _mae, color='#edeae3', zorder=0)
a.hist(_drop, bins=_bins, color='#9aa3ab', zorder=2,
       label=f'제외 · 예측 logS < −4: {len(_drop):,}개 ({len(_drop) / len(_v) * 100:.1f}%)')
a.hist(_keep, bins=_bins, color='#1f6fd0', zorder=2,
       label=f'유지 · 예측 logS ≥ −4: {len(_keep):,}개 ({len(_keep) / len(_v) * 100:.1f}%)')
a.plot([], [], ' ', label=f'기준에서 ±{_mae:.2f}(평균 오차) 이내: {_band:,}개')
a.axvline(-4, color=INK, lw=1.8, zorder=3)
_top = a.get_ylim()[1]
a.set_ylim(0, _top * 1.30)
a.text(-3.85, _top * 1.20, '기준 −4', fontsize=11, fontweight='bold', color=INK, ha='left', va='center')
a.text(-4.15, _top * 1.04, '← 제외', fontsize=10, color=INK, ha='right', va='center')
a.text(-3.85, _top * 1.04, '유지 →', fontsize=10, color=INK, ha='left', va='center')
_lo = -9.2
a.set_xlim(_lo, 0.5)
_off = (_v < _lo).sum()
if _off:
    a.text(_lo + 0.1, _top * 0.08, f'← 축 밖 {_off}개(최소 {_v.min():.2f})', fontsize=8.5, color=MUTE, ha='left', va='center')
a.set_xlabel('예측 logS (log10 mol/L) · 오른쪽일수록 잘 녹음', fontsize=10, color=INK)
fig.text(0.02, 0.95, '활성 수(개)', fontsize=10, color=INK, ha='left', va='center')
a.legend(fontsize=9, loc='upper left', frameon=False, handlelength=1.1, borderpad=0.1, labelspacing=0.35)
for s_ in ('top', 'right', 'left'): a.spines[s_].set_visible(False)
a.spines['bottom'].set_color(MUTE); a.yaxis.grid(True, color='#e3e8ed', lw=1); a.set_axisbelow(True)
a.tick_params(axis='y', length=0, labelsize=9, colors=MUTE); a.tick_params(axis='x', length=0, labelsize=9.5, colors=INK)
fig.savefig(F / 'solubility_logS_hist.png', dpi=200, bbox_inches='tight', facecolor='white'); plt.close(fig)

# ---- Appendix table data: the 13-scaffold equal-footing pool (rule A) plus the 2 added after the excluded-pool docking ----
_pool = sc[(sc.pareto == 1) & sc['flags'].fillna('').eq('')].copy()
_pool = _pool.sort_values(['cnn', 'chembl_id'], ascending=[False, True]).drop_duplicates('scaffold')
assert len(_pool) == sel['pareto_clean_scaffolds'] == 13, len(_pool)
assert list(_pool.chembl_id[:6]) == ids + reserve, list(_pool.chembl_id[:6])
_pool['구분'] = ['최종 후보'] * 5 + ['예비'] + ['동등 후보 풀'] * (len(_pool) - 6)
_add = pd.read_csv(X / 'scored_all.csv').query('chembl_id in @extra').copy()
_add['구분'] = '사후 추가'
# pIC50 is left out on purpose: the report's table 5 shows the 10-seed ensemble value, not this single-model one
_app = pd.concat([_pool, _add])[['chembl_id', '구분', 'logS', 'cnn', 'aff']]
_app.columns = ['chembl_id', 'role', 'pred_logS', 'cnnscore', 'affinity_kcal_mol']
_app.insert(0, 'no', range(1, len(_app) + 1))
_app.to_csv(R / 'finalist_review/appendix_scores.csv', index=False)
print('appendix rows:', len(_app))


print('figures written:', sorted(x.name for x in F.glob('*.png')), 'structures.png')
