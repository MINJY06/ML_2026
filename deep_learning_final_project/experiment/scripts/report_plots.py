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
OFF = [(6, 6), (-6, 12), (8, -14), (-40, -16), (6, 12), (-44, -30)]
for (k, mk), off in zip([(k, 'D') for k in ids] + [(k, 's') for k in reserve], OFF):
    r = scx.loc[k]; a.scatter(r.aff, r.cnn, s=60, c='#096b55' if mk == 'D' else 'white', edgecolor='k', marker=mk, zorder=5)
    a.annotate(k.replace('CHEMBL', ''), (r.aff, r.cnn), xytext=off, textcoords='offset points', fontsize=7, arrowprops=dict(arrowstyle='-', lw=.4))
a.set(xlabel='GNINA affinity (kcal/mol; lower = stronger predicted)', ylabel='GNINA CNN pose score (higher = more plausible pose)', ylim=(.2, 1.0))
a.invert_xaxis(); a.legend(fontsize=7, loc='lower left'); a.set_title('(a) Candidates: diamonds = final 5, square = reserve', fontsize=9)
enr2 = pd.read_csv(R / 'enrichment_dpp4_charge/results.csv'); enr2 = enr2[enr2.status == 'ok']
y1, y2 = enr.label.values, enr2.label.values
S = [('CNNscore, control 1', y1, enr.cnnscore.values, '#096b55', '--', 1.1), ('affinity, control 1', y1, -enr.affinity.values, '#ae5a16', '--', 1.1),
     ('CNNscore, charge-matched', y2, enr2.cnnscore.values, '#096b55', '-', 1.8), ('affinity, charge-matched', y2, -enr2.affinity.values, '#ae5a16', '-', 1.8),
     ('random score', y2, np.random.default_rng(13).random(len(y2)), '#888888', '-', 1.2)]
for n, yy, s, c, ls, lw in S:
    fpr, tpr, _ = roc_curve(yy, s); b.plot(fpr, tpr, c=c, ls=ls, lw=lw, label=f'{n}  AUC {roc_auc_score(yy, s):.3f}')
b.plot([0, 1], [0, 1], 'k:', lw=.8); b.set(xlabel='False positive rate', ylabel='True positive rate'); b.legend(fontsize=6.5, loc='lower right')
b.set_title(f'(b) Control: {int(y2.sum())} actives vs decoys\ndashed: {int((1 - y1).sum())} decoys, solid: {int((1 - y2).sum())} charge-matched decoys', fontsize=8.5)
fig.tight_layout(); fig.savefig(F / 'docking_scatter.png', dpi=200); plt.close(fig)

# ---- Figure 3: final 5 + reserve ----
order = ids + reserve; mols = [Chem.MolFromSmiles(fin.loc[k, 'smiles']) for k in order]
leg = [f"{k} [{fin.loc[k, 'role']}]\nCNN {scx.loc[k, 'cnn']:.3f}  aff {scx.loc[k, 'aff']:.2f}  pIC50 {scx.loc[k, 'pic50']:.2f}" for k in order]
Draw.MolsToGridImage(mols, molsPerRow=3, subImgSize=(430, 330), legends=leg).save(str(R / 'finalist_review/structures.png'))

# ---- Figure 4: reference structure 2RGU (chain A C-alpha trace, linagliptin, pocket residues) ----
from rdkit.Chem import Draw as _Draw
rec = [l for l in open(R / 'full4970/receptor.pdb') if l.startswith('ATOM')]
ca = [(l[17:20].strip(), int(l[22:26]), np.array([float(l[30:38]), float(l[38:46]), float(l[46:54])])) for l in rec if l[12:16] == ' CA ']
allatoms = np.array([[float(l[30:38]), float(l[38:46]), float(l[46:54])] for l in rec])
nat = Chem.MolFromMolBlock(open(R / 'full4970/native.sdf').read().split('$$$$')[0], removeHs=True)
lig = nat.GetConformer().GetPositions()
cax = np.array([c[2] for c in ca]); mu = cax.mean(0); u, sv, vt = np.linalg.svd(cax - mu); P = vt[:2].T
proj = lambda x: (x - mu) @ P
near = {}
for l in rec:
    d = np.linalg.norm(lig - np.array([float(l[30:38]), float(l[38:46]), float(l[46:54])]), axis=1).min()
    if d <= 4.0: near[(l[17:20].strip(), int(l[22:26]))] = True
KEY = {125: 'Arg125', 205: 'Glu205', 206: 'Glu206', 547: 'Tyr547', 630: 'Ser630', 662: 'Tyr662', 666: 'Tyr666', 740: 'His740'}
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.8), gridspec_kw=dict(width_ratios=[1.35, 1]))
xy = proj(cax); a.plot(xy[:, 0], xy[:, 1], c='#9aa5a8', lw=.7, zorder=1, label='DPP-4 chain A (C-alpha trace, 728 residues)')
pk = np.array([proj(c[2]) for c in ca if (c[0], c[1]) in near]); a.scatter(pk[:, 0], pk[:, 1], s=14, c='#287f79', zorder=3, label=f'pocket residues within 4 A of linagliptin (n={len(pk)})')
for (rn, rid, pos) in ca:
    if rid in KEY and (rn, rid) in near:
        q = proj(pos); k = list(KEY).index(rid); a.annotate(KEY[rid], q, xytext=((14, 16), (-48, 18), (14, -18), (-50, -16))[k % 4], textcoords='offset points', fontsize=7.5, color='#0b4f46', arrowprops=dict(arrowstyle='-', lw=.5))
for bd in nat.GetBonds():
    i, j = bd.GetBeginAtomIdx(), bd.GetEndAtomIdx(); q = proj(lig[[i, j]]); a.plot(q[:, 0], q[:, 1], c='#ae5a16', lw=2.2, zorder=4)
a.plot([], [], c='#ae5a16', lw=2.2, label='linagliptin (BI 1356, crystal pose)'); lc = proj(lig).mean(0); a.set_xlim(lc[0] - 15, lc[0] + 15); a.set_ylim(lc[1] - 13, lc[1] + 13); a.set_aspect('equal'); a.axis('off'); a.legend(fontsize=7, loc='upper right', frameon=True, framealpha=.92)
a.set_title('(a) 2RGU pocket (zoomed view of chain A, C-alpha trace)', fontsize=9)
im = _Draw.MolToImage(nat if False else Chem.MolFromSmiles('CC#CCn1c(nc2c1c(=O)n(Cc1nc(C)c3c(n1)cccc3)c(=O)n2C)N1CCC[C@H](C1)N'), size=(520, 360))
b.imshow(im); b.axis('off'); b.set_title('(b) Linagliptin (reference ligand, BI 1356)', fontsize=9)
names = ', '.join(sorted({f'{rn.title()}{rid}' for (rn, rid) in near}, key=lambda t: int(''.join(ch for ch in t if ch.isdigit()))))
b.text(0.5, -0.04, 'Residues within 4 A of the crystal ligand (n=%d):\n%s' % (len(near), names), transform=b.transAxes, ha='center', va='top', fontsize=6.5, wrap=True)
fig.subplots_adjust(bottom=0.2, wspace=0.05); fig.savefig(F / 'structure_2rgu.png', dpi=200, bbox_inches='tight'); plt.close(fig)

print('figures written:', sorted(x.name for x in F.glob('*.png')), 'structures.png')
