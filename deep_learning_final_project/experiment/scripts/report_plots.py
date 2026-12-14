"""Regenerate the three report figures from result files (run from any directory). Numbers are asserted against the files."""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, roc_auc_score
from rdkit import Chem, RDLogger
from rdkit.Chem import Draw
RDLogger.DisableLog('rdApp.*')
R = Path(__file__).resolve().parents[1] / 'results'; A = R / 'full4970/analysis'; F = R / 'report_figures'; F.mkdir(exist_ok=True)
sel = json.load(open(A / 'selection_summary.json')); fin = pd.read_csv(R / 'finalist_review/summary.csv').set_index('chembl_id')
sc = pd.read_csv(A / 'scored_all.csv'); res = pd.read_csv(R / 'full4970/results.csv'); enr = pd.read_csv(R / 'enrichment_dpp4/enrichment_diagnostics.csv')
ids = sel['final5']; reserve = sel['reserve']; scx = sc.set_index('chembl_id')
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
fig, ax = plt.subplots(figsize=(8, 5.2)); labels, vals = zip(*stages)
ax.barh(labels, vals, color=['#287f79'] * 7 + ['#096b55', '#ae5a16', '#ae5a16', '#8c2d19']); ax.invert_yaxis(); ax.set_xscale('log'); ax.set_xlim(1, 3e7)
ax.set_xlabel('Compound count (log scale)'); ax.set_title('DPP-4 screening flow (4,970 docked; 297 prep failures have no score)', fontsize=9)
for i, v in enumerate(vals): ax.text(v * 1.15, i, f'{v:,}', va='center', fontsize=8)
fig.tight_layout(); fig.savefig(F / 'screening_counts.png', dpi=200); plt.close(fig)

# ---- Figure 2: (a) all scored candidates; (b) ROC of actives vs matched decoys (docking control) ----
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw=dict(width_ratios=[1.25, 1]))
a.scatter(sc.aff, sc.cnn, s=5, c='#b9c4c8', label=f'scored candidates (n={len(sc):,})', rasterized=True)
p = sc[sc.pareto == 1]; a.scatter(p.aff, p.cnn, s=26, c='#ae5a16', label=f'Pareto front (n={len(p)})')
OFF = [(6, 6), (-6, 12), (8, -14), (-40, -16), (6, 12), (-44, -30)]
for (k, mk), off in zip([(k, 'D') for k in ids] + [(k, 's') for k in reserve], OFF):
    r = scx.loc[k]; a.scatter(r.aff, r.cnn, s=60, c='#096b55' if mk == 'D' else 'white', edgecolor='k', marker=mk, zorder=5)
    a.annotate(k.replace('CHEMBL', ''), (r.aff, r.cnn), xytext=off, textcoords='offset points', fontsize=7, arrowprops=dict(arrowstyle='-', lw=.4))
a.set(xlabel='GNINA affinity (kcal/mol; lower = stronger predicted)', ylabel='GNINA CNN pose score (higher = more plausible pose)', ylim=(.2, 1.0))
a.invert_xaxis(); a.legend(fontsize=7, loc='lower left'); a.set_title('(a) Candidates: diamonds = final 5, square = reserve', fontsize=9)
y = enr.label.values
S = {'CNNscore': enr.cnnscore.values, 'affinity (sign flipped)': -enr.affinity.values, 'random score': np.random.default_rng(13).random(len(y))}
for (n, s), c in zip(S.items(), ['#096b55', '#ae5a16', '#888888']):
    fpr, tpr, _ = roc_curve(y, s); b.plot(fpr, tpr, c=c, lw=1.6, label=f'{n}  AUC {roc_auc_score(y, s):.3f}')
b.plot([0, 1], [0, 1], 'k:', lw=.8); b.set(xlabel='False positive rate', ylabel='True positive rate'); b.legend(fontsize=7, loc='lower right')
b.set_title(f'(b) Control: {int(y.sum())} DPP-4 actives vs {int((1 - y).sum())} matched decoys', fontsize=9)
fig.tight_layout(); fig.savefig(F / 'docking_scatter.png', dpi=200); plt.close(fig)

# ---- Figure 3: final 5 + reserve ----
order = ids + reserve; mols = [Chem.MolFromSmiles(fin.loc[k, 'smiles']) for k in order]
leg = [f"{k} [{fin.loc[k, 'role']}]\nCNN {scx.loc[k, 'cnn']:.3f}  aff {scx.loc[k, 'aff']:.2f}  pIC50 {scx.loc[k, 'pic50']:.2f}" for k in order]
Draw.MolsToGridImage(mols, molsPerRow=3, subImgSize=(430, 330), legends=leg).save(str(R / 'finalist_review/structures.png'))
print('figures written:', sorted(x.name for x in F.glob('*.png')), 'structures.png')
